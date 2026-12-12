import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB = json.loads((ROOT / "app" / "data" / "kb_data.json").read_text(encoding="utf-8"))
OUT_DIR = ROOT / "knowledge" / "parallel_v2"
OUT_DIR.mkdir(parents=True, exist_ok=True)

cases = KB["cases"]
questions = KB["questions"]

manifest = []

# Group A: 178 cases -> 36 batches of 5 (last batch has 3)
batch_size = 5
for idx in range(0, len(cases), batch_size):
    bnum = idx // batch_size + 1
    chunk = cases[idx : idx + batch_size]
    ids = [c["id"] for c in chunk]
    out_file = f"app/data/shards/cases_friendly/batch_{bnum:02d}.json"
    task_id = f"A{bnum:02d}"
    prompt = (
        f"あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク {task_id}）です。\n"
        f"まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読し、ルールとトーン（気さくなシニアエンジニア口調・たとえ話・安全なSVG図解）を厳守してください。\n"
        f"入力: `app/data/kb_data.json` の `cases` から対象ID {', '.join(ids)} の詳細を読み込んでください。\n"
        f"出力: `{out_file}` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `\"{task_id}\"`、`kind` は `\"cases_friendly\"` とします。\n"
        f"各事例について、一次証拠の事実に100%忠実でありつつ人間が直感的に「なるほど、これヤバい！」と腹落ちする解説と、壊れる瞬間が視覚的に分かる専用SVG図解を作成してください。\n"
        f"完了前に必ず `python3 app/validate_shards.py {out_file}` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。"
    )
    manifest.append(
        {
            "task_id": task_id,
            "group": "A_cases_friendly",
            "title": f"Cases friendly + SVG ({ids[0]}..{ids[-1]})",
            "target_ids": ids,
            "output_path": out_file,
            "prompt": prompt,
        }
    )

# Group B: 52 questions -> 13 batches of 4
q_batch = 4
for idx in range(0, len(questions), q_batch):
    bnum = idx // q_batch + 1
    chunk = questions[idx : idx + q_batch]
    ids = [q["id"] for q in chunk]
    out_file = f"app/data/shards/questions_friendly/batch_{bnum:02d}.json"
    task_id = f"B{bnum:02d}"
    prompt = (
        f"あなたは Production Engineering Dojo v2.0 の並列コンテンツ制作担当（タスク {task_id}）です。\n"
        f"まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読し、ルール・トーン・SVG規約を厳守してください。\n"
        f"入力: `app/data/kb_data.json` の `questions` から対象ID {', '.join(ids)} とその関連 `cases` を読み込んでください。\n"
        f"出力: `{out_file}` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `\"{task_id}\"`、`kind` は `\"questions_friendly\"` とします。\n"
        f"各問について段階的3ヒント・気さくな先輩口調の超わかりやすい解説・初見の落とし穴・一発で覚える合言葉・専用SVG図解を作成してください。\n"
        f"完了前に必ず `python3 app/validate_shards.py {out_file}` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。"
    )
    manifest.append(
        {
            "task_id": task_id,
            "group": "B_questions_friendly",
            "title": f"Questions friendly + hints + SVG ({ids[0]}..{ids[-1]})",
            "target_ids": ids,
            "output_path": out_file,
            "prompt": prompt,
        }
    )

# Group C-1: 20 Interactive Click-the-Bug PR Review Drills (4 batches x 5)
pr_themes = [
    ("C01", "PRR-01..PRR-05", "認証・認可・マルチテナント・RLS（PE-0001, PE-0002, PE-0031, PE-0155, PE-0161 等の実事例ベース）"),
    ("C02", "PRR-06..PRR-10", "DB並行処理・冪等性・マイグレーション・キャッシュ（PE-0003, PE-0006, PE-0009, PE-0023, PE-0091 等）"),
    ("C03", "PRR-11..PRR-15", "外部I/O・課金台帳・AI FinOps・SSRF/Webhook（PE-0004, PE-0007, PE-0041, PE-0052, PE-0032 等）"),
    ("C04", "PRR-16..PRR-20", "モバイルIAP・AIアプリAISVS・リアルタイム音声・Privacy（PE-0131, PE-0144, PE-0146, PE-0167, PE-0121 等）"),
]
for idx, (tid, id_range, theme) in enumerate(pr_themes, start=1):
    out_file = f"app/data/shards/pr_review/batch_{idx:02d}.json"
    prompt = (
        f"あなたは Production Engineering Dojo v2.0 のクリック式PRレビュー問題制作担当（タスク {tid}）です。\n"
        f"まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読し、Group C-1（`pr_review`）のスキーマとルールを厳守してください。\n"
        f"担当テーマ: {theme}（ID: {id_range} の5問）。`app/data/kb_data.json` から実事例を参照し、実務のPRにありそうな10〜18行のリアルなコードから「本番で壊れる1〜2行をクリックで当て、4択から本質的な指摘を選ぶ」問題を5問作成してください。\n"
        f"出力: `{out_file}` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `\"{tid}\"`、`kind` は `\"pr_review\"`。\n"
        f"完了前に必ず `python3 app/validate_shards.py {out_file}` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。"
    )
    manifest.append(
        {
            "task_id": tid,
            "group": "C1_pr_review",
            "title": f"Interactive PR Review ({id_range})",
            "target_ids": [id_range],
            "output_path": out_file,
            "prompt": prompt,
        }
    )

# Group C-2: 10 Production Incident Simulations (2 batches x 5)
inc_themes = [
    ("C05", "INC-01..INC-05", "S3遅延からのWeb全滅カスケード障害、ISRキャッシュ権限漏洩、同時購入による二重課金/残枠突破、Stripe Webhook重複・逆順障害、DBマイグレーションロック停止"),
    ("C06", "INC-06..INC-10", "AIストリーム課金暴走＆予算超過、Supabase RLSポリシー漏れによる他テナント露出、モバイルStoreKit2未完了課金消失、AI音声セッションの割り込み暴走＆ゾンビ課金、ロールバック後の旧版データ不整合"),
]
for idx, (tid, id_range, theme) in enumerate(inc_themes, start=1):
    out_file = f"app/data/shards/incidents/batch_{idx:02d}.json"
    prompt = (
        f"あなたは Production Engineering Dojo v2.0 の本番障害対応シミュレーション制作担当（タスク {tid}）です。\n"
        f"まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読し、Group C-2（`incidents`）のスキーマとルールを厳守してください。\n"
        f"担当シナリオ（5本・ID: {id_range}）: {theme}。\n"
        f"`app/data/kb_data.json` の関連PEを根拠に、各シナリオを「Step 1 初動切り分け → Step 2 応急処置 → Step 3 恒久対策」の3段階×3選択肢（score: 0/1/2）で構成してください。\n"
        f"出力: `{out_file}` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `\"{tid}\"`、`kind` は `\"incidents\"`。\n"
        f"完了前に必ず `python3 app/validate_shards.py {out_file}` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。"
    )
    manifest.append(
        {
            "task_id": tid,
            "group": "C2_incidents",
            "title": f"Incident Simulations ({id_range})",
            "target_ids": [id_range],
            "output_path": out_file,
            "prompt": prompt,
        }
    )

# Group D: 4 Ops & Remaining 10-20% Edge-Case Playbooks
ops_specs = [
    (
        "D01",
        "knowledge/ops/01_cloud_network_cdn_dns.md",
        "クラウドインフラ・ネットワーク・CDN・DNS/メール到達性 本番地雷プレイブック（S3誤公開、IAM最小権限、Cloudflare/Vercel CDNでの認証済みページ誤キャッシュ、TLS失効、SPF/DKIM/DMARC、サブドメイン乗っ取り）",
    ),
    (
        "D02",
        "knowledge/ops/02_abuse_fraud_ddos_store_ops.md",
        "不正利用・DDoS・決済詐欺・商用公開運用プレイブック（AI無料枠への使い捨てアカウント攻撃、Stripeカードテスティング攻撃、WAF/Turnstile、チャージバック、Apple/Googleストア審査リジェクト回避・外部AIプライバシー表記）",
    ),
    (
        "D03",
        "knowledge/ops/03_incident_runbook_slo_postmortems.md",
        "インシデント初動Runbook・SLO/Error Budget・Burn Rateアラート設計 ＋ 有名公開Postmortem（Cloudflare/GitHub/AWS/Stripe等、一次公式URLが確認できる実例のみ）から学ぶ運用原則",
    ),
    (
        "D04",
        "knowledge/ops/04_live_db_debugging_and_app_edge_cases.md",
        "本番現場診断（PostgreSQL pg_stat_activity/pg_locks/Autovacuum/接続枯渇、Node/Python OOM・イベントループ詰まり）＋ アプリ層の残り1〜2割補足（CSP/SameSite Cookie、RDB×ベクトルDBのDual Write整合、UTC/DST/JPY・USD通貨単位、Feature Flag/キルスイッチ）",
    ),
]
for tid, out_file, topic in ops_specs:
    prompt = (
        f"あなたは本番運用（SRE/Cloud Ops）プレイブック制作担当（タスク {tid}）です。\n"
        f"テーマ: {topic}\n"
        f"既存の `knowledge/bible/production_engineering_bible_v3.0.md` の末尾「OSSコード外に残る領域」を確認し、重複を避けつつ**個人〜少人数SaaS/AIアプリ開発者が実際に本番で踏む致命傷と具体的コマンド・設定例・公開前チェック項目**を、読みやすく噛み砕いた日本語でまとめてください。\n"
        f"不確かなURLや架空の障害日付は絶対に出さず、実在が確認できない外部事例は一般的な障害パターンとして明記してください。\n"
        f"出力: `{out_file}` のみを新規作成してください（他ファイルは一切編集禁止）。確認質問せず自律完走し、PRを作成してください。"
    )
    manifest.append(
        {
            "task_id": tid,
            "group": "D_ops_playbooks",
            "title": topic[:60],
            "target_ids": [tid],
            "output_path": out_file,
            "prompt": prompt,
        }
    )

# Group E: 2 Executable Weapons (Semgrep/ESLint/RLS Guardrails + Generic AI Review Skill)
e_specs = [
    (
        "E01",
        "standards_pack/ci_guardrails/",
        "実動CIガードレール集の構築：`knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md` の Layer 3 をベースに、`standards_pack/ci_guardrails/` 配下へ新規リポにそのままコピペできる実動ルール群を作成してください：\n"
        "1. `semgrep/production_ts.yml` & `semgrep/production_py.yml` ＋ 対応する `ruleid:` / `ok:` テストfixture\n"
        "2. `eslint/eslint.production.config.mjs`（`no-misused-promises` / `no-floating-promises` 等の必須ルール）\n"
        "3. `postgres/rls_test_template.sql`（他テナント・匿名ロールでのRLS検証SQLテンプレート）\n"
        "4. `github_actions/production-gate.yml`（PRマージゲート雛形）と `README.md`。\n"
        "手元で可能な構文検証（YAML/JS/Pythonパース等）を必ず通してから完了すること。`standards_pack/ci_guardrails/` 以外は一切編集禁止。",
    ),
    (
        "E02",
        "standards_pack/skills/production-readiness-audit/",
        "汎用AIコードレビューSkillの作成：`knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md` と `knowledge/bible/production_engineering_bible_v3.0.md` の知見を凝縮し、Devin / Codex / Claude 共通でどのプロジェクトからでも呼び出せる実戦スキルを `standards_pack/skills/production-readiness-audit/` に作成してください：\n"
        "1. `SKILL.md`（フロントマター name/description 付き。常時読む最小コア22原則＋変更ファイルに応じたLayer 2オンデマンド参照手順＋P0/P1出力フォーマット）\n"
        "2. `references/checklists_14_domains.md`（14領域チェックリストの高速参照版）\n"
        "3. `references/top_failure_patterns.md`（178事例・681 Advisoryから抽出した最頻出地雷パターン早見表）。\n"
        "`standards_pack/skills/production-readiness-audit/` 以外は一切編集禁止。",
    ),
]
for tid, out_dir, body in e_specs:
    prompt = (
        f"あなたは本番品質の自動化武器パック制作担当（タスク {tid}）です。\n{body}\n"
        f"確認質問せず自律完走し、PRを作成してください。"
    )
    manifest.append(
        {
            "task_id": tid,
            "group": "E_executable_weapons",
            "title": f"Executable pack ({out_dir})",
            "target_ids": [tid],
            "output_path": out_dir,
            "prompt": prompt,
        }
    )

(OUT_DIR / "tasks_manifest.json").write_text(
    json.dumps({"total_tasks": len(manifest), "tasks": manifest}, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

# Also render human/bot-friendly markdown dispatch list
lines = [
    f"# Dojo v2.0 並列ディスパッチ指示一覧（全 {len(manifest)} 並列・衝突率 0%）",
    "",
    "すべて1タスク＝1専用ファイル（または専用サブディレクトリ）のため、**全61タスクを一斉に並列投入してもマージコンフリクトしません**。",
    "JSON系タスク（Group A〜C：55本）は `python3 app/validate_shards.py <file>` による自動検算が組み込まれています。",
    "",
    "| Group | 件数 | 内容 | 出力先 |",
    "| :--- | ---: | :--- | :--- |",
    "| **Group A** (`A01`〜`A36`) | 36 | 全178事例のやさしい解説＋たとえ話＋3ステップ事故＋専用SVG図解 | `app/data/shards/cases_friendly/batch_01..36.json` |",
    "| **Group B** (`B01`〜`B13`) | 13 | 全52問の段階的3ヒント＋噛み砕き解説＋専用SVG図解 | `app/data/shards/questions_friendly/batch_01..13.json` |",
    "| **Group C1** (`C01`〜`C04`) | 4 | クリック式「危険行当て PR Diffレビュー」20問 | `app/data/shards/pr_review/batch_01..04.json` |",
    "| **Group C2** (`C05`〜`C06`) | 2 | 本番インシデント対応シミュレーション 10本 | `app/data/shards/incidents/batch_01..02.json` |",
    "| **Group D** (`D01`〜`D04`) | 4 | コード外の本番運用・インフラ・不正対策・現場診断プレイブック | `knowledge/ops/01..04.md` |",
    "| **Group E** (`E01`〜`E02`) | 2 | 実動Semgrep/ESLint/RLSガードレール集 ＋ 汎用AIレビューSkill | `standards_pack/` |",
    f"| **合計** | **{len(manifest)}** | **全件マージ後に `FINAL_MERGE_DOJO_V2.md` を1本実行** | — |",
    "",
]
for t in manifest:
    lines.append(f"## {t['task_id']} — {t['title']}")
    lines.append(f"- 出力先: `{t['output_path']}`")
    lines.append("```text")
    lines.append(t["prompt"])
    lines.append("```")
    lines.append("")

(OUT_DIR / "DISPATCH_PROMPTS.md").write_text("\n".join(lines), encoding="utf-8")

final_merge = """# Final Merge Task: Dojo v2.0 完全統合（全61シャードマージ後に1本だけ実行）

## 実行ルール（厳守）
- **前提**: Group A〜E（全61本、または完了済みの全シャード）が `main` ブランチにマージされた後に実行すること。
- 確認質問をせず、ビルド・フロントエンド実装・全ユニットテスト・構文チェック・HTTP疎通確認まで自律完走すること。
- 外部パッケージ（npm/pip/CDN）ゼロ、`file://` と `http://` の両方で完全オフライン動作を維持すること。

## 作業内容
1. **データビルダー拡張（`app/build_data.py`）**
   - `python3 app/validate_shards.py` の検証ロジックを通過した全シャードを自動読み込みし、`app/data/kb_data.json` と `app/data/kb_data.js` に統合する：
     - `cases_friendly`（178件）→ 各 `case` に `friendly` フィールドとして結合
     - `questions_friendly`（52件）→ 各 `question` に `friendly` フィールドとして結合
     - `pr_review`（20問）→ `pr_reviews` 配列として追加
     - `incidents`（10本）→ `incidents` 配列として追加
     - `knowledge/ops/01..04.md` → `ops_playbooks` 配列として追加
2. **Dojo v2.0 UI アップグレード（`app/index.html`, `app/styles.css`, `app/app.js`）**
   - **ヘッダーに「やさしい / 技術仕様」切替トグルを追加**（デフォルトは **やさしい**、`localStorage` 保存）。
     - やさしいモードでは、178事例詳細と52問演習の上部に「1行超訳・たとえ話・Vibe Coderの思い込み・3ステップ事故・専用SVG図解・先輩の確認フレーズ」を美しく表示し、下部に技術仕様（原文Diff・一次出典）を展開表示。
     - 52問演習では段階的ヒント（1→2→3）を1つずつ開けるボタンを追加。
   - **Anki式 SRS（SM-2 間隔反復）復習キュー**をコードレビュー道場へ搭載（`1`習得 / `2`要復習 / `3`見落とし に応じて次回出題日を自動計算し、「今日の復習」バッジ・連続学習ストリークを表示）。
   - **新タブ「PRレビュー道場（クリック式20問）」**：コードの各行をクリックして危険行を選択＋4択で原因指摘→採点＆修正コード表示（`localStorage` に成績保存）。
   - **新タブ「障害対応 ＆ 本番運用」**：10本の3段階インシデント対応シミュレーション（スコア・振り返り付き）＋ `knowledge/ops/01..04.md` の4本の運用プレイブック閲覧。
   - **標準ガイドタブ内に「スタック別 処方箋ビルダー」を追加**：自分が作る構成（Next.js / Python-Django / Supabase RLS / Stripe課金 / AI-LLM FinOps / iOS RevenueCat / LiveKit音声 など）を複数チェックすると、該当する Layer 1＋Layer 2＋Layer 3 を組み合わせた **専用 `AGENTS.md` ＆ チェックリスト Markdown** を1クリック生成・コピー・ダウンロード可能にする。
   - SVG挿入時は必ず安全検証（禁止タグ無し）を通した上で描画し、XSSを完全に防ぐこと。
3. **テスト拡張 ＆ 動作確認**
   - `app/test_build_data.py` を拡張し、全シャード統合（178事例のfriendly結合・52問のfriendly結合・20 PRレビュー・10インシデント・4 Opsプレイブック）を機械検証して PASS させること。
   - `python3 app/validate_shards.py`、`python3 -m unittest app/test_build_data.py -v`、`python3 -m unittest discover -s tests -v`、`node --check app/app.js` がすべて PASS すること。
   - ローカルHTTPサーバーで200応答を確認し、完了サマリーを報告してPRを作成すること。
"""
(OUT_DIR / "FINAL_MERGE_DOJO_V2.md").write_text(final_merge, encoding="utf-8")
print(f"Generated {len(manifest)} parallel tasks in {OUT_DIR}")
