import argparse
import datetime
import json
import subprocess

from db import ROOT, get_conn, init_db


GRAPHQL_PRS_QUERY = """
query($owner: String!, $name: String!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    pullRequests(
      states: MERGED,
      first: 50,
      orderBy: {field: UPDATED_AT, direction: DESC},
      after: $cursor
    ) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number
        title
        body
        url
        mergedAt
        changedFiles
        additions
        deletions
        author { login }
        mergeCommit { oid }
        labels(first: 20) { nodes { name } }
        reviews(first: 15) {
          nodes {
            author { login }
            state
            body
            comments(first: 10) {
              totalCount
              nodes {
                path
                body
                author { login }
              }
            }
          }
        }
      }
    }
  }
}
"""


def run_gh_json(args: list[str]):
    proc = subprocess.run(
        ["gh", *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def ingest_advisories(cfg: dict) -> int:
    repo_id = cfg["id"]
    full_name = f"{cfg['owner']}/{cfg['name']}"
    data = run_gh_json(["api", "--paginate", f"repos/{full_name}/security-advisories?per_page=100"])

    conn = get_conn()
    rows = []
    for adv in data:
        cwes = [c.get("cwe_id") for c in (adv.get("cwes") or []) if c.get("cwe_id")]
        rows.append(
            (
                repo_id,
                adv["ghsa_id"],
                adv.get("cve_id"),
                adv.get("severity"),
                adv.get("summary"),
                adv.get("description"),
                adv.get("published_at"),
                adv.get("html_url"),
                json.dumps(cwes, ensure_ascii=False),
                json.dumps(adv, ensure_ascii=False),
            )
        )
    conn.executemany(
        """
        INSERT OR REPLACE INTO security_advisories (
            repo_id, ghsa_id, cve_id, severity, summary, description,
            published_at, html_url, cwes_json, raw_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    conn.execute(
        "UPDATE repos SET last_advisory_sync_at = ? WHERE repo_id = ?",
        (now, repo_id),
    )
    conn.commit()
    conn.close()
    return len(rows)


def ingest_prs(cfg: dict, limit_override: int | None = None) -> int:
    if not cfg.get("fetch_prs"):
        return 0
    repo_id = cfg["id"]
    max_prs = limit_override if limit_override is not None else cfg.get("max_prs", 500)
    cursor = None
    fetched = 0
    conn = get_conn()

    while fetched < max_prs:
        cmd = [
            "api",
            "graphql",
            "-f",
            f"query={GRAPHQL_PRS_QUERY}",
            "-F",
            f"owner={cfg['owner']}",
            "-F",
            f"name={cfg['name']}",
        ]
        if cursor:
            cmd.extend(["-F", f"cursor={cursor}"])
        resp = run_gh_json(cmd)
        pr_conn = resp["data"]["repository"]["pullRequests"]
        nodes = pr_conn["nodes"]
        if not nodes:
            break

        rows = []
        for pr in nodes:
            labels = [l["name"] for l in (pr.get("labels") or {}).get("nodes", [])]
            reviews_compact = []
            review_comments_total = 0
            for rev in (pr.get("reviews") or {}).get("nodes", []):
                comments_obj = rev.get("comments") or {}
                review_comments_total += comments_obj.get("totalCount", 0)
                c_list = [
                    {
                        "author": (c.get("author") or {}).get("login"),
                        "path": c.get("path"),
                        "body": (c.get("body") or "")[:1200],
                    }
                    for c in comments_obj.get("nodes", [])
                    if c.get("body")
                ]
                if (rev.get("body") or "").strip() or c_list:
                    reviews_compact.append(
                        {
                            "author": (rev.get("author") or {}).get("login"),
                            "state": rev.get("state"),
                            "body": (rev.get("body") or "")[:1200],
                            "comments": c_list,
                        }
                    )

            rows.append(
                (
                    repo_id,
                    pr["number"],
                    pr.get("title"),
                    (pr.get("body") or "")[:8000],
                    (pr.get("author") or {}).get("login"),
                    pr.get("mergedAt"),
                    (pr.get("mergeCommit") or {}).get("oid"),
                    json.dumps(labels, ensure_ascii=False),
                    pr.get("changedFiles", 0),
                    pr.get("additions", 0),
                    pr.get("deletions", 0),
                    review_comments_total,
                    json.dumps(reviews_compact, ensure_ascii=False),
                    pr.get("url"),
                )
            )

        conn.executemany(
            """
            INSERT OR REPLACE INTO pull_requests (
                repo_id, number, title, body, author, merged_at, merge_commit_sha,
                labels_json, changed_files, additions, deletions,
                review_comments_count, reviews_json, url
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        conn.commit()
        fetched += len(nodes)
        page_info = pr_conn["pageInfo"]
        if not page_info["hasNextPage"]:
            break
        cursor = page_info["endCursor"]

    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    conn.execute(
        "UPDATE repos SET last_pr_sync_at = ? WHERE repo_id = ?",
        (now, repo_id),
    )
    conn.commit()
    conn.close()
    return fetched


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", help="Specific repo_id")
    parser.add_argument("--max-prs", type=int, default=None)
    parser.add_argument("--advisories-only", action="store_true")
    args = parser.parse_args()

    init_db()
    repos = json.loads((ROOT / "config" / "repos.json").read_text())["wave1"]
    for cfg in repos:
        if args.repo and cfg["id"] != args.repo:
            continue
        adv_n = ingest_advisories(cfg)
        print(f"[{cfg['id']}] ingested {adv_n} security advisories")
        if not args.advisories_only:
            pr_n = ingest_prs(cfg, args.max_prs)
            print(f"[{cfg['id']}] ingested {pr_n} merged PRs")


if __name__ == "__main__":
    main()
