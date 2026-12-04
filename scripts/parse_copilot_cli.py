#!/usr/bin/env python3
"""Extract and validate the final assistant message from Copilot CLI JSONL output."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


ALLOWED_LABELS = {"bug", "enhancement", "question", "documentation", "good first issue"}


def assistant_text(path: Path) -> str:
    messages: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "assistant.message":
            data = event.get("data") or {}
            content = data.get("content")
            if isinstance(content, str) and content.strip():
                messages.append(content.strip())
    if not messages:
        raise ValueError("Copilot CLI output contains no assistant.message event")
    return messages[-1]


def parse_object(text: str) -> dict[str, Any]:
    value = json.loads(text)
    if not isinstance(value, dict):
        raise ValueError("assistant response must be a JSON object")
    labels = value.get("labels")
    summary = value.get("summary")
    plan = value.get("plan")
    if not isinstance(labels, list):
        raise ValueError("labels must be an array")
    clean_labels = [str(x).strip().lower() for x in labels if str(x).strip().lower() in ALLOWED_LABELS]
    if not clean_labels:
        clean_labels = ["question"]
    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("summary must be a non-empty string")
    if isinstance(plan, str):
        plan = [part.strip(" -\t") for part in plan.splitlines() if part.strip(" -\t")]
    if not isinstance(plan, list):
        raise ValueError("plan must be an array")
    clean_plan = [str(item).strip() for item in plan if str(item).strip()]
    if not 2 <= len(clean_plan) <= 5:
        raise ValueError("plan must contain 2–5 separate actionable steps; refusing to publish a collapsed or generic plan")
    if any(len(item) > 400 for item in clean_plan):
        raise ValueError("each plan step must be at most 400 characters")
    return {"labels": clean_labels[:3], "summary": summary.strip()[:500], "plan": clean_plan}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--github-output", type=Path, required=True)
    args = parser.parse_args()
    text = assistant_text(args.input)
    result = parse_object(text)
    payload = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    delimiter = "COPILOT_RESPONSE_" + hashlib.sha256(payload.encode("utf-8")).hexdigest()[:20]
    with args.github_output.open("a", encoding="utf-8") as stream:
        stream.write(f"response<<{delimiter}\n{payload}\n{delimiter}\n")
    print("Copilot CLI response parsed and contract-checked; plan_steps=" + str(len(result["plan"])))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as error:
        raise SystemExit(f"Copilot response rejected: {error}")
