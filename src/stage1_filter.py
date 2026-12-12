import json
import re
from collections import Counter

from db import ROOT, get_conn, init_db
from local_git import pull_request_files


def matches_any(text: str, patterns: list[str]) -> bool:
    return any(re.search(pattern, text) for pattern in patterns)


def classify_text_and_files(
    author: str,
    title: str,
    body: str,
    files: list[str],
    is_merge: int,
    review_comments_count: int,
    rubric: dict,
    *,
    dependency_files: list[str] | None = None,
):
    author_l = (author or "").lower()
    title_l = (title or "").lower().strip()
    text_l = f"{title_l}\n{(body or '').lower()}"

    if is_merge:
        return "noise", "merge_commit", [], [], 0

    dependency_title = re.sub(r"^(?:\[[^\]\r\n]+\]\s*)+", "", title_l)
    bulk_update = matches_any(dependency_title, rubric["stage1_dependency_bulk_subject_patterns"])
    update_title = bulk_update or matches_any(
        dependency_title, rubric["stage1_dependency_update_subject_patterns"]
    )
    paths = files if dependency_files is None else dependency_files
    dependency_artifacts = [
        matches_any(path.lower(), rubric["stage1_dependency_file_patterns"]) for path in paths
    ]
    manifests = rubric["stage1_dependency_manifests"]
    dependency_only = bool(paths) and all(
        is_artifact or path.lower().rsplit("/", 1)[-1] in manifests
        for path, is_artifact in zip(paths, dependency_artifacts)
    )
    security_update = (update_title or dependency_only) and matches_any(
        text_l, rubric["stage1_dependency_security_fix_patterns"]
    )

    if not security_update:
        if bulk_update or (dependency_only and (any(dependency_artifacts) or update_title)):
            return "noise", "dependency_upgrade", [], [], 0

        for bot in rubric["stage1_noise_authors"]:
            if bot in author_l:
                return "noise", f"bot:{bot}", [], [], 0

        for pat in rubric["stage1_noise_subject_patterns"]:
            if re.search(pat, title_l):
                return "noise", f"subject_pattern:{pat}", [], [], 0

        doc_exts = tuple(rubric["stage1_doc_only_extensions"])
        if files and all(
            f.lower().endswith(doc_exts)
            or f.lower().startswith(("docs/", "doc/", "locale/", "translations/"))
            for f in files
        ):
            return "noise", "docs_or_assets_only", [], [], 0

    categories = []
    matched = []
    for cat, kws in rubric["stage1_fast_track_categories"].items():
        hits = [kw for kw in kws if kw in text_l]
        if hits:
            categories.append(cat)
            matched.extend(hits[:5])

    score = 0
    if "security_auth" in categories:
        score += 40
    if "concurrency_integrity" in categories:
        score += 35
    if "billing_webhook" in categories:
        score += 35
    if "db_migration_perf" in categories:
        score += 25
    if "reliability_ops" in categories:
        score += 25

    if len(categories) >= 2:
        score += 15
    if review_comments_count >= 5:
        score += 20
    elif review_comments_count >= 2:
        score += 10

    if any(
        any(tok in f.lower() for tok in ("auth", "perm", "security", "billing", "stripe", "webhook", "migration", "middleware"))
        for f in files
    ):
        score += 15

    bucket = "fast_track" if score >= 35 else "normal"
    return bucket, None, categories, sorted(set(matched)), score


def run_stage1() -> None:
    init_db()
    rubric = json.loads((ROOT / "config" / "rubric.json").read_text())
    conn = get_conn()

    flag_rows = []
    summary = Counter()

    # 1. Security Advisories -> always fast_track with max priority
    for row in conn.execute("SELECT repo_id, ghsa_id, severity FROM security_advisories"):
        sev_bonus = {"critical": 100, "high": 95, "medium": 85, "low": 75}.get(
            (row["severity"] or "").lower(), 80
        )
        flag_rows.append(
            (
                row["repo_id"],
                "advisory",
                row["ghsa_id"],
                "fast_track",
                None,
                json.dumps(["security_auth"]),
                json.dumps(["security_advisory"]),
                sev_bonus,
            )
        )
        summary[(row["repo_id"], "advisory", "fast_track")] += 1

    # 2. Commits
    for row in conn.execute(
        "SELECT repo_id, sha, author_name, subject, body, files_json, is_merge FROM commits"
    ):
        files = json.loads(row["files_json"] or "[]")
        bucket, reason, cats, kws, score = classify_text_and_files(
            row["author_name"],
            row["subject"],
            row["body"],
            files,
            row["is_merge"],
            0,
            rubric,
        )
        flag_rows.append(
            (
                row["repo_id"],
                "commit",
                row["sha"],
                bucket,
                reason,
                json.dumps(cats),
                json.dumps(kws),
                score,
            )
        )
        summary[(row["repo_id"], "commit", bucket)] += 1

    # 3. Pull Requests
    for row in conn.execute(
        """
        SELECT p.repo_id, p.number, p.author, p.title, p.body, p.labels_json,
               p.review_comments_count, p.merge_commit_sha, p.changed_files, p.merged_at, c.files_json
        FROM pull_requests p
        LEFT JOIN commits c ON c.repo_id = p.repo_id AND c.sha = p.merge_commit_sha
        """
    ):
        expected_files = row["changed_files"] or 0
        pr_files = json.loads(row["files_json"] or "[]")
        if expected_files and len(pr_files) != expected_files:
            local_paths, _ = pull_request_files(
                row["repo_id"], row["merge_commit_sha"], expected_files, row["merged_at"]
            )
            pr_files = local_paths or []
        # A rebase merge SHA can describe only the final commit of the PR.
        if len(pr_files) != expected_files:
            pr_files = []
        labels = json.loads(row["labels_json"] or "[]")
        body_with_labels = f"{row['body'] or ''}\nlabels: {' '.join(labels)}"
        bucket, reason, cats, kws, score = classify_text_and_files(
            row["author"],
            row["title"],
            body_with_labels,
            [],
            0,
            row["review_comments_count"] or 0,
            rubric,
            dependency_files=pr_files,
        )
        flag_rows.append(
            (
                row["repo_id"],
                "pr",
                str(row["number"]),
                bucket,
                reason,
                json.dumps(cats),
                json.dumps(kws),
                score,
            )
        )
        summary[(row["repo_id"], "pr", bucket)] += 1

    conn.execute("DELETE FROM stage1_flags")
    conn.executemany(
        """
        INSERT INTO stage1_flags (
            repo_id, item_type, item_id, bucket, noise_reason,
            categories_json, matched_keywords_json, priority_score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        flag_rows,
    )
    conn.commit()
    conn.close()

    print("=== Stage 1 Summary ===")
    for (repo_id, item_type, bucket), cnt in sorted(summary.items()):
        print(f"{repo_id:14s} | {item_type:8s} | {bucket:10s} | {cnt:6d}")


if __name__ == "__main__":
    run_stage1()
