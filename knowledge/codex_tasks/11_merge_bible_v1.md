# Codex Task 11（最終統合・Task 07〜10 完了後に1本だけ実行）: Production Engineering Bible v1.0（全7 OSS・80事例・25/25領域完全版）

## 実行ルール（厳守）
- **前提**: Task 07〜10 の出力ファイルが揃った後に実行すること（万一一部未完了でも実在ファイルのみで統合し、未完了分は明記すること）。
- 確認質問をせず、最後まで自律的に実行・出力・セルフチェックを完了させること。
- 作業ルート: `/Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab`
- 出力言語は日本語。

## 読み込むファイル
- Wave 1 資産:
  - `knowledge/bible/production_engineering_bible_v0.2.md`
  - `knowledge/standards/PRODUCTION_STANDARDS_3LAYER.md`
  - `knowledge/drills/review_drill_v0.2_20q.md`
- Wave 2 資産（Task 07〜10 の成果物）:
  - `knowledge/records/lago_billing_10.md`
  - `knowledge/records/litellm_finops_10.md`
  - `knowledge/records/cloudnativepg_dr_supplychain_10.md`
  - `knowledge/records/postiz_queue_oauth_10.md`

## 出力先（3ファイル）
1. `knowledge/bible/production_engineering_bible_v1.0.md`
2. `knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v1.0.md`
3. `knowledge/drills/review_drill_v1.0_30q.md`

## 作業内容
1. **Production Engineering Bible v1.0 (`knowledge/bible/production_engineering_bible_v1.0.md`)**
   - Wave 1（Zulip / Healthchecks / Papermark：40事例）＋ Wave 2（Lago / LiteLLM / CloudNativePG / Postiz：40事例）＝ **全7 OSS・80事例（`PE-0001`〜`PE-0080`）** を統合する。
   - **25領域すべてのカバレッジ表**を更新し、各領域の件数・対象OSS・PEリンク・レビュー観点を整理する（Wave 1で0件だった4領域＋課金台帳がどう埋まったか明確に比較）。
   - 全7 OSS・125件の公式Security Advisory（Zulip 55 + Healthchecks 1 + Lago 2 + LiteLLM 31 + CloudNativePG 4 + Postiz 32）から見えた **「商用SaaSで本当に起きる失敗の構造マップ」** と **横断普遍原則（最大15項目）** を完成させる。
   - 末尾に80事例の出典台帳（PE番号 / OSS / 要点 / 一次出典URL）を載せる。

2. **3層本番開発標準ガイド v1.0 (`knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v1.0.md`)**
   - `PRODUCTION_STANDARDS_3LAYER.md` をベースに Wave 2 の知見（課金台帳・従量計量冪等性、AI FinOps/予算上限、DR/PITR復元、Rollback、Supply Chain署名/SBOM、OAuth/外部APIリトライ）を統合する。
   - **Layer 1（常時ロード用コア規則）**: 肥大化を防ぎ **最大28項目以内** に厳選。
   - **Layer 2（領域別オンデマンドチェックリスト）**: 既存6領域に加え、**「AI FinOps・LLM原価管理」「DR・Rollback・Supply Chain」「OAuth・外部API連携」** の3領域を追加し計9領域にする（各5〜6項目）。
   - **Layer 3（CIで強制するゲート）**: Semgrep / ESLint・TS strict / CodeQL / 必須回帰テストに加え、**コンテナ/ビルドの署名・SBOM・依存ピン留めゲート**と**課金・予算の並行回帰テスト**を追加。

3. **実戦コードレビュー演習 30問 (`knowledge/drills/review_drill_v1.0_30q.md`)**
   - v0.2の20問に加え、Wave 2（`PE-0041`〜`PE-0080`）から最も学びが深い **10問（Q21〜Q30）** を追加する（内訳：Lago課金/冪等性 3問、LiteLLM FinOps/AI Gateway 3問、CloudNativePG DR/Rollback/Supply Chain 2問、Postiz OAuth/Queue/Security 2問）。
   - 全問に難易度・領域・事例リンク・Beforeコード/設定・`<details>` 折り畳み解答・実出典・合格条件を揃えること。

## 品質基準・完了セルフチェック
- 引用しているすべての `PE-XXXX`（`PE-0001`〜`PE-0080`）が実在レコードと一致していること（Python等で番号の抜け・重複を検算すること）。
- 25領域のうち何領域が一次証拠付きで埋まったか、残る薄い論点があれば正直に明記すること。
- 最後に「統合した総事例数・25領域の達成状況（v0.2→v1.0比較）・30問演習の完成確認」を簡潔に報告して終了すること。
