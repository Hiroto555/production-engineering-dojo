import argparse
import json
from contextlib import closing
from hashlib import sha256
from html import escape
from math import fsum
from pathlib import Path

from build_pilot_dataset import PILOT_DIR, corpus_counts, write_output
from clients.base import (
    DECISIONS_USD_PER_MILLION,
    JEV_USD_PER_MILLION,
    DecisionResult,
    MockDecisionClient,
)
from db import DB_PATH, get_read_conn

DATASET_PATH = PILOT_DIR / "pilot_300.jsonl"
REPORT_PATH = PILOT_DIR / "dryrun_eval_report.md"
MODELS = ("mock_jev", "mock_luna")
THRESHOLDS = (0.5, 0.6, 0.7, 0.8)


def read_jsonl(data: str, path: Path):
    for line_number, line in enumerate(data.split("\n"), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if not isinstance(row, dict):
            raise ValueError(f"{path}:{line_number}: expected a JSON object")
        yield row


def load_results(path: Path, pilot_ids: set[str], models: tuple[str, str]) -> dict:
    results = {model: {} for model in models}
    for row in read_jsonl(path.read_text(encoding="utf-8"), path):
        model = row.get("model")
        pilot_id = row.get("pilot_id")
        if model not in results or pilot_id not in pilot_ids:
            raise ValueError(f"Unknown result model or pilot ID: {model!r}, {pilot_id!r}")
        if pilot_id in results[model]:
            raise ValueError(f"Duplicate result for {model!r}, {pilot_id!r}")
        score = row.get("score")
        cost = row.get("cost_usd")
        tokens = row.get("input_tokens")
        if type(score) not in (int, float) or not 0 <= score <= 1:
            raise ValueError(f"Invalid score for {model!r}, {pilot_id!r}")
        if type(cost) not in (int, float) or not 0 <= cost < float("inf"):
            raise ValueError(f"Invalid cost_usd for {model!r}, {pilot_id!r}")
        if tokens is not None and (type(tokens) is not int or tokens < 0):
            raise ValueError(f"Invalid input_tokens for {model!r}, {pilot_id!r}")
        results[model][pilot_id] = DecisionResult(score, tokens, cost)
    for model in models:
        missing = pilot_ids - results[model].keys()
        if missing:
            raise ValueError(f"{model!r} is missing {len(missing)} pilot results")
    return results


def recall_at_threshold(
    results: dict[str, DecisionResult], gold_ids: set[str], threshold: float
) -> tuple[int, int, float]:
    if not gold_ids:
        raise ValueError("Recall requires at least one gold_known item")
    hits = sum(results[pilot_id].score >= threshold for pilot_id in gold_ids)
    return hits, len(gold_ids), hits / len(gold_ids)


def markdown_cell(value: str) -> str:
    return escape(" ".join(value.split())).replace("\\", "\\\\").replace("|", "\\|")


def evaluate_pilot(
    dataset_path: Path = DATASET_PATH,
    db_path: Path = DB_PATH,
    report_path: Path = REPORT_PATH,
    results_path: Path | None = None,
    models: tuple[str, str] = MODELS,
) -> None:
    if not all(models) or models[0] == models[1]:
        raise ValueError("Stage 2 and Stage 3 require distinct model names")
    dataset_bytes = dataset_path.read_bytes()
    records = list(read_jsonl(dataset_bytes.decode("utf-8"), dataset_path))
    pilot_ids = {record["pilot_id"] for record in records}
    if len(pilot_ids) != len(records):
        raise ValueError("Duplicate pilot IDs in the dataset")
    gold_ids = {record["pilot_id"] for record in records if record["stratum"] == "gold_known"}

    if results_path is None:
        results = {}
        for model, field, rate in zip(
            models, ("stage2_input", "stage3_input"), (JEV_USD_PER_MILLION, DECISIONS_USD_PER_MILLION)
        ):
            client = MockDecisionClient(model, rate)
            results[model] = {record["pilot_id"]: client.score(record[field]) for record in records}
        evaluation_source = "外部有料APIの呼び出しは0件です。再現可能な疑似スコアを使って集計手順を検証しました。"
    else:
        results = load_results(results_path, pilot_ids, models)
        evaluation_source = "指定の結果JSONLに含まれるスコアと1件ごとの費用を集計しました。"

    with closing(get_read_conn(db_path)) as conn:
        source_counts = corpus_counts(conn)
    total_source = sum(source_counts.values())
    model2, model3 = models
    label2, label3 = map(markdown_cell, models)
    lines = [
        "# パイロット評価レポート",
        "",
        f"パイロットは **{len(records):,}件**、既知陽性は **{len(gold_ids):,}件**です。{evaluation_source}",
        "",
        f"データセットのSHA-256は {sha256(dataset_bytes).hexdigest()} です。",
        "",
        "## 既知陽性に対するRecall",
        "",
        "各モデルのスコアが閾値以上だった既知陽性の割合を集計しました。"
        "Precisionの評価には、他の層の人手ラベルが必要です。",
        "",
        f"| 閾値 | Stage 2 {label2} | Stage 3 {label3} |",
        "| ---: | ---: | ---: |",
    ]
    for threshold in THRESHOLDS:
        measures = []
        for model in models:
            hits, total, recall = recall_at_threshold(results[model], gold_ids, threshold)
            measures.append(f"{hits}/{total} ({recall:.1%})")
        lines.append(f"| {threshold:.1f} | {' | '.join(measures)} |")

    def score_gap(pilot_id: str) -> float:
        return abs(results[model2][pilot_id].score - results[model3][pilot_id].score)

    ranked = sorted(records, key=lambda row: (-score_gap(row["pilot_id"]), row["pilot_id"]))
    lines.extend([
        "",
        "## スコア差の上位20件",
        "",
        f"| 順位 | パイロットID | リポジトリ / 種別 / ID | 層 | タイトル | {label2} | {label3} | 絶対差 |",
        "| ---: | --- | --- | --- | --- | ---: | ---: | ---: |",
    ])
    for rank, row in enumerate(ranked[:20], 1):
        pilot_id = row["pilot_id"]
        item = markdown_cell(f"{row['repo_id']} / {row['item_type']} / {row['item_id']}")
        title = markdown_cell(row["title"])
        score2, score3 = results[model2][pilot_id].score, results[model3][pilot_id].score
        lines.append(
            f"| {rank} | {pilot_id} | {item} | {row['stratum']} | {title}"
            f" | {score2:.4f} | {score3:.4f} | {score_gap(pilot_id):.4f} |"
        )

    repo_counts = "、".join(f"{repo} {count:,}件" for repo, count in source_counts.items())
    lines.extend([
        "",
        "## 費用試算",
        "",
        f"SQLiteに収録された全 **{total_source:,}件**（{repo_counts}）に、"
        "各モデルを1回ずつ適用する前提です。各モデルのパイロット平均費用に収録件数を掛けました。",
        "",
        "| モデル | パイロット合計 USD | 1件あたり USD | 全件へ拡張した場合 USD |",
        "| --- | ---: | ---: | ---: |",
    ])
    pilot_costs = []
    for model in models:
        pilot_cost = fsum(result.cost_usd for result in results[model].values())
        pilot_costs.append(pilot_cost)
        mean = pilot_cost / len(records)
        lines.append(
            f"| {markdown_cell(model)} | {pilot_cost:.9f} | {mean:.9f} | {mean * total_source:.6f} |"
        )
    total_cost = fsum(pilot_costs)
    mean_total = total_cost / len(records)
    lines.append(
        f"| 合計 | {total_cost:.9f} | {mean_total:.9f} | {mean_total * total_source:.6f} |"
    )
    if results_path is None:
        lines.extend([
            "",
            f"入力トークンは文字数を4で割って切り上げ、100万トークンあたり Jev {JEV_USD_PER_MILLION:.3f} USD、"
            f"Decisions API {DECISIONS_USD_PER_MILLION:.2f} USD で試算しました。",
            "層別サンプルの平均を用いた概算です。",
        ])
    write_output(report_path, "\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate Wave 1 pilot scores without calling an API.")
    parser.add_argument("--dataset", type=Path, default=DATASET_PATH)
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--output", type=Path, default=REPORT_PATH)
    parser.add_argument("--results", type=Path, help="Optional JSONL with pilot_id, model, score and cost_usd.")
    parser.add_argument("--stage2-model", default=MODELS[0])
    parser.add_argument("--stage3-model", default=MODELS[1])
    args = parser.parse_args()
    evaluate_pilot(args.dataset, args.db, args.output, args.results, (args.stage2_model, args.stage3_model))
    print(f"Wrote evaluation report to {args.output}")


if __name__ == "__main__":
    main()
