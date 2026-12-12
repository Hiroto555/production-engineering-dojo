# Codex Task 22（最終統合・Task 18〜21 完了後に1本だけ実行）: Production Engineering Bible v3.0（全16 OSS / 18リポ・178事例・全29領域完全網羅）

## 実行ルール（厳守）
- **前提**: Task 18〜21 の出力ファイルが揃った後に実行すること（万一一部未完了でも実在ファイルのみで統合し、未完了分は明記すること）。
- 確認質問をせず、最後まで自律的に実行・出力・セルフチェックを完了させること。
- 作業ルート: `/Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab`
- 出力言語は日本語。

## 読み込むファイル
- v2.0 統合資産（Wave 1〜3：12 OSS・130事例・649 Advisory）:
  - `knowledge/bible/production_engineering_bible_v2.0.md`
  - `knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v2.0.md`
  - `knowledge/drills/review_drill_v2.0_40q.md`
- Wave 4 資産（Task 18〜21 の成果物：4特化ドメイン・6リポ・48事例・32 Advisory）:
  - `knowledge/records/revenuecat_mobile_iap_12.md`
  - `knowledge/records/dify_ai_app_security_12.md`
  - `knowledge/records/supabase_auth_storage_rls_12.md`
  - `knowledge/records/livekit_realtime_voice_12.md`
- Wave 4 Advisory 検算用JSON: `data/candidates/wave4_*_advisories.json`

## 出力先（3ファイル）
1. `knowledge/bible/production_engineering_bible_v3.0.md`
2. `knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md`
3. `knowledge/drills/review_drill_v3.0_52q.md`

## 作業内容
1. **Production Engineering Bible v3.0 (`knowledge/bible/production_engineering_bible_v3.0.md`)**
   - Wave 1〜3（12 OSS・130事例）＋ Wave 4（6リポ・48事例）＝ **全18リポジトリ・178事例（`PE-0001` 〜 `PE-0178`）** を完全統合する。
   - **Web SaaS 基本25領域（v0.2 → v1.0 → v2.0 → v3.0 推移表）＋ 新設の特化4ドメイン（26 Mobile IAP & Offline / 27 AI App Security & OWASP AISVS / 28 Supabase & PostgreSQL RLS / 29 Realtime Voice & WebSocket）＝全29領域の完全マップ** を作成する。
   - 全18リポジトリの公式Security Advisory（v2.0の649件＋Wave 4全件＝**681件**）の「守る境界」別横断統計を更新し、重複ゼロのユニークGHSA総数をPythonで検算する。
   - Web / Mobile / AI / Realtime を貫く **横断普遍原則（最大18項目）** と、**全178事例の出典台帳**（`PE-0001`〜`PE-0178`、アンカーリンク `#pe-0001`〜`#pe-0178` 付き）を完成させる。
   - 末尾に「OSSコード外に残る最後の領域（盲点⑤：クラウドIAM・DNS/TLS・DDoS/WAF・オンコールPostmortem）」を1節で明示し、この知識体系の境界線を誠実に示すこと。

2. **3層本番開発標準ガイド v3.0 (`knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md`)**
   - **Layer 1（常時ロード用コア規則）**: 肥大化を防ぎ **最大30項目以内** に厳選（Web/Mobile/AI/Realtime共通で外せない絶対原則のみ）。
   - **Layer 2（領域別オンデマンドチェックリスト）**: v2.0の10領域に **「Mobile IAP・オフライン・互換性」「AIアプリ・RAG・ツールセキュリティ（AISVS）」「Supabase・PostgreSQL RLS」「Realtime音声・WebSocket長寿命セッション」** の4領域を追加し、**計14領域×各6項目** に整える。
   - **Layer 3（CIで強制するゲート）**: v2.0の6ゲートに、**モバイル課金/互換性テスト、AIアプリ/SSRF/Sandbox回帰テスト、PostgreSQL RLSポリシー単体テスト（他テナント・匿名ロール検証）** を組み込む。

3. **実戦コードレビュー演習 v3.0（全52問：`knowledge/drills/review_drill_v3.0_52q.md`）**
   - v2.0の40問（Q01〜Q40）に加え、Wave 4（`PE-0131`〜`PE-0178`）から厳選した **12問（Q41〜Q52）** を追加する（RevenueCat 3問、Dify 3問、Supabase Auth/Storage 3問、LiveKit Agents/Server 3問）。
   - 全52問に難易度・領域・事例リンク・Beforeコード/設定・`<details>` 折り畳み解答・実出典・合格条件を揃えること。

## 品質基準・完了セルフチェック
- Pythonで以下を機械検算すること：
  - `PE-0001` 〜 `PE-0178` の欠番・重複が 0件
  - 演習問題がちょうど 52問（Q01〜Q52）
  - 内部アンカーリンクの参照切れが 0件
  - Advisoryユニーク総数が実JSON＋SQLiteと1件の誤差なく一致すること
- 最後に「18リポ・178事例・681 Advisory・全29領域のカバレッジ結果と、知識体系としての到達点」を簡潔に報告して終了すること。
