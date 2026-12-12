import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "lab.sqlite"


def get_conn(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def get_read_conn(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DB_PATH) -> None:
    conn = get_conn(db_path)
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS repos (
            repo_id TEXT PRIMARY KEY,
            owner TEXT NOT NULL,
            name TEXT NOT NULL,
            default_branch TEXT NOT NULL,
            stack_json TEXT,
            last_commit_sync_at TEXT,
            last_pr_sync_at TEXT,
            last_advisory_sync_at TEXT
        );

        CREATE TABLE IF NOT EXISTS commits (
            repo_id TEXT NOT NULL,
            sha TEXT NOT NULL,
            authored_at TEXT,
            author_name TEXT,
            author_email TEXT,
            subject TEXT,
            body TEXT,
            files_json TEXT,
            files_count INTEGER DEFAULT 0,
            insertions INTEGER DEFAULT 0,
            deletions INTEGER DEFAULT 0,
            is_merge INTEGER DEFAULT 0,
            PRIMARY KEY (repo_id, sha)
        );

        CREATE INDEX IF NOT EXISTS idx_commits_repo_date
            ON commits (repo_id, authored_at DESC);

        CREATE TABLE IF NOT EXISTS pull_requests (
            repo_id TEXT NOT NULL,
            number INTEGER NOT NULL,
            title TEXT,
            body TEXT,
            author TEXT,
            merged_at TEXT,
            merge_commit_sha TEXT,
            labels_json TEXT,
            changed_files INTEGER DEFAULT 0,
            additions INTEGER DEFAULT 0,
            deletions INTEGER DEFAULT 0,
            review_comments_count INTEGER DEFAULT 0,
            reviews_json TEXT,
            url TEXT,
            PRIMARY KEY (repo_id, number)
        );

        CREATE INDEX IF NOT EXISTS idx_prs_repo_merged
            ON pull_requests (repo_id, merged_at DESC);

        CREATE TABLE IF NOT EXISTS security_advisories (
            repo_id TEXT NOT NULL,
            ghsa_id TEXT NOT NULL,
            cve_id TEXT,
            severity TEXT,
            summary TEXT,
            description TEXT,
            published_at TEXT,
            html_url TEXT,
            cwes_json TEXT,
            raw_json TEXT,
            PRIMARY KEY (repo_id, ghsa_id)
        );

        CREATE TABLE IF NOT EXISTS stage1_flags (
            repo_id TEXT NOT NULL,
            item_type TEXT NOT NULL,      -- 'commit' | 'pr' | 'advisory'
            item_id TEXT NOT NULL,        -- sha | pr_number | ghsa_id
            bucket TEXT NOT NULL,         -- 'noise' | 'normal' | 'fast_track'
            noise_reason TEXT,
            categories_json TEXT,
            matched_keywords_json TEXT,
            priority_score INTEGER DEFAULT 0,
            PRIMARY KEY (repo_id, item_type, item_id)
        );

        CREATE INDEX IF NOT EXISTS idx_stage1_bucket
            ON stage1_flags (repo_id, item_type, bucket, priority_score DESC);

        CREATE TABLE IF NOT EXISTS screening_scores (
            repo_id TEXT NOT NULL,
            item_type TEXT NOT NULL,
            item_id TEXT NOT NULL,
            stage TEXT NOT NULL,          -- 'stage2_jev' | 'stage3_decisions'
            model TEXT NOT NULL,
            scores_json TEXT NOT NULL,
            input_tokens INTEGER DEFAULT 0,
            cost_usd REAL DEFAULT 0.0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (repo_id, item_type, item_id, stage, model)
        );
        """
    )
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Initialized database at {DB_PATH}")
