import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB = json.loads((ROOT / "app" / "data" / "kb_data.json").read_text(encoding="utf-8"))
OUT_DIR = ROOT / "knowledge" / "parallel_v2"
OUT_DIR.mkdir(parents=True, exist_ok=True)

cases = KB["cases"]
questions = KB["questions"]

manifest = []

OVERPROTECTIVE_NOTE = (
    "【超・過保護解説の厳守】論文調・仕様書調は禁止。面倒見の良いシニアの先輩がホワイトボードで図を書きながら手取り足取り教える口調で書くこと。"
    "専門用語は本文で必ず「（＝〇〇のこと）」と噛み砕き、`glossary`にもミニ解説を入れること。"
)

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
        f"まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。\n"
        f"{OVERPROTECTIVE_NOTE}\n"
        f"入力: `app/data/kb_data.json` の `cases` から対象ID {', '.join(ids)} の詳細を読み込んでください。\n"
        f"出力: `{out_file}` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `\"{task_id}\"`、`kind` は `\"cases_friendly\"` とします。\n"
        f"各事例について、`background_for_beginners`（そもそも何の機能の話か）・`analogy`（日常の超わかりやすい例え話）・`crash_story_3steps`・`fix_in_plain_japanese`・`glossary`（最低2語）・左ダメ/右安全が直感で分かる専用 `svg_diagram` を一次出典の事実に100%忠実に作成してください。\n"
        f"完了前に必ず `python3 app/validate_shards.py {out_file}` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。"
    )
    manifest.append(
        {
            "task_id": task_id,
            "group": "A_cases_friendly",
            "title": f"Cases overprotective friendly + SVG ({ids[0]}..{ids[-1]})",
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
        f"まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読してください。\n"
        f"{OVERPROTECTIVE_NOTE}\n"
        f"入力: `app/data/kb_data.json` の `questions` から対象ID {', '.join(ids)} とその関連 `cases` を読み込んでください。\n"
        f"出力: `{out_file}` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `\"{task_id}\"`、`kind` は `\"questions_friendly\"` とします。\n"
        f"各問について段階的3ヒント・過保護な先輩口調の解説・初見の落とし穴・合言葉・`glossary`（最低1語）・専用 `svg_diagram` を作成してください。\n"
        f"完了前に必ず `python3 app/validate_shards.py {out_file}` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。"
    )
    manifest.append(
        {
            "task_id": task_id,
            "group": "B_questions_friendly",
            "title": f"Questions overprotective hints + SVG ({ids[0]}..{ids[-1]})",
            "target_ids": ids,
            "output_path": out_file,
            "prompt": prompt,
        }
    )

# Group C-1: 20 Click-the-Bug PR Review Drills (4 batches x 5)
pr_themes = [
    ("C01", "PRR-01..PRR-05", "認証・認可・マルチテナント・RLS（PE-0001, PE-0002, PE-0031, PE-0155, PE-0161 等の実事例ベース）"),
    ("C02", "PRR-06..PRR-10", "DB並行処理・冪等性・マイグレーション・キャッシュ（PE-0003, PE-0006, PE-0009, PE-0023, PE-0091 等）"),
    ("C03", "PRR-11..PRR-15", "外部I/O・課金台帳・AI FinOps・SSRF/Webhook（PE-0004, PE-0007, PE-0041, PE-0052, PE-0032 等）"),
    ("C04", "PRR-16..PRR-20", "モバイルIAP・AIアプリAISVS・リアルタイム音声・Privacy（PE-0131, PE-0144, PE-0146, PE-0167, PE-0121 等）"),
]
for idx, (tid, id_range, theme) in enumerate(pr_themes, start=1):
    out_file = f"app/data/shards/pr_review/batch_{idx:02d}.json"
    prompt = (
        f"あなたは Production Engineering Dojo v2.0 のクリック式PRレビュー（バグ行当てゲーム）制作担当（タスク {tid}）です。\n"
        f"まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読し、Group C-1（`pr_review`）のスキーマとルールを厳守してください。\n"
        f"{OVERPROTECTIVE_NOTE}\n"
        f"担当テーマ: {theme}（ID: {id_range} の5問）。`app/data/kb_data.json` から実事例を参照し、実務のPRにありそうな10〜18行のリアルなコードから「本番で壊れる1〜2行をクリックで当て、4択から本質的な指摘を選ぶ」問題を5問作成してください。\n"
        f"出力: `{out_file}` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `\"{tid}\"`、`kind` は `\"pr_review\"`。\n"
        f"完了前に必ず `python3 app/validate_shards.py {out_file}` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。"
    )
    manifest.append(
        {
            "task_id": tid,
            "group": "C1_pr_review",
            "title": f"Interactive Click-the-Bug PR Review ({id_range})",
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
        f"あなたは Production Engineering Dojo v2.0 の深夜障害対応シミュレーションRPG制作担当（タスク {tid}）です。\n"
        f"まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` を熟読し、Group C-2（`incidents`）のスキーマとルールを厳守してください。\n"
        f"{OVERPROTECTIVE_NOTE}\n"
        f"担当シナリオ（5本・ID: {id_range}）: {theme}。\n"
        f"`app/data/kb_data.json` の関連PEを根拠に、各シナリオを「Step 1 初動切り分け → Step 2 応急処置 → Step 3 恒久対策」の3段階×3選択肢（score: 0/1/2）で構成してください。\n"
        f"出力: `{out_file}` のみを新規作成してください（他ファイルは一切編集禁止）。`batch_id` は `\"{tid}\"`、`kind` は `\"incidents\"`。\n"
        f"完了前に必ず `python3 app/validate_shards.py {out_file}` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。"
    )
    manifest.append(
        {
            "task_id": tid,
            "group": "C2_incidents",
            "title": f"Incident Simulation RPG ({id_range})",
            "target_ids": [id_range],
            "output_path": out_file,
            "prompt": prompt,
        }
    )

# Group D: 4 Ops & Remaining Edge-Case Playbooks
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
        "インシデント初動Runbook・SLO/Error Budget・Burn Rateアラート設計 ＋ 有名公開Postmortemの一般的教訓（不確かなURL・日付は出さないこと）",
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
        f"{OVERPROTECTIVE_NOTE}\n"
        f"既存の `knowledge/bible/production_engineering_bible_v3.0.md` の末尾「OSSコード外に残る領域」を確認し、個人〜少人数SaaS/AIアプリ開発者が本番で踏む致命傷・具体的コマンド・設定例・公開前チェック項目を過保護にわかりやすくまとめてください。\n"
        f"不確かなURLや架空の障害日付は絶対に出さないこと。\n"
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

# Group E: 2 Executable Weapons
e_specs = [
    (
        "E01",
        "standards_pack/ci_guardrails/",
        "実動CIガードレール集の構築：`knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md` の Layer 3 をベースに、`standards_pack/ci_guardrails/` 配下へ新規リポにそのままコピペできる実動ルール群を作成してください：\n"
        "1. `semgrep/production_ts.yml` & `semgrep/production_py.yml` ＋ 対応する `ruleid:` / `ok:` テストfixture\n"
        "2. `eslint/eslint.production.config.mjs`（`no-misused-promises` / `no-floating-promises` 等の必須ルール）\n"
        "3. `postgres/rls_test_template.sql`（他テナント・匿名ロールでのRLS検証SQLテンプレート）\n"
        "4. `github_actions/production-gate.yml`（PRマージゲート雛形）と超やさしい導入 `README.md`。\n"
        "手元で可能な構文検証を必ず通してから完了すること。`standards_pack/ci_guardrails/` 以外は一切編集禁止。",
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

# Group F: 10 Hands-on "Break & Fix" Reproduction Labs
lab_specs = [
    ("F01", "labs/01_await_auth_bypass", "PE-0001", "Node.js", "await忘れによるPromise truthy認証バイパス＋チーム認可漏れの再現と修正"),
    ("F02", "labs/02_truthiness_oidc_false", "PE-0002", "Python", "OIDC email_verified 文字列 'false' が truthy になる認証バイパスの再現と厳格型検証"),
    ("F03", "labs/03_stale_cache_permission_leak", "PE-0003", "Python", "権限変更時のキャッシュ無効化漏れ（ISR/メモリキャッシュ）による非公開データ露出の再現と修正"),
    ("F04", "labs/04_db_pool_exhaustion_io", "PE-0004", "Python", "外部HTTP待ちでDBコネクションを握り続けてプールが枯渇する障害の再現とIO前解放"),
    ("F05", "labs/05_circuit_breaker_cascade", "PE-0005", "Python", "副次ストレージ(S3相当)遅延でメインAPIまで全滅するカスケード障害の再現とサーキットブレーカー"),
    ("F06", "labs/06_concurrent_quota_cas", "PE-0006", "Python", "SELECT→UPDATEの競合で同時リクエストが残枠1を突破・二重処理する再現とSQLite原子的CAS修正"),
    ("F07", "labs/07_webhook_crlf_injection", "PE-0007", "Python", "ユーザー入力の改行文字によるHTTPヘッダ注入(CRLF Injection)の再現とサニタイズ"),
    ("F08", "labs/08_webhook_idempotency_billing", "PE-0041", "Python", "決済Webhookの二重配送・順不同到着による二重課金/状態巻き戻しの再現と冪等台帳修正"),
    ("F09", "labs/09_ai_budget_race_finops", "PE-0052", "Python", "AI APIの同時呼び出しで予算上限を突き抜けるレースの再現と送信前予約＋完了後精算"),
    ("F10", "labs/10_realtime_interrupt_race", "PE-0167", "Python", "リアルタイムAI音声の割り込みキャンセル漏れによる旧世代出力混線の再現と世代番号ガード"),
]
for tid, out_dir, pe, lang, topic in lab_specs:
    prompt = (
        f"あなたは Production Engineering Dojo の「実際に壊して直すハンズオン再現ラボ」制作担当（タスク {tid}）です。\n"
        f"まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group F 規約を熟読してください。\n"
        f"{OVERPROTECTIVE_NOTE}\n"
        f"担当テーマ: {topic}（出典事例: {pe} / 言語: {lang}・標準ライブラリのみ・外部パッケージ禁止）。\n"
        f"出力先ディレクトリ: `{out_dir}/` のみ（他ファイルは一切編集禁止）。\n"
        f"必須ファイル: `README.md`（超やさしい解説＆実行手順）、`buggy`実装、`fixed`実装、`test_repro`（`buggy`で実際に問題が再現してFAILし、`fixed`で全件PASSすることを手元コマンドで実測確認すること）。\n"
        f"確認質問せず自律完走し、PRを作成してください。"
    )
    manifest.append(
        {
            "task_id": tid,
            "group": "F_hands_on_labs",
            "title": f"Hands-on Lab ({pe}: {topic[:42]})",
            "target_ids": [pe],
            "output_path": out_dir + "/",
            "prompt": prompt,
        }
    )

# Group G: 300-item Pilot Independent Gold Labeling (6 batches x 50)
for bnum in range(1, 7):
    start_i = (bnum - 1) * 50 + 1
    end_i = bnum * 50
    tid = f"G{bnum:02d}"
    out_file = f"data/pilot/shards/gold_{bnum:02d}.jsonl"
    prompt = (
        f"あなたは 300件パイロットデータセットの独立Gold審査担当（タスク {tid}）です。\n"
        f"まず `knowledge/parallel_v2/SCHEMA_AND_RULES.md` の Group G 規約を熟読してください。\n"
        f"入力: `data/pilot/pilot_300.jsonl` のうち `PILOT-{start_i:04d}` 〜 `PILOT-{end_i:04d}` の50件を1件ずつ精読してください。\n"
        f"判定基準: 「他の商用SaaS開発者にも転用できる本番運用・セキュリティ・データ整合性・信頼性・課金の設計判断と一次証拠があるか」を厳密に評価し、`is_production_gold`（true/false）・`confidence`・`primary_domain`・`vibe_coder_risk`(1..5)・`educational_value`(1..5)・`reason`（日本語1〜2文）を付けてください。\n"
        f"出力: `{out_file}` のみを新規作成してください（ちょうど50行のJSONL・他ファイルは一切編集禁止）。\n"
        f"完了前に必ず `python3 app/validate_shards.py {out_file}` を実行してエラー0件を確認してください。確認質問せず自律完走し、PRを作成してください。"
    )
    manifest.append(
        {
            "task_id": tid,
            "group": "G_pilot_gold_labels",
            "title": f"Pilot Gold Labeling (PILOT-{start_i:04d}..PILOT-{end_i:04d})",
            "target_ids": [f"PILOT-{start_i:04d}..PILOT-{end_i:04d}"],
            "output_path": out_file,
            "prompt": prompt,
        }
    )

(OUT_DIR / "tasks_manifest.json").write_text(
    json.dumps({"total_tasks": len(manifest), "tasks": manifest}, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

lines = [
    f"# Dojo v2.0 並列ディスパッチ指示一覧（全 {len(manifest)} 並列・衝突率 0%）",
    "",
    "すべて1タスク＝1専用ファイル（または専用サブディレクトリ）のため、**全77タスクを一斉並列投入してもマージコンフリクトしません**。",
    "PR作成時に GitHub Actions（`.github/workflows/validate-shards.yml`）が自動でスキーマ・SVG安全・他ファイル無編集を検証します。",
    "",
    "### おすすめの2段ロケット発射",
    "1. **第1波（テスト3本）**: まず `A01`, `B01`, `C01` の3本だけ走らせ、過保護トーンとSVGの見た目を1回目視確認。",
    "2. **第2波（全弾発射）**: 品質に納得したら残り74本を一斉並列投入！",
    "",
    "| Group | 件数 | 内容 | 出力先 |",
    "| :--- | ---: | :--- | :--- |",
    "| **Group A** (`A01`〜`A36`) | 36 | 全178事例の超・過保護解説＋前提＋ミニ用語集＋専用SVG図解 | `app/data/shards/cases_friendly/batch_01..36.json` |",
    "| **Group B** (`B01`〜`B13`) | 13 | 全52問の段階的3ヒント＋過保護解説＋ミニ用語集＋専用SVG図解 | `app/data/shards/questions_friendly/batch_01..13.json` |",
    "| **Group C1** (`C01`〜`C04`) | 4 | クリック式「バグ行当て」PRレビュー間違い探し 20問 | `app/data/shards/pr_review/batch_01..04.json` |",
    "| **Group C2** (`C05`〜`C06`) | 2 | 深夜2時の障害対応シミュレーションRPG 10本 | `app/data/shards/incidents/batch_01..02.json` |",
    "| **Group D** (`D01`〜`D04`) | 4 | コード外の本番運用・インフラ・不正対策・現場診断プレイブック | `knowledge/ops/01..04.md` |",
    "| **Group E** (`E01`〜`E02`) | 2 | 実動Semgrep/ESLint/RLSガードレール集 ＋ 汎用AIレビューSkill | `standards_pack/` |",
    "| **Group F** (`F01`〜`F10`) | 10 | 実際に壊して直すハンズオン再現ラボ（外部依存ゼロ） | `labs/01_...` 〜 `labs/10_...` |",
    "| **Group G** (`G01`〜`G06`) | 6 | 300件パイロット全件の独立Gold正解ラベリング | `data/pilot/shards/gold_01..06.jsonl` |",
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

final_merge = """# Final Merge Task: Dojo v2.0 完全統合（全77シャードマージ後に1本だけ実行）

## 実行ルール（厳守）
- **前提**: Group A〜G（全77本、または完了済みの全シャード）が `main` ブランチにマージされた後に実行すること。
- 確認質問をせず、ビルド・フロントエンド実装・全ユニットテスト・構文チェック・HTTP疎通確認まで自律完走すること。
- 外部パッケージ（npm/pip/CDN）ゼロ、`file://` と `http://` の両方で完全オフライン動作を維持すること。

## 作業内容
1. **データビルダー拡張（`app/build_data.py`）**
   - `python3 app/validate_shards.py` の検証を通過した全シャードを自動読み込みし、`app/data/kb_data.json` と `app/data/kb_data.js` に統合する：
     - `cases_friendly`（178件）→ 各 `case` に `friendly`（前提・例え話・3ステップ事故・ミニ用語集・SVG図解）として結合
     - `questions_friendly`（52件）→ 各 `question` に `friendly`（段階的3ヒント・過保護解説・ミニ用語集・SVG図解）として結合
     - `pr_review`（20問）→ `pr_reviews` 配列として追加
     - `incidents`（10本）→ `incidents` 配列として追加
     - `knowledge/ops/01..04.md` → `ops_playbooks` 配列として追加
     - `labs/01..10/README.md` → `labs` 配列として追加
2. **Dojo v2.0 UI アップグレード（`app/index.html`, `app/styles.css`, `app/app.js`）**
   - **ヘッダーに「やさしい解説 / 技術仕様」切替トグルを追加**（デフォルトは **やさしい解説**、`localStorage` 保存）。
     - やさしいモードでは、178事例詳細と52問演習の上部に「1行超訳・そもそも何の話？（前提）・日常のたとえ話・Vibe Coderの思い込み・3ステップ事故・専用SVG図解・ミニ用語集・先輩の確認フレーズ」を見やすく表示し、下部に技術仕様（原文Diff・一次出典）を配置。
     - 52問演習では **段階的ヒント（ヒント1 → ヒント2 → ヒント3）** を1つずつ開けるボタンを追加。
   - **Anki式 SRS（SM-2 間隔反復）復習キュー**をコードレビュー道場へ搭載（次回出題日・今日の復習バッジ・連続学習ストリーク表示）。
   - **新タブ「間違い探しPR道場（20問）」**：コードの行をクリックして危険行を選択＋4択で原因指摘→即時採点＆修正コード表示。
   - **新タブ「障害対応RPG ＆ 本番運用」**：10本の3段階インシデント対応シミュレーション＋4本の運用プレイブック＋10本のハンズオン再現ラボ一覧。
   - **標準ガイドタブ内に「スタック別 処方箋ビルダー」を追加**：作るアプリの構成をチェックすると専用 `AGENTS.md`＋チェックリストMarkdownを1クリック生成・コピー。
   - SVG挿入時は必ず安全検証を通した上で描画し、XSSを完全に防ぐこと。
3. **テスト拡張 ＆ 動作確認**
   - `app/test_build_data.py` を拡張して全シャード統合を機械検証し、既存 `tests/`・`validate_shards.py`・`node --check app/app.js` すべて PASS を確認してPRを作成すること。
"""
(OUT_DIR / "FINAL_MERGE_DOJO_V2.md").write_text(final_merge, encoding="utf-8")
print(f"Generated {len(manifest)} parallel tasks in {OUT_DIR}")
