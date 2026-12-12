# Orchestrator Playbook — 77並列 Dojo v2.0 展開マニュアル（Devin Cloud / 専用Bot用）

この手順書は、**Devin Cloud または専用オーケストレーターBotが `Hiroto555/production-engineering-dojo` を開いて77並列タスクを展開・検収・マージ・最終統合する** ための完全ガイドです。

---

## 1. 背景とゴール（なぜこれをやるのか）
- このリポジトリには既に **16商用OSS・178事例（`PE-0001`〜`PE-0178`）・681 Advisory・52問演習・オフラインWebアプリ `app/`** が完成しています。
- ただし現在の文章は「硬派な技術仕様書調」で読みにくいため、以下を一気に並列生成して **Dojo v2.0** へ進化させます：
  1. 全178事例＆全52問に **「超・過保護なくらい分かりやすい日本語解説＋前提説明＋たとえ話＋ミニ用語集＋専用SVG図解」** を追加（Group A: 36本 / Group B: 13本）
  2. 体験型ゲームドリル **「クリック式バグ行当てPRレビュー20問」＋「深夜2時の障害対応RPG 10本」** を追加（Group C: 6本）
  3. OSSコード外の本番運用（クラウド/CDN/DNS・不正/カード詐欺・Runbook・DB現場診断）を4本のプレイブックで補完（Group D: 4本）
  4. 今後の自作プロジェクトに即投入できる **実動Semgrep/ESLint/RLSテスト集 ＋ 汎用AIレビューSkill** を整備（Group E: 2本）
  5. 実際にローカルで壊して直す **ハンズオン再現ラボ 10本** を構築（Group F: 10本）
  6. 300件パイロットデータセットの **独立Gold正解ラベル** を完成（Group G: 6本）

**合計 77タスク**。すべて出力先が完全に分離されているため、**同時並列でPRを出してもマージコンフリクトしません**。

---

## 2. タスクマニフェストの構造
`knowledge/parallel_v2/tasks_manifest.json` の各要素は以下の構造です：

```json
{
  "task_id": "A01",
  "group": "A_cases_friendly",
  "title": "Cases overprotective friendly + SVG (PE-0001..PE-0005)",
  "target_ids": ["PE-0001", "PE-0002", "PE-0003", "PE-0004", "PE-0005"],
  "output_path": "app/data/shards/cases_friendly/batch_01.json",
  "prompt": "...子ワーカーにそのまま渡せる自己完結プロンプト..."
}
```

### グループ一覧（77本）
| Group | Task ID | 件数 | 出力先 | バリデーション方法 |
| :--- | :--- | ---: | :--- | :--- |
| `A_cases_friendly` | `A01`〜`A36` | 36 | `app/data/shards/cases_friendly/batch_01..36.json` | `python3 app/validate_shards.py <path>` |
| `B_questions_friendly` | `B01`〜`B13` | 13 | `app/data/shards/questions_friendly/batch_01..13.json` | `python3 app/validate_shards.py <path>` |
| `C1_pr_review` | `C01`〜`C04` | 4 | `app/data/shards/pr_review/batch_01..04.json` | `python3 app/validate_shards.py <path>` |
| `C2_incidents` | `C05`〜`C06` | 2 | `app/data/shards/incidents/batch_01..02.json` | `python3 app/validate_shards.py <path>` |
| `D_ops_playbooks` | `D01`〜`D04` | 4 | `knowledge/ops/01..04.md` | CI（スコープ＋既存テスト） |
| `E_executable_weapons` | `E01`〜`E02` | 2 | `standards_pack/...` | CI（スコープ＋構文確認） |
| `F_hands_on_labs` | `F01`〜`F10` | 10 | `labs/01_...` 〜 `labs/10_...` | `buggy`でFAIL・`fixed`でPASS確認＋CI |
| `G_pilot_gold_labels` | `G01`〜`G06` | 6 | `data/pilot/shards/gold_01..06.jsonl` | `python3 app/validate_shards.py <path>` |

---

## 3. 推奨オーケストレーション手順

### Phase 1：パイロット3本で品質確認（必須推奨）
1. `tasks_manifest.json` から **`A01`**, **`B01`**, **`C01`** の3タスクだけを並列起動する。
2. 3本のPRが上がったら以下を確認：
   - GitHub Actions `Validate Parallel Shards & Tests` が全件 PASS していること
   - 出力内容が本当に「過保護なくらい分かりやすい日本語」であり、SVGが安全・見やすいこと
3. OKなら3本を `main` へマージする（改善点があれば `SCHEMA_AND_RULES.md` を1回調整してからPhase 2へ）。

### Phase 2：残り74本の一斉並列展開
1. 残りの全タスク（`A02`〜`A36`, `B02`〜`B13`, `C02`〜`C06`, `D01`〜`D04`, `E01`〜`E02`, `F01`〜`F10`, `G01`〜`G06`）を並列子セッションとして発射する。
   - **重要**: 各子セッションには、該当タスクの `prompt` をそのまま渡し、必ず **1タスク＝1ブランチ（例：`shard/A02`）＝1 PR** で提出させること。
   - 環境の同時起動上限がある場合は、20〜50並列ずつのウェーブで連続投入する。
2. PRの検収＆マージ：
   - CI（`Validate Parallel Shards & Tests`）が緑になったPRから順次 `squash merge` してブランチ削除する。
   - CIが赤になったPRは、エラーメッセージ（`validate_shards.py` やスコープ違反）を該当セッションにフィードバックして修正させる。
   - 77本すべてが揃っているか、`app/data/shards/`・`knowledge/ops/`・`standards_pack/`・`labs/`・`data/pilot/shards/` のファイル数を検算する。

### Phase 3：最終統合（1セッション単独実行）
1. 77本（または完了分すべて）が `main` にマージされたら、最後に **`knowledge/parallel_v2/FINAL_MERGE_DOJO_V2.md`** を **1つの単独セッション** で実行する。
2. このセッションが以下を完了してPRを出す：
   - `app/build_data.py` の拡張＆全シャード統合ビルド（`app/data/kb_data.json` / `kb_data.js` 再生成）
   - Dojo v2.0 UI（「やさしい解説 / 技術仕様」切替トグル・段階的ヒント・SVG図解・SRS忘却曲線・間違い探しPR道場・障害対応RPG＆本番運用タブ・スタック別処方箋ビルダー）
   - `python3 app/validate_shards.py` + `python3 -m unittest app/test_build_data.py -v` + `python3 -m unittest discover -s tests -v` + `node --check app/app.js` 全PASS。
3. PRを `main` へマージすれば **Dojo v2.0 完成**！

---

## 4. 絶対に避けるべきアンチパターン
- 77タスクを1つのセッション内で直列生成しないこと（コンテキスト枯渇＆解説が薄くなる）。
- シャードPRの中で `app/app.js`, `app/build_data.py`, `knowledge/bible/*` などの既存コアファイルを編集しないこと（CIで自動ブロックされます）。
- `data/repos/`（他社OSS）をわざわざ再クローンしないこと。必要な一次情報はすべて `app/data/kb_data.json` と `knowledge/` に揃っています。
