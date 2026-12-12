# Dojo v2.0 並列ディスパッチ指示一覧（全 77 並列・衝突率 0%）

すべて1タスク＝1専用ファイル（または専用サブディレクトリ）のため、**全77タスクを一斉並列投入してもマージコンフリクトしません**。
PR作成時に GitHub Actions（`.github/workflows/validate-shards.yml`）が自動でスキーマ・SVG安全・他ファイル無編集を検証します。

### おすすめの2段ロケット発射
1. **第1波（テスト3本）**: まず `A01`, `B01`, `C01` の3本だけ走らせ、過保護トーンとSVGの見た目を1回目視確認。
2. **第2波（全弾発射）**: 品質に納得したら残り74本を一斉並列投入！

| Group | 件数 | 内容 | 出力先 |
| :--- | ---: | :--- | :--- |
| **Group A** (`A01`〜`A36`) | 36 | 全178事例の超・過保護解説＋前提＋ミニ用語集＋専用SVG図解 | `app/data/shards/cases_friendly/batch_01..36.json` |
| **Group B** (`B01`〜`B13`) | 13 | 全52問の段階的3ヒント＋過保護解説＋ミニ用語集＋専用SVG図解 | `app/data/shards/questions_friendly/batch_01..13.json` |
| **Group C1** (`C01`〜`C04`) | 4 | クリック式「バグ行当て」PRレビュー間違い探し 20問 | `app/data/shards/pr_review/batch_01..04.json` |
| **Group C2** (`C05`〜`C06`) | 2 | 深夜2時の障害対応シミュレーションRPG 10本 | `app/data/shards/incidents/batch_01..02.json` |
| **Group D** (`D01`〜`D04`) | 4 | コード外の本番運用・インフラ・不正対策・現場診断プレイブック | `knowledge/ops/01..04.md` |
| **Group E** (`E01`〜`E02`) | 2 | 実動Semgrep/ESLint/RLSガードレール集 ＋ 汎用AIレビューSkill | `standards_pack/` |
| **Group F** (`F01`〜`F10`) | 10 | 実際に壊して直すハンズオン再現ラボ（外部依存ゼロ） | `labs/01_...` 〜 `labs/10_...` |
| **Group G** (`G01`〜`G06`) | 6 | 300件パイロット全件の独立Gold正解ラベリング | `data/pilot/shards/gold_01..06.jsonl` |
| **合計** | **77** | **全件マージ後に `FINAL_MERGE_DOJO_V2.md` を1本実行** | — |

## A01 — Cases overprotective friendly + SVG (PE-0001..PE-0005)
- 出力先: `app/data/shards/cases_friendly/batch_01.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A01）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0001, PE-0002, PE-0003, PE-0004, PE-0005 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_01.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A01"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_01.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A02 — Cases overprotective friendly + SVG (PE-0006..PE-0010)
- 出力先: `app/data/shards/cases_friendly/batch_02.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A02）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0006, PE-0007, PE-0008, PE-0009, PE-0010 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_02.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A02"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_02.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A03 — Cases overprotective friendly + SVG (PE-0011..PE-0015)
- 出力先: `app/data/shards/cases_friendly/batch_03.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A03）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0011, PE-0012, PE-0013, PE-0014, PE-0015 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_03.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A03"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_03.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A04 — Cases overprotective friendly + SVG (PE-0016..PE-0020)
- 出力先: `app/data/shards/cases_friendly/batch_04.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A04）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0016, PE-0017, PE-0018, PE-0019, PE-0020 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_04.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A04"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_04.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A05 — Cases overprotective friendly + SVG (PE-0021..PE-0025)
- 出力先: `app/data/shards/cases_friendly/batch_05.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A05）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0021, PE-0022, PE-0023, PE-0024, PE-0025 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_05.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A05"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_05.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A06 — Cases overprotective friendly + SVG (PE-0026..PE-0030)
- 出力先: `app/data/shards/cases_friendly/batch_06.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A06）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0026, PE-0027, PE-0028, PE-0029, PE-0030 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_06.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A06"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_06.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A07 — Cases overprotective friendly + SVG (PE-0031..PE-0035)
- 出力先: `app/data/shards/cases_friendly/batch_07.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A07）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0031, PE-0032, PE-0033, PE-0034, PE-0035 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_07.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A07"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_07.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A08 — Cases overprotective friendly + SVG (PE-0036..PE-0040)
- 出力先: `app/data/shards/cases_friendly/batch_08.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A08）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0036, PE-0037, PE-0038, PE-0039, PE-0040 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_08.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A08"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_08.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A09 — Cases overprotective friendly + SVG (PE-0041..PE-0045)
- 出力先: `app/data/shards/cases_friendly/batch_09.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A09）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0041, PE-0042, PE-0043, PE-0044, PE-0045 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_09.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A09"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_09.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A10 — Cases overprotective friendly + SVG (PE-0046..PE-0050)
- 出力先: `app/data/shards/cases_friendly/batch_10.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A10）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0046, PE-0047, PE-0048, PE-0049, PE-0050 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_10.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A10"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_10.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A11 — Cases overprotective friendly + SVG (PE-0051..PE-0055)
- 出力先: `app/data/shards/cases_friendly/batch_11.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A11）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0051, PE-0052, PE-0053, PE-0054, PE-0055 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_11.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A11"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_11.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A12 — Cases overprotective friendly + SVG (PE-0056..PE-0060)
- 出力先: `app/data/shards/cases_friendly/batch_12.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A12）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0056, PE-0057, PE-0058, PE-0059, PE-0060 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_12.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A12"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_12.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A13 — Cases overprotective friendly + SVG (PE-0061..PE-0065)
- 出力先: `app/data/shards/cases_friendly/batch_13.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A13）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0061, PE-0062, PE-0063, PE-0064, PE-0065 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_13.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A13"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_13.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A14 — Cases overprotective friendly + SVG (PE-0066..PE-0070)
- 出力先: `app/data/shards/cases_friendly/batch_14.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A14）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0066, PE-0067, PE-0068, PE-0069, PE-0070 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_14.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A14"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_14.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A15 — Cases overprotective friendly + SVG (PE-0071..PE-0075)
- 出力先: `app/data/shards/cases_friendly/batch_15.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A15）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0071, PE-0072, PE-0073, PE-0074, PE-0075 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_15.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A15"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_15.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A16 — Cases overprotective friendly + SVG (PE-0076..PE-0080)
- 出力先: `app/data/shards/cases_friendly/batch_16.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A16）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0076, PE-0077, PE-0078, PE-0079, PE-0080 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_16.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A16"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_16.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A17 — Cases overprotective friendly + SVG (PE-0081..PE-0085)
- 出力先: `app/data/shards/cases_friendly/batch_17.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A17）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0081, PE-0082, PE-0083, PE-0084, PE-0085 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_17.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A17"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_17.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A18 — Cases overprotective friendly + SVG (PE-0086..PE-0090)
- 出力先: `app/data/shards/cases_friendly/batch_18.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A18）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0086, PE-0087, PE-0088, PE-0089, PE-0090 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_18.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A18"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_18.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A19 — Cases overprotective friendly + SVG (PE-0091..PE-0095)
- 出力先: `app/data/shards/cases_friendly/batch_19.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A19）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0091, PE-0092, PE-0093, PE-0094, PE-0095 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_19.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A19"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_19.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A20 — Cases overprotective friendly + SVG (PE-0096..PE-0100)
- 出力先: `app/data/shards/cases_friendly/batch_20.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A20）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0096, PE-0097, PE-0098, PE-0099, PE-0100 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_20.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A20"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_20.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A21 — Cases overprotective friendly + SVG (PE-0101..PE-0105)
- 出力先: `app/data/shards/cases_friendly/batch_21.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A21）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0101, PE-0102, PE-0103, PE-0104, PE-0105 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_21.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A21"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_21.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A22 — Cases overprotective friendly + SVG (PE-0106..PE-0110)
- 出力先: `app/data/shards/cases_friendly/batch_22.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A22）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0106, PE-0107, PE-0108, PE-0109, PE-0110 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_22.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A22"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_22.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A23 — Cases overprotective friendly + SVG (PE-0111..PE-0115)
- 出力先: `app/data/shards/cases_friendly/batch_23.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A23）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0111, PE-0112, PE-0113, PE-0114, PE-0115 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_23.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A23"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_23.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A24 — Cases overprotective friendly + SVG (PE-0116..PE-0120)
- 出力先: `app/data/shards/cases_friendly/batch_24.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A24）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0116, PE-0117, PE-0118, PE-0119, PE-0120 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_24.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A24"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_24.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A25 — Cases overprotective friendly + SVG (PE-0121..PE-0125)
- 出力先: `app/data/shards/cases_friendly/batch_25.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A25）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0121, PE-0122, PE-0123, PE-0124, PE-0125 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_25.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A25"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_25.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A26 — Cases overprotective friendly + SVG (PE-0126..PE-0130)
- 出力先: `app/data/shards/cases_friendly/batch_26.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A26）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0126, PE-0127, PE-0128, PE-0129, PE-0130 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_26.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A26"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_26.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A27 — Cases overprotective friendly + SVG (PE-0131..PE-0135)
- 出力先: `app/data/shards/cases_friendly/batch_27.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A27）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0131, PE-0132, PE-0133, PE-0134, PE-0135 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_27.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A27"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_27.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A28 — Cases overprotective friendly + SVG (PE-0136..PE-0140)
- 出力先: `app/data/shards/cases_friendly/batch_28.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A28）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0136, PE-0137, PE-0138, PE-0139, PE-0140 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_28.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A28"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_28.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A29 — Cases overprotective friendly + SVG (PE-0141..PE-0145)
- 出力先: `app/data/shards/cases_friendly/batch_29.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A29）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0141, PE-0142, PE-0143, PE-0144, PE-0145 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_29.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A29"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_29.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A30 — Cases overprotective friendly + SVG (PE-0146..PE-0150)
- 出力先: `app/data/shards/cases_friendly/batch_30.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A30）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0146, PE-0147, PE-0148, PE-0149, PE-0150 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_30.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A30"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_30.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A31 — Cases overprotective friendly + SVG (PE-0151..PE-0155)
- 出力先: `app/data/shards/cases_friendly/batch_31.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A31）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0151, PE-0152, PE-0153, PE-0154, PE-0155 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_31.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A31"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_31.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A32 — Cases overprotective friendly + SVG (PE-0156..PE-0160)
- 出力先: `app/data/shards/cases_friendly/batch_32.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A32）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0156, PE-0157, PE-0158, PE-0159, PE-0160 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_32.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A32"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_32.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A33 — Cases overprotective friendly + SVG (PE-0161..PE-0165)
- 出力先: `app/data/shards/cases_friendly/batch_33.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A33）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0161, PE-0162, PE-0163, PE-0164, PE-0165 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_33.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A33"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_33.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A34 — Cases overprotective friendly + SVG (PE-0166..PE-0170)
- 出力先: `app/data/shards/cases_friendly/batch_34.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A34）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0166, PE-0167, PE-0168, PE-0169, PE-0170 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_34.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A34"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_34.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A35 — Cases overprotective friendly + SVG (PE-0171..PE-0175)
- 出力先: `app/data/shards/cases_friendly/batch_35.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A35）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0171, PE-0172, PE-0173, PE-0174, PE-0175 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_35.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A35"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_35.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## A36 — Cases overprotective friendly + SVG (PE-0176..PE-0178)
- 出力先: `app/data/shards/cases_friendly/batch_36.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク A36）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `cases` から対象ID PE-0176, PE-0177, PE-0178 の詳細を読み込んでください。
出力: `app/data/shards/cases_friendly/batch_36.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"A36"`、`kind` は `"cases_friendly"` とします。
各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/cases_friendly/batch_36.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## B01 — Questions overprotective hints + SVG (Q01..Q04)
- 出力先: `app/data/shards/questions_friendly/batch_01.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク B01）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `questions` から対象ID Q01, Q02, Q03, Q04 とその関連 `cases` を読み込んでください。
出力: `app/data/shards/questions_friendly/batch_01.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"B01"`、`kind` は `"questions_friendly"` とします。
各問について段階的3ヒント・過保護な先輩口調の解説・初見の落とし穴・合言葉・`glossary`（最低1語）・専用 `svg_diagram` を作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/questions_friendly/batch_01.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## B02 — Questions overprotective hints + SVG (Q05..Q08)
- 出力先: `app/data/shards/questions_friendly/batch_02.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク B02）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `questions` から対象ID Q05, Q06, Q07, Q08 とその関連 `cases` を読み込んでください。
出力: `app/data/shards/questions_friendly/batch_02.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"B02"`、`kind` は `"questions_friendly"` とします。
各問について段階的3ヒント・過保護な先輩口調の解説・初見の落とし穴・合言葉・`glossary`（最低1語）・専用 `svg_diagram` を作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/questions_friendly/batch_02.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## B03 — Questions overprotective hints + SVG (Q09..Q12)
- 出力先: `app/data/shards/questions_friendly/batch_03.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク B03）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `questions` から対象ID Q09, Q10, Q11, Q12 とその関連 `cases` を読み込んでください。
出力: `app/data/shards/questions_friendly/batch_03.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"B03"`、`kind` は `"questions_friendly"` とします。
各問について段階的3ヒント・過保護な先輩口調の解説・初見の落とし穴・合言葉・`glossary`（最低1語）・専用 `svg_diagram` を作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/questions_friendly/batch_03.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## B04 — Questions overprotective hints + SVG (Q13..Q16)
- 出力先: `app/data/shards/questions_friendly/batch_04.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク B04）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `questions` から対象ID Q13, Q14, Q15, Q16 とその関連 `cases` を読み込んでください。
出力: `app/data/shards/questions_friendly/batch_04.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"B04"`、`kind` は `"questions_friendly"` とします。
各問について段階的3ヒント・過保護な先輩口調の解説・初見の落とし穴・合言葉・`glossary`（最低1語）・専用 `svg_diagram` を作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/questions_friendly/batch_04.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## B05 — Questions overprotective hints + SVG (Q17..Q20)
- 出力先: `app/data/shards/questions_friendly/batch_05.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク B05）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `questions` から対象ID Q17, Q18, Q19, Q20 とその関連 `cases` を読み込んでください。
出力: `app/data/shards/questions_friendly/batch_05.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"B05"`、`kind` は `"questions_friendly"` とします。
各問について段階的3ヒント・過保護な先輩口調の解説・初見の落とし穴・合言葉・`glossary`（最低1語）・専用 `svg_diagram` を作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/questions_friendly/batch_05.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## B06 — Questions overprotective hints + SVG (Q21..Q24)
- 出力先: `app/data/shards/questions_friendly/batch_06.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク B06）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `questions` から対象ID Q21, Q22, Q23, Q24 とその関連 `cases` を読み込んでください。
出力: `app/data/shards/questions_friendly/batch_06.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"B06"`、`kind` は `"questions_friendly"` とします。
各問について段階的3ヒント・過保護な先輩口調の解説・初見の落とし穴・合言葉・`glossary`（最低1語）・専用 `svg_diagram` を作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/questions_friendly/batch_06.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## B07 — Questions overprotective hints + SVG (Q25..Q28)
- 出力先: `app/data/shards/questions_friendly/batch_07.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク B07）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `questions` から対象ID Q25, Q26, Q27, Q28 とその関連 `cases` を読み込んでください。
出力: `app/data/shards/questions_friendly/batch_07.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"B07"`、`kind` は `"questions_friendly"` とします。
各問について段階的3ヒント・過保護な先輩口調の解説・初見の落とし穴・合言葉・`glossary`（最低1語）・専用 `svg_diagram` を作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/questions_friendly/batch_07.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## B08 — Questions overprotective hints + SVG (Q29..Q32)
- 出力先: `app/data/shards/questions_friendly/batch_08.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク B08）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `questions` から対象ID Q29, Q30, Q31, Q32 とその関連 `cases` を読み込んでください。
出力: `app/data/shards/questions_friendly/batch_08.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"B08"`、`kind` は `"questions_friendly"` とします。
各問について段階的3ヒント・過保護な先輩口調の解説・初見の落とし穴・合言葉・`glossary`（最低1語）・専用 `svg_diagram` を作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/questions_friendly/batch_08.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## B09 — Questions overprotective hints + SVG (Q33..Q36)
- 出力先: `app/data/shards/questions_friendly/batch_09.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク B09）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `questions` から対象ID Q33, Q34, Q35, Q36 とその関連 `cases` を読み込んでください。
出力: `app/data/shards/questions_friendly/batch_09.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"B09"`、`kind` は `"questions_friendly"` とします。
各問について段階的3ヒント・過保護な先輩口調の解説・初見の落とし穴・合言葉・`glossary`（最低1語）・専用 `svg_diagram` を作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/questions_friendly/batch_09.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## B10 — Questions overprotective hints + SVG (Q37..Q40)
- 出力先: `app/data/shards/questions_friendly/batch_10.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク B10）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `questions` から対象ID Q37, Q38, Q39, Q40 とその関連 `cases` を読み込んでください。
出力: `app/data/shards/questions_friendly/batch_10.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"B10"`、`kind` は `"questions_friendly"` とします。
各問について段階的3ヒント・過保護な先輩口調の解説・初見の落とし穴・合言葉・`glossary`（最低1語）・専用 `svg_diagram` を作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/questions_friendly/batch_10.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## B11 — Questions overprotective hints + SVG (Q41..Q44)
- 出力先: `app/data/shards/questions_friendly/batch_11.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク B11）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `questions` から対象ID Q41, Q42, Q43, Q44 とその関連 `cases` を読み込んでください。
出力: `app/data/shards/questions_friendly/batch_11.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"B11"`、`kind` は `"questions_friendly"` とします。
各問について段階的3ヒント・過保護な先輩口調の解説・初見の落とし穴・合言葉・`glossary`（最低1語）・専用 `svg_diagram` を作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/questions_friendly/batch_11.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## B12 — Questions overprotective hints + SVG (Q45..Q48)
- 出力先: `app/data/shards/questions_friendly/batch_12.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク B12）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `questions` から対象ID Q45, Q46, Q47, Q48 とその関連 `cases` を読み込んでください。
出力: `app/data/shards/questions_friendly/batch_12.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"B12"`、`kind` は `"questions_friendly"` とします。
各問について段階的3ヒント・過保護な先輩口調の解説・初見の落とし穴・合言葉・`glossary`（最低1語）・専用 `svg_diagram` を作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/questions_friendly/batch_12.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## B13 — Questions overprotective hints + SVG (Q49..Q52)
- 出力先: `app/data/shards/questions_friendly/batch_13.json`
```text
あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク B13）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
入力: `app/data/kb_data.json` の `questions` から対象ID Q49, Q50, Q51, Q52 とその関連 `cases` を読み込んでください。
出力: `app/data/shards/questions_friendly/batch_13.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"B13"`、`kind` は `"questions_friendly"` とします。
各問について段階的3ヒント・過保護な先輩口調の解説・初見の落とし穴・合言葉・`glossary`（最低1語）・専用 `svg_diagram` を作成してください。
完了前に必ず `python3 app/validate_shards.py app/data/shards/questions_friendly/batch_13.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## C01 — Interactive Click-the-Bug PR Review (PRR-01..PRR-05)
- 出力先: `app/data/shards/pr_review/batch_01.json`
```text
あなたは Production Engineering Dojo v2.0 のクリック式PRレビュー（バグ行当てゲーム）制作担当（タスク C01）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読し、Group C-1（`pr_review`）のスキーマとルールを厳守してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当テーマ: 認証・認可・マルチテナント・RLS（PE-0001, PE-0002, PE-0031, PE-0155, PE-0161 等の実事例ベース）（ID: PRR-01..PRR-05 の5問）。`app/data/kb_data.json` から実事例を参照し、実務のPRにありそうな10〜18行のリアルなコードから「本番で壊れる1〜2行をクリックで当て、4択から本質的な指摘を選ぶ」問題を5問作成してください。
出力: `app/data/shards/pr_review/batch_01.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"C01"`、`kind` は `"pr_review"`。
完了前に必ず `python3 app/validate_shards.py app/data/shards/pr_review/batch_01.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## C02 — Interactive Click-the-Bug PR Review (PRR-06..PRR-10)
- 出力先: `app/data/shards/pr_review/batch_02.json`
```text
あなたは Production Engineering Dojo v2.0 のクリック式PRレビュー（バグ行当てゲーム）制作担当（タスク C02）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読し、Group C-1（`pr_review`）のスキーマとルールを厳守してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当テーマ: DB並行処理・冪等性・マイグレーション・キャッシュ（PE-0003, PE-0006, PE-0009, PE-0023, PE-0091 等）（ID: PRR-06..PRR-10 の5問）。`app/data/kb_data.json` から実事例を参照し、実務のPRにありそうな10〜18行のリアルなコードから「本番で壊れる1〜2行をクリックで当て、4択から本質的な指摘を選ぶ」問題を5問作成してください。
出力: `app/data/shards/pr_review/batch_02.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"C02"`、`kind` は `"pr_review"`。
完了前に必ず `python3 app/validate_shards.py app/data/shards/pr_review/batch_02.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## C03 — Interactive Click-the-Bug PR Review (PRR-11..PRR-15)
- 出力先: `app/data/shards/pr_review/batch_03.json`
```text
あなたは Production Engineering Dojo v2.0 のクリック式PRレビュー（バグ行当てゲーム）制作担当（タスク C03）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読し、Group C-1（`pr_review`）のスキーマとルールを厳守してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当テーマ: 外部I/O・課金台帳・AI FinOps・SSRF/Webhook（PE-0004, PE-0007, PE-0041, PE-0052, PE-0032 等）（ID: PRR-11..PRR-15 の5問）。`app/data/kb_data.json` から実事例を参照し、実務のPRにありそうな10〜18行のリアルなコードから「本番で壊れる1〜2行をクリックで当て、4択から本質的な指摘を選ぶ」問題を5問作成してください。
出力: `app/data/shards/pr_review/batch_03.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"C03"`、`kind` は `"pr_review"`。
完了前に必ず `python3 app/validate_shards.py app/data/shards/pr_review/batch_03.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## C04 — Interactive Click-the-Bug PR Review (PRR-16..PRR-20)
- 出力先: `app/data/shards/pr_review/batch_04.json`
```text
あなたは Production Engineering Dojo v2.0 のクリック式PRレビュー（バグ行当てゲーム）制作担当（タスク C04）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読し、Group C-1（`pr_review`）のスキーマとルールを厳守してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当テーマ: モバイルIAP・AIアプリAISVS・リアルタイム音声・Privacy（PE-0131, PE-0144, PE-0146, PE-0167, PE-0121 等）（ID: PRR-16..PRR-20 の5問）。`app/data/kb_data.json` から実事例を参照し、実務のPRにありそうな10〜18行のリアルなコードから「本番で壊れる1〜2行をクリックで当て、4択から本質的な指摘を選ぶ」問題を5問作成してください。
出力: `app/data/shards/pr_review/batch_04.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"C04"`、`kind` は `"pr_review"`。
完了前に必ず `python3 app/validate_shards.py app/data/shards/pr_review/batch_04.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## C05 — Incident Simulation RPG (INC-01..INC-05)
- 出力先: `app/data/shards/incidents/batch_01.json`
```text
あなたは Production Engineering Dojo v2.0 の深夜障害対応シミュレーションRPG制作担当（タスク C05）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読し、Group C-2（`incidents`）のスキーマとルールを厳守してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当シナリオ（5本・ID: INC-01..INC-05）: S3遅延からのWeb全滅カスケード障害、ISRキャッシュ権限漏洩、同時購入による二重課金/残枠突破、Stripe Webhook重複・逆順障害、DBマイグレーションロック停止。
`app/data/kb_data.json` の関連PEを根拠に、各シナリオを「Step 1 初動切り分け → Step 2 応急処置 → Step 3 恒久対策」の3段階×3選択肢（score: 0/1/2）で構成してください。
出力: `app/data/shards/incidents/batch_01.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"C05"`、`kind` は `"incidents"`。
完了前に必ず `python3 app/validate_shards.py app/data/shards/incidents/batch_01.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## C06 — Incident Simulation RPG (INC-06..INC-10)
- 出力先: `app/data/shards/incidents/batch_02.json`
```text
あなたは Production Engineering Dojo v2.0 の深夜障害対応シミュレーションRPG制作担当（タスク C06）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読し、Group C-2（`incidents`）のスキーマとルールを厳守してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当シナリオ（5本・ID: INC-06..INC-10）: AIストリーム課金暴走＆予算超過、Supabase RLSポリシー漏れによる他テナント露出、モバイルStoreKit2未完了課金消失、AI音声セッションの割り込み暴走＆ゾンビ課金、ロールバック後の旧版データ不整合。
`app/data/kb_data.json` の関連PEを根拠に、各シナリオを「Step 1 初動切り分け → Step 2 応急処置 → Step 3 恒久対策」の3段階×3選択肢（score: 0/1/2）で構成してください。
出力: `app/data/shards/incidents/batch_02.json` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `"C06"`、`kind` は `"incidents"`。
完了前に必ず `python3 app/validate_shards.py app/data/shards/incidents/batch_02.json` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## D01 — クラウドインフラ・ネットワーク・CDN・DNS/メール到達性 本番地雷プレイブック（S3誤公開、IAM最小権限、Clou
- 出力先: `knowledge/ops/01_cloud_network_cdn_dns.md`
```text
あなたは本番運用（SRE/Cloud Ops）プレイブック制作担当（タスク D01）です。
テーマ: クラウドインフラ・ネットワーク・CDN・DNS/メール到達性 本番地雷プレイブック（S3誤公開、IAM最小権限、Cloudflare/Vercel CDNでの認証済みページ誤キャッシュ、TLS失効、SPF/DKIM/DMARC、サブドメイン乗っ取り）
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
既存の `knowledge/bible/production_engineering_bible_v3.0.md` の末尾「OSSコード外に残る領域」を確認し、個人〜少人数SaaS/AIアプリ開発者が本番で踏む致命傷・具体的コマンド・設定例・公開前チェック項目を過保護にわかりやすくまとめてください。
不確かなURLや架空の障害日付は絶対に出さないこと。
出力: `knowledge/ops/01_cloud_network_cdn_dns.md` のみを新規作成してください（他ファイルは一切編集禁止）。確認質問せず自律完走し、PRを作成してください。
```

## D02 — 不正利用・DDoS・決済詐欺・商用公開運用プレイブック（AI無料枠への使い捨てアカウント攻撃、Stripeカードテスティ
- 出力先: `knowledge/ops/02_abuse_fraud_ddos_store_ops.md`
```text
あなたは本番運用（SRE/Cloud Ops）プレイブック制作担当（タスク D02）です。
テーマ: 不正利用・DDoS・決済詐欺・商用公開運用プレイブック（AI無料枠への使い捨てアカウント攻撃、Stripeカードテスティング攻撃、WAF/Turnstile、チャージバック、Apple/Googleストア審査リジェクト回避・外部AIプライバシー表記）
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
既存の `knowledge/bible/production_engineering_bible_v3.0.md` の末尾「OSSコード外に残る領域」を確認し、個人〜少人数SaaS/AIアプリ開発者が本番で踏む致命傷・具体的コマンド・設定例・公開前チェック項目を過保護にわかりやすくまとめてください。
不確かなURLや架空の障害日付は絶対に出さないこと。
出力: `knowledge/ops/02_abuse_fraud_ddos_store_ops.md` のみを新規作成してください（他ファイルは一切編集禁止）。確認質問せず自律完走し、PRを作成してください。
```

## D03 — インシデント初動Runbook・SLO/Error Budget・Burn Rateアラート設計 ＋ 有名公開Postm
- 出力先: `knowledge/ops/03_incident_runbook_slo_postmortems.md`
```text
あなたは本番運用（SRE/Cloud Ops）プレイブック制作担当（タスク D03）です。
テーマ: インシデント初動Runbook・SLO/Error Budget・Burn Rateアラート設計 ＋ 有名公開Postmortemの一般的教訓（不確かなURL・日付は出さないこと）
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
既存の `knowledge/bible/production_engineering_bible_v3.0.md` の末尾「OSSコード外に残る領域」を確認し、個人〜少人数SaaS/AIアプリ開発者が本番で踏む致命傷・具体的コマンド・設定例・公開前チェック項目を過保護にわかりやすくまとめてください。
不確かなURLや架空の障害日付は絶対に出さないこと。
出力: `knowledge/ops/03_incident_runbook_slo_postmortems.md` のみを新規作成してください（他ファイルは一切編集禁止）。確認質問せず自律完走し、PRを作成してください。
```

## D04 — 本番現場診断（PostgreSQL pg_stat_activity/pg_locks/Autovacuum/接続枯渇、
- 出力先: `knowledge/ops/04_live_db_debugging_and_app_edge_cases.md`
```text
あなたは本番運用（SRE/Cloud Ops）プレイブック制作担当（タスク D04）です。
テーマ: 本番現場診断（PostgreSQL pg_stat_activity/pg_locks/Autovacuum/接続枯渇、Node/Python OOM・イベントループ詰まり）＋ アプリ層の残り1〜2割補足（CSP/SameSite Cookie、RDB×ベクトルDBのDual Write整合、UTC/DST/JPY・USD通貨単位、Feature Flag/キルスイッチ）
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
既存の `knowledge/bible/production_engineering_bible_v3.0.md` の末尾「OSSコード外に残る領域」を確認し、個人〜少人数SaaS/AIアプリ開発者が本番で踏む致命傷・具体的コマンド・設定例・公開前チェック項目を過保護にわかりやすくまとめてください。
不確かなURLや架空の障害日付は絶対に出さないこと。
出力: `knowledge/ops/04_live_db_debugging_and_app_edge_cases.md` のみを新規作成してください（他ファイルは一切編集禁止）。確認質問せず自律完走し、PRを作成してください。
```

## E01 — Executable pack (standards_pack/ci_guardrails/)
- 出力先: `standards_pack/ci_guardrails/`
```text
あなたは本番品質の自動化武器パック制作担当（タスク E01）です。
実動CIガードレール集の構築：`knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md` の Layer 3 をベースに、`standards_pack/ci_guardrails/` 配下へ新規リポにそのままコピペできる実動ルール群を作成してください：
1. `semgrep/production_ts.yml` & `semgrep/production_py.yml` ＋ 対応する `ruleid:` / `ok:` テストfixture
2. `eslint/eslint.production.config.mjs`（`no-misused-promises` / `no-floating-promises` 等の必須ルール）
3. `postgres/rls_test_template.sql`（他テナント・匿名ロールでのRLS検証SQLテンプレート）
4. `github_actions/production-gate.yml`（PRマージゲート雛形）と超やさしい導入 `README.md`。
手元で可能な構文検証を必ず通してから完了すること。`standards_pack/ci_guardrails/` 以外は一切編集禁止。
確認質問せず自律完走し、PRを作成してください。
```

## E02 — Executable pack (standards_pack/skills/production-readiness-audit/)
- 出力先: `standards_pack/skills/production-readiness-audit/`
```text
あなたは本番品質の自動化武器パック制作担当（タスク E02）です。
汎用AIコードレビューSkillの作成：`knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md` と `knowledge/bible/production_engineering_bible_v3.0.md` の知見を凝縮し、Devin / Codex / Claude 共通でどのプロジェクトからでも呼び出せる実戦スキルを `standards_pack/skills/production-readiness-audit/` に作成してください：
1. `SKILL.md`（フロントマター name/description 付き。常時読む最小コア22原則＋変更ファイルに応じたLayer 2オンデマンド参照手順＋P0/P1出力フォーマット）
2. `references/checklists_14_domains.md`（14領域チェックリストの高速参照版）
3. `references/top_failure_patterns.md`（178事例・681 Advisoryから抽出した最頻出地雷パターン早見表）。
`standards_pack/skills/production-readiness-audit/` 以外は一切編集禁止。
確認質問せず自律完走し、PRを作成してください。
```

## F01 — Hands-on Lab (PE-0001: await忘れによるPromise truthy認証バイパス＋チーム認可漏れの再現と)
- 出力先: `labs/01_await_auth_bypass/`
```text
あなたは Production Engineering Dojo の「実際に壊して直すハンズオン再現ラボ」制作担当（タスク F01）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group F 規約を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当テーマ: await忘れによるPromise truthy認証バイパス＋チーム認可漏れの再現と修正（出典事例: PE-0001 / 言語: Node.js・標準ライブラリのみ・外部パッケージ禁止）。
出力先ディレクトリ: `labs/01_await_auth_bypass/` のみ（他ファイルは一切編集禁止）。
必須ファイル: `README.md`（超やさしい解説＆実行手順）、`buggy`実装、`fixed`実装、`test_repro`（`buggy`で実際に問題が再現してFAILし、`fixed`で全件PASSすることを手元コマンドで実測確認すること）。
確認質問せず自律完走し、PRを作成してください。
```

## F02 — Hands-on Lab (PE-0002: OIDC email_verified 文字列 'false' が truthy に)
- 出力先: `labs/02_truthiness_oidc_false/`
```text
あなたは Production Engineering Dojo の「実際に壊して直すハンズオン再現ラボ」制作担当（タスク F02）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group F 規約を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当テーマ: OIDC email_verified 文字列 'false' が truthy になる認証バイパスの再現と厳格型検証（出典事例: PE-0002 / 言語: Python・標準ライブラリのみ・外部パッケージ禁止）。
出力先ディレクトリ: `labs/02_truthiness_oidc_false/` のみ（他ファイルは一切編集禁止）。
必須ファイル: `README.md`（超やさしい解説＆実行手順）、`buggy`実装、`fixed`実装、`test_repro`（`buggy`で実際に問題が再現してFAILし、`fixed`で全件PASSすることを手元コマンドで実測確認すること）。
確認質問せず自律完走し、PRを作成してください。
```

## F03 — Hands-on Lab (PE-0003: 権限変更時のキャッシュ無効化漏れ（ISR/メモリキャッシュ）による非公開データ露出の)
- 出力先: `labs/03_stale_cache_permission_leak/`
```text
あなたは Production Engineering Dojo の「実際に壊して直すハンズオン再現ラボ」制作担当（タスク F03）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group F 規約を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当テーマ: 権限変更時のキャッシュ無効化漏れ（ISR/メモリキャッシュ）による非公開データ露出の再現と修正（出典事例: PE-0003 / 言語: Python・標準ライブラリのみ・外部パッケージ禁止）。
出力先ディレクトリ: `labs/03_stale_cache_permission_leak/` のみ（他ファイルは一切編集禁止）。
必須ファイル: `README.md`（超やさしい解説＆実行手順）、`buggy`実装、`fixed`実装、`test_repro`（`buggy`で実際に問題が再現してFAILし、`fixed`で全件PASSすることを手元コマンドで実測確認すること）。
確認質問せず自律完走し、PRを作成してください。
```

## F04 — Hands-on Lab (PE-0004: 外部HTTP待ちでDBコネクションを握り続けてプールが枯渇する障害の再現とIO前解放)
- 出力先: `labs/04_db_pool_exhaustion_io/`
```text
あなたは Production Engineering Dojo の「実際に壊して直すハンズオン再現ラボ」制作担当（タスク F04）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group F 規約を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当テーマ: 外部HTTP待ちでDBコネクションを握り続けてプールが枯渇する障害の再現とIO前解放（出典事例: PE-0004 / 言語: Python・標準ライブラリのみ・外部パッケージ禁止）。
出力先ディレクトリ: `labs/04_db_pool_exhaustion_io/` のみ（他ファイルは一切編集禁止）。
必須ファイル: `README.md`（超やさしい解説＆実行手順）、`buggy`実装、`fixed`実装、`test_repro`（`buggy`で実際に問題が再現してFAILし、`fixed`で全件PASSすることを手元コマンドで実測確認すること）。
確認質問せず自律完走し、PRを作成してください。
```

## F05 — Hands-on Lab (PE-0005: 副次ストレージ(S3相当)遅延でメインAPIまで全滅するカスケード障害の再現とサーキ)
- 出力先: `labs/05_circuit_breaker_cascade/`
```text
あなたは Production Engineering Dojo の「実際に壊して直すハンズオン再現ラボ」制作担当（タスク F05）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group F 規約を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当テーマ: 副次ストレージ(S3相当)遅延でメインAPIまで全滅するカスケード障害の再現とサーキットブレーカー（出典事例: PE-0005 / 言語: Python・標準ライブラリのみ・外部パッケージ禁止）。
出力先ディレクトリ: `labs/05_circuit_breaker_cascade/` のみ（他ファイルは一切編集禁止）。
必須ファイル: `README.md`（超やさしい解説＆実行手順）、`buggy`実装、`fixed`実装、`test_repro`（`buggy`で実際に問題が再現してFAILし、`fixed`で全件PASSすることを手元コマンドで実測確認すること）。
確認質問せず自律完走し、PRを作成してください。
```

## F06 — Hands-on Lab (PE-0006: SELECT→UPDATEの競合で同時リクエストが残枠1を突破・二重処理する再現とS)
- 出力先: `labs/06_concurrent_quota_cas/`
```text
あなたは Production Engineering Dojo の「実際に壊して直すハンズオン再現ラボ」制作担当（タスク F06）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group F 規約を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当テーマ: SELECT→UPDATEの競合で同時リクエストが残枠1を突破・二重処理する再現とSQLite原子的CAS修正（出典事例: PE-0006 / 言語: Python・標準ライブラリのみ・外部パッケージ禁止）。
出力先ディレクトリ: `labs/06_concurrent_quota_cas/` のみ（他ファイルは一切編集禁止）。
必須ファイル: `README.md`（超やさしい解説＆実行手順）、`buggy`実装、`fixed`実装、`test_repro`（`buggy`で実際に問題が再現してFAILし、`fixed`で全件PASSすることを手元コマンドで実測確認すること）。
確認質問せず自律完走し、PRを作成してください。
```

## F07 — Hands-on Lab (PE-0007: ユーザー入力の改行文字によるHTTPヘッダ注入(CRLF Injection)の再現)
- 出力先: `labs/07_webhook_crlf_injection/`
```text
あなたは Production Engineering Dojo の「実際に壊して直すハンズオン再現ラボ」制作担当（タスク F07）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group F 規約を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当テーマ: ユーザー入力の改行文字によるHTTPヘッダ注入(CRLF Injection)の再現とサニタイズ（出典事例: PE-0007 / 言語: Python・標準ライブラリのみ・外部パッケージ禁止）。
出力先ディレクトリ: `labs/07_webhook_crlf_injection/` のみ（他ファイルは一切編集禁止）。
必須ファイル: `README.md`（超やさしい解説＆実行手順）、`buggy`実装、`fixed`実装、`test_repro`（`buggy`で実際に問題が再現してFAILし、`fixed`で全件PASSすることを手元コマンドで実測確認すること）。
確認質問せず自律完走し、PRを作成してください。
```

## F08 — Hands-on Lab (PE-0041: 決済Webhookの二重配送・順不同到着による二重課金/状態巻き戻しの再現と冪等台帳)
- 出力先: `labs/08_webhook_idempotency_billing/`
```text
あなたは Production Engineering Dojo の「実際に壊して直すハンズオン再現ラボ」制作担当（タスク F08）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group F 規約を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当テーマ: 決済Webhookの二重配送・順不同到着による二重課金/状態巻き戻しの再現と冪等台帳修正（出典事例: PE-0041 / 言語: Python・標準ライブラリのみ・外部パッケージ禁止）。
出力先ディレクトリ: `labs/08_webhook_idempotency_billing/` のみ（他ファイルは一切編集禁止）。
必須ファイル: `README.md`（超やさしい解説＆実行手順）、`buggy`実装、`fixed`実装、`test_repro`（`buggy`で実際に問題が再現してFAILし、`fixed`で全件PASSすることを手元コマンドで実測確認すること）。
確認質問せず自律完走し、PRを作成してください。
```

## F09 — Hands-on Lab (PE-0052: AI APIの同時呼び出しで予算上限を突き抜けるレースの再現と送信前予約＋完了後精算)
- 出力先: `labs/09_ai_budget_race_finops/`
```text
あなたは Production Engineering Dojo の「実際に壊して直すハンズオン再現ラボ」制作担当（タスク F09）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group F 規約を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当テーマ: AI APIの同時呼び出しで予算上限を突き抜けるレースの再現と送信前予約＋完了後精算（出典事例: PE-0052 / 言語: Python・標準ライブラリのみ・外部パッケージ禁止）。
出力先ディレクトリ: `labs/09_ai_budget_race_finops/` のみ（他ファイルは一切編集禁止）。
必須ファイル: `README.md`（超やさしい解説＆実行手順）、`buggy`実装、`fixed`実装、`test_repro`（`buggy`で実際に問題が再現してFAILし、`fixed`で全件PASSすることを手元コマンドで実測確認すること）。
確認質問せず自律完走し、PRを作成してください。
```

## F10 — Hands-on Lab (PE-0167: リアルタイムAI音声の割り込みキャンセル漏れによる旧世代出力混線の再現と世代番号ガー)
- 出力先: `labs/10_realtime_interrupt_race/`
```text
あなたは Production Engineering Dojo の「実際に壊して直すハンズオン再現ラボ」制作担当（タスク F10）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group F 規約を熟読してください。
【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。
担当テーマ: リアルタイムAI音声の割り込みキャンセル漏れによる旧世代出力混線の再現と世代番号ガード（出典事例: PE-0167 / 言語: Python・標準ライブラリのみ・外部パッケージ禁止）。
出力先ディレクトリ: `labs/10_realtime_interrupt_race/` のみ（他ファイルは一切編集禁止）。
必須ファイル: `README.md`（超やさしい解説＆実行手順）、`buggy`実装、`fixed`実装、`test_repro`（`buggy`で実際に問題が再現してFAILし、`fixed`で全件PASSすることを手元コマンドで実測確認すること）。
確認質問せず自律完走し、PRを作成してください。
```

## G01 — Pilot Gold Labeling (PILOT-0001..PILOT-0050)
- 出力先: `data/pilot/shards/gold_01.jsonl`
```text
あなたは 300件パイロットデータセットの独立Gold審査担当（タスク G01）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group G 規約を熟読してください。
入力: `data/pilot/pilot_300.jsonl` のうち `PILOT-0001` 〜 `PILOT-0050` の50件を1件ずつ精読してください。
判定基準: 「他の商用SaaS開発者にも転用できる本番運用・セキュリティ・データ整合性・信頼性・課金の設計判断と一次証拠があるか」を厳密に評価し、`is_production_gold`（true/false）・`confidence`・`primary_domain`・`vibe_coder_risk`(1..5)・`educational_value`(1..5)・`reason`（日本語1〜2文）を付けてください。
出力: `data/pilot/shards/gold_01.jsonl` のみを新規作成してください（ちょうど50行のJSONL・他ファイルは一切編集禁止）。
完了前に必ず `python3 app/validate_shards.py data/pilot/shards/gold_01.jsonl` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## G02 — Pilot Gold Labeling (PILOT-0051..PILOT-0100)
- 出力先: `data/pilot/shards/gold_02.jsonl`
```text
あなたは 300件パイロットデータセットの独立Gold審査担当（タスク G02）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group G 規約を熟読してください。
入力: `data/pilot/pilot_300.jsonl` のうち `PILOT-0051` 〜 `PILOT-0100` の50件を1件ずつ精読してください。
判定基準: 「他の商用SaaS開発者にも転用できる本番運用・セキュリティ・データ整合性・信頼性・課金の設計判断と一次証拠があるか」を厳密に評価し、`is_production_gold`（true/false）・`confidence`・`primary_domain`・`vibe_coder_risk`(1..5)・`educational_value`(1..5)・`reason`（日本語1〜2文）を付けてください。
出力: `data/pilot/shards/gold_02.jsonl` のみを新規作成してください（ちょうど50行のJSONL・他ファイルは一切編集禁止）。
完了前に必ず `python3 app/validate_shards.py data/pilot/shards/gold_02.jsonl` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## G03 — Pilot Gold Labeling (PILOT-0101..PILOT-0150)
- 出力先: `data/pilot/shards/gold_03.jsonl`
```text
あなたは 300件パイロットデータセットの独立Gold審査担当（タスク G03）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group G 規約を熟読してください。
入力: `data/pilot/pilot_300.jsonl` のうち `PILOT-0101` 〜 `PILOT-0150` の50件を1件ずつ精読してください。
判定基準: 「他の商用SaaS開発者にも転用できる本番運用・セキュリティ・データ整合性・信頼性・課金の設計判断と一次証拠があるか」を厳密に評価し、`is_production_gold`（true/false）・`confidence`・`primary_domain`・`vibe_coder_risk`(1..5)・`educational_value`(1..5)・`reason`（日本語1〜2文）を付けてください。
出力: `data/pilot/shards/gold_03.jsonl` のみを新規作成してください（ちょうど50行のJSONL・他ファイルは一切編集禁止）。
完了前に必ず `python3 app/validate_shards.py data/pilot/shards/gold_03.jsonl` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## G04 — Pilot Gold Labeling (PILOT-0151..PILOT-0200)
- 出力先: `data/pilot/shards/gold_04.jsonl`
```text
あなたは 300件パイロットデータセットの独立Gold審査担当（タスク G04）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group G 規約を熟読してください。
入力: `data/pilot/pilot_300.jsonl` のうち `PILOT-0151` 〜 `PILOT-0200` の50件を1件ずつ精読してください。
判定基準: 「他の商用SaaS開発者にも転用できる本番運用・セキュリティ・データ整合性・信頼性・課金の設計判断と一次証拠があるか」を厳密に評価し、`is_production_gold`（true/false）・`confidence`・`primary_domain`・`vibe_coder_risk`(1..5)・`educational_value`(1..5)・`reason`（日本語1〜2文）を付けてください。
出力: `data/pilot/shards/gold_04.jsonl` のみを新規作成してください（ちょうど50行のJSONL・他ファイルは一切編集禁止）。
完了前に必ず `python3 app/validate_shards.py data/pilot/shards/gold_04.jsonl` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## G05 — Pilot Gold Labeling (PILOT-0201..PILOT-0250)
- 出力先: `data/pilot/shards/gold_05.jsonl`
```text
あなたは 300件パイロットデータセットの独立Gold審査担当（タスク G05）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group G 規約を熟読してください。
入力: `data/pilot/pilot_300.jsonl` のうち `PILOT-0201` 〜 `PILOT-0250` の50件を1件ずつ精読してください。
判定基準: 「他の商用SaaS開発者にも転用できる本番運用・セキュリティ・データ整合性・信頼性・課金の設計判断と一次証拠があるか」を厳密に評価し、`is_production_gold`（true/false）・`confidence`・`primary_domain`・`vibe_coder_risk`(1..5)・`educational_value`(1..5)・`reason`（日本語1〜2文）を付けてください。
出力: `data/pilot/shards/gold_05.jsonl` のみを新規作成してください（ちょうど50行のJSONL・他ファイルは一切編集禁止）。
完了前に必ず `python3 app/validate_shards.py data/pilot/shards/gold_05.jsonl` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```

## G06 — Pilot Gold Labeling (PILOT-0251..PILOT-0300)
- 出力先: `data/pilot/shards/gold_06.jsonl`
```text
あなたは 300件パイロットデータセットの独立Gold審査担当（タスク G06）です。
まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group G 規約を熟読してください。
入力: `data/pilot/pilot_300.jsonl` のうち `PILOT-0251` 〜 `PILOT-0300` の50件を1件ずつ精読してください。
判定基準: 「他の商用SaaS開発者にも転用できる本番運用・セキュリティ・データ整合性・信頼性・課金の設計判断と一次証拠があるか」を厳密に評価し、`is_production_gold`（true/false）・`confidence`・`primary_domain`・`vibe_coder_risk`(1..5)・`educational_value`(1..5)・`reason`（日本語1〜2文）を付けてください。
出力: `data/pilot/shards/gold_06.jsonl` のみを新規作成してください（ちょうど50行のJSONL・他ファイルは一切編集禁止）。
完了前に必ず `python3 app/validate_shards.py data/pilot/shards/gold_06.jsonl` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。
```
