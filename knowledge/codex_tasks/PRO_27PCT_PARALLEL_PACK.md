# Pro 27%枠（残り5時間）並列投入用・深掘りタスクパック

API残高（Jev $5 / OpenAI $200）を一切使わず、**サブスク枠（Codex Pro 等）で最大5セッション並列稼働させて一気に知識を結晶化するための実行指示書**です。
全データ（ローカルclone＋SQLite `data/lab.sqlite`＋候補JSON `data/candidates/`）はすでに準備済みのため、各セッションに以下のプロンプトをそのまま投げるだけで独立して並列稼働できます。

共通作業ディレクトリ：
`/Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab`

---

## Session 1：Zulip Security Advisories 55件の完全分類＆重要10件の修正Diff解剖
**狙い**：55件の公式Security Advisoryから「実SaaSの認可・ファイル・SSO・XSS事故の全体地図」を完成させる。

```text
作業ディレクトリ: /Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab

data/candidates/zulip_advisories.json にある Zulip の Security Advisory 全55件を読み込み、以下を作成してください。
出力先: knowledge/records/zulip_advisories_55_analysis.md

1. 55件すべてを「根本原因パターン（例：認可漏れ/IDOR、権限残存、ファイル境界、SSO/OIDC、SSRF/Proxy迂回、XSS/注入、その他）」に分類した集計表と、Vibe Coderが最も踏みやすいトップ5パターンの解説。
2. 深刻度 High / Critical および学習価値が特に高い10件について、説明文と（可能なら data/repos/zulip の git log から特定できる）修正コミット/ファイルパスを紐づけ、以下の定型で PE-0011〜PE-0020 としてまとめること：
   - 出典（GHSA ID / URL / 確認できたコミットまたはファイル）
   - 発生した脆弱性と攻撃シナリオ
   - なぜ素朴な実装だと起きるか
   - 修正の設計原則と検証テスト方法
   - コードから確認できない点は必ず「未確認」と明記し、推測で補わないこと。
```

---

## Session 2：Healthchecks の高トラフィック・信頼性・DB運用 10事例の深層解剖
**狙い**：1日1.7億リクエストを少人数で捌く Django+PostgreSQL の実戦知恵を吸い上げる。

```text
作業ディレクトリ: /Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab

data/candidates/healthchecks_top_commits.json および data/repos/healthchecks を分析し、以下を作成してください。
出力先: knowledge/records/healthchecks_deep_10.md

1. 既存レコード（a463daa77, b5d4f2aa7, ff4fba48c, sendalerts.py）と重複しない重要コミットを10件選定する（例：fd0c428e2, 6158f9c53, 28af3720f, 0b685e8b5, 438c94efb, e2e289da2, 39aeaa278, 080e44f7b, CVE-2023-0440関連などに加え、Ping受信エンドポイントやDBインデックス・マイグレーション最適化コミットも git log から探索）。
2. 各コミットについて `git show` で実Diffとテスト変更を確認し、PE-0021〜PE-0030 としてまとめること：
   - コミットSHA・日付・対象ファイル
   - 解決しようとした本番問題
   - Before/Afterの核心Diff（最小抜粋）
   - この設計のトレードオフと普遍原則
   - 再発防止テストの書き方
3. 末尾に「Healthchecks が Celery/Redis なしで1日1.7億リクエストを捌くために採用しているアーキテクチャ上の簡素化原則（5項目）」を実ファイル根拠付きでまとめること。
```

---

## Session 3：Papermark の現代的 Next.js / Prisma / Stripe / Trigger.dev 本番設計 10事例
**狙い**：自分が今後作る可能性が高い TypeScript/Next.js SaaS のリアルな地雷と防御パターンを網羅する。

```text
作業ディレクトリ: /Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab

data/candidates/papermark_top_prs.json、data/lab.sqlite（pull_requests テーブルの reviews_json）、および data/repos/papermark を分析し、以下を作成してください。
出力先: knowledge/records/papermark_deep_10.md

1. PR #2096, #2127 を除く重要PRを10件選定する（特に #2032, #1829, #1900, #1699, #2073, #1865, #2159, #2138, #1886 等から、認可・レート制限・URL/SSRF検証・Stripe課金・外部連携・キャッシュ・並行処理に関わるものを優先）。
2. マージコミットは `git show --first-parent -p <sha>` で実Diffを確認し、SQLiteに保存済みのレビューコメント（CodeRabbit・人間・GitHub Code Scanning）も必ず参照して、PE-0031〜PE-0040 としてまとめること。
3. 末尾に「Next.js + Prisma + Vercel + Trigger.dev 構成で特に踏みやすい8つの本番地雷チェックリスト」を Papermark の実ファイル根拠付きでまとめること。
```

---

## Session 4：Zulip の「シニアコードレビュー基準」と「Semgrep / テストによる機械強制」解剖
**狙い**：「どうレビューすればAI生成コードの本番品質を見抜けるか」の判断軸をZulipの実レビューから抽出する。

```text
作業ディレクトリ: /Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab

data/repos/zulip と data/lab.sqlite（zulip の pull_requests.reviews_json）を調査し、以下を作成してください。
出力先: knowledge/bible/zulip_review_and_guardrails.md

1. data/repos/zulip の `tools/semgrep-py.yml` やリンター設定、および `docs/contributing/code-reviewing.md`（存在する場合）を読み、Zulipが「人間の注意力に頼らずCI/Semgrepで機械的に禁止している危険パターン」を一覧化すること。
2. data/lab.sqlite の zulip PR から review_comments_count が多いPR上位20件を調べ、シニア開発者が実際に差し戻した・指摘した「本番品質・設計・テスト・マイグレーション・性能」の指摘パターンを10個抽出すること（PR番号・レビュアー名・引用付き）。
3. 最後に、これらを「AIコーディングエージェント（Devin/Codex/Claude Code）に課すべき最小20項目のコードレビュー基準（AGENTS_PRODUCTION_CORE.md 草案）」へ変換して `knowledge/standards/AGENTS_PRODUCTION_CORE_draft.md` にも書き出すこと。
```

---

## Session 5：Stage 1 精度改善 ＋ 後日すぐ叩ける Jev / OpenAI Decisions API 評価ハーネス設計
**狙い**：リセット後に Jev ($5) と OpenAI Decisions API ($200) を使うPhase 2〜3の準備をゼロ課金で終わらせる。

```text
作業ディレクトリ: /Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab

既存の src/stage1_filter.py、config/rubric.json、data/lab.sqlite を確認し、以下を実装してください。
1. Stage 1 の誤検知改善：Zulipの `Upgrade Python requirements` 等の依存更新PRが高スコアにならないよう、config/rubric.json と src/stage1_filter.py を改善して再実行し、Before/AfterのFast-Track件数と上位20件の品質変化を確認する。
2. 300件パイロット評価データセット抽出スクリプト `src/build_pilot_dataset.py` を作成・実行する：
   - 3リポ合計300件（Gold既知当たり＋Fast-Track上位＋境界ケース＋ランダム）を `data/pilot/pilot_300.jsonl` へ出力。
   - 各レコードに Stage 2用（軽量入力：タイトル/本文/ファイル一覧）と Stage 3用（詳細入力：Diff要約＋Reviewコメント）を含め、トークン概算も集計すること。
3. 実APIを叩く前のドライラン対応ラッパー雛形 `src/clients/base.py` と評価集計スクリプト `src/eval_pilot_metrics.py`（Recall / Precision / モデル間不一致リスト / 1件あたりコスト算出）を実装し、ダミー出力で動作確認（ユニットテスト含む）まで完了させること。
```
