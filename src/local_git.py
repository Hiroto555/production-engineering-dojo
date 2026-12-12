import os
import re
import subprocess
from datetime import datetime
from pathlib import Path

from db import ROOT

REPOS_DIR = ROOT / "data" / "repos"
COMMIT_ID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")


def _repo_with_commit(repo_id: str, sha: str | None, repos_dir: Path) -> Path | None:
    if not sha or not COMMIT_ID.fullmatch(sha):
        return None
    if not re.fullmatch(r"[a-z0-9_-]+", repo_id):
        return None
    repo_dir = repos_dir / repo_id
    return repo_dir if repo_dir.is_dir() else None


def _git(repo_dir: Path, *args: str, input_bytes: bytes | None = None) -> bytes | None:
    # Missing objects in a partial clone must stay missing during an offline run.
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="")
    try:
        result = subprocess.run(
            ["git", "--no-pager", "--literal-pathspecs", "-C", str(repo_dir), *args],
            input=input_bytes,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env=env,
            check=True,
            timeout=10,
        )
    except (subprocess.SubprocessError, OSError):
        return None
    return result.stdout


def _delta(repo_dir: Path, sha: str, *options: str, base: str | None = None, paths=()) -> bytes | None:
    diff_options = ("--no-renames", "--no-ext-diff", "--no-textconv", "--no-color", *options)
    if base:
        return _git(repo_dir, "diff", *diff_options, base, sha, "--", *paths)
    return _git(
        repo_dir, "show", "--format=", "--diff-merges=first-parent", "--root",
        *diff_options, sha, "--", *paths,
    )


def _changed_files(repo_dir: Path, sha: str, base: str | None = None) -> list[str] | None:
    output = _delta(repo_dir, sha, "--name-only", "-z", base=base)
    return None if output is None else [
        path.decode("utf-8", errors="replace") for path in output.split(b"\0") if path
    ]


def changed_files(repo_id: str, sha: str | None, repos_dir: Path = REPOS_DIR) -> list[str] | None:
    repo_dir = _repo_with_commit(repo_id, sha, repos_dir)
    return _changed_files(repo_dir, sha) if repo_dir is not None and sha is not None else None


def pull_request_files(
    repo_id: str, sha: str | None, expected_count: int | None, merged_at: str | None,
    repos_dir: Path = REPOS_DIR,
) -> tuple[list[str] | None, str | None]:
    """Return the known paths and the base SHA if a rebase range matches PR metadata."""
    repo_dir = _repo_with_commit(repo_id, sha, repos_dir)
    if repo_dir is None or sha is None:
        return None, None
    files = _changed_files(repo_dir, sha)
    if files is None or not expected_count or not merged_at:
        return files, None
    try:
        merge_time = int(datetime.fromisoformat(merged_at.replace("Z", "+00:00")).timestamp())
    except ValueError:
        return files, None

    # GitHub can record the rebase group one second after the commits themselves.
    history_limit = 100
    log = _git(
        repo_dir, "log", "--first-parent", f"-{history_limit}", "--no-show-signature",
        "--format=%ct %P", sha, "--",
    )
    if not log:
        return files, None
    commits = [line.split() for line in log.decode("ascii").splitlines() if line]
    head_time = int(commits[0][0])
    if merge_time - head_time not in (0, 1):
        return files, None
    parents = []
    for stamp, *parent_ids in commits:
        if int(stamp) != head_time:
            break
        if len(parent_ids) != 1:
            return files, None
        parents.append(parent_ids[0])
    if not 1 < len(parents) < history_limit:
        return files, None
    base = parents[-1]
    range_files = _changed_files(repo_dir, sha, base)
    if range_files is not None and len(range_files) == expected_count:
        return range_files, base
    return files, None


def diff_excerpt(
    repo_id: str, sha: str | None, repos_dir: Path = REPOS_DIR, *, base: str | None = None
) -> tuple[str, bool] | None:
    """Return the patch prefix and whether missing blobs shortened it."""
    repo_dir = _repo_with_commit(repo_id, sha, repos_dir)
    if repo_dir is None or sha is None or (base is not None and not COMMIT_ID.fullmatch(base)):
        return None
    raw = _delta(repo_dir, sha, "--raw", "--no-abbrev", "-z", base=base)
    if not raw:
        return None
    fields = raw[:-1].split(b"\0")
    changes = []
    for status, path in zip(fields[::2], fields[1::2]):
        old_mode, new_mode, old_id, new_id, _ = status.split()
        required = {
            obj for mode, obj in ((old_mode.lstrip(b":"), old_id), (new_mode, new_id))
            if mode not in (b"000000", b"160000")
        }
        changes.append((os.fsdecode(path), required))

    objects = set().union(*(required for _, required in changes))
    available = set()
    if objects:
        checks = _git(
            repo_dir, "cat-file", "--batch-check=%(objectname) %(objecttype)",
            input_bytes=b"\n".join(sorted(objects)) + b"\n",
        )
        if checks is None:
            return None
        available = {line.split()[0] for line in checks.splitlines() if line.endswith(b" blob")}

    # Keep a contiguous prefix so the excerpt has the order of the original patch.
    paths = []
    for path, required in changes:
        if not required <= available:
            break
        paths.append(path)
    if not paths:
        return None
    missing_blobs = len(paths) != len(changes)
    output = _delta(repo_dir, sha, "--patch", base=base, paths=paths if missing_blobs else ())
    if not output:
        return None
    patch = output.decode("utf-8", errors="replace")
    return patch[:3000], missing_blobs and len(patch) < 3000
