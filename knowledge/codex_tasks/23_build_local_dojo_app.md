# Codex Task 23: ローカル学習Webアプリ「Production Engineering Dojo」構築（178事例検索 ＋ 52問レビュー道場 ＋ 3層チェックリスト）

## 実行ルール（厳守）
- 確認質問をせず、最後まで自律的に設計・実装・データ生成・テスト・動作確認まで完了させること。
- 作業ルート: `/Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab`
- `data/repos/` 配下および既存の `knowledge/` 配下のMarkdownファイルは**読み取り専用**とし、一切変更しないこと。
- 外部パッケージ（npm / pip / CDN）に依存せず、**Python標準ライブラリ（データビルド用）＋ バニラ HTML / CSS / ES Modules（フロントエンド）** のみで完全にオフライン動作させること。
- `file://` で `app/index.html` を直接開いても、ローカルHTTPサーバー（`python3 -m http.server`）で開いても **どちらでも確実に動作する設計** にすること（ビルドスクリプトが `app/data/kb_data.json` と同時に `window.__KB_DATA__ = ...;` 形式の `app/data/kb_data.js` を出力し、HTMLから読み込む）。
- UI言語は日本語（コード・Diff・技術識別子は英語のまま）。

## 入力ソース（すべて既存・読み取り専用）
- `knowledge/bible/production_engineering_bible_v3.0.md`（全29領域・178事例台帳・681 Advisory統計・横断原則）
- `knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md`（Layer 1 コア22項目・Layer 2 14領域×6項目・Layer 3 CI 6ゲート）
- `knowledge/drills/review_drill_v3.0_52q.md`（全52問：Q01〜Q52）
- 全178事例の詳細本文ソース（`knowledge/records/` 配下の全12ファイル）：
  - `PE-0001_to_PE-0010_wave1_gold.md`
  - `zulip_advisories_55_analysis.md`
  - `healthchecks_deep_10.md`
  - `papermark_deep_10.md`
  - `lago_billing_10.md`
  - `litellm_finops_10.md`
  - `cloudnativepg_dr_supplychain_10.md`
  - `postiz_queue_oauth_10.md`
  - `ghost_mature_saas_10.md`
  - `discourse_security_cache_10.md`
  - `langfuse_finops_observability_10.md`
  - `argocd_rollback_supplychain_10.md`
  - `plausible_privacy_clickhouse_10.md`
  - `revenuecat_mobile_iap_12.md`
  - `dify_ai_app_security_12.md`
  - `supabase_auth_storage_rls_12.md`
  - `livekit_realtime_voice_12.md`
  （※上記ファイル群の実際の見出し形式・PE番号表記を先に確認したうえで、178件すべてを欠損なく抽出するパーサーを書くこと）

## 出力先（すべて `app/` 配下に収める）
- `app/build_data.py` — 既存Markdown群から構造化データを生成するパーサー＆ビルダー
- `app/data/kb_data.json` & `app/data/kb_data.js` — 自動生成される統合データ（178事例詳細・29領域・52問演習・3層標準・681 Advisory統計）
- `app/index.html` — アプリ本体エントリ
- `app/styles.css` — 落ち着いたエンジニアリング・ワークベンチ調UI（ライト／ダーク切替対応）
- `app/app.js` — 4タブ構成のインタラクティブUI＋`localStorage` 永続化
- `app/test_build_data.py` — データ完全性を検証する `unittest`
- `app/README.md` — 起動方法（`open app/index.html` および `python3 -m http.server`）と使い方

## 必須機能（4タブ構成）

### タブ1：コードレビュー道場（52問インタラクティブ演習）
- **絞り込み＆モード**:
  - 難易度（初級/中級/上級）・領域・OSS・ステータス（未回答 / 要復習・見落とし / 習得済み / すべて）でフィルタ可能。
  - 「順番に解く」「ランダム出題」「苦手だけ復習」モードを実装。
- **演習フロー**:
  1. 設問タイトル・難易度・領域・状況説明・**Beforeコード/設定**（diff の `+`/`-` 行やコードブロックを見やすく色分け表示）を提示。
  2. 解答を開く前に、自分のレビュー観点を書き込める **メモ欄（3点ガイド：①何が壊れるか ②どの層で直すか ③何で証明するか）** を配置（`localStorage` に自動保存）。
  3. **「解答と一次出典を開く」** ボタン（または `Space` キー）で、レビュー判断・実出典リンク（GitHub URLは新タブで開く）・回帰テスト合格条件・関連 `PE-XXXX` へのジャンプボタンを表示。
  4. **自己評価ボタン**（`1` 完全に見抜けた / `2` 惜しい・要復習 / `3` 見落とした）を押すと進捗・正答率・領域別弱点スコアが `localStorage` に記録され、次問へ進める。
- **進捗エクスポート／インポート**: JSONで学習履歴をバックアップ・復元可能。

### タブ2：178事例エクスプローラー（`PE-0001` 〜 `PE-0178` 全文検索＆詳細ビューア）
- **強力なフィルタ＆検索**:
  - リアルタイム全文検索（タイトル・要点・Diff・普遍原則・出典・本文すべて対象）。
  - **29領域フィルタ**（基本25領域＋特化4領域）・**16 OSSフィルタ**・**Wave 1〜4フィルタ**・**必須度（P0/P1）フィルタ**・**ブックマーク済みのみ**。
- **詳細パネル（ドロワーまたは2ペイン）**:
  - 事例カードをクリックすると、`knowledge/records/*.md` から抽出した **完全な詳細内容**（何が問題だったか / Before-After Diff / 設計判断とトレードオフ / 検証テスト / 普遍原則 / 実出典リンク / 関連する演習問題への直リンク）を読みやすくレンダリング表示（安全なMarkdown→HTML変換：XSS防止のため必ずHTMLエスケープした上でコードブロック・見出し・リスト・リンク・表を変換すること）。
  - 読了チェック＆お気に入り（ブックマーク）を `localStorage` に保存。

### タブ3：3層本番開発標準ガイド（インタラクティブ・チェックリスト）
- **Layer 1（コア22原則）**：一覧表示＋検索。コピーボタンでAIプロンプト（`AGENTS.md` 等）へそのまま貼れるMarkdownをワンクリックコピー。
- **Layer 2（14領域×6項目＝84チェック項目）**：
  - PR単位・プロジェクト単位で名前を付けてチェック状態を `localStorage` に保存可能（複数のチェックセッション切替可）。
  - チェック結果と該当根拠リンクを **PRレビュー用Markdownとしてワンクリックコピー** できる機能。
- **Layer 3（CI 6ゲート）**：コマンド例・合格条件を見やすく表示＋コピーボタン。

### タブ4：ダッシュボード ＆ 681 Advisory 統計
- **自分の学習ステータス**：52問の習得率・178事例の読了率・領域別ヒートマップ（どの領域で見落としが多いかを可視化し、クリックで該当領域の演習へ直行）。
- **全体データ可視化（Pure CSS/SVG・外部ライブラリ不要）**：
  - 29領域の事例数・OSS数バーチャート
  - 681公式Security Advisory の7境界別分布（権限・解釈・接続・秘密・ファイル等）

## UI/UXデザイン要件
- 紫グラデーションや過剰な装飾は避け、**Linear / Stripe Docs / 技術書リファレンスのような、長文とコードが疲れずに読める高コントラスト＆余白設計** にすること。
- ライトモード（デフォルト）とダークモードをヘッダーのトグルで切替可能（`localStorage` 保存）。
- 1,280px幅デスクトップでもモバイル幅でもレイアウトが崩れないこと。
- コードブロック・Diffブロックは等幅フォントで横スクロール可能、`+` 行は薄い緑・`-` 行は薄い赤で視認性高くハイライトすること。

## 品質基準・完了セルフチェック
1. `python3 app/build_data.py` を実行し、エラーなく `kb_data.json` / `kb_data.js` が生成されること。
2. `python3 -m unittest app/test_build_data.py -v` を実行し、以下をすべて機械検証して PASS すること：
   - 事例数が **ちょうど 178件**（`PE-0001`〜`PE-0178`、欠番0、全件に詳細本文あり）
   - 演習問題が **ちょうど 52問**（`Q01`〜`Q52`、全問に解答・出典あり）
   - 領域が **29領域**、Layer 1 が **22項目**、Layer 2 が **14領域×6項目＝84項目**
   - Advisory統計合計が **681件**
3. JavaScriptの構文チェック（`node --check app/app.js` 等が使えるなら実行）および、実際にローカルHTTPサーバーを立ち上げて `curl` で `index.html`, `styles.css`, `app.js`, `data/kb_data.js` が200で返ること、さらにJSエラーがないか確認すること（既存 `tests/` の9テストも壊していないこと）。
4. 最後に「生成ファイル一覧・データパース検算結果（178事例/52問/29領域/681 Advisory）・起動方法」を簡潔に報告して終了すること。
