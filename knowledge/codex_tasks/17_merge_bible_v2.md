# Codex Task 17（最終統合・Task 12〜16 完了後に1本だけ実行）: Production Engineering Bible v2.0（全12 OSS・130事例・25/25すべて複数OSS裏付け）

## 実行ルール（厳守）
- **前提**: Task 12〜16 の出力ファイルが揃った後に実行すること（万一一部未完了でも実在ファイルのみで統合し、未完了分は明記すること）。
- 確認質問をせず、最後まで自律的に実行・出力・セルフチェックを完了させること。
- 作業ルート: `/Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab`
- 出力言語は日本語。

## 読み込むファイル
- v1.0 統合資産（Wave 1 + Wave 2：7 OSS・80事例）:
  - `knowledge/bible/production_engineering_bible_v1.0.md`
  - `knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v1.0.md`
  - `knowledge/drills/review_drill_v1.0_30q.md`
- Wave 3 資産（Task 12〜16 の成果物：5 OSS・50事例）:
  - `knowledge/records/ghost_mature_saas_10.md`
  - `knowledge/records/discourse_security_cache_10.md`
  - `knowledge/records/langfuse_finops_observability_10.md`
  - `knowledge/records/argocd_rollback_supplychain_10.md`
  - `knowledge/records/plausible_privacy_clickhouse_10.md`
- Advisory 検算用JSON: `data/candidates/wave3_*_advisories.json`

## 出力先（3ファイル）
1. `knowledge/bible/production_engineering_bible_v2.0.md`
2. `knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v2.0.md`
3. `knowledge/drills/review_drill_v2.0_40q.md`

## 作業内容
1. **Production Engineering Bible v2.0 (`knowledge/bible/production_engineering_bible_v2.0.md`)**
   - 全12 OSS（Zulip / Healthchecks / Papermark / Lago / LiteLLM / CloudNativePG / Postiz / Ghost / Discourse / Langfuse / Argo CD / Plausible）の **全130事例（`PE-0001` 〜 `PE-0130`）** を統合する。
   - **25領域すべてのカバレッジ比較表（v0.2 → v1.0 → v2.0）** を作成し、**25領域のうち何領域が複数OSS裏付けに到達したか** を厳密集計する。
   - 全12 OSSの公式Security Advisory（v1.0の125件＋Wave 3全件＝400件超）の **「守る境界」別・横断統計表** を作成し、重複のないGHSA ID総数をPython等で検算する。
   - 12 OSS横断で見えた **普遍原則（15項目以内）** と、**130事例の出典台帳**（`PE-0001`〜`PE-0130`、アンカーリンク `#pe-0001`〜`#pe-0130` 付き）を完成させる。

2. **3層本番開発標準ガイド v2.0 (`knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v2.0.md`)**
   - v1.0 をベースに Wave 3 の知見（Privacy-by-Design・日次ソルト/匿名化/保持期限削除、大規模Caching/単一フライト/失効、アプリ配備Rollback＋Sync保護、2本目のFinOps・ClickHouse大量取込）を統合する。
   - **Layer 1（常時ロード用コア規則）**: 肥大化させず **厳密に25〜28項目以内** に収める。
   - **Layer 2（領域別チェックリスト）**: 9領域に **「Privacy・データ保持・削除」** を加えた **10領域×各6項目** に整える。
   - **Layer 3（CIで強制するゲート）**: Semgrep / ESLint・TS strict / CodeQL / 必須回帰テスト / 署名・SBOM・Action SHAピン留め / マイグレーション互換チェック を実戦仕様で完成させる。

3. **実戦コードレビュー演習 40問 (`knowledge/drills/review_drill_v2.0_40q.md`)**
   - v1.0の30問（Q01〜Q30）に加え、Wave 3（`PE-0081`〜`PE-0130`）から最も学びが深い **10問（Q31〜Q40）** を追加する（内訳：Ghost 2問、Discourse 2問、Langfuse 2問、Argo CD 2問、Plausible 2問）。
   - 全40問に難易度・領域・事例リンク・Beforeコード/設定・`<details>` 折り畳み解答・実出典・合格条件を揃えること。

## 品質基準・完了セルフチェック
- Python等で `PE-0001` 〜 `PE-0130` の欠番・重複が0件、演習問題がちょうど40問、Advisory総数が実JSONと1件の誤差なく一致することを検算すること。
- 最後に「12 OSS・130事例・Advisory総数・25領域の複数OSS到達数（v0.2→v1.0→v2.0比較）」を簡潔に報告して終了すること。
