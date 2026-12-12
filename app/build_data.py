"""Build Production Engineering Dojo's offline dataset from the v3.0 Markdown."""

import json
import re
from pathlib import Path

if __package__:
    from .validate_shards import validate_json_shard
else:
    from validate_shards import validate_json_shard


# The ledger distinguishes 18 repositories. The coverage table counts 16 products.
PRODUCTS = {
    "RevenueCat iOS": "RevenueCat",
    "Supabase Auth": "Supabase", "Supabase Storage": "Supabase",
    "LiveKit Agents": "LiveKit", "LiveKit Server": "LiveKit",
}


def _record_sections(path):
    """Keep all subsections until a heading of equal or higher rank, outside code."""
    lines = path.read_text(encoding="utf-8").splitlines()
    headings = []
    fenced = False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced:
            heading = re.fullmatch(r"(#{1,3}) +(.+)", line)
            if heading:
                headings.append((i, len(heading[1]), heading[2]))
    if fenced:
        raise ValueError(f"{path.name} のコードブロックが閉じていません")
    for index, (start, depth, label) in enumerate(headings):
        # Wave 1 uses both '：' and ASCII spaces. Later records use full-width spaces.
        match = re.fullmatch(r"(PE-\d{4})[： 　]+(.+)", label)
        if not match:
            continue
        case_id, title = match.groups()
        end = next((i for i, level, _ in headings[index + 1:] if level <= depth), len(lines))
        body = "\n".join(lines[start + 1:end]).strip()
        # Exclude the separator or anchor belonging to the following section.
        body = re.sub(r'(?m)^(?:---|<a id="[^"]+"></a>)\Z', "", body).rstrip()
        # Some entries include a second, conditional priority after the primary one.
        priority = re.search(r"(?:必須度|公開前)\*\*[^\n]*?(P[01])", body)
        if not body or not priority:
            raise ValueError(f"{path.name} の {case_id} で本文または必須度が欠けています")
        yield {
            "id": case_id, "title": title.replace("`", ""), "body": body,
            "priority": priority[1], "file": path.name,
        }


def _read_cases(knowledge, rows):
    details = {}
    for path in sorted((knowledge / "records").glob("*.md")):
        for record in _record_sections(path):
            if record["id"] in details:
                raise ValueError(f"事例本文が重複しています: {record['id']}")
            details[record["id"]] = record

    cases = {}
    for key, repo, summary, sources in rows:
        case_id = key.split("</a>")[-1]
        if case_id not in details or case_id in cases:
            raise ValueError(f"台帳と事例本文が一対一に対応しません: {case_id}")
        if not summary or "](https://github.com/" not in sources:
            raise ValueError(f"{case_id} の台帳で要点または一次出典が欠けています")
        # Cumulative counts in the v3.0 coverage table are 40, 80, 130, 178.
        number = int(case_id[3:])
        wave = 1 + sum(number > cutoff for cutoff in (40, 80, 130))
        cases[case_id] = {
            **details[case_id], "repo": repo, "oss": PRODUCTS.get(repo, repo),
            "wave": wave, "domains": [], "summary": summary.replace("<br>", " "),
            "sources": sources.replace("<br>", "\n"),
        }
    expected = [f"PE-{i:04d}" for i in range(1, 179)]
    if list(cases) != expected or cases.keys() != details.keys():
        raise ValueError("出典台帳と詳細記録の両方に PE-0001〜0178 が必要です")
    return cases


def _read_domains(rows, cases):
    """Use the curated many-to-many index, not the free-form tags in each record."""
    domains = []
    for header, older, latest in rows:
        match = re.fullmatch(r'<a id="domain-(\d{2})"></a>\*\*\1 (.+?)\*\*<br>(.+)', header)
        if not match:
            raise ValueError(f"領域の書式を確認してください: {header}")
        domain_id, name, prompt = match.groups()
        refs = re.findall(r"\[(PE-\d{4})\]", older + latest)
        if not refs or len(set(refs)) != len(refs) or not cases.keys() >= set(refs):
            raise ValueError(f"領域 {domain_id} の事例参照を確認してください")
        for ref in refs:
            cases[ref]["domains"].append(domain_id)
        domains.append({
            "id": domain_id, "name": name, "prompt": prompt,
            "caseCount": len(refs), "ossCount": len({cases[ref]["oss"] for ref in refs}),
        })
    if [d["id"] for d in domains] != [f"{i:02d}" for i in range(1, 30)]:
        raise ValueError("事例索引に領域01〜29が必要です")
    if any(not case["domains"] for case in cases.values()):
        raise ValueError("領域が紐付いていない事例があります")
    return domains


def _read_advisories(rows):
    # Check the boundary totals independently against both source tables.
    repos = [r for r in rows if len(r) == 10 and "](../records/" in r[0]]
    if len(repos) != 18 or any(sum(map(int, r[1:8])) != int(r[8]) for r in repos):
        raise ValueError("Advisory の18リポジトリ別集計が一致しません")
    boundaries = []
    for row in rows:
        if not re.match(r"B[1-7] ", row[0]):
            continue
        key, name = row[0].split(" ", 1)
        severity = dict(zip(("Critical", "High", "Medium", "Low"), map(int, row[1:5])))
        count = int(row[5])
        repo_count = sum(int(r[int(key[1])]) for r in repos)
        if sum(severity.values()) != count or repo_count != count:
            raise ValueError(f"{key} の深刻度別・リポジトリ別集計が一致しません")
        boundaries.append({
            "id": key, "name": name, "count": count, "severity": severity,
            "review": row[7],
        })
    if ([b["id"] for b in boundaries] != [f"B{i}" for i in range(1, 8)]
            or sum(b["count"] for b in boundaries) != 681):
        raise ValueError("Advisory の7境界・総数681件を確認できません")
    return boundaries


def read_bible(knowledge: Path) -> dict:
    bible = (knowledge / "bible/production_engineering_bible_v3.0.md").read_text(encoding="utf-8")
    rows = [line[2:-2].split(" | ") for line in bible.splitlines()
            if line.startswith("| ") and line.endswith(" |")]
    cases = _read_cases(knowledge, (r for r in rows if r[0].startswith('<a id="pe-')))
    domains = _read_domains((r for r in rows if r[0].startswith('<a id="domain-')), cases)
    section = bible.split('<a id="principles"></a>', 1)[1].split('<a id="ledger"></a>', 1)[0]
    principles = re.findall(r"^\d+\. (.+)$", section, re.MULTILINE)
    if len(principles) != 18:
        raise ValueError("横断原則18項目を確認できません")
    return {
        "cases": list(cases.values()), "domains": domains,
        "advisories": _read_advisories(rows), "principles": principles,
        "limits": bible.split('<a id="limits"></a>', 1)[1].strip(),
    }


def _parse_questions(text: str, by_id: dict) -> list:
    questions = []
    headings = list(re.finditer(r"^## (Q\d{2})[ \u3000]+(.+)$", text, re.M))
    if [h[1] for h in headings] != [f"Q{n:02d}" for n in range(1, 53)]:
        raise ValueError("演習の見出しが Q01〜Q52 と一致しません")

    for index, heading in enumerate(headings):
        qid, title = heading.groups()
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        section = text[heading.end():end].strip()
        first_line, content = section.split("\n", 1)
        meta = re.fullmatch(
            r"\*\*難易度\*\*\s*(初級|中級|上級)\s*\*\*領域\*\*\s*(.+?)\s*\*\*事例\*\*\s*(.+)",
            first_line,
        )
        if not meta:
            raise ValueError(f"{qid} の難易度・領域・事例を読み取れません")
        difficulty, topic, links = meta.groups()
        ids = re.findall(r"\[(PE-\d{4})\]", links)
        if not ids or not all(key in by_id for key in ids):
            raise ValueError(f"{qid} の参照事例が不正です")
        records = [by_id[key] for key in ids]

        # Match whole field labels at the start of lines, keeping fenced code intact.
        fields = re.split(r"^\*\*(Before|レビュー判断|実出典|回帰テストの合格条件)\*\*", content, flags=re.M)
        if fields[1::2] != ["Before", "レビュー判断", "実出典", "回帰テストの合格条件"]:
            raise ValueError(f"{qid} の設問または解答欄が不正です")
        prompt, before, answer, sources, criteria = (s.strip() for s in fields[::2])
        before = before.partition("<details>")[0].strip()
        criteria = criteria.partition("</details>")[0].strip()
        if not (prompt and before.startswith("```") and before.endswith("```")
                and answer and "https://github.com/" in sources and criteria):
            raise ValueError(f"{qid} の本文・コード・解答・出典・合格条件に欠落があります")
        questions.append({
            "id": qid, "title": title.strip(), "difficulty": difficulty, "topic": topic,
            "cases": ids, "oss": sorted({r["oss"] for r in records}),
            "domains": sorted({d for r in records for d in r["domains"]}),
            "prompt": prompt, "before": before, "answer": answer,
            "sources": sources, "criteria": criteria,
        })
    return questions


def _standard_sections(text: str) -> tuple:
    # Only level-three headings start a group or gate. Subsections stay with the parent.
    headings = list(re.finditer(r'^<a id="((?:check|gate)-[a-z-]+)"></a>\s+### (.+)$', text, re.M))
    if not headings:
        raise ValueError("標準ガイドに領域またはゲートの見出しがありません")
    sections = []
    for index, heading in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        sections.append({
            "id": heading[1], "title": heading[2].strip(),
            "body": text[heading.end():end].strip(),
        })
    return text[:headings[0].start()].strip(), sections


def _parse_standards(text: str, by_id: dict) -> dict:
    _, layer1, layer2, layer3 = re.split(r'^<a id="layer-[123]"></a>\s+## Layer [123].*$', text, flags=re.M)
    numbered = re.findall(r"^(\d+)\. (.+)$", layer1, re.M)
    if [int(n) for n, _ in numbered] != list(range(1, 23)):
        raise ValueError("Layer 1 の規則番号が 1〜22 と一致しません")
    core = [rule for _, rule in numbered]

    _, groups = _standard_sections(layer2)
    for group in groups:
        body = group.pop("body")
        group["items"] = re.findall(r"^- \[ \] (.+)$", body, re.M)
        # The first ten groups cite records together, the last four cite them per item.
        ids = list(dict.fromkeys(re.findall(r"\[(PE-\d{4})\]", body)))
        if len(group["items"]) != 6 or not ids or any(key not in by_id for key in ids):
            raise ValueError(f"{group['id']} の項目数または参照事例が不正です")
        group["cases"] = ids
        group["extra"] = "\n\n".join(
            paragraph for paragraph in body.split("\n\n")
            if not paragraph.startswith(("- [ ] ", "関連事例"))
        )

    intro, gates = _standard_sections(layer3)
    for sections, prefix, count in [(groups, "check-", 14), (gates, "gate-", 6)]:
        ids = {s["id"] for s in sections}
        if len(sections) != count or len(ids) != count or not all(i.startswith(prefix) for i in ids):
            raise ValueError(f"{prefix} の見出しが {count} 件と一致しません")
    return {"core": core, "groups": groups, "gates": gates, "intro": intro}


def parse_lessons(knowledge: Path, cases: list) -> dict:
    by_id = {case["id"]: case for case in cases}
    drills = knowledge / "drills" / "review_drill_v3.0_52q.md"
    standards = knowledge / "standards" / "PRODUCTION_STANDARDS_3LAYER_v3.0.md"
    return {
        "questions": _parse_questions(drills.read_text(encoding="utf-8"), by_id),
        "cs_fundamentals": (knowledge / "drills/cs_fundamentals.md").read_text(encoding="utf-8"),
        "standards": _parse_standards(standards.read_text(encoding="utf-8"), by_id),
    }


APP = Path(__file__).resolve().parent


def _read_shards(cases, questions):
    case_ids = {record["id"] for record in cases}
    question_ids = {record["id"] for record in questions}
    expected = {
        "cases_friendly": case_ids,
        "questions_friendly": question_ids,
        "pr_review": {f"PRR-{n:02d}" for n in range(1, 21)},
        "incidents": {f"INC-{n:02d}" for n in range(1, 11)},
    }
    shards = {kind: {} for kind in expected}
    for path in sorted((APP / "data/shards").rglob("*.json")):
        errors = validate_json_shard(path, case_ids, question_ids)
        if errors:
            raise ValueError("\n".join(errors))
        batch = json.loads(path.read_text(encoding="utf-8"))
        kind = batch["kind"]
        if path.parent.name != kind:
            raise ValueError(f"{path}: expected {kind} directory")
        for item in batch["items"]:
            if item["id"] in shards[kind]:
                raise ValueError(f"{path}: duplicate {item['id']}")
            shards[kind][item["id"]] = item

    for kind, ids in expected.items():
        mismatch = ids.symmetric_difference(shards[kind])
        if mismatch:
            raise ValueError(f"{kind}: missing or unexpected IDs {sorted(mismatch)}")
    return shards


def _discourse_excerpt(knowledge):
    """Keep the two appendix entries cited by the operations playbook available offline."""
    source = knowledge / "records/discourse_security_cache_10.md"
    table = source.read_text(encoding="utf-8").split("| JSON順 |", 1)[1]
    lines = ("| JSON順 |" + table).splitlines()
    entries = [line for line in lines if line.startswith(("| 70 |", "| 71 |"))]
    if len(entries) != 2:
        raise ValueError(f"{source}: expected Discourse entries 70 and 71")
    return "\n".join(lines[:2] + entries)


def _guides(paths, prefix, count):
    guides = []
    for number, path in enumerate(sorted(paths), start=1):
        guide_id = f"{prefix}{number:02d}"
        title, _, body = path.read_text(encoding="utf-8").partition("\n")
        if not title.startswith(f"# {guide_id}") or not body.strip():
            raise ValueError(f"{path}: expected heading for {guide_id} and a body")
        guides.append({
            "id": guide_id, "title": title[2:], "body": body.strip(),
            "file": path.relative_to(APP.parent).as_posix(),
        })
    if len(guides) != count:
        raise ValueError(f"{prefix}: expected {count} documents, found {len(guides)}")
    return guides


def build_data() -> dict:
    knowledge = APP.parent / "knowledge"
    bible = read_bible(knowledge)
    lessons = parse_lessons(knowledge, bible["cases"])
    shards = _read_shards(bible["cases"], lessons["questions"])
    for records, kind in [(bible["cases"], "cases_friendly"), (lessons["questions"], "questions_friendly")]:
        for record in records:
            record["friendly"] = shards[kind][record["id"]]
    return {
        "version": "3.0", **bible, **lessons,
        "discourse_excerpt": _discourse_excerpt(knowledge),
        "pr_reviews": [shards["pr_review"][key] for key in sorted(shards["pr_review"])],
        "incidents": [shards["incidents"][key] for key in sorted(shards["incidents"])],
        "ops_playbooks": _guides(knowledge.glob("ops/[0-9][0-9]*.md"), "D", 4),
        "labs": _guides(APP.parent.glob("labs/[0-9][0-9]*/README.md"), "F", 10),
    }


def main():
    data = build_data()
    target = APP / "data"
    target.mkdir(exist_ok=True)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    (target / "kb_data.json").write_text(payload + "\n", encoding="utf-8")
    (target / "kb_data.js").write_text(f"window.__KB_DATA__ = {payload};\n", encoding="utf-8")
    std = data["standards"]
    print(f'{len(data["cases"])}事例 / {len(data["questions"])}問 / {len(data["domains"])}領域 / '
          f'{len({row["oss"] for row in data["cases"]})} OSS / '
          f'{sum(b["count"] for b in data["advisories"])} Advisory')
    print(f'Layer 1: {len(std["core"])}, Layer 2: {len(std["groups"])} × 6, '
          f'Layer 3: {len(std["gates"])} → {target}')


if __name__ == "__main__":
    main()
