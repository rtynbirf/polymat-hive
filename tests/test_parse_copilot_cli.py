import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from parse_copilot_cli import parse_object


class CopilotCliParserTests(unittest.TestCase):
    def test_accepts_clean_json_response(self):
        result = parse_object('{"labels":["bug"],"summary":"Падает импорт","plan":["Воспроизвести ошибку импорта","Проверить трассировку и версию зависимости"]}')
        self.assertEqual(result["labels"], ["bug"])
        self.assertEqual(len(result["plan"]), 2)

    def test_strips_numbering_from_individual_plan_items(self):
        result = parse_object('{"labels":["enhancement"],"summary":"Суть","plan":["1. Проверить receipt","2) Сверить fingerprint"]}')
        self.assertEqual(result["plan"], ["Проверить receipt", "Сверить fingerprint"])

    def test_rejects_collapsed_single_step(self):
        with self.assertRaisesRegex(ValueError, "2–5 separate actionable steps"):
            parse_object('{"labels":["question"],"summary":"Проверка","plan":["Проверить receipt, hash-chain, checkpoint, marker и fingerprint"]}')

    def test_rejects_missing_or_invalid_json_contract(self):
        with self.assertRaises(ValueError):
            parse_object('{"labels":["bug"],"summary":"Нет плана","plan":[]}')

    def test_filters_unapproved_labels_and_uses_safe_question(self):
        result = parse_object('{"labels":["admin","question"],"summary":"Нужны детали","plan":["Уточнить ожидаемый результат","Проверить связанный сценарий"]}')
        self.assertEqual(result["labels"], ["question"])

    def test_rejects_non_json_or_markdown_wrapped_output(self):
        with self.assertRaises(ValueError):
            parse_object('Ответ: {"labels":["bug"],"summary":"Суть","plan":["Шаг один","Шаг два"]}')


if __name__ == "__main__":
    unittest.main()
