import argparse
import json
import re
import sqlite3
from collections import Counter
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from clients.base import (
    DECISIONS_USD_PER_MILLION,
    JEV_USD_PER_MILLION,
    estimate_cost_usd,
    estimate_tokens,
)
from db import DB_PATH, ROOT, get_read_conn
from local_git import REPOS_DIR, changed_files, diff_excerpt, pull_request_files

PILOT_DIR = ROOT / "data" / "pilot"
REPO_IDS = ("healthchecks", "papermark", "zulip")
SEED = 42
LOW_NORMAL_SCORE = 10
STRATUM_COUNTS = {"gold_known": 30, "fast_track_top": 120, "boundary_normal": 100, "random_audit": 50}

# Evidence IDs from knowledge/records/PE-0001_to_PE-0010_wave1_gold.md.
# PE-0006 uses the local commits for the two changes cited by source line.
GOLD_EVIDENCE = {
    ("papermark", "pr", "2096"): "PE-0001",
    ("zulip", "advisory", "GHSA-gfjf-c5f3-846x"): "PE-0002",
    ("papermark", "pr", "2127"): "PE-0003",
    ("healthchecks", "commit", "a463daa77584fd29e2667f1d3781ca9313616910"): "PE-0004",
    ("healthchecks", "commit", "b5d4f2aa74a50afefe3807354d07e97978a96eea"): "PE-0005",
    ("healthchecks", "commit", "e581a8fa57a5cfc23c890b1a85d5a97110f35520"): "PE-0006",
    ("healthchecks", "commit", "4f6f1d9f66bbcfcfee59f249e48aa63b6b1888d5"): "PE-0006",
    ("healthchecks", "commit", "ff4fba48c035d799de9bc843084eddb418bbb37f"): "PE-0007",
    ("zulip", "advisory", "GHSA-f7qf-999g-f6h9"): "PE-0008",
    ("zulip", "advisory", "GHSA-m6r3-3498-4vwm"): "PE-0008",
    ("zulip", "pr", "40398"): "PE-0009",
    ("zulip", "pr", "39985"): "PE-0010",
    ("zulip", "pr", "39642"): "PE-0010",
}

SOURCE_COUNTS_SQL = """
    SELECT r.repo_id,
           (SELECT count(*) FROM commits c WHERE c.repo_id = r.repo_id)
         + (SELECT count(*) FROM pull_requests p WHERE p.repo_id = r.repo_id)
         + (SELECT count(*) FROM security_advisories a WHERE a.repo_id = r.repo_id) AS total
    FROM repos r
    WHERE r.repo_id IN (?, ?, ?)
    ORDER BY r.repo_id
"""

ITEMS_SQL = """
    WITH items AS (
        SELECT repo_id, 'commit' AS item_type, sha AS item_id,
               subject AS title, body, authored_at AS item_date, sha AS diff_sha,
               files_count, files_json, 0 AS review_count, NULL AS reviews_json
        FROM commits
        UNION ALL
        SELECT repo_id, 'pr', CAST(number AS TEXT), title, body, merged_at, merge_commit_sha,
               changed_files, NULL, review_comments_count, reviews_json
        FROM pull_requests
        UNION ALL
        SELECT repo_id, 'advisory', ghsa_id, summary, description, published_at, NULL,
               0, NULL, 0, NULL
        FROM security_advisories
    )
    SELECT i.*, r.owner, r.name, f.bucket, f.noise_reason, f.priority_score
    FROM items i
    JOIN repos r ON r.repo_id = i.repo_id
    JOIN stage1_flags f USING (repo_id, item_type, item_id)
    WHERE i.repo_id IN (?, ?, ?)
    ORDER BY i.repo_id, i.item_type, i.item_id
"""


def corpus_counts(conn: sqlite3.Connection) -> dict[str, int]:
    counts = dict(conn.execute(SOURCE_COUNTS_SQL, REPO_IDS))
    if set(counts) != set(REPO_IDS) or any(count == 0 for count in counts.values()):
        raise ValueError("Expected source items for all three Wave 1 repos")
    return counts


def item_key(item: sqlite3.Row) -> tuple[str, str, str]:
    return item["repo_id"], item["item_type"], item["item_id"]


def select_items(items: list[sqlite3.Row]) -> list[tuple[str, sqlite3.Row]]:
    selected = []
    seen = set()

    def choose(stratum, pool, quota):
        added = 0
        for item in pool:
            if added == quota:
                break
            # A PR and its merge commit must not appear in different strata.
            key = item_key(item)
            if item["diff_sha"]:
                key = item["repo_id"], "commit", item["diff_sha"]
            if key not in seen:
                selected.append((stratum, item))
                seen.add(key)
                added += 1
        if added != quota:
            raise ValueError(f"{stratum}: only {added} of {quota} eligible items")

    by_key = {item_key(item): item for item in items}
    missing = GOLD_EVIDENCE.keys() - by_key.keys()
    if missing:
        raise ValueError(f"Missing Wave 1 gold evidence: {sorted(missing)}")
    choose("gold_known", (by_key[key] for key in GOLD_EVIDENCE), len(GOLD_EVIDENCE))
    advisories = (
        item for item in items if item["repo_id"] == "zulip" and item["item_type"] == "advisory"
    )
    choose(
        "gold_known",
        sorted(advisories, key=lambda item: (item["priority_score"], item["item_date"] or ""), reverse=True),
        STRATUM_COUNTS["gold_known"] - len(GOLD_EVIDENCE),
    )

    fast_quota = STRATUM_COUNTS["fast_track_top"] // len(REPO_IDS)
    for repo_id in REPO_IDS:
        fast = (item for item in items if item["repo_id"] == repo_id and item["bucket"] == "fast_track")
        ranked = sorted(
            fast,
            key=lambda item: (item["priority_score"], item["review_count"] or 0, item["item_date"] or ""),
            reverse=True,
        )
        choose("fast_track_top", ranked, fast_quota)

    normal = [item for item in items if item["bucket"] == "normal"]
    boundary_quota = STRATUM_COUNTS["boundary_normal"] // 2
    choose(
        "boundary_normal",
        sorted(normal, key=lambda item: (item["files_count"] or 0, len(item["body"] or "")), reverse=True),
        boundary_quota,
    )
    choose(
        "boundary_normal",
        sorted(normal, key=lambda item: (len(item["body"] or ""), item["files_count"] or 0), reverse=True),
        boundary_quota,
    )

    rng = Random(SEED)
    noise = [item for item in items if item["bucket"] == "noise"]
    low_normal = [item for item in normal if item["priority_score"] <= LOW_NORMAL_SCORE]
    for pool in (noise, low_normal):
        rng.shuffle(pool)
        choose("random_audit", pool, STRATUM_COUNTS["random_audit"] // 2)
    return selected


def summarize_reviews(reviews_json: str | None) -> list[str]:
    reviews = json.loads(reviews_json or "[]")
    excerpts = []
    for review in sorted(reviews, key=lambda entry: entry.get("state") != "CHANGES_REQUESTED"):
        state = review.get("state") or "COMMENTED"
        comments = [*review.get("comments", []), {"body": review.get("body")}]
        for comment in comments:
            text = re.sub(r"<!--.*?-->", "", comment.get("body") or "", flags=re.DOTALL)
            quote = " ".join(text.split())
            if not quote:
                continue
            if len(quote) > 240:
                quote = quote[:237] + "..."
            path = comment.get("path")
            excerpt = f"[{state}] {path}: {quote}" if path else f"[{state}] {quote}"
            if excerpt not in excerpts:
                excerpts.append(excerpt)
            if len(excerpts) == 5:
                return excerpts
    return excerpts


def make_record(index: int, stratum: str, item: sqlite3.Row, repos_dir: Path) -> dict:
    repo_id, item_type, item_id = item_key(item)
    title = item["title"] or ""
    body = item["body"] or ""
    sha = item["diff_sha"]
    if item_type == "advisory":
        repo_path = re.escape(f"{item['owner']}/{item['name']}")
        linked_commit = re.search(
            rf"https://github\.com/{repo_path}/commit/([0-9a-f]{{40}})\b", body
        )
        if linked_commit:
            sha = linked_commit[1]

    base = None
    if item_type == "pr":
        files, base = pull_request_files(repo_id, sha, item["files_count"], item["item_date"], repos_dir)
    else:
        files = changed_files(repo_id, sha, repos_dir)
    if files is None and item["files_json"]:
        files = json.loads(item["files_json"]) or None

    coverage = "unavailable"
    if files is not None:
        coverage = "complete"
        if item_type == "pr" and len(files) != item["files_count"]:
            coverage = "partial"
    file_list = "\n".join(f"- {path}" for path in (files or [])) or "(none available)"
    file_label = coverage
    if base:
        file_label = f"complete; local PR range {base}..{sha}"
    elif coverage == "partial":
        file_label = f"partial; merge commit has {len(files)} paths, PR reports {item['files_count']}"
    stage2 = f"Title: {title}\n\nBody:\n{body[:1500]}\n\nChanged files ({file_label}):\n{file_list}"

    reviews = summarize_reviews(item["reviews_json"])
    review_text = "\n".join(f"- {excerpt}" for excerpt in reviews) or "(no local review excerpts)"
    stage3 = f"{stage2}\n\nReview summary ({item['review_count'] or 0} recorded inline comments):\n{review_text}"
    local_diff = diff_excerpt(repo_id, sha, repos_dir, base=base)
    diff_limited = False
    if local_diff:
        diff, diff_limited = local_diff
        diff_scope = "merge commit only" if coverage == "partial" else "first parent"
        if base:
            diff_scope = f"local PR range {base}..{sha}"
        if diff_limited:
            diff_scope += "; shortened by missing local blobs"
        stage3 += f"\n\nDiff excerpt ({sha}; {diff_scope}; up to 3000 characters):\n{diff}"

    return {
        "pilot_id": f"PILOT-{index:04d}",
        "stratum": stratum,
        "repo_id": repo_id,
        "item_type": item_type,
        "item_id": item_id,
        "title": title,
        "gold_case_id": GOLD_EVIDENCE.get(item_key(item)),
        "stage1_bucket": item["bucket"],
        "stage1_score": item["priority_score"],
        "stage1_noise_reason": item["noise_reason"],
        "changed_files_coverage": coverage,
        "local_pr_range_base": base,
        "review_summary_included": bool(reviews),
        "diff_included": bool(local_diff),
        "diff_shortened_by_missing_blobs": diff_limited,
        "stage2_input": stage2,
        "stage3_input": stage3,
        "est_tokens_stage2": estimate_tokens(stage2),
        "est_tokens_stage3": estimate_tokens(stage3),
    }


def write_output(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as directory:
        draft = Path(directory) / path.name
        draft.write_text(content, encoding="utf-8")
        draft.replace(path)


def build_pilot_dataset(
    db_path: Path = DB_PATH, out_dir: Path = PILOT_DIR, repos_dir: Path = REPOS_DIR
) -> dict:
    with closing(get_read_conn(db_path)) as conn:
        conn.execute("BEGIN")
        source_counts = corpus_counts(conn)
        items = conn.execute(ITEMS_SQL, REPO_IDS).fetchall()
    if Counter(item["repo_id"] for item in items) != source_counts:
        raise ValueError("Stage 1 flags do not cover the source corpus; run src/stage1_filter.py first")

    records = [
        make_record(index, stratum, item, repos_dir)
        for index, (stratum, item) in enumerate(select_items(items), 1)
    ]
    dataset = "".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records)
    stage2_tokens = sum(record["est_tokens_stage2"] for record in records)
    stage3_tokens = sum(record["est_tokens_stage3"] for record in records)
    jev_cost = estimate_cost_usd(stage2_tokens, JEV_USD_PER_MILLION)
    decisions_cost = estimate_cost_usd(stage3_tokens, DECISIONS_USD_PER_MILLION)
    summary = {
        "total_items": len(records),
        "counts_by_stratum": dict(Counter(record["stratum"] for record in records)),
        "counts_by_repo": dict(Counter(record["repo_id"] for record in records)),
        "counts_by_stratum_and_repo": {
            stratum: dict(Counter(record["repo_id"] for record in records if record["stratum"] == stratum))
            for stratum in STRATUM_COUNTS
        },
        "source_counts_by_repo": source_counts,
        "gold_case_ids": sorted(set(GOLD_EVIDENCE.values())),
        "gold_case_evidence_items": len(GOLD_EVIDENCE),
        "random_seed": SEED,
        "random_audit_max_normal_score": LOW_NORMAL_SCORE,
        "random_audit_counts_by_bucket": dict(
            Counter(record["stage1_bucket"] for record in records if record["stratum"] == "random_audit")
        ),
        "boundary_normal_counts_by_rank": {
            "changed_files": STRATUM_COUNTS["boundary_normal"] // 2,
            "body_length": STRATUM_COUNTS["boundary_normal"] // 2,
        },
        "changed_files_coverage_counts": dict(Counter(record["changed_files_coverage"] for record in records)),
        "pr_items_with_local_range": sum(record["local_pr_range_base"] is not None for record in records),
        "review_summary_items": sum(record["review_summary_included"] for record in records),
        "diff_items": sum(record["diff_included"] for record in records),
        "diff_items_shortened_by_missing_blobs": sum(record["diff_shortened_by_missing_blobs"] for record in records),
        "total_est_tokens_stage2": stage2_tokens,
        "total_est_tokens_stage3": stage3_tokens,
        "usd_per_million_input_tokens": {
            "jev": JEV_USD_PER_MILLION,
            "decisions": DECISIONS_USD_PER_MILLION,
        },
        "expected_input_cost_usd": {"jev": jev_cost, "decisions": decisions_cost, "total": jev_cost + decisions_cost},
        "dataset_sha256": sha256(dataset.encode("utf-8")).hexdigest(),
    }
    write_output(out_dir / "pilot_300.jsonl", dataset)
    write_output(out_dir / "pilot_summary.json", json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the offline Wave 1 pilot dataset.")
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--out-dir", type=Path, default=PILOT_DIR)
    args = parser.parse_args()
    summary = build_pilot_dataset(args.db, args.out_dir)
    print(f"Wrote {summary['total_items']} pilot records to {args.out_dir}")


if __name__ == "__main__":
    main()
