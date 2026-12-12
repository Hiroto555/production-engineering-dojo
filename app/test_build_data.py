"""Cross-check the v3.0 sources and both offline distribution formats."""

import json
import re
import unittest
from collections import Counter
from pathlib import Path

from app.build_data import build_data


APP = Path(__file__).resolve().parent
KNOWLEDGE = APP.parent / "knowledge"


class DojoDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = build_data()
        cls.cases = {record["id"]: record for record in cls.data["cases"]}

    def test_all_178_records_have_original_detail_and_sources(self):
        records = self.data["cases"]
        self.assertEqual([r["id"] for r in records], [f"PE-{n:04d}" for n in range(1, 179)])
        files = {p.name: p.read_text(encoding="utf-8") for p in (KNOWLEDGE / "records").glob("*.md")}
        self.assertEqual(len({r["file"] for r in records}), 17)
        self.assertEqual(len({r["body"] for r in records}), 178)
        for r in records:
            with self.subTest(case=r["id"]):
                self.assertTrue(r["title"].strip() and r["summary"].strip())
                self.assertIn("](https://github.com/", r["sources"])
                self.assertIn("原則", r["body"])
                self.assertNotRegex(r["body"], r"(?m)^#{2,3} PE-\d{4}")
                self.assertEqual(r["body"].count("```") % 2, 0)
                source = files[r["file"]]
                heading = re.search(r"(?m)^#{2,3} " + r["id"] + r".+$", source)
                self.assertIsNotNone(heading)
                self.assertTrue(source[heading.end():].lstrip().startswith(r["body"]))

    def test_case_filters(self):
        records = self.data["cases"]
        self.assertEqual(Counter(r["wave"] for r in records), {1: 40, 2: 40, 3: 50, 4: 48})
        self.assertEqual(len({r["oss"] for r in records}), 16)
        self.assertEqual({r["priority"] for r in records}, {"P0", "P1"})

    def test_29_domains_match_index_and_product_counts(self):
        domains = self.data["domains"]
        ids = [f"{n:02d}" for n in range(1, 30)]
        self.assertEqual([d["id"] for d in domains], ids)
        for r in self.cases.values():
            self.assertTrue(r["domains"] and set(r["domains"]).issubset(ids))
            self.assertEqual(len(set(r["domains"])), len(r["domains"]))
        bible = (KNOWLEDGE / "bible/production_engineering_bible_v3.0.md").read_text(encoding="utf-8")
        for domain in domains:
            key = domain["id"]
            with self.subTest(domain=key):
                members = [r for r in self.cases.values() if key in r["domains"]]
                index_line = next(line for line in bible.splitlines() if f'id="domain-{key}"' in line)
                self.assertCountEqual([r["id"] for r in members], re.findall(r"\[(PE-\d{4})\]", index_line))
                self.assertEqual(domain["caseCount"], len(members))
                self.assertEqual(domain["ossCount"], len({r["oss"] for r in members}))
                if key >= "26":
                    self.assertEqual((domain["caseCount"], domain["ossCount"]), (12, 1))
        self.assertEqual(len(self.data["principles"]), 18)

    def test_52_questions_answers_and_primary_links(self):
        questions = self.data["questions"]
        self.assertEqual([q["id"] for q in questions], [f"Q{n:02d}" for n in range(1, 53)])
        original = (KNOWLEDGE / "drills/review_drill_v3.0_52q.md").read_text(encoding="utf-8")
        self.assertEqual([q["before"] for q in questions], re.findall(r"^```.+?^```$", original, re.M | re.S))
        for q in questions:
            with self.subTest(question=q["id"]):
                self.assertIn(q["difficulty"], {"初級", "中級", "上級"})
                for field in ("title", "topic", "prompt", "answer", "sources", "criteria"):
                    self.assertTrue(q[field].strip(), field)
                    self.assertIn(q[field], original)
                self.assertIn("](https://github.com/", q["sources"])
                self.assertTrue(q["cases"])
                linked = [self.cases[key] for key in q["cases"]]
                self.assertCountEqual(q["domains"], {d for r in linked for d in r["domains"]})
                self.assertCountEqual(q["oss"], {r["oss"] for r in linked})

    def test_22_rules_and_14_groups_of_six(self):
        standards = self.data["standards"]
        self.assertEqual(len(standards["core"]), 22)
        self.assertTrue(all(rule.strip() for rule in standards["core"]))
        groups = standards["groups"]
        self.assertEqual(len(groups), 14)
        self.assertEqual(len({g["id"] for g in groups}), 14)
        items = [item for g in groups for item in g["items"]]
        self.assertEqual(len(items), 84)
        source = (KNOWLEDGE / "standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md").read_text(encoding="utf-8")
        self.assertEqual(items, re.findall(r"^- \[ \] (.+)$", source, re.M))
        for group in groups:
            self.assertEqual(len(group["items"]), 6)
            self.assertTrue(group["cases"] and set(group["cases"]).issubset(self.cases))

    def test_six_ci_gates_and_subsections(self):
        gates = self.data["standards"]["gates"]
        self.assertEqual(len(gates), 6)
        self.assertEqual(len({g["id"] for g in gates}), 6)
        self.assertTrue(all(g["title"].strip() and g["body"].strip() for g in gates))
        body = next(g["body"] for g in gates if g["id"] == "gate-tests")
        for subsection in ("mobile", "ai", "rls", "voice"):
            self.assertIn(f'id="suite-{subsection}"', body)

    def test_advisory_boundary_and_severity_totals(self):
        rows = self.data["advisories"]
        self.assertEqual([r["id"] for r in rows], [f"B{n}" for n in range(1, 8)])
        self.assertEqual([r["count"] for r in rows], [258, 34, 53, 41, 145, 65, 85])
        self.assertEqual(sum(r["count"] for r in rows), 681)
        severity = Counter()
        for row in rows:
            self.assertEqual(row["count"], sum(row["severity"].values()))
            severity.update(row["severity"])
        self.assertEqual(severity, {"Critical": 42, "High": 170, "Medium": 379, "Low": 90})

    def test_generated_json_and_javascript_match_build(self):
        payload = (APP / "data/kb_data.json").read_text(encoding="utf-8")
        script = (APP / "data/kb_data.js").read_text(encoding="utf-8").strip()
        prefix = "window.__KB_DATA__ = "
        self.assertTrue(script.startswith(prefix) and script.endswith(";"))
        self.assertEqual(json.loads(payload), self.data)
        self.assertEqual(json.loads(script[len(prefix):-1]), self.data)


if __name__ == "__main__":
    unittest.main()
