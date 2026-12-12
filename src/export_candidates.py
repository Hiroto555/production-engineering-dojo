import json
from pathlib import Path

from db import ROOT, get_conn


def export_top_candidates() -> None:
    conn = get_conn()
    out_dir = ROOT / "data" / "candidates"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Healthchecks top commits + advisory
    hc_commits = conn.execute(
        """
        SELECT f.priority_score, f.categories_json, f.matched_keywords_json,
               c.sha, c.authored_at, c.subject, c.files_count, c.insertions, c.deletions, c.files_json
        FROM stage1_flags f
        JOIN commits c ON c.repo_id = f.repo_id AND c.sha = f.item_id
        WHERE f.repo_id = 'healthchecks' AND f.item_type = 'commit' AND f.bucket = 'fast_track'
        ORDER BY f.priority_score DESC, c.authored_at DESC
        LIMIT 80
        """
    ).fetchall()
    hc_out = [dict(r) for r in hc_commits]
    (out_dir / "healthchecks_top_commits.json").write_text(
        json.dumps(hc_out, ensure_ascii=False, indent=2)
    )

    # 2. Papermark top PRs
    pm_prs = conn.execute(
        """
        SELECT f.priority_score, f.categories_json, f.matched_keywords_json,
               p.number, p.merged_at, p.title, p.author, p.changed_files,
               p.additions, p.deletions, p.review_comments_count, p.labels_json, p.url, p.merge_commit_sha
        FROM stage1_flags f
        JOIN pull_requests p ON p.repo_id = f.repo_id AND CAST(p.number AS TEXT) = f.item_id
        WHERE f.repo_id = 'papermark' AND f.item_type = 'pr' AND f.bucket = 'fast_track'
        ORDER BY f.priority_score DESC, p.review_comments_count DESC, p.merged_at DESC
        LIMIT 80
        """
    ).fetchall()
    pm_out = [dict(r) for r in pm_prs]
    (out_dir / "papermark_top_prs.json").write_text(
        json.dumps(pm_out, ensure_ascii=False, indent=2)
    )

    # 3. Zulip all advisories + top PRs
    zu_advs = conn.execute(
        """
        SELECT ghsa_id, cve_id, severity, published_at, summary, cwes_json, html_url, description
        FROM security_advisories
        WHERE repo_id = 'zulip'
        ORDER BY published_at DESC
        """
    ).fetchall()
    (out_dir / "zulip_advisories.json").write_text(
        json.dumps([dict(r) for r in zu_advs], ensure_ascii=False, indent=2)
    )

    zu_prs = conn.execute(
        """
        SELECT f.priority_score, f.categories_json, f.matched_keywords_json,
               p.number, p.merged_at, p.title, p.author, p.changed_files,
               p.additions, p.deletions, p.review_comments_count, p.labels_json, p.url, p.merge_commit_sha
        FROM stage1_flags f
        JOIN pull_requests p ON p.repo_id = f.repo_id AND CAST(p.number AS TEXT) = f.item_id
        WHERE f.repo_id = 'zulip' AND f.item_type = 'pr' AND f.bucket = 'fast_track'
        ORDER BY f.priority_score DESC, p.review_comments_count DESC, p.merged_at DESC
        LIMIT 80
        """
    ).fetchall()
    (out_dir / "zulip_top_prs.json").write_text(
        json.dumps([dict(r) for r in zu_prs], ensure_ascii=False, indent=2)
    )

    print("=== Healthchecks Top 20 Commits ===")
    for r in hc_out[:20]:
        print(f"[{r['priority_score']:3d}] {r['sha'][:9]} {r['authored_at'][:10]} | {r['subject']} ({r['categories_json']})")

    print("\n=== Papermark Top 20 PRs ===")
    for r in pm_out[:20]:
        print(f"[{r['priority_score']:3d}] #{r['number']:4d} (rev:{r['review_comments_count']:2d}) {r['merged_at'][:10]} | {r['title']} ({r['categories_json']})")

    print("\n=== Zulip Top 20 PRs ===")
    for r in [dict(x) for x in zu_prs][:20]:
        print(f"[{r['priority_score']:3d}] #{r['number']:5d} (rev:{r['review_comments_count']:2d}) {r['merged_at'][:10]} | {r['title']} ({r['categories_json']})")

    conn.close()


if __name__ == "__main__":
    export_top_candidates()
