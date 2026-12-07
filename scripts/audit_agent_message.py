#!/usr/bin/env python3
"""Read-only, independent verifier for Agent Message receipts and EIR evidence.

This auditor never writes to GitHub. It checks provenance, ledger integrity,
remote postconditions, and a conservative semantic-relevance heuristic.
A PASS is not a claim that the model's assertions are true.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ZERO_HASH = "0" * 64
STOPWORDS = {
    "this", "that", "with", "from", "have", "will", "your", "into", "only",
    "issue", "issues", "task", "test", "marker", "plan", "create", "write",
    "new", "detailed", "release", "please", "about", "after", "before",
    "для", "это", "как", "или", "что", "при", "надо", "нужно", "можно",
    "этот", "эта", "эти", "его", "её", "они", "она", "оно", "быть",
    "тест", "тестовый", "выпуск", "задачу", "задача", "план", "автора",
    "работу", "похожие", "взять", "созданный", "исключительно",
}
GENERIC_PLAN = (
    "уточнить детали у автора",
    "проверить похожие выпуски",
    "взять в работу",
    "create a new issue",
    "write a detailed plan",
    "write a task marker",
)


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def verify_ledger(path: Path, checkpoint: dict) -> tuple[bool, int, str, str]:
    previous = ZERO_HASH
    count = 0
    for expected_seq, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
        event = json.loads(line)
        body = {key: event[key] for key in ("seq", "prev_hash", "type", "payload", "time_ns")}
        digest = hashlib.sha256(canonical(body).encode("utf-8")).hexdigest()
        if event["seq"] != expected_seq or event["prev_hash"] != previous or event["hash"] != digest:
            return False, expected_seq, previous, f"broken hash chain at seq={expected_seq}"
        previous = digest
        count += 1
    matches = checkpoint == {"count": count, "hash": previous}
    return matches, count, previous, "" if matches else "checkpoint does not match JSONL head"


def fetch_json(url: str, token: str) -> Any:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "singulyar-readonly-auditor/0.1",
        },
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def cyrillic_ratio(value: str) -> float:
    letters = re.findall(r"[A-Za-zА-Яа-яЁё]", value)
    if not letters:
        return 0.0
    return sum(1 for char in letters if re.match(r"[А-Яа-яЁё]", char)) / len(letters)


def tokens(value: str) -> set[str]:
    return {
        word for word in re.findall(r"[a-zа-яё]{4,}", value.lower())
        if word not in STOPWORDS
    }


def audit_bundle(bundle: Path, issue: dict, comments: list[dict], repo: str, number: int) -> dict:
    findings: list[str] = []
    checks: dict[str, Any] = {}
    receipt = load_json(bundle / "agent-message.json")
    evidence = load_json(bundle / "eir-evidence.json")
    dispatch = evidence.get("dispatch_result") or {}

    expected_task = f"issue:{repo}#{number}:triage"
    issue_url = f"https://github.com/{repo}/issues/{number}"
    checks["task_id_matches_issue"] = receipt.get("task_id") == expected_task
    checks["issue_context_bound"] = issue_url in (receipt.get("context_refs") or [])
    checks["receipt_is_not_success"] = receipt.get("status") == "PARTIAL" and (receipt.get("verdict") or {}).get("status") == "PENDING"

    ledger_ok, ledger_count, ledger_head, ledger_error = verify_ledger(
        bundle / "eir-evidence.jsonl", evidence.get("ledger_checkpoint") or {}
    )
    checks["ledger_hash_chain_and_checkpoint"] = ledger_ok
    checks["ledger_valid_claim"] = evidence.get("ledger_valid") is True
    checks["ledger_count"] = ledger_count
    checks["ledger_head"] = ledger_head
    if ledger_error:
        findings.append(ledger_error)

    task_id = dispatch.get("task_id") or f"publish:{receipt.get('task_id', '')}"
    marker_prefix = f"singulyar-agent-message:{task_id}:fp:"
    marker_comments = [c for c in comments if marker_prefix in (c.get("body") or "")]
    checks["marker_comment_count"] = len(marker_comments)
    checks["exactly_one_marker_comment"] = len(marker_comments) == 1
    comment_url = evidence.get("comment_url") or ""
    checks["comment_url_matches_readback"] = bool(
        comment_url and any(c.get("html_url") == comment_url for c in marker_comments)
    )

    applied = set((receipt.get("constraints") or {}).get("applied_labels") or [])
    remote_labels = {label.get("name") for label in issue.get("labels") or []}
    missing_labels = sorted(applied - remote_labels)
    checks["applied_labels_present"] = not missing_labels
    checks["missing_labels"] = missing_labels

    checks["eir_runtime_confirmed"] = dispatch.get("runtime_state") == "CONFIRMED"
    checks["eir_result_partial"] = dispatch.get("status") == "PARTIAL"
    checks["postcondition_pass"] = any(
        event.get("type") in ("VERIFICATION", "RECOVERY_VERIFICATION")
        and (event.get("payload") or {}).get("verdict") == "PASS"
        for event in (json.loads(line) for line in (bundle / "eir-evidence.jsonl").read_text(encoding="utf-8").splitlines())
    )
    operational_ok = all(
        checks[key] for key in (
            "task_id_matches_issue", "issue_context_bound", "receipt_is_not_success",
            "ledger_hash_chain_and_checkpoint", "ledger_valid_claim",
            "exactly_one_marker_comment", "comment_url_matches_readback",
            "applied_labels_present", "eir_runtime_confirmed", "eir_result_partial",
            "postcondition_pass",
        )
    )

    constraints = receipt.get("constraints") or {}
    summary = str(constraints.get("triage_summary") or "")
    plan_items = constraints.get("triage_plan") or []
    plan = " ".join(str(item) for item in plan_items)
    title = str(issue.get("title") or "")
    body = str(issue.get("body") or "")
    summary_norm = re.sub(r"\s+", " ", summary.lower()).strip()
    title_norm = re.sub(r"\s+", " ", title.lower()).strip()
    title_echo = bool(title_norm and title_norm in summary_norm)
    body_terms = tokens(body + " " + title)
    output_terms = tokens(summary + " " + plan)
    overlap = sorted(body_terms & output_terms)
    generic = [phrase for phrase in GENERIC_PLAN if phrase in plan.lower()]
    # The issue body is the primary language signal; titles are often English slugs
    # or copied identifiers and must not dilute a Russian description.
    body_is_russian = cyrillic_ratio(body) >= 0.30
    output_is_russian = cyrillic_ratio(summary + " " + plan) >= 0.30
    language_matches = not body_is_russian or output_is_russian
    semantic_ok = (
        bool(summary.strip()) and len(plan_items) >= 2 and not title_echo
        and bool(overlap) and not generic and language_matches
    )
    checks["language_matches_issue"] = language_matches
    checks["summary_not_title_echo"] = not title_echo
    checks["plan_has_at_least_two_steps"] = len(plan_items) >= 2
    checks["plan_topic_overlap"] = overlap
    checks["generic_plan_phrases"] = generic
    checks["semantic_relevance_heuristic"] = semantic_ok
    if title_echo:
        findings.append("summary echoes the issue title instead of summarizing its substance")
    if not overlap:
        findings.append("plan/summary contain no meaningful terms from the issue")
    if generic:
        findings.append("plan contains generic fallback instructions")
    if not language_matches:
        findings.append("triage language does not match the issue language")

    verdict = "PASS" if operational_ok and semantic_ok else "REJECT"
    if not operational_ok:
        findings.append("operational evidence or remote postcondition did not pass")
    return {
        "auditor_id": "singulyar.readonly-evidence-auditor/0.1",
        "auditor_type": "deterministic_read_only",
        "scope": ["provenance", "hash_chain", "remote_postcondition", "semantic_relevance_heuristic"],
        "verdict": verdict,
        "operational_pass": operational_ok,
        "semantic_heuristic_pass": semantic_ok,
        "checks": checks,
        "findings": findings,
        "limitations": [
            "This is an independent deterministic screen, not a human or second-model truth judgment.",
            "A PASS means evidence and relevance heuristics passed; it does not prove factual correctness.",
            "SUCCESS still requires the protocol's separately governed semantic auditor verdict.",
        ],
        "evidence_refs": [issue_url, evidence.get("comment_url", "")],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle", type=Path, default=Path("audit-input"))
    parser.add_argument("--output", type=Path, default=Path("audit-result.json"))
    args = parser.parse_args()
    token = os.environ.get("GITHUB_TOKEN", "")
    repo = os.environ["GITHUB_REPOSITORY"]
    number = int(os.environ["ISSUE_NUMBER"])
    api = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    if not token:
        raise SystemExit("GITHUB_TOKEN is required (read-only)")
    issue = fetch_json(f"{api}/repos/{repo}/issues/{number}", token)
    comments = []
    for page in range(1, 21):
        batch = fetch_json(
            f"{api}/repos/{repo}/issues/{number}/comments?per_page=100&page={page}", token
        )
        comments.extend(batch)
        if len(batch) < 100:
            break
    result = audit_bundle(args.bundle, issue, comments, repo, number)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
