import json
import sys
import unittest
from collections import Counter
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from build_pilot_dataset import GOLD_EVIDENCE, REPO_IDS, STRATUM_COUNTS, build_pilot_dataset
from clients.base import JEV_USD_PER_MILLION, DecisionResult, MockDecisionClient
from db import get_conn, init_db
from eval_pilot_metrics import evaluate_pilot, load_results, recall_at_threshold
from local_git import pull_request_files
from stage1_filter import classify_text_and_files


class Stage1Tests(unittest.TestCase):
    rubric = json.loads((ROOT / "config" / "rubric.json").read_text(encoding="utf-8"))

    def classify(self, title, body="", files=None, author="maintainer", **kwargs):
        return classify_text_and_files(author, title, body, files or [], 0, 0, self.rubric, **kwargs)

    def test_bulk_subjects_preempt_package_keywords(self):
        for title in (
            "requirements: Upgrade Python requirements",
            "Upgrade Python requirements",
            "[Backport]  Upgrade Python requirements.",
            "Upgrade JavaScript dependencies",
        ):
            with self.subTest(title=title):
                flag = self.classify(title, body="google-auth, stripe, filelock, cachetools, backoff")
                self.assertEqual(flag, ("noise", "dependency_upgrade", [], [], 0))

    def test_lock_and_requirements_only_updates(self):
        files = ["deploy/requirements/prod.txt", "requirements_dev.in", "uv.lock", "pyproject.toml"]
        self.assertEqual(
            self.classify("Refresh production pins", "auth backoff", files=files)[:2],
            ("noise", "dependency_upgrade"),
        )
        self.assertEqual(
            self.classify("Refresh production pins", dependency_files=["pnpm-lock.yaml", "package.json"])[:2],
            ("noise", "dependency_upgrade"),
        )

    def test_security_update_survives_dependency_bot_and_docs_filters(self):
        cases = (
            ("Bump urllib3 from 1.26.0 to 1.26.1", "Fixes CVE-2026-12345.", ["requirements.txt"], "dependabot[bot]"),
            ("chore(deps): bump example for GHSA-2c2h-778f-773j", "", [], "renovate[bot]"),
            ("[ai] requirements: Upgrade brotli for security fix.", "", ["uv.lock", "version.py"], "maintainer"),
            ("Refresh pinned packages", "Address a known vulnerability in the client.", ["requirements.txt"], "maintainer"),
        )
        for title, body, files, author in cases:
            with self.subTest(title=title):
                bucket, reason, categories, _, score = self.classify(title, body, files, author)
                self.assertEqual((bucket, reason), ("fast_track", None))
                self.assertIn("security_auth", categories)
                self.assertGreaterEqual(score, 35)

    def test_general_manifest_and_application_changes_remain_eligible(self):
        self.assertEqual(self.classify("Change start command", files=["package.json"])[0], "normal")
        bucket, reason, *_ = self.classify(
            "Update auth dependency to 2.0", files=["package-lock.json", "src/auth/permissions.py"]
        )
        self.assertEqual((bucket, reason), ("fast_track", None))


class LocalGitTests(unittest.TestCase):
    def test_pr_range_requires_matching_merge_time_and_file_count(self):
        head, parent, base = "a" * 40, "b" * 40, "c" * 40
        log = f"1704067200 {parent}\n1704067200 {base}\n1704067100 {'d' * 40}\n".encode()
        with TemporaryDirectory() as directory:
            repos = Path(directory)
            (repos / "zulip").mkdir()
            for time, count, expected in (
                ("2024-01-01T00:00:01Z", 2, (["first.py", "second.py"], base)),
                ("2024-01-01T00:00:01Z", 3, (["second.py"], None)),
                ("2024-01-01T00:00:10Z", 2, (["second.py"], None)),
            ):
                with self.subTest(time=time, count=count):
                    with patch("local_git._git", return_value=log), patch(
                        "local_git._changed_files", side_effect=[["second.py"], ["first.py", "second.py"]]
                    ):
                        self.assertEqual(pull_request_files("zulip", head, count, time, repos), expected)


class PilotDatasetTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.db = self.root / "lab.sqlite"
        self.output = self.root / "pilot"
        init_db(self.db)
        with closing(get_conn(self.db)) as conn:
            conn.executemany(
                "INSERT INTO repos (repo_id, owner, name, default_branch) VALUES (?, ?, ?, 'main')",
                ((repo, repo, repo) for repo in REPO_IDS),
            )
            for repo, item_type, item_id in GOLD_EVIDENCE:
                self.add_item(conn, repo, item_type, item_id, "fast_track", 95)
            for i in range(21):
                self.add_item(conn, "zulip", "advisory", f"ADVISORY-{i:02d}", "fast_track", 90)
            for repo in REPO_IDS:
                for bucket, count in (("fast_track", 45), ("normal", 52), ("noise", 14)):
                    for i in range(count):
                        item_id = sha256(f"{repo}/{bucket}/{i}".encode()).hexdigest()[:40]
                        score = 70 if bucket == "fast_track" else 0
                        self.add_item(conn, repo, "commit", item_id, bucket, score, i)
            conn.execute(
                """
                INSERT INTO commits (repo_id, sha, subject)
                SELECT repo_id, merge_commit_sha, 'Duplicate PR representation'
                FROM pull_requests
                """
            )
            conn.execute(
                """
                INSERT INTO stage1_flags (repo_id, item_type, item_id, bucket, priority_score)
                SELECT repo_id, 'commit', merge_commit_sha, 'fast_track', 175 FROM pull_requests
                """
            )
            conn.commit()

    @staticmethod
    def add_item(conn, repo, item_type, item_id, bucket, score, size=0):
        title = f"Example {item_id}"
        body = "仮" * (size * 40)
        if item_type == "commit":
            files = [f"src/example{i}.py" for i in range(size + 1)]
            conn.execute(
                "INSERT INTO commits (repo_id, sha, subject, body, files_json, files_count) VALUES (?, ?, ?, ?, ?, ?)",
                (repo, item_id, title, body, json.dumps(files), len(files)),
            )
        elif item_type == "pr":
            reviews = [{
                "state": "CHANGES_REQUESTED",
                "comments": [{"path": "src/example.py", "body": "Validate this value before use."}],
            }]
            merge_sha = sha256(f"{repo}#{item_id}".encode()).hexdigest()[:40]
            conn.execute(
                """
                INSERT INTO pull_requests (repo_id, number, title, body, merge_commit_sha,
                                           review_comments_count, reviews_json)
                VALUES (?, ?, ?, ?, ?, 1, ?)
                """,
                (repo, item_id, title, body, merge_sha, json.dumps(reviews)),
            )
        else:
            conn.execute(
                "INSERT INTO security_advisories (repo_id, ghsa_id, summary, description) VALUES (?, ?, ?, ?)",
                (repo, item_id, title, body),
            )
        conn.execute(
            "INSERT INTO stage1_flags (repo_id, item_type, item_id, bucket, priority_score) VALUES (?, ?, ?, ?, ?)",
            (repo, item_type, item_id, bucket, score),
        )

    def test_dataset_schema_quotas_and_reproducibility(self):
        summary = build_pilot_dataset(self.db, self.output, self.root / "repos")
        path = self.output / "pilot_300.jsonl"
        first = path.read_bytes()
        self.assertEqual(build_pilot_dataset(self.db, self.output, self.root / "repos"), summary)
        self.assertEqual(path.read_bytes(), first)
        self.assertEqual(summary["dataset_sha256"], sha256(first).hexdigest())
        self.assertEqual(json.loads((self.output / "pilot_summary.json").read_text()), summary)

        records = [json.loads(line) for line in first.splitlines()]
        self.assertEqual(len(records), 300)
        self.assertEqual(len({record["pilot_id"] for record in records}), 300)
        self.assertEqual(Counter(record["stratum"] for record in records), STRATUM_COUNTS)
        self.assertEqual(
            Counter(row["repo_id"] for row in records if row["stratum"] == "fast_track_top"),
            {repo: 40 for repo in REPO_IDS},
        )
        self.assertEqual(
            Counter(row["stage1_bucket"] for row in records if row["stratum"] == "random_audit"),
            {"noise": 25, "normal": 25},
        )
        self.assertEqual(
            {row["gold_case_id"] for row in records if row["gold_case_id"]}, set(GOLD_EVIDENCE.values())
        )
        self.assertFalse(any(row["title"] == "Duplicate PR representation" for row in records))
        self.assertTrue(any("Validate this value" in row["stage3_input"] for row in records))
        for row in records:
            for key in ("repo_id", "item_type", "item_id", "stage1_bucket", "stage2_input", "stage3_input"):
                self.assertIsInstance(row[key], str)
            self.assertIsInstance(row["stage1_score"], int)
            self.assertTrue(row["stage3_input"].startswith(row["stage2_input"]))
            self.assertLessEqual(row["stage2_input"].count("仮"), 1500)
            self.assertEqual(row["est_tokens_stage2"], (len(row["stage2_input"]) + 3) // 4)
            self.assertEqual(row["est_tokens_stage3"], (len(row["stage3_input"]) + 3) // 4)
        self.assertEqual(summary["total_est_tokens_stage2"], sum(row["est_tokens_stage2"] for row in records))
        self.assertEqual(summary["total_est_tokens_stage3"], sum(row["est_tokens_stage3"] for row in records))

    def test_evaluation_uses_supplied_results(self):
        build_pilot_dataset(self.db, self.output, self.root / "repos")
        dataset_path = self.output / "pilot_300.jsonl"
        report_path = self.output / "report.md"
        results_path = self.output / "scores.jsonl"
        models = ("jev_results", "decisions_results")
        rows = [json.loads(line) for line in dataset_path.read_text(encoding="utf-8").splitlines()]
        with results_path.open("w", encoding="utf-8") as output:
            for row in rows:
                for model, score in zip(models, (0.6, 0.8)):
                    output.write(json.dumps({
                        "pilot_id": row["pilot_id"], "model": model, "score": score, "cost_usd": 0.01
                    }) + "\n")
        evaluate_pilot(dataset_path, self.db, report_path, results_path, models)
        report = report_path.read_text(encoding="utf-8")
        self.assertIn("| 0.6 | 30/30 (100.0%) | 30/30 (100.0%) |", report)
        self.assertIn("| 0.7 | 0/30 (0.0%) | 30/30 (100.0%) |", report)
        self.assertIn("| 0.8 | 0/30 (0.0%) | 30/30 (100.0%) |", report)
        self.assertIn("| 20 | PILOT-", report)
        self.assertIn("| 合計 | 6.000000000 | 0.020000000 |", report)
        with self.assertRaisesRegex(ValueError, "missing"):
            load_results(results_path, {row["pilot_id"] for row in rows} | {"MISSING"}, models)


class EvaluationTests(unittest.TestCase):
    def test_recall_includes_threshold_and_uses_only_gold(self):
        results = {
            "first": DecisionResult(0.5, 12, 0.0),
            "second": DecisionResult(0.6, 12, 0.0),
            "third": DecisionResult(0.8, 12, 0.0),
            "unjudged": DecisionResult(0.99, 12, 0.0),
        }
        gold = {"first", "second", "third"}
        self.assertEqual(recall_at_threshold(results, gold, 0.5), (3, 3, 1.0))
        self.assertEqual(recall_at_threshold(results, gold, 0.6), (2, 3, 2 / 3))
        self.assertEqual(recall_at_threshold(results, gold, 0.7), (1, 3, 1 / 3))
        self.assertEqual(recall_at_threshold(results, gold, 0.8), (1, 3, 1 / 3))

    def test_mock_scores_and_costs_are_reproducible(self):
        client = MockDecisionClient("mock_jev", JEV_USD_PER_MILLION)
        first = client.score("example")
        self.assertEqual(first, client.score("example"))
        self.assertNotEqual(first.score, MockDecisionClient("mock_luna", JEV_USD_PER_MILLION).score("example").score)
        self.assertGreaterEqual(first.score, 0)
        self.assertLessEqual(first.score, 1)
        self.assertEqual(first.input_tokens, 2)
        self.assertAlmostEqual(first.cost_usd, 0.000000084)


if __name__ == "__main__":
    unittest.main()
