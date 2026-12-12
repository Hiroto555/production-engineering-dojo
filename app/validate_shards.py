import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARDS_ROOT = ROOT / "app" / "data" / "shards"
KB_PATH = ROOT / "app" / "data" / "kb_data.json"

FORBIDDEN_SVG_PATTERNS = [
    re.compile(r"<\s*script\b", re.I),
    re.compile(r"<\s*foreignObject\b", re.I),
    re.compile(r"\bon[a-z]+\s*=", re.I),
    re.compile(r"javascript:", re.I),
    re.compile(r"https?://(?!www\.w3\.org/)", re.I),
]


def validate_svg(svg: str, ctx: str, errors: list[str]) -> None:
    if not isinstance(svg, str) or "<svg" not in svg or "</svg>" not in svg:
        errors.append(f"{ctx}: invalid svg_diagram (missing <svg>...</svg>)")
        return
    if "viewBox=" not in svg:
        errors.append(f"{ctx}: svg_diagram missing viewBox")
    for pat in FORBIDDEN_SVG_PATTERNS:
        if pat.search(svg):
            errors.append(f"{ctx}: svg_diagram matched forbidden pattern {pat.pattern}")


def validate_file(path: Path, valid_pe_ids: set[str], valid_q_ids: set[str]) -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"{path}: invalid JSON ({exc})"]

    kind = data.get("kind")
    items = data.get("items")
    if data.get("schema_version") != 1:
        errors.append(f"{path}: schema_version must be 1")
    if not isinstance(items, list) or not items:
        errors.append(f"{path}: items must be a non-empty list")
        return errors

    seen_ids: set[str] = set()
    for idx, item in enumerate(items):
        ctx = f"{path.name}[{idx}]({item.get('id')})"
        item_id = item.get("id")
        if not item_id or item_id in seen_ids:
            errors.append(f"{ctx}: missing or duplicate id")
        seen_ids.add(item_id)

        if kind == "cases_friendly":
            if item_id not in valid_pe_ids:
                errors.append(f"{ctx}: unknown PE id")
            for k in (
                "tldr_one_liner",
                "analogy",
                "vibe_coder_thought",
                "fix_in_plain_japanese",
                "senior_check_phrase",
                "diagram_caption",
            ):
                if not isinstance(item.get(k), str) or len(item[k].strip()) < 8:
                    errors.append(f"{ctx}: missing/short {k}")
            steps = item.get("crash_story_3steps")
            if not isinstance(steps, list) or len(steps) != 3 or any(not isinstance(s, str) or len(s.strip()) < 6 for s in steps):
                errors.append(f"{ctx}: crash_story_3steps must be a 3-item list of strings")
            validate_svg(item.get("svg_diagram", ""), ctx, errors)

        elif kind == "questions_friendly":
            if item_id not in valid_q_ids:
                errors.append(f"{ctx}: unknown Question id")
            for k in ("warm_intro", "plain_explanation", "common_trap", "memory_hook"):
                if not isinstance(item.get(k), str) or len(item[k].strip()) < 8:
                    errors.append(f"{ctx}: missing/short {k}")
            hints = item.get("hints")
            if not isinstance(hints, list) or len(hints) != 3 or any(not isinstance(h, str) or len(h.strip()) < 6 for h in hints):
                errors.append(f"{ctx}: hints must be a 3-item list of strings")
            validate_svg(item.get("svg_diagram", ""), ctx, errors)

        elif kind == "pr_review":
            if item.get("source_pe") not in valid_pe_ids:
                errors.append(f"{ctx}: unknown source_pe {item.get('source_pe')}")
            lines = item.get("lines")
            bug_lines = item.get("bug_lines")
            if not isinstance(lines, list) or len(lines) < 5:
                errors.append(f"{ctx}: lines must have >= 5 lines")
            else:
                line_nos = {l.get("no") for l in lines if isinstance(l, dict)}
                if not isinstance(bug_lines, list) or not bug_lines or not set(bug_lines).issubset(line_nos):
                    errors.append(f"{ctx}: bug_lines must be non-empty subset of line numbers")
            choices = item.get("choices")
            if not isinstance(choices, list) or len(choices) != 4:
                errors.append(f"{ctx}: choices must have 4 options")
            else:
                c_ids = {c.get("id") for c in choices if isinstance(c, dict)}
                if item.get("correct_choice") not in c_ids:
                    errors.append(f"{ctx}: correct_choice not in choices")
            for k in ("title", "context", "filename", "explanation", "fixed_snippet"):
                if not isinstance(item.get(k), str) or len(item[k].strip()) < 4:
                    errors.append(f"{ctx}: missing {k}")

        elif kind == "incidents":
            rel = item.get("related_pes")
            if not isinstance(rel, list) or not rel or any(p not in valid_pe_ids for p in rel):
                errors.append(f"{ctx}: related_pes must contain valid PE ids")
            steps = item.get("steps")
            if not isinstance(steps, list) or len(steps) != 3:
                errors.append(f"{ctx}: steps must have exactly 3 stages")
            else:
                for st in steps:
                    opts = st.get("options") if isinstance(st, dict) else None
                    if not isinstance(opts, list) or len(opts) != 3:
                        errors.append(f"{ctx}: each step must have 3 options")
                    elif not any(o.get("score") == 2 for o in opts):
                        errors.append(f"{ctx}: each step must have a best option with score=2")
            for k in ("title", "alert_banner", "postmortem_takeaway"):
                if not isinstance(item.get(k), str) or len(item[k].strip()) < 8:
                    errors.append(f"{ctx}: missing {k}")
        else:
            errors.append(f"{path}: unknown kind {kind!r}")

    return errors


def main() -> int:
    kb = json.loads(KB_PATH.read_text(encoding="utf-8"))
    valid_pe_ids = {c["id"] for c in kb["cases"]}
    valid_q_ids = {q["id"] for q in kb["questions"]}

    targets = [Path(p) for p in sys.argv[1:]] if len(sys.argv) > 1 else sorted(SHARDS_ROOT.rglob("*.json"))
    if not targets:
        print("No shard JSON files found yet. (OK)")
        return 0

    all_errors: list[str] = []
    for t in targets:
        errs = validate_file(t, valid_pe_ids, valid_q_ids)
        all_errors.extend(errs)
        if not errs:
            print(f"OK: {t}")

    if all_errors:
        print("\n=== VALIDATION ERRORS ===", file=sys.stderr)
        for e in all_errors:
            print(" -", e, file=sys.stderr)
        return 1
    print(f"\nValidated {len(targets)} shard file(s) with 0 errors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
