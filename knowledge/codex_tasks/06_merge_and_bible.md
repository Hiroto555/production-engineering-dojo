# Codex Task 06（最終統合・Session 1〜5 完了後に1本だけ実行）: Wave 1 横断統合 Bible v0.2 ＋ 演習20問 ＋ 最終チェックリスト

## 実行ルール（厳守）
- **前提**: Task 01〜04 の出力ファイルが揃った後に実行すること（一部未完了でも存在するファイルだけで統合し、未完了分は明記すること）。
- 確認質問をせず、最後まで自律的に実行・出力・セルフチェックを完了させること。
- 作業ルート: `/Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab`
- 出力言語は日本語。

## 読み込むファイル
- `knowledge/records/PE-0001_to_PE-0010_wave1_gold.md`
- `knowledge/records/zulip_advisories_55_analysis.md`（存在する場合）
- `knowledge/records/healthchecks_deep_10.md`（存在する場合）
- `knowledge/records/papermark_deep_10.md`（存在する場合）
- `knowledge/bible/zulip_review_and_guardrails.md`（存在する場合）
- `knowledge/standards/AGENTS_PRODUCTION_CORE_draft.md`（存在する場合）
- `knowledge/bible/production_engineering_bible_v0.1.md`
- `knowledge/drills/review_drill_v0.1.md`

## 出力先（3ファイル）
1. `knowledge/bible/production_engineering_bible_v0.2.md`
2. `knowledge/drills/review_drill_v0.2_20q.md`
3. `knowledge/standards/PRODUCTION_STANDARDS_3LAYER.md`

## 作業内容
1. **Production Engineering Bible v0.2 (`knowledge/bible/production_engineering_bible_v0.2.md`)**
   - `PE-0001` 〜 `PE-0040`（実在分すべて）を横断整理し、**25領域別の知識インデックス＋横断普遍原則（最大15原則）** に統合する。
   - 重複・類似パターン（例：複数OSSで繰り返し現れた認可漏れ、TUS境界、DB競合、キャッシュ不整合など）をクラスタリングし、「なぜ何度も起きるのか」の構造的原因を明記する。
   - 25領域カバレッジの最新集計表を作り、**Wave 2 で次に分析すべきOSS 3候補（理由＋不足領域との対応付き）** を提案する。

2. **実戦コードレビュー演習 20問 (`knowledge/drills/review_drill_v0.2_20q.md`)**
   - v0.1の6問に加え、`PE-0011` 〜 `PE-0040` から厳選した14問を追加し、計20問の Beforeコード→解答（実PR/Advisory/Reviewer指摘付き）形式の演習問題集を完成させる。
   - 難易度（初級/中級/上級）と領域タグを各問題に付与すること。

3. **3層構造の標準ガイド (`knowledge/standards/PRODUCTION_STANDARDS_3LAYER.md`)**
   - 将来自分がプロダクトを作る際にそのまま使えるよう、以下3層を1ファイルに目次・実体付きで整備する：
     - **Layer 1（常時ロード用コア規則）**: 20〜25項目（`AGENTS_PRODUCTION_CORE_draft.md` を全40事例でブラッシュアップ）
     - **Layer 2（領域別オンデマンドチェックリスト）**: 認証・認可 / ファイルアップロード / DB・マイグレーション / 非同期・外部I/O / キャッシュ・ISR / 課金・クォータ の6領域（各5〜7項目）
     - **Layer 3（CI/静的解析で機械強制すべきゲート）**: Semgrep / ESLint・TypeScript strict / Code Scanning / 必須回帰テスト一覧

## 完了セルフチェック
- 引用しているすべての `PE-XXXX` 番号が実在レコードと一致していること。
- 20問すべてに `<details>` 折り畳み解答と実出典が付いていること。
- 最後に「統合した総事例数・25領域の達成状況・次にやるべきWave 2 / API実験の一手」を簡潔に報告して終了すること。
