# Production Engineering Bible v0.1（Wave 1 横断統合）

対象OSS：`Healthchecks`（Python/Django）・`Papermark`（Next.js/TS/Prisma）・`Zulip`（Python/Django/TS/RabbitMQ）

---

## 1. 言語・フレームワークを超えて一致した「7つの普遍原則」

| # | 普遍原則 | 横断で一致した一次証拠 |
| :-: | :--- | :--- |
| **1** | **セキュリティ判定に Truthiness を使うな** | Papermark `PR #2096`（`await`漏れPromiseがtruthy）× Zulip `GHSA-gfjf`（文字列`"false"`がtruthy） |
| **2** | **マルチステップ／代理エンドポイントの全メソッドで認可を検証せよ** | Papermark `PR #2096`（TUSのHEAD/PATCH/DELETE認可）× Zulip `GHSA-m6r3`（tusd削除フック未ログイン抜け）× Zulip `GHSA-xgvh`（招待URL経由のSSOスキップ） |
| **3** | **キャッシュと権限制御が交差する場所が最も漏洩しやすい** | Papermark `PR #2127`（ISRキャッシュによる権限グループ無視）× Zulip `GHSA-fm99`（脱退後の添付ファイル残存アクセス） |
| **4** | **事前チェックではなく DB制約・原子的UPDATE を整合性の最終防衛線にせよ** | Healthchecks `sendalerts.py`（CAS `UPDATE ... WHERE processed IS NULL`）× Healthchecks `438c94efb`（Change Email競合）× Zulip `PR #40398`（サブドメイン作成レース＋ドメイン層での例外翻訳） |
| **5** | **外部I/Oは必ず「DB接続解放・タイムアウト・サーキットブレーカー・キュー分離」とセットで設計せよ** | Healthchecks `a463daa77`（HTTP前DB解放）× `b5d4f2aa7`（S3障害サーキットブレーカー）× Zulip `PR #39985`（高レイテンシキュー分離） |
| **6** | **信頼できないユーザー入力は「下位層が守る」と仮定せず、ストレージ境界と制御文字を明示遮断せよ** | Zulip `GHSA-f7qf`（アップロード物とtusd内部ファイルの分離不足）× Healthchecks `ff4fba48c`（libcurlヘッダCRLF注入）× Healthchecks `hc/api/views.py`（NUL文字 `\x00` 拒否）× Papermark `PR #1829`（URL/SSRF検証） |
| **7** | **一度踏んだ本番地雷は「人間の注意力」ではなく CI / Semgrep / 回帰テストで機械強制せよ** | Zulip `PR #39642`（`tools/semgrep-py.yml` で生インデックス作成禁止）× Papermark（CodeRabbit + GitHub Code Scanning の2重網）× Healthchecks（全修正に最小再現テスト付与） |

---

## 2. 25領域カバレッジ表（v0.1時点）と Wave 2 への示唆

| ステータス | 領域 | 主な供給元（Wave 1） |
| :--- | :--- | :--- |
| **濃い（一次事例取得済み）** | Authentication / Authorization / Multi-tenancy / Input Validation / Concurrency / Reliability / Caching / Queue / Migration / CI-Static Analysis / File Upload Security | Zulip, Papermark, Healthchecks |
| **中程度（これから深掘り可）** | Rate Limiting / Timeout & Retry / Secrets Management / Observability / Error Handling / SSRF | Papermark (`#1900`, `#1829`), Healthchecks (`6158f9c53`, `settings.py`), Zulip (`#40329`) |
| **まだ薄い（Wave 2で補強候補）** | **Billing & Stripe Webhook 冪等性 / 従量課金 / 返金整合性**、**FinOps（LLM/APIコスト暴走防止）**、**Disaster Recovery（バックアップ復元）**、**Supply Chain Security** | Wave 2 筆頭候補：`getlago/lago-api`（課金・冪等性・トランザクション）、`gitroomhq/postiz-app`（OAuth・外部API・Queue） |

---

## 3. 今回のパイプライン実験（Phase 0〜1）で判明した設計上の重要な学び

後日 **Jev ($5)** と **OpenAI Decisions API ($200)** を投入する際、そのまま活かすべき実測知見：

1. **「PRだけ収集」では優良OSSを取りこぼす**
   - `Healthchecks` は Merged PR が **0件**（4,034直コミット＋1 Advisory）。収集スキーマは必ず **Commit / PR / Advisory の3系統統合** にする必要がある（今回実装済み）。
2. **部分クローン（`--filter=blob:none`）では `--numstat` を使ってはいけない**
   - blobフェッチが走って激重になるため、`is_promisor_repo()` 検出で `--name-only` に自動切替する設計が有効だった。
3. **Stage 1 ルールベースだけでは「依存パッケージ一括更新PR」が誤って高スコア化する**
   - 実測で `Zulip #40204 Upgrade Python requirements` が本文にセキュリティ関連パッケージ名を大量に含むためスコア175で最上位に来た。
   - **対策**: Stage 1 に `^requirements:|^upgrade .* requirements` のノイズルールを追加し、さらに Stage 2（Jev）で「これは依存バージョン更新か、アプリ設計・バグ修正か」を1軸で切らせると精度が劇的に上がる。
4. **AI生成PR（Cursor / `[ai]` タグ付き）＋自動レビュー（CodeRabbit / Code Scanning）が実OSSに大量に入り始めている**
   - 2026年の `Papermark` や `Zulip` のPR自体にAI生成PRとそれへのシニア/ボット指摘が残っており、**「AIが書いたコードのどこを熟練者が差し戻すか」** を直接学べる最高データになっている。
