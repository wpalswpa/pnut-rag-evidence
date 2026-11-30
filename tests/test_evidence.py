import json
import re
import unittest
from pathlib import Path

from evidence.check_record import check

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT / "evidence" / name).read_text(encoding="utf-8"))


def readme():
    return (ROOT / "README.md").read_text(encoding="utf-8")


def comma(n):
    return f"{n:,}"


class EvidenceTests(unittest.TestCase):
    def test_historical_totals_and_image_hashes(self):
        self.assertEqual(check(), {"A_raw": "3/18", "B_scoped": "18/18",
                                  "C_scoped_ontology": "18/18", "D_existing_bundle": "18/18",
                                  "E_dense_raw": "4/18", "F_dense_scoped": "17/18"})


class McpDemoTests(unittest.TestCase):
    def setUp(self):
        self.d = load("mcp-demo.json")
        self.steps = self.d["steps"]

    def test_tools_and_four_step_order(self):
        self.assertEqual(self.d["tools"], ["list_documents", "list_riders", "search_clauses", "get_clause",
                                           "lookup_ontology", "calculate_silson", "submit_feedback"])
        self.assertEqual([s["tool"] for s in self.steps[:4]],
                         ["list_documents", "list_riders", "search_clauses", "get_clause"])
        self.assertFalse(any(s["is_error"] for s in self.steps[:4]))

    def test_scope_kept_and_clause_read(self):
        doc = self.steps[0]["result"]["documents"][0]
        self.assertEqual(doc["rider_count"], 717)
        hits = self.steps[2]["result"]["hits"]
        self.assertTrue(self.steps[2]["result"]["scoped"])
        self.assertEqual({h["doc_id"] for h in hits}, {doc["doc_id"]})
        clause = self.steps[3]["result"]
        self.assertEqual(clause["doc_id"], doc["doc_id"])
        self.assertIn("골절진단비", clause["text"])

    def test_guards(self):
        cap, hint = self.steps[4], self.steps[5]
        self.assertEqual(cap["args"]["limit"], 200)
        self.assertEqual(len(cap["result"]["riders"]), cap["result"]["next_offset"])
        self.assertLess(cap["result"]["next_offset"], 200)
        self.assertTrue(hint["is_error"])
        self.assertIn("먼저 list_documents", hint["message"])

    def test_readme_numbers_match_record(self):
        text = readme()
        total = sum(s["response_chars"] for s in self.steps[:4])
        self.assertEqual(total, self.d["four_step_chars"])
        self.assertIn(f"**{comma(total)}**", text)
        self.assertIn(comma(self.d["whole_document"]["text_chars"]), text)
        self.assertIn(f'{comma(self.d["whole_document"]["last_page"])}쪽', text)
        for s in self.steps[:4]:
            self.assertIn(f'| {comma(s["response_chars"])} |', text)
        riders = self.steps[1]["result"]["riders"]
        self.assertIn(f"골절 관련 특약 {len(riders)}개", text)
        self.assertIn(f'발췌 {len(self.steps[2]["result"]["hits"])}건', text)
        self.assertIn(f'`next_offset: {self.steps[4]["result"]["next_offset"]}`', text)


class AnswerCheckTests(unittest.TestCase):
    def test_same_golden_set_and_readme_rates(self):
        d = load("answer-check.json")
        self.assertEqual(len({r["golden_sha256"] for r in d["runs"]}), 1)
        text = readme()
        for r in d["runs"]:
            self.assertEqual(r["questions"], 144)
            self.assertIn(f'{r["citation_hallucination_rate"] * 100:.2f}%', text)
        for r in d["runs"]:
            if r["in_portfolio"]:
                self.assertIn(f'{r["holdout_citation_hallucination_rate"] * 100:.2f}%', text)


class PublicScopeTests(unittest.TestCase):
    def test_no_connection_strings_or_old_name(self):
        bad = re.compile(r"postgres(ql)?://|password=|찾았슈|foundshu", re.I)
        for path in ROOT.rglob("*"):
            if ".git" in path.parts or "__pycache__" in path.parts or not path.is_file():
                continue
            if path.suffix not in {".md", ".json", ".py", ".yml"}:
                continue
            if path.name == "test_evidence.py":
                continue
            self.assertIsNone(bad.search(path.read_text(encoding="utf-8")), path)


if __name__ == "__main__":
    unittest.main()
