import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "candidates"
OUT_DIR.mkdir(parents=True, exist_ok=True)

WAVE4 = [
    {
        "id": "revenuecat-ios",
        "owner": "RevenueCat",
        "name": "purchases-ios",
        "max_prs": 250,
        "keywords": [
            "storekit", "receipt", "transaction", "entitlement", "offline", "cache",
            "signature", "verif", "race", "lock", "thread", "concurrent", "duplicate",
            "retry", "backoff", "refund", "grace", "renewal", "restore", "compat",
            "migration", "keychain", "timeout", "crash", "memory", "deadlock",
        ],
    },
    {
        "id": "dify",
        "owner": "langgenius",
        "name": "dify",
        "max_prs": 250,
        "keywords": [
            "security", "ssrf", "sandbox", "inject", "prompt", "xss", "csrf", "rce",
            "traversal", "auth", "permission", "tenant", "rbac", "rag", "knowledge",
            "dataset", "tool", "mcp", "workflow", "timeout", "retry", "rate limit",
            "quota", "token", "cost", "upload", "file", "race", "lock", "webhook",
        ],
    },
    {
        "id": "supabase-auth",
        "owner": "supabase",
        "name": "auth",
        "max_prs": 250,
        "keywords": [
            "jwt", "session", "refresh", "revoke", "oauth", "pkce", "saml", "sso",
            "mfa", "totp", "webauthn", "otp", "email", "redirect", "rate limit",
            "security", "bypass", "race", "lock", "transaction", "migration", "audit",
            "hook", "password", "token", "anonymous", "rls", "claim",
        ],
    },
    {
        "id": "supabase-storage",
        "owner": "supabase",
        "name": "storage",
        "max_prs": 250,
        "keywords": [
            "rls", "policy", "signed", "tus", "upload", "s3", "bucket", "tenant",
            "auth", "jwt", "permission", "traversal", "ssrf", "cors", "cache",
            "cdn", "rate limit", "lock", "race", "concurrent", "migration", "pool",
            "timeout", "retry", "quota", "size", "mime", "security",
        ],
    },
    {
        "id": "livekit-agents",
        "owner": "livekit",
        "name": "agents",
        "max_prs": 250,
        "keywords": [
            "vad", "turn", "interrupt", "stream", "stt", "tts", "llm", "realtime",
            "voice", "audio", "fallback", "retry", "timeout", "disconnect", "reconnect",
            "shutdown", "graceful", "drain", "worker", "queue", "memory", "leak",
            "race", "cancel", "tool", "usage", "metrics", "session", "error",
        ],
    },
    {
        "id": "livekit-server",
        "owner": "livekit",
        "name": "livekit",
        "max_prs": 250,
        "keywords": [
            "auth", "token", "jwt", "permission", "revoke", "disconnect", "reconnect",
            "websocket", "webrtc", "ice", "room", "participant", "race", "deadlock",
            "lock", "memory", "leak", "rate limit", "dos", "timeout", "shutdown",
            "drain", "redis", "failover", "security", "egress", "ingress", "backpressure",
        ],
    },
]

GRAPHQL_PRS = """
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
        labels(first: 15) { nodes { name } }
        reviews(first: 10) {
          nodes {
            author { login }
            state
            body
            comments(first: 8) {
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
    proc = subprocess.run(["gh", *args], capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def fetch_advisories(cfg: dict) -> list[dict]:
    proc = subprocess.run(
        [
            "gh", "api", "--paginate", "--slurp",
            f"repos/{cfg['owner']}/{cfg['name']}/security-advisories?per_page=100",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    pages = json.loads(proc.stdout)
    data = [item for page in pages for item in page]
    out = [
        {
            "ghsa_id": a["ghsa_id"],
            "cve_id": a.get("cve_id"),
            "severity": a.get("severity"),
            "published_at": a.get("published_at"),
            "summary": a.get("summary"),
            "cwes": [c.get("cwe_id") for c in (a.get("cwes") or []) if c.get("cwe_id")],
            "html_url": a.get("html_url"),
            "description": a.get("description"),
        }
        for a in data
    ]
    (OUT_DIR / f"wave4_{cfg['id']}_advisories.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2)
    )
    return out


def fetch_prs(cfg: dict) -> list[dict]:
    cursor = None
    items = []
    while len(items) < cfg["max_prs"]:
        cmd = [
            "api", "graphql",
            "-f", f"query={GRAPHQL_PRS}",
            "-F", f"owner={cfg['owner']}",
            "-F", f"name={cfg['name']}",
        ]
        if cursor:
            cmd.extend(["-F", f"cursor={cursor}"])
        resp = run_gh_json(cmd)
        conn = resp["data"]["repository"]["pullRequests"]
        nodes = conn["nodes"]
        if not nodes:
            break
        for pr in nodes:
            title_l = (pr.get("title") or "").lower()
            if re.match(r"^(chore|build)\(deps|bump |release/", title_l):
                continue
            body_l = (pr.get("body") or "").lower()
            text_l = f"{title_l}\n{body_l}"
            hits = [kw for kw in cfg["keywords"] if kw in text_l]
            reviews = []
            rev_count = 0
            for rev in (pr.get("reviews") or {}).get("nodes", []):
                cobj = rev.get("comments") or {}
                rev_count += cobj.get("totalCount", 0)
                clist = [
                    {
                        "author": (c.get("author") or {}).get("login"),
                        "path": c.get("path"),
                        "body": (c.get("body") or "")[:1200],
                    }
                    for c in cobj.get("nodes", [])
                    if c.get("body")
                ]
                if (rev.get("body") or "").strip() or clist:
                    reviews.append(
                        {
                            "author": (rev.get("author") or {}).get("login"),
                            "state": rev.get("state"),
                            "body": (rev.get("body") or "")[:1200],
                            "comments": clist,
                        }
                    )
            items.append(
                {
                    "number": pr["number"],
                    "title": pr.get("title"),
                    "author": (pr.get("author") or {}).get("login"),
                    "merged_at": pr.get("mergedAt"),
                    "merge_commit_sha": (pr.get("mergeCommit") or {}).get("oid"),
                    "url": pr.get("url"),
                    "changed_files": pr.get("changedFiles", 0),
                    "additions": pr.get("additions", 0),
                    "deletions": pr.get("deletions", 0),
                    "labels": [l["name"] for l in (pr.get("labels") or {}).get("nodes", [])],
                    "review_comments_count": rev_count,
                    "matched_keywords": hits,
                    "score": len(hits) * 15 + min(rev_count, 20) * 2,
                    "body": (pr.get("body") or "")[:4000],
                    "reviews": reviews,
                }
            )
        if not conn["pageInfo"]["hasNextPage"]:
            break
        cursor = conn["pageInfo"]["endCursor"]

    items.sort(key=lambda x: (x["score"], x["review_comments_count"], x["merged_at"] or ""), reverse=True)
    (OUT_DIR / f"wave4_{cfg['id']}_prs.json").write_text(
        json.dumps(items, ensure_ascii=False, indent=2)
    )
    return items


def extract_top_commits(cfg: dict) -> list[dict]:
    repo_dir = ROOT / "data" / "repos" / cfg["id"]
    proc = subprocess.run(
        [
            "git", "-C", str(repo_dir), "log", "-n", "3000", "--no-merges",
            "--format=%H%x1f%aI%x1f%an%x1f%s%x1f%b%x1e",
        ],
        capture_output=True,
        text=True,
        errors="replace",
        check=True,
    )
    scored = []
    for rec in proc.stdout.split("\x1e"):
        rec = rec.strip()
        if not rec:
            continue
        parts = rec.split("\x1f")
        if len(parts) < 5:
            continue
        sha, date_s, author, subject, body = parts[0], parts[1], parts[2], parts[3], "\x1f".join(parts[4:]).strip()
        if any(b in author.lower() for b in ("dependabot", "renovate", "github-actions")):
            continue
        if re.match(r"^(chore|build)\(deps|bump |i18n|translations|release", subject.lower()):
            continue
        text_l = f"{subject}\n{body}".lower()
        hits = [kw for kw in cfg["keywords"] if kw in text_l]
        if not hits:
            continue
        bonus = 15 if re.search(r"\b(fix|prevent|handle|avoid|enforce|security|race|bug|deadlock|leak|crash)\b", subject.lower()) else 0
        scored.append(
            {
                "sha": sha,
                "authored_at": date_s,
                "author": author,
                "subject": subject,
                "body": body[:1500],
                "matched_keywords": hits,
                "score": len(hits) * 15 + bonus,
            }
        )
    scored.sort(key=lambda x: (x["score"], x["authored_at"]), reverse=True)
    top = scored[:150]
    (OUT_DIR / f"wave4_{cfg['id']}_commits.json").write_text(
        json.dumps(top, ensure_ascii=False, indent=2)
    )
    return top


def main() -> None:
    for cfg in WAVE4:
        advs = fetch_advisories(cfg)
        prs = fetch_prs(cfg)
        commits = extract_top_commits(cfg)
        print(f"[{cfg['id']:16s}] advisories={len(advs):2d} | prs={len(prs):3d} | top_commits={len(commits):3d}")
        for p in prs[:4]:
            print(f"   PR #{p['number']} (score:{p['score']}, rev:{p['review_comments_count']}) {p['title']}")


if __name__ == "__main__":
    main()
