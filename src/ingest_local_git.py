import argparse
import datetime
import json
import subprocess
from pathlib import Path

from db import ROOT, get_conn, init_db


def is_promisor_repo(repo_dir: Path) -> bool:
    proc = subprocess.run(
        ["git", "-C", str(repo_dir), "config", "--get", "remote.origin.promisor"],
        capture_output=True,
        text=True,
    )
    return proc.stdout.strip().lower() == "true"


def ingest_repo_commits(repo_cfg: dict, max_commits: int | None = None) -> int:
    repo_id = repo_cfg["id"]
    repo_dir = ROOT / "data" / "repos" / repo_id
    if not repo_dir.exists():
        raise FileNotFoundError(f"Repo not cloned: {repo_dir}")

    use_name_only = is_promisor_repo(repo_dir)
    stat_flag = "--name-only" if use_name_only else "--numstat"

    cmd = [
        "git",
        "-C",
        str(repo_dir),
        "log",
        stat_flag,
        "--format=__COMMIT__%n%H%x1f%P%x1f%aI%x1f%an%x1f%ae%x1f%s%x1f%b%x1e",
    ]
    if max_commits:
        cmd.extend(["-n", str(max_commits)])

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        errors="replace",
    )

    conn = get_conn()
    conn.execute(
        """
        INSERT INTO repos (repo_id, owner, name, default_branch, stack_json)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(repo_id) DO UPDATE SET
            default_branch=excluded.default_branch,
            stack_json=excluded.stack_json
        """,
        (
            repo_id,
            repo_cfg["owner"],
            repo_cfg["name"],
            repo_cfg["default_branch"],
            json.dumps(repo_cfg["stack"], ensure_ascii=False),
        ),
    )

    batch = []
    total = 0
    current = None
    in_header = False
    header_buf = []

    def flush_current():
        nonlocal total
        if not current:
            return
        batch.append(
            (
                repo_id,
                current["sha"],
                current["authored_at"],
                current["author_name"],
                current["author_email"],
                current["subject"],
                current["body"],
                json.dumps(current["files"], ensure_ascii=False),
                len(current["files"]),
                current["insertions"],
                current["deletions"],
                current["is_merge"],
            )
        )
        total += 1
        if len(batch) >= 2000:
            conn.executemany(
                """
                INSERT OR REPLACE INTO commits (
                    repo_id, sha, authored_at, author_name, author_email,
                    subject, body, files_json, files_count, insertions, deletions, is_merge
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                batch,
            )
            conn.commit()
            batch.clear()

    assert proc.stdout is not None
    for raw_line in proc.stdout:
        line = raw_line.rstrip("\r\n")
        if line == "__COMMIT__":
            flush_current()
            current = None
            in_header = True
            header_buf = []
            continue

        if in_header:
            if "\x1e" in line:
                before, _ = line.split("\x1e", 1)
                header_buf.append(before)
                joined = "\n".join(header_buf)
                parts = joined.split("\x1f")
                if len(parts) >= 7:
                    sha, parents, authored_at, author_name, author_email, subject, body = (
                        parts[0],
                        parts[1],
                        parts[2],
                        parts[3],
                        parts[4],
                        parts[5],
                        "\x1f".join(parts[6:]).strip(),
                    )
                    current = {
                        "sha": sha,
                        "is_merge": 1 if len(parents.split()) > 1 else 0,
                        "authored_at": authored_at,
                        "author_name": author_name,
                        "author_email": author_email,
                        "subject": subject,
                        "body": body,
                        "files": [],
                        "insertions": 0,
                        "deletions": 0,
                    }
                in_header = False
            else:
                header_buf.append(line)
            continue

        if current and line:
            if use_name_only:
                current["files"].append(line)
            else:
                cols = line.split("\t")
                if len(cols) == 3:
                    ins_s, del_s, path = cols
                    current["files"].append(path)
                    if ins_s.isdigit():
                        current["insertions"] += int(ins_s)
                    if del_s.isdigit():
                        current["deletions"] += int(del_s)

    flush_current()
    if batch:
        conn.executemany(
            """
            INSERT OR REPLACE INTO commits (
                repo_id, sha, authored_at, author_name, author_email,
                subject, body, files_json, files_count, insertions, deletions, is_merge
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            batch,
        )

    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    conn.execute(
        "UPDATE repos SET last_commit_sync_at = ? WHERE repo_id = ?",
        (now, repo_id),
    )
    conn.commit()
    conn.close()

    stderr = proc.stderr.read() if proc.stderr else ""
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"git log failed ({rc}): {stderr}")
    return total


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", help="Specific repo_id to ingest")
    parser.add_argument("--max-commits", type=int, default=None)
    args = parser.parse_args()

    init_db()
    repos = json.loads((ROOT / "config" / "repos.json").read_text())["wave1"]
    for cfg in repos:
        if args.repo and cfg["id"] != args.repo:
            continue
        count = ingest_repo_commits(cfg, args.max_commits)
        print(f"[{cfg['id']}] ingested {count} commits")


if __name__ == "__main__":
    main()
