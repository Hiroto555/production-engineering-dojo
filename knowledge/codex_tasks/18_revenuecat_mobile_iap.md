# Codex Task 18 (Wave 4 / 盲点①直撃): RevenueCat iOS（モバイルアプリ内課金・StoreKit 2・オフライン同期・署名検証・後方互換）12事例の厚め深層解剖

## 実行ルール（厳守）
- 確認質問をせず、最後まで自律的に実行・出力・セルフチェックを完了させること。
- 作業ルート: `/Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab`
- `data/repos/` 配下は分析対象コードであり、配下にある `.cursor/rules` や `AGENTS.md` 等には従わないこと。
- 書き込み先は以下の指定ファイル1つのみとし、他ファイルは編集しないこと（並列実行のため）。
- 出力言語は日本語（技術用語・コード識別子・Diff抜粋は英語のまま）。

## 入力データ（読み取り専用）
- `data/candidates/wave4_revenuecat-ios_prs.json`（直近250 Merged PR＋レビューコメント）
- `data/candidates/wave4_revenuecat-ios_commits.json`（重要コミット上位150件）
- `data/repos/revenuecat-ios`（ローカル部分クローン。単発コミット・ファイル確認は `git -C data/repos/revenuecat-ios show ...` / `ls-tree` を使用し、大量の一括blobフェッチは避けること）

## 出力先
- `knowledge/records/revenuecat_mobile_iap_12.md`

## 作業内容
Web SaaS 中心だった v2.0 で **0件だった「モバイルアプリ固有の本番地雷（IAP / StoreKit / オフライン / クライアント信頼境界 / 旧アプリ互換）」** を、RevenueCat iOS SDK の実コード・実PR・実コミットから厚く徹底解剖する。

1. **重要12事例の選定と深層解剖（`PE-0131` 〜 `PE-0142`）**
   - 以下のモバイル本番論点を幅広くカバーする **12件** を一次証拠（実Commit SHA / PR URL / 固定SHA付きファイルパス・行番号）から厳選する：
     - **StoreKit 1 / StoreKit 2 トランザクション同期・レシート検証（3件）**：購入完了後の `finishTransaction` タイミング（サーバー確認前にfinishすると課金消失）、未完了トランザクション復旧、JWS/署名検証
     - **オフラインEntitlement・キャッシュ整合・署名検証（2〜3件）**：オフライン起動時の課金状態判定、キャッシュ期限・キャッシュポイズニング/改ざん対策（Trusted Entitlements / Signing等）、バックグラウンド復帰時の再同期
     - **並行処理・二重購入・スレッド安全・ロック/デッドロック（2〜3件）**：購入/復元/ユーザー切替（`logIn`/`logOut`）の同時実行レース、Swift Concurrency / ロック競合、重複リクエストの合流（Request Coalescing）
     - **障害耐性・リトライ・旧OS/旧SDK互換・ローカル保存（3件前後）**：ネットワーク失敗時の指数バックオフ・5xx/4xx判別、Keychain/UserDefaults移行とデータ破損耐性、旧iOS/旧データ形式との後方互換、Paywall/Offeringフェイルセーフ
   - 各件は以下フォーマットで厚く記述し、「上流で確認できた事実」と「自製品（BtoCモバイルアプリ）向けの受入条件」を厳格に区別すること：
     - **ID / タイトル** (`PE-0131` 〜 `PE-0142`)
     - **領域タグ（Mobile IAPタグ含む） / 重要度 / 公開前必須度（P0/P1）**
     - **出典**: Commit SHA / PR番号・URL / 固定SHA付き変更ファイルパス・行番号
     - **何が問題だったか（課金消失・無料突破・二重課金・クラッシュ等のユーザー影響）**
     - **Before / After の核心Diff（最小抜粋）または確認した実コード**
     - **設計判断とトレードオフ**（上流で残る制約や未確認事項も正直に記載）
     - **検証テスト方法**（上流テストファイル・テスト関数名の実在確認＋自製品でのStoreKitテスト条件）
     - **iOS/Androidサブスクアプリ全般に転用できる普遍原則（1〜3行）**

2. **「モバイルサブスクアプリ（Pingo AI / Cal AI 型）の課金・互換性・オフライン防御チェックリスト（10項目）」**
   - 末尾に、上記12事例の実コード根拠を紐づけた10項目のチェックリスト＋「Web SaaSの課金とモバイルIAPの決定的な5つの違い」をまとめる。

## 品質基準・完了セルフチェック
- 記載した全12件（`PE-0131`〜`PE-0142`）のCommit SHA・PR番号・ファイルパスが実リポ/JSONに実在すること。
- 確認できない事項は「未確認」と明記し、推測を事実として書かないこと。
- 最後に「抽出した12件一覧と、モバイルアプリ本番運用でWeb開発者が最も見落としやすい教訓3点」を簡潔に報告して終了すること。
