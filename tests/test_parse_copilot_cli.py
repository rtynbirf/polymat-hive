import json
import tempfile
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))

from parse_copilot_cli import assistant_text, parse_object


class CopilotCliParserTests(unittest.TestCase):
    def test_extracts_last_assistant_message(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            path.write_text(
                json.dumps({"type": "assistant.message", "data": {"content": "first"}}) + "\n" +
                json.dumps({"type": "tool.execution", "data": {}}) + "\n" +
                json.dumps({"type": "assistant.message", "data": {"content": '{"labels":["bug"],"summary":"Суть","plan":["Шаг один","Шаг два"]}'}}) + "\n",
                encoding="utf-8",
            )
            self.assertIn('"summary":"Суть"', assistant_text(path))

    def test_accepts_two_or_more_separate_steps(self):
        result = parse_object('{"labels":["bug"],"summary":"Падает импорт","plan":["Воспроизвести ошибку импорта","Проверить трассировку и версию зависимости"]}')
        self.assertEqual(len(result["plan"]), 2)

    def test_rejects_collapsed_single_step(self):
        with self.assertRaisesRegex(ValueError, "2–5 separate actionable steps"):
            parse_object('{"labels":["question"],"summary":"Проверка","plan":["Проверить receipt, hash-chain, checkpoint, marker и fingerprint"]}')

    def test_rejects_missing_or_invalid_json_contract(self):
        with self.assertRaises(ValueError):
            parse_object('{"labels":["bug"],"summary":"Нет плана","plan":[]}')

    def test_filters_unapproved_labels_and_uses_safe_question(self):
        result = parse_object('{"labels":["admin","question"],"summary":"Нужны детали","plan":["Уточнить ожидаемый результат","Проверить связанный сценарий"]}')
        self.assertEqual(result["labels"], ["question"])


if __name__ == "__main__":
    unittest.main()
