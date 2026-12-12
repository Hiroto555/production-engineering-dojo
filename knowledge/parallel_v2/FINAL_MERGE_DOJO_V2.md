# Final Merge Task: Dojo v2.0 完全統合（全61シャードマージ後に1本だけ実行）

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
