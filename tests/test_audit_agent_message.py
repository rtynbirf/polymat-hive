import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts.audit_agent_message import audit_bundle, canonical


class ReadOnlyAuditorTests(unittest.TestCase):
    def make_bundle(self, root, *, good=True):
        task = "issue:owner/repo#7:triage"
        publish_task = "publish:" + task
        summary = "Add timeout readback and fingerprint verification before retry."
        plan = [
            "Read the existing comment marker after timeout.",
            "Compare the stored fingerprint before retry.",
            "Record the evidence ledger result.",
        ]
        labels = ["bug"]
        if not good:
            summary = "TEST ONLY — issue title copied verbatim"
            plan = ["Уточнить детали у автора.", "Проверить похожие выпуски.", "Взять в работу."]
            labels = ["question"]

        receipt = {
            "schema_version": "agent-message/0.1",
            "task_id": task,
            "context_refs": ["https://github.com/owner/repo/issues/7"],
            "status": "PARTIAL",
            "verdict": {"status": "PENDING"},
            "constraints": {"applied_labels": labels, "triage_summary": summary, "triage_plan": plan},
        }
        events = [
            {"type": "AGENT_MESSAGE_ACCEPTED", "payload": {"task_id": publish_task}},
            {"type": "INTENT_ACCEPTED", "payload": {"intent_id": publish_task}},
            {"type": "VERIFICATION" if good else "RECOVERY_VERIFICATION",
             "payload": {"intent_id": publish_task, "verdict": "PASS" if good else "FAIL"}},
        ]
        prev = "0" * 64
        lines = []
        for seq, event in enumerate(events):
            body = {
                "seq": seq, "prev_hash": prev, "type": event["type"],
                "payload": event["payload"], "time_ns": seq + 1,
            }
            digest = hashlib.sha256(canonical(body).encode("utf-8")).hexdigest()
            lines.append({**body, "hash": digest})
            prev = digest

        marker = f"singulyar-agent-message:{publish_task}:fp:"
        comment_url = "https://github.com/owner/repo/issues/7#issuecomment-77"
        evidence = {
            "dispatch_result": {
                "status": "PARTIAL" if good else "FAILED",
                "runtime_state": "CONFIRMED" if good else "FAILED",
                "task_id": publish_task,
            },
            "ledger_valid": True,
            "ledger_checkpoint": {"count": len(lines), "hash": prev},
            "comment_url": comment_url if good else "",
        }
        (root / "agent-message.json").write_text(json.dumps(receipt), encoding="utf-8")
        (root / "eir-evidence.json").write_text(json.dumps(evidence), encoding="utf-8")
        (root / "eir-evidence.jsonl").write_text(
            "".join(canonical(event) + "\n" for event in lines), encoding="utf-8"
        )
        issue = {
            "title": "Add timeout recovery for GitHub adapter",
            "body": "The adapter must verify the issue comment fingerprint after timeout and preserve evidence ledger.",
            "labels": [{"name": label} for label in labels],
        }
        comments = [{"body": f"<!-- {marker}abc123 -->", "html_url": comment_url}]
        return issue, comments

    def test_relevant_triage_and_confirmed_effect_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            issue, comments = self.make_bundle(root, good=True)
            result = audit_bundle(root, issue, comments, "owner/repo", 7)
            self.assertEqual(result["verdict"], "PASS")
            self.assertTrue(result["operational_pass"])
            self.assertTrue(result["semantic_heuristic_pass"])

    def test_title_echo_and_generic_plan_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            issue, comments = self.make_bundle(root, good=False)
            result = audit_bundle(root, issue, comments, "owner/repo", 7)
            self.assertEqual(result["verdict"], "REJECT")
            self.assertFalse(result["semantic_heuristic_pass"])

    def test_english_triage_for_russian_issue_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            issue, comments = self.make_bundle(root, good=True)
            issue["body"] = "Проверьте receipt, fingerprint и evidence ledger через readback. Сохраните checkpoint."
            result = audit_bundle(root, issue, comments, "owner/repo", 7)
            self.assertFalse(result["checks"]["language_matches_issue"])
            self.assertFalse(result["semantic_heuristic_pass"])
            self.assertEqual(result["verdict"], "REJECT")


    def test_russian_issue_with_technical_terms_rejects_english_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            issue, comments = self.make_bundle(root, good=True)
            issue["title"] = "Проверка readback и receipt"
            issue["body"] = (
                "Проверьте receipt, fingerprint и evidence ledger через readback. "
                "Сохраните checkpoint и сравните результат."
            )
            result = audit_bundle(root, issue, comments, "owner/repo", 7)
            self.assertFalse(result["checks"]["language_matches_issue"])
            self.assertFalse(result["semantic_heuristic_pass"])
            self.assertTrue(any("language" in item for item in result["findings"]))

    def test_russian_output_with_english_technical_terms_matches_russian_issue(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            issue, comments = self.make_bundle(root, good=True)
            issue["title"] = "Проверка readback и receipt"
            issue["body"] = (
                "Проверьте receipt, fingerprint и evidence ledger через readback. "
                "Сохраните checkpoint и сравните результат."
            )
            receipt_path = root / "agent-message.json"
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            receipt["constraints"]["triage_summary"] = (
                "Проверить подтверждение чтения и целостность журнала evidence ledger."
            )
            receipt["constraints"]["triage_plan"] = [
                "Считать marker через readback и сверить fingerprint.",
                "Пересчитать hash-chain и checkpoint журнала.",
                "Зафиксировать PARTIAL без повышения до SUCCESS."
            ]
            receipt_path.write_text(json.dumps(receipt, ensure_ascii=False), encoding="utf-8")
            result = audit_bundle(root, issue, comments, "owner/repo", 7)
            self.assertTrue(result["checks"]["language_matches_issue"])

    def test_single_string_plan_is_one_step_and_has_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            issue, comments = self.make_bundle(root, good=True)
            receipt_path = root / "agent-message.json"
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            receipt["constraints"]["triage_plan"] = (
                "Первый шаг; второй шаг; третий шаг."
            )
            receipt_path.write_text(json.dumps(receipt, ensure_ascii=False), encoding="utf-8")
            result = audit_bundle(root, issue, comments, "owner/repo", 7)
            self.assertFalse(result["checks"]["plan_has_at_least_two_steps"])
            self.assertTrue(any("structured step" in item for item in result["findings"]))

    def test_reject_always_explains_plan_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            issue, comments = self.make_bundle(root, good=True)
            receipt_path = root / "agent-message.json"
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            receipt["constraints"]["triage_plan"] = ["Один шаг."]
            receipt_path.write_text(json.dumps(receipt, ensure_ascii=False), encoding="utf-8")
            result = audit_bundle(root, issue, comments, "owner/repo", 7)
            self.assertEqual(result["verdict"], "REJECT")
            self.assertTrue(result["findings"])
            self.assertTrue(any("structured step" in item for item in result["findings"]))

    def test_changed_payload_failure_is_not_operational_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            issue, comments = self.make_bundle(root, good=False)
            result = audit_bundle(root, issue, comments, "owner/repo", 7)
            self.assertFalse(result["operational_pass"])
            self.assertIn("applied_labels_present", result["checks"])


if __name__ == "__main__":
    unittest.main()
