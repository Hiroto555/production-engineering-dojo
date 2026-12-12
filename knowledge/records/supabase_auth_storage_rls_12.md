# Supabase Auth・Storage・PostgreSQL RLS の本番設計を検証する12事例

2026年12月12日 · Wave 4 / Task 20 · PE-0155〜PE-0166 · Auth 6件、Storage / RLS 6件

**非公開ファイルを退会者から守るには、何を止めればよいか。** 認証セッションを終えても発行済みJWTには残存時間があり、署名URLには別の期限があり、共有キャッシュにはさらに別の保存期間がある。新しいダウンロードを拒否する時刻を決め、同じファイルを通常のAPI、署名URL、CDNの各経路から確認する。この一連の判断を、認証からDB・配信・再開可能アップロードまで追う。

## 公式 Security Advisory 9件

指定の [Auth JSON](../../data/candidates/wave4_supabase-auth_advisories.json) と [Storage JSON](../../data/candidates/wave4_supabase-storage_advisories.json) の順。深刻度は `severity` の原表記、公開日は `published_at` のUTC日付。原因と影響は本文を要約した。版の列は各リンク先の公式版欄で補足し、差異を併記した。矢印の右は当該告知が示す修正版である。採用する版では利用中の全機能について修正の有無を確認する。

| 製品 | GHSA ID | 深刻度 | 公開日 UTC | 根本原因 | 影響範囲と成立条件 | 影響版 → 修正版 | 主事例 |
|---|---|---|---|---|---|---|---|
| Auth | [GHSA-v36f-qvww-8w8m](https://github.com/supabase/auth/security/advisories/GHSA-v36f-qvww-8w8m) | medium | 2026-03-11 | Apple／Azure用IDトークンの発行者をプロバイダーに十分拘束できなかった。 | 該当プロバイダーが有効で、外部のOIDC発行元に到達でき、対象の登録メールが知られている場合、第三者発行のトークンから既存ユーザーのセッションを誤発行し得た。 | `< 2.185.0` → `2.185.0` | PE-0156 |
| Auth | [GHSA-3529-5m8x-rpv3](https://github.com/supabase/auth/security/advisories/GHSA-3529-5m8x-rpv3) | high | 2024-11-06 | 未検証の転送ホスト・プロトコルを認証メールのリンク生成に使った。 | 自己運用でプロキシから未検証のホストを受け、受信者が該当リンクを使用すると認証情報が外部へ渡り、なりすましが可能。Supabaseのホステッド版は告知時に対処済み。 | `2.67.1〜2.163.0` → `2.163.1` | PE-0158 |
| Auth | [GHSA-9wqv-qhrh-87f4](https://github.com/supabase/auth/security/advisories/GHSA-9wqv-qhrh-87f4) | medium | 2023-02-13 | プロバイダー未指定時の自由入力のOIDC issuerを、サーバーの信頼先に限定していなかった。 | 標的の非OIDC登録に先立つ特定の順序で、信頼外の発行者を経由し本人として認証され得た。 | `< 2.47.0` → `2.47.0` | PE-0156 |
| Auth | [GHSA-5hvv-9cqv-894r](https://github.com/supabase/auth/security/advisories/GHSA-5hvv-9cqv-894r) | high | 2022-02-09 | 外部ユーザー情報APIの非2xx応答で、解釈できるJSONを成功データとして扱った。 | プロバイダーごとに誤ったIDが衝突し、最初に該当した利用者の権限を別人が得た。クラウドでは組織・プロジェクト、その他では当該ユーザーの資源に影響。 | `2.1.11〜2.5.6` → `2.5.7` | PE-0156 |
| Storage | [GHSA-fgvp-cqg6-q8h2](https://github.com/supabase/storage/security/advisories/GHSA-fgvp-cqg6-q8h2) | critical | 2026-11-06 | 署名済みJWTの予約値 `none` がPostgreSQLの実効ロールを接続ユーザーに戻した。 | 信頼する発行元がその値を発行し、接続者が表所有者でRLS強制なし等の条件で、非公開読取・アップロード・バケット作成が許可され得た。 | `≤ 1.89.8` → `1.89.9` | PE-0161 |
| Storage | [GHSA-2p28-q2vx-mw6w](https://github.com/supabase/storage/security/advisories/GHSA-2p28-q2vx-mw6w) | medium | 2026-11-02 | S3 SigV4のヘッダー署名の鮮度と、事前署名URLの期限・日付の検証が不十分だった。 | 正規の署名済み要求を入手すると資格情報の権限・寿命内で想定期間を越えて再利用できた。事前署名側は本文で `1.5.0` から。 | 本文は `< 1.81.4` → `1.81.4`、版欄は `≤ 1.84.13` → `1.84.14`。下記注記参照 | PE-0165 |
| Storage | [GHSA-8rrf-w776-x75g](https://github.com/supabase/storage/security/advisories/GHSA-8rrf-w776-x75g) | critical | 2026-10-14 | 署名必須かどうかを生のURLで決め、ルーターの経路判定と食い違った。 | 署名付きTUS経路が特権DB接続を使うため、公開・非公開を問わず無権限の新規作成・上書き・内容消失に至り得た。 | `≤ 1.80.1` → `1.80.2` | PE-0163 |
| Storage | [GHSA-3m3f-pjv4-x2fp](https://github.com/supabase/storage/security/advisories/GHSA-3m3f-pjv4-x2fp) | high | 2026-11-05 | SigV4の署名対象に含まれないヘッダーが、実行するS3操作を変えられた。 | 単一オブジェクトへの事前署名PUTを委ねた相手が、署名者の読取権限が及ぶ別バケットのデータまでコピー経由で取得し得た。 | 版欄 `≤ 1.89.9` → `1.89.10`。JSON本文の観測版は `1.72.4`・`1.73.0` | PE-0165 |
| Storage | [GHSA-67rp-h2mf-ph72](https://github.com/supabase/storage/security/advisories/GHSA-67rp-h2mf-ph72) | critical | 2026-10-14 | Iceberg専用S3経路が通常の行認可を経ないまま、サービスロールの検査を欠いた。 | S3経由で既存の分析表を解決できると、公開anon権限でデータの読取・改変が可能。削除機能が有効なら削除も対象。 | `≤ 1.80.0` → `1.80.1` | PE-0166 |

**検算**　Auth は high 2 ＋ medium 2 ＝ 4。Storage は critical 3 ＋ high 1 ＋ medium 1 ＝ 5。合計 **9件、異なるIDも9件**。全体で critical 3・high 3・medium 3・low 0。Authの3件は外部IDの信頼、1件はメールリンク。Storageの3件はロールまたは特権経路、2件はS3署名の有効範囲に関わる。各IDを主事例に1回ずつ数えた。事例には機能の実装・運用上の判断も含むため、12件すべてを脆弱性としては扱わない。現存する未修正件数や発生頻度はこの母数から推定できない。

**修正版の食い違い**　[GHSA-2p28-q2vx-mw6w](https://github.com/supabase/storage/security/advisories/GHSA-2p28-q2vx-mw6w) の説明本文と版欄は公式ページ内でも一致しない。ローカルで `git merge-base --is-ancestor` を用いると、期限検証の [PR #1578](https://github.com/supabase/storage/pull/1578) は [v1.81.4](https://github.com/supabase/storage/tree/v1.81.4)・[v1.84.12](https://github.com/supabase/storage/tree/v1.84.12) に含まれず、[v1.84.13](https://github.com/supabase/storage/tree/v1.84.13) がそのコミットを指し、[v1.84.14](https://github.com/supabase/storage/tree/v1.84.14) にも含まれる。後二者のツリー差分はTUSのライフサイクル実装とテストの2ファイル。コミットの包含と告知上の修正判定には差がある。自製品では `1.81.4` という文字列だけで合格にせず、版欄の修正版以降を候補に、配布物のSHAとPE-0165の境界試験で判断する。別ビルドやバックポートの有無は未確認。

## 証拠と合格判定の読み方

- **変更の出典**　[Auth PR 294件](../../data/candidates/wave4_supabase-auth_prs.json)・[コミット150件](../../data/candidates/wave4_supabase-auth_commits.json)、[Storage PR 298件](../../data/candidates/wave4_supabase-storage_prs.json)・[コミット150件](../../data/candidates/wave4_supabase-storage_commits.json) を候補とした。候補外の来歴はGitの件名と変更ツリーで補った。各PR横に完全なコミットSHAと変更パスを示す。GHSAとの対応は本文、版タグと変更内容の照合による。GitHubが各PRを公式に紐づけたかは未確認。
- **実コードと上流テスト**　行番号付きリンクはすべて手元の固定版。Auth は [3272cc4d3e9abbacc11c7699ecaa76ca0015119f](https://github.com/supabase/auth/commit/3272cc4d3e9abbacc11c7699ecaa76ca0015119f)、Storage は [0e527567792391007f259e78679e8df8dfc1a284](https://github.com/supabase/storage/commit/0e527567792391007f259e78679e8df8dfc1a284)。短い引用は同じ行の実コード。各PRのマージ当時と固定版の挙動を混同しない。上流テストの「あり」は定義と検査内容の確認を指す。対象コードの変更、実サービスへのリクエスト、上流スイートの実行は行っていない。
- **今回の確認**　AuthではPKCEの上流テストデータ12件をPython標準ライブラリで独立に再計算。Storageでは固定版の関数をメモリ上で切り出し、Node.js v24.20.0で型を除いて43条件を検査した。DB・認証・ストレージなどの依存先は必要に応じてスタブに置き換えた。実行箇所と限界は各節に示す。
- **自製品向け**　重要度は顧客データへの影響を見積もった本稿の評価。P0は対象機能を公開する前の必須条件、P1は対象の追加機能を導入する時点までに満たす条件。未採用機能は外部から到達できない状態を確かめる。設計判断、受入条件、普遍原則は本稿の提案。受入試験には隔離環境で作った組織A・B、各組織の一般利用者、組織をまたぐ同名ファイルを使う。検査記録には相関ID、判断理由、対象の識別子、成否を残し、トークンや認証コード、署名付きURLの全文は残さない。
- **二つのテナント境界**　Storageの `tenantId` はプロジェクト側の分離に使われる。同じプロジェクト内にある自製品の複数組織は、組織ごとの所属・権限をRLSやサーバーで判定する。以下ではこの二つを分けて扱う。

| Authの事例 | 判定すること | Storage / RLSの事例 | 判定すること |
|---|---|---|---|
| [PE-0155](#pe-0155) | 更新の再試行と失効の範囲 | [PE-0161](#pe-0161) | 接続ごとの実効ロールとRLS |
| [PE-0156](#pe-0156) | 外部IDの発行者と本人性 | [PE-0162](#pe-0162) | 配信権限とキャッシュの寿命 |
| [PE-0157](#pe-0157) | OAuthの戻り先とPKCE | [PE-0163](#pe-0163) | TUS再開時の署名と保存先 |
| [PE-0158](#pe-0158) | メール・OTP・アカウントリンク | [PE-0164](#pe-0164) | サイズ・MIME・S3とDBの整合 |
| [PE-0159](#pe-0159) | MFAの昇格と降格、試行制御 | [PE-0165](#pe-0165) | S3署名の時刻と操作 |
| [PE-0160](#pe-0160) | Auth Hook・匿名からの移行 | [PE-0166](#pe-0166) | Iceberg専用経路の権限 |

<a id="pe-0155"></a>

## PE-0155　更新の再試行を許しながら、失った端末のセッションを止める

**領域タグ**　Supabase / RLS / Auth / Refresh Token / Session / Password　｜　**重要度**　Critical　｜　**公開前必須度**　P0

**出典**　[supabase/auth](https://github.com/supabase/auth)　｜　指定のAuth告知4件に直接の該当なし。メール侵害後の失効勧告は [GHSA-3529-5m8x-rpv3](https://github.com/supabase/auth/security/advisories/GHSA-3529-5m8x-rpv3) を参照。

- 旧方式のトークン系列の失効　[PR #1312](https://github.com/supabase/auth/pull/1312) · [6e313f813fc14337a3cd0bdd898f76fe02c9be40](https://github.com/supabase/auth/commit/6e313f813fc14337a3cd0bdd898f76fe02c9be40) · [internal/models/refresh_token.go](https://github.com/supabase/auth/blob/6e313f813fc14337a3cd0bdd898f76fe02c9be40/internal/models/refresh_token.go)
- カウンター方式の導入　[PR #2216](https://github.com/supabase/auth/pull/2216) · [dea5b8e5353ea240c658b030325432ce512f18a8](https://github.com/supabase/auth/commit/dea5b8e5353ea240c658b030325432ce512f18a8) · [internal/api/token_refresh.go](https://github.com/supabase/auth/blob/dea5b8e5353ea240c658b030325432ce512f18a8/internal/api/token_refresh.go)
- ログアウトの範囲　[PR #1112](https://github.com/supabase/auth/pull/1112) · [df075408fbbde2179fd449d98841b4329b3798f3](https://github.com/supabase/auth/commit/df075408fbbde2179fd449d98841b4329b3798f3) · [internal/api/logout.go](https://github.com/supabase/auth/blob/df075408fbbde2179fd449d98841b4329b3798f3/internal/api/logout.go)
- パスワード変更とセッション　[PR #1162](https://github.com/supabase/auth/pull/1162) · [b079c3561c4e8166e3a562732c03c237e17abb82](https://github.com/supabase/auth/commit/b079c3561c4e8166e3a562732c03c237e17abb82) · [internal/models/user.go](https://github.com/supabase/auth/blob/b079c3561c4e8166e3a562732c03c237e17abb82/internal/models/user.go)
- パスワード変更に伴うOTP無効化　[PR #1489](https://github.com/supabase/auth/pull/1489) · [960a4f94f5500e33a0ec2f6afe0380bbc9562500](https://github.com/supabase/auth/commit/960a4f94f5500e33a0ec2f6afe0380bbc9562500) · [internal/models/user.go](https://github.com/supabase/auth/blob/960a4f94f5500e33a0ec2f6afe0380bbc9562500/internal/models/user.go)

### 何が問題だったか

端末が更新に成功し、応答だけを失うと、手元には一世代前の更新トークンが残る。複数タブの同時更新でも同様の状況になる。すべてを盗用とみなせば正常な利用者を締め出し、何世代前でも通せば紛失端末の利用を止められない。さらに「ログアウト成功」と、別サービスでの既発行JWTの利用停止には時間差がある。

### 上流で確認した実コード

- 旧方式は失効済みトークンが現在のトークンの直接の親なら、現在の値を返す。親以外で再利用猶予を過ぎ、ローテーション有効なら `RevokeTokenFamily` の結果を `NewCommitWithError` で確定しつつ要求を拒否する。セッションIDありのSQLは同セッションの未失効トークンを対象にする。[service.go L375–407](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service.go#L375-L407)、[refresh_token.go L87–100](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/refresh_token.go#L87-L100)
- 新方式は `counterDifference := *session.RefreshTokenCounter - token.Counter` を使う。差0なら1進め、差1・同時更新とみなす時間内・明示的な許可のいずれかなら現在のカウンターを再利用する。許可外の古い値でローテーション有効なら `models.LogoutSession(tx, session.ID)` を確定してエラーを返す。ローテーション無効時は当該要求のみ失敗する。[service.go L481–585](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service.go#L481-L585)
- ログアウトは既定が `global`。セッションが取れると `local` は当該IDだけ、`others` は本人の他IDを削除する。セッションが空の場合は全体の処理へ進む。[logout.go L25–64](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/logout.go#L25-L64)、[sessions.go L364–375](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/sessions.go#L364-L375)
- パスワード更新は設定に応じて再認証や現在パスワードを要求する。現在のセッションIDが渡された場合は、そのIDだけを残す。IDなしでは本人の全セッションを終了する。確認・復旧・変更用の値と一回用トークンも消す。[user.go L153–181](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/user.go#L153-L181)、[user.go L206–214](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/user.go#L206-L214)、[user.go L497–524](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/user.go#L497-L524)

### 設計判断とトレードオフ

応答喪失の救済と失効の強度には緊張関係がある。自製品では同時更新をクライアントでまとめ、拒否した操作の中で失効処理までロールバックしない。JWT検証だけのサービスにDBの削除が即時反映される保証はない。[Supabaseのセッション仕様](https://supabase.com/docs/guides/auth/sessions)に沿い、権限変更や署名URL発行は `session_id` の有効性も確認するか、許容できる残存時間を定める。各配備先の設定と失効遅延は未確認。

### 検証テスト方法

**上流テストあり**　[token_test.go L407–514](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token_test.go#L407-L514) の `TestRefreshTokenReuseRevocation`、[service_test.go L254–397](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service_test.go#L254-L397) の `TestMaliciousReuse` はそれぞれ系列の拒否とセッション消失を検査する。[service_test.go L399–566](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service_test.go#L399-L566) は並行・保存失敗を扱う。[user_test.go L620–695](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/user_test.go#L620-L695) は変更元だけが再更新できることを検査する。[logout_test.go L55–74](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/logout_test.go#L55-L74) は4種類の指定で204を見る。これだけでは各端末の残存権限まで証明できない。

**自製品向けの受入条件**

1. 端末A・Bで同一ユーザーにログインし、Aの更新応答を破棄して再試行する。正常な再試行は一つの現行系列に収束し、許可外の古い世代は拒否され、該当セッションから再更新できない。Bの別セッションは保持する。
2. 初期状態を毎回作り直し、Aの `local` 後はBのみ、`others` 後はAのみ、`global` 後は双方とも更新不可と確認する。Aの通常のパスワード変更後はBと変更前の復旧コードを拒否し、侵害対応の全失効ではAも拒否する。
3. 失効直前に発行したJWTで通常のRLS読取と高リスク操作を別々に検査する。高リスク操作は失効確定後の次の要求で拒否し、通常読取の最終成功時刻が事前に決めた上限内であることを記録する。

**普遍原則**　更新資格、セッション行、発行済みJWTの寿命を個別に定義する。失効の成否は次に使える権限で判定する。

<a id="pe-0156"></a>

## PE-0156　外部IDを受け入れる前に、HTTPの成否と発行者を確かめる

**領域タグ**　Supabase / RLS / Auth / OAuth / OIDC / Identity　｜　**重要度**　Critical　｜　**公開前必須度**　P0

**出典**　[supabase/auth](https://github.com/supabase/auth)　｜　[GHSA-5hvv-9cqv-894r](https://github.com/supabase/auth/security/advisories/GHSA-5hvv-9cqv-894r) ・ [GHSA-9wqv-qhrh-87f4](https://github.com/supabase/auth/security/advisories/GHSA-9wqv-qhrh-87f4) ・ [GHSA-v36f-qvww-8w8m](https://github.com/supabase/auth/security/advisories/GHSA-v36f-qvww-8w8m)

- プロバイダーHTTP応答の検査　[PR #382](https://github.com/supabase/auth/pull/382) · [b6a9c88bbab7053550c0af88038b0893d7ad2127](https://github.com/supabase/auth/commit/b6a9c88bbab7053550c0af88038b0893d7ad2127) · [api/provider/provider.go](https://github.com/supabase/auth/blob/b6a9c88bbab7053550c0af88038b0893d7ad2127/api/provider/provider.go)
- 任意issuerを許可リストに限定　[PR #934](https://github.com/supabase/auth/pull/934) · [99df661e4a367543c4d1a8aeee18724b023f7c13](https://github.com/supabase/auth/commit/99df661e4a367543c4d1a8aeee18724b023f7c13) · [internal/api/token.go](https://github.com/supabase/auth/blob/99df661e4a367543c4d1a8aeee18724b023f7c13/internal/api/token.go)
- Apple・Azureの発行者照合　[PR #2326](https://github.com/supabase/auth/pull/2326) · [cb79a7414e8b2bff30113bdf2b9ec6d6e93c1146](https://github.com/supabase/auth/commit/cb79a7414e8b2bff30113bdf2b9ec6d6e93c1146) · [internal/api/token_oidc.go](https://github.com/supabase/auth/blob/cb79a7414e8b2bff30113bdf2b9ec6d6e93c1146/internal/api/token_oidc.go)

### 何が問題だったか

2022年はエラー応答から同一の誤った識別子が生まれた。2023年と2026年は外部のトークンを誰の証明として扱うかが問題になった。署名の正しさを確かめても、自社が信頼した発行者か、対象アプリ向けか、同じ主体かを取り違えれば、その後の `auth.uid()` による行認可まで別人のものになる。

### 上流で確認した実コード

1. 外部APIの共通処理は `res.StatusCode < http.StatusOK || res.StatusCode >= http.StatusMultipleChoices` ならエラーを返し、その後でJSONをデコードする。2022年の変更時とファイルの位置が異なる。[provider.go L164–184](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/provider/provider.go#L164-L184)
2. IDトークンのApple分岐ではトークンから検出した発行者を `IsAppleIssuer` に通す。Azure分岐ではMicrosoftの許可された発行元の接頭辞を検査する。両方とも別途指定したissuerがあれば検出値と照合し、許容クライアントIDを設定から集める。旧来の自由指定分岐には `slices.Contains(config.External.AllowedIdTokenIssuers, p.Issuer)` がある。[token_oidc.go L45–92](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token_oidc.go#L45-L92)、[token_oidc.go L163–185](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token_oidc.go#L163-L185)
3. Appleはパーサー側で `SkipIssuerCheck` と `SkipClientIDCheck` を指定するため、前段のissuer検査と後段の `aud` 照合を一組で読む必要がある。nonce検査も設定と有無に依存し、両方があるときは入力のSHA-256と比較する。[token_oidc.go L240–260](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token_oidc.go#L240-L260)、[token_oidc.go L278–306](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token_oidc.go#L278-L306)
4. 既存IDの取得は `FindIdentityByIdAndProvider(tx, sub, providerName)`。既存IDによる同定と後段のメール照合を分けている。[linking.go L69–110](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/linking.go#L69-L110)

### 設計判断とトレードオフ

複数プロバイダーを扱うほど、共通の検査とプロバイダー固有の例外を同時に保守する必要がある。自製品では発行者・クライアント・必要ならIdPテナントの組を構成管理し、外部IDと自社内ユーザーの対応を一意に保つ。Azureの一般的な発行元の判定だけで、自社の契約組織への所属までは確定できない。実IdPの設定・鍵更新時の挙動は未確認。

### 検証テスト方法

**上流テストあり**　[token_oidc_test.go L100–170](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token_oidc_test.go#L100-L170) に `TestGetProviderAppleWithIncorrectIssuer`、`TestGetProviderAzureWithNonAzureTokenIssuer`、`TestGetProviderAppleWithNonAppleIssuerInToken` がある。検査対象はプロバイダー選択。2022年の非2xxと2023年の自由指定を各修正時点で直接覆った専用テストは未確認。

**自製品向けの受入条件**

1. 固定した疑似IdPで成功応答、非2xxのJSON、主体ID欠落を比較する。失敗時にセッション、外部ID行、組織所属の増減がないことを確認する。
2. テスト用の信頼設定についてissuer・対象アプリ・テナント・必須nonceのいずれかが不一致なら拒否する。同じ文字列の `sub` を返す別発行者の利用者に、元の組織の行もファイルも見せない。
3. 発行者設定を更新する際は、既存の連携IDを発行者別に集計し、意図しない所属の移動がゼロであることを確認する。実トークンは保管しない。

**普遍原則**　RLSの利用者IDは認証結果を引き継ぐ。外部応答の成功、発行者、宛先、主体を確かめてから内部IDに対応付ける。

<a id="pe-0157"></a>

## PE-0157　OAuthの戻り先、使用済みstate、PKCEのコード交換を別々に検証する

**領域タグ**　Supabase / RLS / Auth / OAuth / PKCE / Open Redirect　｜　**重要度**　High　｜　**公開前必須度**　P0

**出典**　[supabase/auth](https://github.com/supabase/auth)　｜　指定されたAuthのGHSA 4件に直接の該当なし。メールリンクのホスト検査はPE-0158。

- OAuthのPKCE導入　[PR #891](https://github.com/supabase/auth/pull/891) · [cf47ec2d356e63d976b2b9338f3bc5ae29db3a0e](https://github.com/supabase/auth/commit/cf47ec2d356e63d976b2b9338f3bc5ae29db3a0e) · [internal/api/external.go](https://github.com/supabase/auth/blob/cf47ec2d356e63d976b2b9338f3bc5ae29db3a0e/internal/api/external.go)
- 戻り先の同一オリジン判定　[PR #2479](https://github.com/supabase/auth/pull/2479) · [26adce254d2119a59e72454364a079d88b43a00f](https://github.com/supabase/auth/commit/26adce254d2119a59e72454364a079d88b43a00f) · [internal/utilities/request.go](https://github.com/supabase/auth/blob/26adce254d2119a59e72454364a079d88b43a00f/internal/utilities/request.go)
- 使用済みstateの拒否　[PR #2483](https://github.com/supabase/auth/pull/2483) · [88dcb2d290a7c06cfff707ddf918b08f25ec141c](https://github.com/supabase/auth/commit/88dcb2d290a7c06cfff707ddf918b08f25ec141c) · [internal/api/external.go](https://github.com/supabase/auth/blob/88dcb2d290a7c06cfff707ddf918b08f25ec141c/internal/api/external.go)、[internal/models/flow_state.go](https://github.com/supabase/auth/blob/88dcb2d290a7c06cfff707ddf918b08f25ec141c/internal/models/flow_state.go)

### 何が問題だったか

ログインを開始したブラウザー、認証後に戻す場所、認可コードを利用できるクライアントは、それぞれ別の検査対象になる。PR #2483はユーザーが既に紐づいたPKCEのフローを再使用させない変更。戻り先の制約と、同一コードを同時交換したときの挙動には別の検査が要る。

### 上流で確認した実コード

- 開始時に戻り先とチャレンジをフローへ格納し、生成したIDをOAuthの `state` にする。`GetReferrer` は入力の戻り先、HTTP Referer、設定の `SiteURL` の順で選ぶ。同一サイトについてscheme・hostname・portを比較し、ローカルのポート例外、IPの判定、フラグメントを除いた許可パターン判定も持つ。[external.go L64–68](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/external.go#L64-L68)、[external.go L107–134](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/external.go#L107-L134)、[request.go L75–138](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/utilities/request.go#L75-L138)
- コールバックは期限と使用済み状態を検査し、PKCEではトランザクション内で `FindFlowStateByIDForUpdate` を呼び、`flowState.UserID != nil` を再検査してからユーザーと発行時刻を記録する。SQLの `FOR UPDATE SKIP LOCKED` により競合時は行なしに見える場合がある。[external.go L569–605](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/external.go#L569-L605)、[external.go L233–248](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/external.go#L233-L248)、[flow_state.go L170–185](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/flow_state.go#L170-L185)
- コード交換時はコードと検証子の必須・期限・紐づく利用者を確認し、`flowState.VerifyPKCE(params.CodeVerifier)`、発行、`tx.Destroy(flowState)` と進む。共通関数にはS256とplainがある。Magic Linkは発行時刻がある場合にそこを期限の起点とする。[token.go L299–352](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token.go#L299-L352)、[pkce.go L16–31](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/security/pkce.go#L16-L31)、[flow_state.go L203–215](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/flow_state.go#L203-L215)

### 設計判断とトレードオフ

自製品の本番WebではHTTPSの固定コールバックとS256に絞る。開発用やネイティブアプリ向けの例外は環境別に管理する。自サイト内の中継ページがさらに外へ転送する場合も最終到達先まで検査する。ロックを長く持つと並行処理が遅れるため、コード消費とセッション発行の一意性をDBで保証する。固定版の並行交換時の実測は未確認。

### 検証テスト方法

**上流テストあり**　[external_test.go L661–708](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/external_test.go#L661-L708) の `TestPKCEFlowStateReuseRejected` は同じstateの2回目のコールバックでエラーを確認する。[request_test.go L13–45](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/utilities/request_test.go#L13-L45) の `TestIsRedirectURLValidSameOrigin` と [token_test.go L336–389](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token_test.go#L336-L389) の `TestTokenPKCEGrantFailure` もある。後者の期待値は一律404で、検証子の比較に到達した証拠にはならない。直列のコールバック再送と並行交換は異なる試験。

**今回の確認**　[pkce_test.go L9–120](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/security/pkce_test.go#L9-L120) の12組から方式、検証子、チャレンジ、期待値を抽出し、S256をSHA-256とパディングなしBase64URL、plainを文字列比較で独立に再計算した。成功5、失敗7が全件一致。両方空のplainは関数単体では一致するがAPI入口では空の検証子を拒否する。Go本体は実行していない。

**自製品向けの受入条件**

1. 本番の許可先、異なるscheme・port、未登録の戻り先、失敗画面のそれぞれで最終遷移先を記録する。認可コードや検証子が未許可のオリジン、Referer、アクセスログに出ない。
2. 無効・期限切れ・使用済みのstate、別ブラウザーの検証子では新しいセッションを作らない。正常なS256フローでは意図した組織に一度だけログインできる。
3. 疑似IdPで同時コールバックと同時コード交換を別試験にする。成功した発行は各フローで最大1回、再試行しても別人への紐づけや2個目のセッションがないことをDBで確認する。

**普遍原則**　遷移先を制限し、開始したフローとコードを一度だけ消費させる。コールバックとトークン交換の双方で重複を試験する。

<a id="pe-0158"></a>

## PE-0158　認証メールの送り先と、OTPで確認したアカウントを一致させる

**領域タグ**　Supabase / RLS / Auth / Email Link / OTP / Account Linking　｜　**重要度**　Critical　｜　**公開前必須度**　P0

**出典**　[supabase/auth](https://github.com/supabase/auth)　｜　[GHSA-3529-5m8x-rpv3](https://github.com/supabase/auth/security/advisories/GHSA-3529-5m8x-rpv3) はメールのホストに対応。OTPと連携の変更は別の防御策。

- 外部ホストの検査　[PR #1808](https://github.com/supabase/auth/pull/1808) · [4f6a4617074e61ba3b31836ccb112014904ce97c](https://github.com/supabase/auth/commit/4f6a4617074e61ba3b31836ccb112014904ce97c) · [internal/api/middleware.go](https://github.com/supabase/auth/blob/4f6a4617074e61ba3b31836ccb112014904ce97c/internal/api/middleware.go)
- 一回用トークンを参照するOTP経路　[PR #2788](https://github.com/supabase/auth/pull/2788) · [2c2acf6fc9ab9ccdf4640ded5599187ad38ed845](https://github.com/supabase/auth/commit/2c2acf6fc9ab9ccdf4640ded5599187ad38ed845) · [internal/api/verify_ott.go](https://github.com/supabase/auth/blob/2c2acf6fc9ab9ccdf4640ded5599187ad38ed845/internal/api/verify_ott.go)
- 重複する未確認メールの扱い　[PR #2945](https://github.com/supabase/auth/pull/2945) · [deb6d9ea77f7568ec2d233680a4c67f25c4ad4d6](https://github.com/supabase/auth/commit/deb6d9ea77f7568ec2d233680a4c67f25c4ad4d6) · [internal/models/linking.go](https://github.com/supabase/auth/blob/deb6d9ea77f7568ec2d233680a4c67f25c4ad4d6/internal/models/linking.go)、[internal/api/external.go](https://github.com/supabase/auth/blob/deb6d9ea77f7568ec2d233680a4c67f25c4ad4d6/internal/api/external.go)

### 何が問題だったか

パスワード復旧を通して、リンクの発行先、クリック後の戻り先、どのIDに資格を付与するかが連続して決まる。2024年の告知は転送ヘッダーを経由してリンク先ホストが変わる問題だった。一方、未確認の外部メールを扱うPR #2945は、別ユーザーを作り得る既存挙動の改善である。既存アカウントへの不正統合が実際に起きたとする告知ではない。

### 上流で確認した実コード

- メールの基準URLは `Mailer.ExternalHosts` にある転送ホストまたは要求URLのホストだけを採る。通常はHTTPSで、localhostにはHTTPの例外がある。未一致なら `config.API.ExternalURL` に戻る。画面遷移に使うPE-0157の `SiteURL` と役割が違う。[middleware.go L313–351](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/middleware.go#L313-L351)、[middleware.go L381–390](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/middleware.go#L381-L390)、[request.go L75–88](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/utilities/request.go#L75-L88)
- トークンハッシュ経路は用途に応じて確認用・復旧用・メール変更用を選ぶ。数値コード等を照合する経路では `EnableOTTAsSourceOfTruth` が有効な場合に別表を使う。`ott.IsExpired()` と用途を確認し、利用者のaudienceやメール変更の旧・新アドレスも照合する。`EmailOTPVerification` のように許容型が複数の用途もある。[verify.go L651–676](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/verify.go#L651-L676)、[verify.go L706–713](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/verify.go#L706-L713)、[verify_ott.go L134–171](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/verify_ott.go#L134-L171)、[verify_ott.go L212–246](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/verify_ott.go#L212-L246)
- 自動連携では `email.Verified || config.Mailer.Autoconfirm` なら照合候補になる。既存の外部IDがなく確認済み候補もないときは新規作成の判断に進み、重複を記録する。`RejectUnverifiedEmailInUseEnabled` ほかの条件を満たすと `email_exists` でロールバックする。手動連携では既に誰かに紐づく外部IDを拒否する。[linking.go L69–124](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/linking.go#L69-L124)、[external.go L302–312](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/external.go#L302-L312)、[external.go L356–364](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/external.go#L356-L364)、[identity.go L174–195](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/identity.go#L174-L195)

### 設計判断とトレードオフ

複数のメール送信ドメインや自動確認は登録の手間を減らす一方で、プロキシや発行元の設定が本人性を左右する。自製品では入口で外部由来の転送ヘッダーを除去して信頼できる値だけを設定する。既存利用者への統合には既存側での再認証を求め、案内文から他人の登録の有無を推定されにくくする。送信済みメールや実プロキシの状態は未確認。

### 検証テスト方法

**上流テストあり**　`TestIsValidExternalHost` が許可リストと代替URLを検査する。[middleware_test.go L191–232](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/middleware_test.go#L191-L232)。[one_time_token_expiry_test.go L44–68](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/one_time_token_expiry_test.go#L44-L68) はメール用の復旧トークンの期限設定、[verify_ott_parity_test.go L96–104](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/verify_ott_parity_test.go#L96-L104) は期限切れ登録コードの拒否を検査する。`TestExpiredRecoveryToken` は [verify_test.go L450–471](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/verify_test.go#L450-L471) では `signup` を指定し303だけを検査するため、復旧コード再利用の拒否までは裏付けない。一回性と識別子の紐づけは [verify_ott_parity_test.go L453–488](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/verify_ott_parity_test.go#L453-L488)、[verify_ott_parity_test.go L632–695](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/verify_ott_parity_test.go#L632-L695)。[external_test.go L99–144](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/external_test.go#L99-L144) は登録前Hookが呼ばれず、余分なユーザー・外部IDが残らないことまで確認する。

**自製品向けの受入条件**

1. テスト用プロキシとメール受け箱を通し、登録・復旧・メール変更のリンクを解析する。未承認ホストが入力されても許可したHTTPSホストだけを使い、確認後の転送先も許可範囲に収まる。
2. 正しい利用者と用途で1回のみ成功させ、期限切れ、使用後、別宛先、別audience、復旧用と変更用の取り違えを拒否する。送信と照合の両方で試行制限を検査する。旧・新メール両方の承認を要求する設定では片方だけで変更しない。
3. 既存アドレスと一致する未確認ID、既に別人に紐づくIDは既存権限を得ない。新旧IDの関連、組織所属、ファイル所有者が変わらないことを確認する。誤発行を検知したら対象メールのホストと時刻から範囲を特定し、PE-0155の失効手順を適用する。

**普遍原則**　認証リンクのホスト、確認した宛先、連携対象の利用者をそれぞれ確定する。メール文字列の一致だけで所有権を移さない。

<a id="pe-0159"></a>

## PE-0159　MFAの成功と解除をセッション・JWT・RLSまで反映する

**領域タグ**　Supabase / RLS / Auth / MFA / TOTP / WebAuthn / AAL / Rate Limit　｜　**重要度**　Critical　｜　**公開前必須度**　P0

**出典**　[supabase/auth](https://github.com/supabase/auth)　｜　指定4件に直接対応するGHSAなし。[GHSA-v36f-qvww-8w8m](https://github.com/supabase/auth/security/advisories/GHSA-v36f-qvww-8w8m) のMFA推奨に関連。

- 重要な利用者情報の更新に必要なAAL　[PR #1766](https://github.com/supabase/auth/pull/1766) · [25d98743f6cc2cca2b490a087f468c8556ec5e44](https://github.com/supabase/auth/commit/25d98743f6cc2cca2b490a087f468c8556ec5e44) · [internal/api/user.go](https://github.com/supabase/auth/blob/25d98743f6cc2cca2b490a087f468c8556ec5e44/internal/api/user.go)
- WebAuthnのMFA対応　[PR #1775](https://github.com/supabase/auth/pull/1775) · [8cc2f0e14d06d0feb56b25a0278fda9e213b6b5a](https://github.com/supabase/auth/commit/8cc2f0e14d06d0feb56b25a0278fda9e213b6b5a) · [internal/api/mfa.go](https://github.com/supabase/auth/blob/8cc2f0e14d06d0feb56b25a0278fda9e213b6b5a/internal/api/mfa.go)
- MFA成功時の更新世代　[PR #2284](https://github.com/supabase/auth/pull/2284) · [2a3866854fe7cb58a6cb84e7a82ce5d07bb920ee](https://github.com/supabase/auth/commit/2a3866854fe7cb58a6cb84e7a82ce5d07bb920ee) · [internal/api/token.go](https://github.com/supabase/auth/blob/2a3866854fe7cb58a6cb84e7a82ce5d07bb920ee/internal/api/token.go)
- 解除時のAMR削除　[PR #2615](https://github.com/supabase/auth/pull/2615) · [dfe62d0fcc047099614c2eaff4b4d20d807671d9](https://github.com/supabase/auth/commit/dfe62d0fcc047099614c2eaff4b4d20d807671d9) · [internal/models/factor.go](https://github.com/supabase/auth/blob/dfe62d0fcc047099614c2eaff4b4d20d807671d9/internal/models/factor.go)

### 何が問題だったか

AALはセッションの認証強度、AMRは使った認証方法の履歴である。PR #2615によると、解除時に要素の種類をそのままAMRの削除条件に使うと、TOTPで一致しても電話やWebAuthnで記録が残った。MFAを登録済みという事実も、いまの要求が二段階目を完了したことの証明にはならない。

### 上流で確認した実コード

- 検証は要素に結びつくチャレンジを探し、使用済み・IP不一致・期限切れを検査する。TOTPは30秒周期、前後1ステップ、6桁で検証し、成功時にチャレンジとセッションを更新する。WebAuthnは保存したセッションデータで登録と認証を分け、`CreateCredential` または `ValidateLogin` を呼ぶ。[mfa.go L640–658](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/mfa.go#L640-L658)、[mfa.go L692–715](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/mfa.go#L692-L715)、[mfa.go L768–801](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/mfa.go#L768-L801)、[mfa.go L978–1017](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/mfa.go#L978-L1017)、[mfa.go L1047–1064](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/mfa.go#L1047-L1064)
- MFA成功時のv2更新カウンターは `counter := *session.RefreshTokenCounter + 2`。PE-0155の「一世代前」の救済条件から昇格前の値を外す意図がコメントにある。低いAALのセッション削除SQLには `oauth_client_id IS NULL` が付く。すべての経路の即時失効はここから断定できない。[token.go L405–428](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token.go#L405-L428)、[sessions.go L355–361](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/sessions.go#L355-L361)
- `HasMFAEnabled` は確認済みの要素があるかを判定する。該当時のパスワード・メール・電話の変更、要素の追加や確認済み要素の解除にはAAL2の検査がある。解除処理は `factor.DowngradeSessionsToAAL1(tx)` を呼び、要素種別をAMRの方式に変換して削除する。[user.go L1067–1075](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/user.go#L1067-L1075)、[user.go L106–109](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/user.go#L106-L109)、[mfa.go L107–133](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/mfa.go#L107-L133)、[mfa.go L1140–1168](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/mfa.go#L1140-L1168)、[factor.go L432–463](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/factor.go#L432-L463)
- challengeとverifyには別々のリミッターを割り当てる。初期化は同じ設定を毎秒の率に換算し、それぞれ `SetBurst(30)` を指定する。[api.go L310–330](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/api.go#L310-L330)、[apilimiter.go L207–215](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/apilimiter/apilimiter.go#L207-L215)

### 設計判断とトレードオフ

自製品では所属条件に加えて機微操作にAAL2を要求する。RLSで追加するなら、適用対象の許可ポリシーを残したうえで制限ポリシーにする。許可ポリシーを1本足すだけではORで範囲が広がり得る。[PostgreSQLのポリシー合成規則](https://www.postgresql.org/docs/current/sql-createpolicy.html) と [SupabaseのMFA仕様](https://supabase.com/docs/guides/auth/auth-mfa)を参照。復旧経路と試行制限の設計には正当な利用者の締め出しも考慮する。実機WebAuthn、複数プロセス合算の制限、古いJWTの失効時間は未確認。

### 検証テスト方法

**上流テストあり**　[mfa_test.go L521–550](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/mfa_test.go#L521-L550) はTOTPの正常・期限切れ・誤コード、[mfa_test.go L722–746](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/mfa_test.go#L722-L746) は更新後のAAL、[mfa_test.go L781–796](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/mfa_test.go#L781-L796) はWebAuthnチャレンジの成功、[factor_test.go L140–207](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/factor_test.go#L140-L207) は電話・WebAuthn・TOTPの降格とAMR削除を扱う。[mfa_test.go L368–377](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/mfa_test.go#L368-L377) の `AAL2RequiredToUpdatePasswordAfterEnrollment` はメソッド名に `Test` 接頭辞がないため、自動実行される回帰テストとしては数えない。

**自製品向けの受入条件**

1. 登録済みでもAAL1なら、直接API、RLSで保護した行、機密ファイルのURL発行を拒否する。TOTPとWebAuthnの成功後は対象組織内に限って許可する。期限切れ・使用済みチャレンジは拒否する。
2. 昇格直前の更新資格、解除直後の既存JWT、更新後JWTを分けて検査する。解除後の関連セッションはAAL1で、削除した方法がAMRに戻らない。旧資格だけで高リスク操作を継続できない。
3. 試験用の閾値でchallengeとverifyの両経路の超過を検査する。複数インスタンス経由でも定めた総量を超えず、制限と復帰を観測でき、別ユーザーへの影響と復旧手段を記録できる。

**普遍原則**　要素の登録、現在のセッション強度、各操作の必要強度を分ける。昇格、解除、更新のどの順でも要求した強度が保たれるかを試す。

<a id="pe-0160"></a>

## PE-0160　匿名ユーザーの昇格とAuth Hookの出力を別々に認可する

**領域タグ**　Supabase / RLS / Auth / Custom Access Token Hook / JWT / Anonymous　｜　**重要度**　Critical　｜　**公開前必須度**　P0

**出典**　[supabase/auth](https://github.com/supabase/auth)　｜　Authの指定4件に直接対応するGHSAなし。下流のDBロールに関係するのはStorageの [GHSA-fgvp-cqg6-q8h2](https://github.com/supabase/storage/security/advisories/GHSA-fgvp-cqg6-q8h2)。

- 匿名サインインとID連携　[PR #1460](https://github.com/supabase/auth/pull/1460) · [130df165270c69c8e28aaa1b9421342f997c1ff3](https://github.com/supabase/auth/commit/130df165270c69c8e28aaa1b9421342f997c1ff3) · [internal/api/identity.go](https://github.com/supabase/auth/blob/130df165270c69c8e28aaa1b9421342f997c1ff3/internal/api/identity.go)
- Hookの必須セッションID　[PR #1360](https://github.com/supabase/auth/pull/1360) · [31222d5ad997bad1ea4e6509480c15eab8f4745a](https://github.com/supabase/auth/commit/31222d5ad997bad1ea4e6509480c15eab8f4745a) · [internal/hooks/auth_hooks.go](https://github.com/supabase/auth/blob/31222d5ad997bad1ea4e6509480c15eab8f4745a/internal/hooks/auth_hooks.go)
- Hookの匿名フラグ　[PR #1667](https://github.com/supabase/auth/pull/1667) · [f9df65c91e226084abfa2e868ab6bab892d16d2f](https://github.com/supabase/auth/commit/f9df65c91e226084abfa2e868ab6bab892d16d2f) · [internal/hooks/auth_hooks.go](https://github.com/supabase/auth/blob/f9df65c91e226084abfa2e868ab6bab892d16d2f/internal/hooks/auth_hooks.go)

### 何が問題だったか

[匿名サインインの公式仕様](https://supabase.com/docs/guides/auth/auth-anonymous)では匿名ユーザーも `authenticated` ロールを使う。未ログインの `anon` とは区別される。「ログイン済みなら組織文書を閲覧可」という判定には匿名ユーザーも含まれる。さらにカスタムHookが変更した値は、署名後には下流のRLSやStorageが信頼する材料になる。

### 上流で確認した実コード

- 匿名登録でもユーザーとトークンを作る。通常の変更ではメール確認処理が `user.IsAnonymous = false` を保存する。自動確認が有効な場合はメール追加から同じ確認処理を直接呼ぶ分岐もある。外部IDの連携には別経路がある。[anonymous.go L27–53](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/anonymous.go#L27-L53)、[verify.go L621–630](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/verify.go#L621-L630)、[user.go L251–267](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/user.go#L251-L267)、[identity.go L199–224](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/identity.go#L199-L224)
- 発行サービスはユーザーとセッションから `sub`、`role`、`session_id`、`aal`、`is_anonymous` 等を組み立てる。Hook有効時は `InvokeHook` → `validateTokenClaims(output.Claims)` → `gotrueClaims = jwt.MapClaims(output.Claims)` → `SignJWT` と処理する。返却されたclaimsが署名対象になる。[service.go L713–757](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service.go#L713-L757)、[v0hooks.go L189–211](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/hooks/v0hooks/v0hooks.go#L189-L211)
- 検査はJSON Schemaを使う。固定版の `required` には `session_id` と `is_anonymous` があり、`role` と `aal` のプロパティ定義は文字列。ユーザー情報更新で `app_metadata` は管理者を要求する。[service.go L1004–1029](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service.go#L1004-L1029)、[service.go L1033–1095](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service.go#L1033-L1095)、[user.go L100–115](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/user.go#L100-L115)

### 設計判断とトレードオフ

自製品のHookは、管理された所属テーブルを読み、許可した追加クレームだけを生成する。ユーザー編集可能なプロフィールを組織管理者判定に使わない。JWTに所属情報を入れると読取回数を減らせるが、除名から更新まで古い権限が残る。退会や課金管理など即時反映が必要な操作は最新の所属で再判定する。各環境のHook権限、タイムアウト、匿名データの移管方針は未確認。

### 検証テスト方法

**上流テストあり**　[token_test.go L698–750](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token_test.go#L698-L750) の `TestCustomAccessToken` は追加クレーム、必須role削除の失敗、任意メタデータ削除を扱う。[anonymous_test.go L87–126](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/anonymous_test.go#L87-L126)、[anonymous_test.go L150–212](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/anonymous_test.go#L150-L212) の `TestConvertAnonymousUserToPermanent` は確認前の匿名状態と確認後の同一ユーザーIDを検査する。

**今回の確認**　固定版の `MinimumViableTokenSchema` をJSONとして読み、必須10項目を照合した。`is_anonymous` は必須一覧にあり、このスキーマの `properties` には個別の型定義がない。[公式Hook仕様](https://supabase.com/docs/guides/auth/auth-hooks/custom-access-token-hook)が必須とする `iss` も、この `required` 配列にはない。これは単一スキーマの静的確認であり、発行処理全体や配備先での許容を示さない。

**自製品向けの受入条件**

1. 未ログイン、匿名サインイン、確認待ち、確認後の非会員、組織会員を用意する。自分の下書きと組織共有ファイルを別々に検査し、確認完了だけで組織の読取・一覧・署名権限が増えない。
2. Hookの単体検査で入力と出力の主体・発行者・対象・期限・セッション・AAL・匿名性・ロールを比較する。必須項目の欠落、型違い、許可外のロール、Hook失敗時には権限を付けず、拒否理由だけを記録する。
3. 匿名からの移行後は新JWTと旧JWTの両方でアクセスを検査する。所有データは同じ利用者に一度だけ引き継ぎ、既存会員との統合は双方の権利を確認するまで保留する。

**普遍原則**　署名する直前の値を権限設定としてレビューする。本人確認、匿名解除、組織参加、管理者昇格は別の状態遷移として扱う。

<a id="pe-0161"></a>

## PE-0161　JWTのロールを検査し、プール接続の権限をトランザクション内に閉じる

**領域タグ**　Supabase / RLS / Storage / PostgreSQL RLS / Transaction Pooling / JWT　｜　**重要度**　Critical　｜　**公開前必須度**　P0

**出典**　[supabase/storage](https://github.com/supabase/storage)　｜　[GHSA-fgvp-cqg6-q8h2](https://github.com/supabase/storage/security/advisories/GHSA-fgvp-cqg6-q8h2)。プール再利用と入れ子処理は同じ認可経路で別途確認した。

- 予約されたロール値を拒否　[PR #1660](https://github.com/supabase/storage/pull/1660) · [55f335fb9dc50d2ff8673f9428873d05bacd127b](https://github.com/supabase/storage/commit/55f335fb9dc50d2ff8673f9428873d05bacd127b) · [src/internal/database/postgres/scope.ts](https://github.com/supabase/storage/blob/55f335fb9dc50d2ff8673f9428873d05bacd127b/src/internal/database/postgres/scope.ts)
- サービス用アダプターを重ねた際の呼出者保持　[PR #1372](https://github.com/supabase/storage/pull/1372) · [57e20c2f430755d5260e3a8a545d4f4f472c072e](https://github.com/supabase/storage/commit/57e20c2f430755d5260e3a8a545d4f4f472c072e) · [src/storage/database/pg.ts](https://github.com/supabase/storage/blob/57e20c2f430755d5260e3a8a545d4f4f472c072e/src/storage/database/pg.ts)
- 構成に応じたDB管理ロールの拒否　[PR #1661](https://github.com/supabase/storage/pull/1661) · [6a56aacbc6fb02072b56cb879f8e06580b91967f](https://github.com/supabase/storage/commit/6a56aacbc6fb02072b56cb879f8e06580b91967f) · [src/internal/database/postgres/scope.ts](https://github.com/supabase/storage/blob/6a56aacbc6fb02072b56cb879f8e06580b91967f/src/internal/database/postgres/scope.ts)
- 利用者コンテキストの切替　[PR #1817](https://github.com/supabase/storage/pull/1817) · [1b52333a1d5211eedf9d40c4e514e133143eff12](https://github.com/supabase/storage/commit/1b52333a1d5211eedf9d40c4e514e133143eff12) · [src/storage/database/pg.ts](https://github.com/supabase/storage/blob/1b52333a1d5211eedf9d40c4e514e133143eff12/src/storage/database/pg.ts)、[src/internal/database/pg-connection.ts](https://github.com/supabase/storage/blob/1b52333a1d5211eedf9d40c4e514e133143eff12/src/internal/database/pg-connection.ts)

### 何が問題だったか

署名されたクレームでも、DBがその文字列をどう解釈するかは別問題である。告知の成立条件は信頼する発行者が予約値を発行し、接続ユーザーが所有者としてRLSを免れる等の条件がそろうこと。別の問題として、プールの物理接続を次の顧客に回した際や、同じ処理の途中で特権照会をした際に、元の利用者の権限へ戻す必要がある。

### 上流で確認した実コード

- 初期マイグレーションには `storage.objects` のRLS有効化、ロールを導入する場合のサービスロールの `bypassrls` と所有者の設定が含まれる。表所有者が通常RLSの対象外になる仕組みと、ロール属性による適用除外は別である。[0002-storage-schema.sql L20–34](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/migrations/tenant/0002-storage-schema.sql#L20-L34)、[0002-storage-schema.sql L106–108](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/migrations/tenant/0002-storage-schema.sql#L106-L108)、[0002-storage-schema.sql L180–203](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/migrations/tenant/0002-storage-schema.sql#L180-L203)。[PostgreSQLの行セキュリティ](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
- 接続オブジェクトでは `options.user.payload.role || 'anon'` を使う。SQL生成前に `if (role === 'none')` で403。別途、マルチテナント構成かつ拒否設定が有効な場合にDB管理ロールを拒否する。カスタムロールをどこまで認めるかは別途決める。[pg-connection.ts L613–622](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/internal/database/pg-connection.ts#L613-L622)、[scope.ts L59–87](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/internal/database/postgres/scope.ts#L59-L87)。[SET ROLEの仕様](https://www.postgresql.org/docs/current/sql-set-role.html)
- `setScope(tnx)` は同じトランザクションの `tnx.query` で文を実行する。実際のSQL断片は `set_config('role', $1, true)`、`set_config('request.jwt.claim.sub', $3, true)`、`set_config('request.jwt.claims', $4, true)`。ヘッダー、method、path、操作名も同じ文で設定する。第3引数の `true` により、その設定はトランザクション内だけで有効になる。[pg-connection.ts L757–779](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/internal/database/pg-connection.ts#L757-L779)、[scope.ts L15–34](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/internal/database/postgres/scope.ts#L15-L34)。[set_configの仕様](https://www.postgresql.org/docs/current/functions-admin.html)
- `withTransaction` は親がなければトランザクションを開始する。入れ子のロール切替はsavepoint内で行い、成功なら親の設定を戻してから解放する。失敗ならsavepointへ戻し、追跡している状態も復元する。COMMIT・ROLLBACKの失敗時はエラー付きで接続を返す。[pg.ts L284–352](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/database/pg.ts#L284-L352)、[pg.ts L409–415](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/database/pg.ts#L409-L415)、[pg-connection.ts L518–553](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/internal/database/pg-connection.ts#L518-L553)

### 設計判断とトレードオフ

[PgBouncerのTransaction Pooling](https://www.pgbouncer.org/features.html)はトランザクション終了で接続を返す。自製品では同じ接続で明示的にトランザクションを開始し、`SET LOCAL role` に相当する設定と検証済みクレームの設定を済ませてから、RLS対象の処理、確定または取消しまでを行う。リクエスト単位の `SET` や別接続への設定分散を避ける。ローカル設定の終了後には元のセッション設定が再び効くため、元の権限も最小にする。[SETとsavepointの仕様](https://www.postgresql.org/docs/current/sql-set.html)

入れ子のロールが同じ場合に再設定を省く処理があるので、同じ `authenticated` でも異なる主体を一つのトランザクションに混在させない。DB往復は増えるが、本人の権限での判定を特権処理より先に置く。実際の接続ユーザー、所有者、`FORCE ROW LEVEL SECURITY`、プーラー設定は未確認。

### 検証テスト方法

**上流テストあり**　[scope.test.ts L62–79](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/internal/database/postgres/scope.test.ts#L62-L79) が予約値と通常ロールを区別する。[jwt-role.test.ts L95–129](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/jwt-role.test.ts#L95-L129)、[jwt-role.test.ts L147–206](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/jwt-role.test.ts#L147-L206) は読取・アップロード・バケット作成に加えて `current_user` と `row_security_active`、TUSとS3の拒否を扱う。[storage-pg-db.test.ts L464–522](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/storage-pg-db.test.ts#L464-L522) は二重の権限切替と失敗後の復元を検査する。[object-versioning-rls.test.ts L191–197](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/object-versioning-rls.test.ts#L191-L197)、[object-versioning-rls.test.ts L342–367](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/object-versioning-rls.test.ts#L342-L367) には所有者条件とコピー先の `WITH CHECK` がある。

**今回の確認**　SQL組立て関数で4条件を確認。予約値の拒否、設定有効時の管理ロール拒否、値のバインド順、生成した文の全設定がトランザクション内に限定されること。実DBへの適用、同一接続再利用の実測は含まない。

**自製品向けの受入条件**

1. テスト用プールの接続上限を1にし、同じロールのA→B→未ログインを順に処理する。正常終了、明示的取消し、SQLエラー、キャンセルをそれぞれ挟む。同一バックエンドの再利用を識別し、Bの設定前にAの識別子が残らず、設定後にBだけの行が見える。新規接続に替わった回は再利用成功の回数に含めない。
2. 検査用の同一トランザクション内で `pg_backend_pid()`、`current_user`、`session_user`、`row_security_active('storage.objects')` と、`current_setting('request.jwt.claims', true)` から取り出した主体の一致だけを記録する。特権照会を成功・失敗させた直後も親の利用者に戻り、復元不能時は処理を中止し接続を破棄する。
3. 実際のRLSで組織AからBへの読取・一覧・新規作成・上書き・移動・削除を拒否する。`USING` で既存行、`WITH CHECK` で作成・更新後の行を検査し、別の許可ポリシーとの合成後も越境0件とする。

**普遍原則**　署名済みのロールとDBの実効ロールを照合する。接続を貸し出すたびに主体を設定し、例外処理を含めて権限の復元を検査する。

<a id="pe-0162"></a>

## PE-0162　非公開ファイルの署名URLに、操作・対象・鍵・配信期限を結び付ける

**領域タグ**　Supabase / RLS / Storage / Signed URL / Bucket / CORS / CDN　｜　**重要度**　Critical　｜　**公開前必須度**　P0

**出典**　[supabase/storage](https://github.com/supabase/storage)　｜　Storageの指定5件にREST署名URLそのものの独立した告知なし。署名の用途に関係する [GHSA-8rrf-w776-x75g](https://github.com/supabase/storage/security/advisories/GHSA-8rrf-w776-x75g) はTUS、[GHSA-3m3f-pjv4-x2fp](https://github.com/supabase/storage/security/advisories/GHSA-3m3f-pjv4-x2fp) はS3に対応。

- 用途の検査　[PR #1135](https://github.com/supabase/storage/pull/1135) · [4e15308493ad648e42e17b2bfbfa8e7af0ff12c0](https://github.com/supabase/storage/commit/4e15308493ad648e42e17b2bfbfa8e7af0ff12c0) · [src/storage/object.ts](https://github.com/supabase/storage/blob/4e15308493ad648e42e17b2bfbfa8e7af0ff12c0/src/storage/object.ts)
- 有効期限クレームの必須化　[PR #1790](https://github.com/supabase/storage/pull/1790) · [249d612fa6bfc050d5de4345b26d835ad7e62e56](https://github.com/supabase/storage/commit/249d612fa6bfc050d5de4345b26d835ad7e62e56) · [src/storage/object.ts](https://github.com/supabase/storage/blob/249d612fa6bfc050d5de4345b26d835ad7e62e56/src/storage/object.ts)
- URL署名用の検証鍵を分離　[PR #1808](https://github.com/supabase/storage/pull/1808) · [e73393d5c06f3867d70f76f1c0fbd2b19fe6fac4](https://github.com/supabase/storage/commit/e73393d5c06f3867d70f76f1c0fbd2b19fe6fac4) · [src/internal/auth/jwt.ts](https://github.com/supabase/storage/blob/e73393d5c06f3867d70f76f1c0fbd2b19fe6fac4/src/internal/auth/jwt.ts)

### 何が問題だったか

非公開バケットでも、読み出し用の署名URLを持つ相手は委譲された操作を実行できる。発行時に本人のRLSで許可していても、利用時点で所属が変わることがある。さらにブラウザーやCDNが保持した応答については、オリジンでトークンを再検証する機会がない場合がある。

### 上流で確認した実コード

| 経路 | 固定版で権限が決まる箇所 |
|---|---|
| 公開・通常の取得 | 公開専用経路は `isPublic: true` を要求する。通常のGETでも未認証なら公開性を検査し、公開バケットのオブジェクトは特権で検索する。非公開では呼出者のDBで検索する。[getPublicObject.ts L53–72](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/object/getPublicObject.ts#L53-L72)、[getObject.ts L48–78](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/object/getObject.ts#L48-L78) |
| ダウンロードURLの発行 | `findObject` を先に実行し、任意メタデータから `role`・`upsert`・`owner` を除く。署名には対象URLとdownloadの用途、指定時はバージョンを含める。[object.ts L1888–1930](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/object.ts#L1888-L1930) |
| アップロードURLの発行 | `uploader.canUpload` で作成・上書き条件を確認し、所有者・対象・上書き可否・uploadの用途を署名する。[object.ts L2003–2031](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/object.ts#L2003-L2031) |
| 検証と取得 | URL署名用の鍵集合を使う。鍵IDなしには指定アルゴリズムと共有秘密を使う互換経路がある。用途、`payload.url` とバケット＋キーの一致、有限な数値の `exp` と期限を検査する。署名GETは検証後に特権で検索する。[jwt.ts L397–422](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/internal/auth/jwt.ts#L397-L422)、[jwt.ts L608–622](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/internal/auth/jwt.ts#L608-L622)、[object.ts L2042–2083](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/object.ts#L2042-L2083)、[getSignedObject.ts L58–81](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/object/getSignedObject.ts#L58-L81) |

旧形式でscopeがない場合は `upsert` の有無でアップロード用かを区別する。値が `false` でも「存在する」に当たる。署名応答のrendererは `Expires` を設定し、保存されたCache-Controlのうち `no-transform` を必要に応じて渡す。`Vary` には表現に関する処理がある。[jwt.ts L82–101](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/internal/auth/jwt.ts#L82-L101)、[renderer.ts L172–185](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/renderer/renderer.ts#L172-L185)。[app.ts L32–33](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/app.ts#L32-L33) はCORSをKong側に委ねる意図を示すコメントで、稼働中のゲートウェイ設定を示すものではない。

### 設計判断とトレードオフ

[Storageのアクセス制御](https://supabase.com/docs/guides/storage/security/access-control)では公開読取と一覧・更新の権限を区別している。[Smart CDNの公式説明](https://supabase.com/docs/guides/storage/cdn/smart-cdn)では署名トークンごとにキャッシュが分かれ、トークンの失効・期限切れはエッジ上の応答を直ちに消さない。固定版の応答ヘッダー、実配信のキャッシュ規則、利用者の手元にダウンロード済みの複製を分けて考える。即時停止が必要な資料は認証付き経路で都度判定し、共有キャッシュを使わない設計を優先する。自製品のCDN、ブラウザー、CORSの実測は未確認。

### 検証テスト方法

**上流テストあり**　[object.test.ts L2976–3040](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/object.test.ts#L2976-L3040) と [object.test.ts L3521–3561](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/object.test.ts#L3521-L3561) が用途の混用と互換性、[storage.test.ts L92–142](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/storage.test.ts#L92-L142) が期限欠落・変換時の桁あふれ・正常な将来値を検査する。[signed-routes.test.ts L325–349](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/signed-routes.test.ts#L325-L349)、[signed-routes.test.ts L364–381](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/signed-routes.test.ts#L364-L381)、[signed-routes.test.ts L475–495](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/signed-routes.test.ts#L475-L495) は署名鍵の分離と経路別の許否、[renderer.test.ts L57–63](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/renderer/renderer.test.ts#L57-L63) は署名応答のヘッダーを見る。CDN実機の破棄試験とは別である。

**今回の確認**　用途判定の2関数を5組で実行した。upload、download、scopeもupsertもない旧形式、`upsert: false` の旧形式、未知のscopeが順に「書込のみ、読取のみ、読取のみ、書込のみ、双方不可」と一致した。暗号署名の検証は対象外。

**自製品向けの受入条件**

1. 公開素材と契約書を別バケットに置き、未ログイン・A・Bの通常GET、一覧、署名発行、上書きを確認する。BにAのURLを発行させない。正規URLがBへ転送された場合の利用可否も確認し、転送を許容できない資料は毎回本人を検査する。
2. 正しい鍵・用途・対象・期限を揃えた組だけが成功する。バージョン固定が必要な資料は差替え後も署名した版だけを返す。期限欠落・期限切れ・用途違いでは内容も新しい署名も返さない。
3. キャッシュを温めた後に別組織、別トークン、異なるOrigin、期限後、非公開化後の応答と `Age`・`Vary`・キャッシュ状態を比較する。認証付きの機密応答は共有せず、動的にOriginを返す場合は許可先ごとに分離する。CORS外のクライアントでも同じサーバー認可を適用し、失効目標時刻以後の新規配信を0件にする。

**普遍原則**　URLを発行する権限、URLが委譲する操作、キャッシュから再配信できる期間をそれぞれ制限する。

<a id="pe-0163"></a>

## PE-0163　TUSの再開要求でも署名と保存先を確定してから処理する

**領域タグ**　Supabase / RLS / Storage / TUS / Signed Upload / Multi-tenancy / Path Traversal　｜　**重要度**　Critical　｜　**公開前必須度**　P0

**出典**　[supabase/storage](https://github.com/supabase/storage)　｜　[GHSA-8rrf-w776-x75g](https://github.com/supabase/storage/security/advisories/GHSA-8rrf-w776-x75g)。ファイルバックエンドのパストラバーサル対策は別の変更。

- 署名要否をルートに紐づける　[PR #1492](https://github.com/supabase/storage/pull/1492) · [db42280506a07a165376219b2d6ac7bc92ccdfcc](https://github.com/supabase/storage/commit/db42280506a07a165376219b2d6ac7bc92ccdfcc) · [src/http/routes/tus/lifecycle.ts](https://github.com/supabase/storage/blob/db42280506a07a165376219b2d6ac7bc92ccdfcc/src/http/routes/tus/lifecycle.ts)、[src/http/routes/tus/index.ts](https://github.com/supabase/storage/blob/db42280506a07a165376219b2d6ac7bc92ccdfcc/src/http/routes/tus/index.ts)
- ファイル保存先の検証　[PR #1039](https://github.com/supabase/storage/pull/1039) · [a6ded4fd014830b873fe518cf4f6c0eb6bea1249](https://github.com/supabase/storage/commit/a6ded4fd014830b873fe518cf4f6c0eb6bea1249) · [src/storage/backend/secure-path.ts](https://github.com/supabase/storage/blob/a6ded4fd014830b873fe518cf4f6c0eb6bea1249/src/storage/backend/secure-path.ts)、[src/storage/protocols/tus/file-store.ts](https://github.com/supabase/storage/blob/a6ded4fd014830b873fe518cf4f6c0eb6bea1249/src/storage/protocols/tus/file-store.ts)
- ファイル名とバージョンの分離　[PR #1472](https://github.com/supabase/storage/pull/1472) · [7de38fdff012502a1c128544cb10b667093b4f25](https://github.com/supabase/storage/commit/7de38fdff012502a1c128544cb10b667093b4f25) · [src/storage/protocols/tus/upload-id.ts](https://github.com/supabase/storage/blob/7de38fdff012502a1c128544cb10b667093b4f25/src/storage/protocols/tus/upload-id.ts)

### 何が問題だったか

署名付き再開経路は通常の利用者JWTの代わりにアップロード用の署名を使い、DBには強い権限で接続する。旧処理は生のURL文字列を別途判定し、ルーターが受け取った意味と一致しない場合に署名確認が抜け落ちた。オブジェクト名、アップロードID、ローカルの保存パスも別の形式である。名前の解釈が異なれば、認可した対象と書き込む対象がずれる。

### 上流で確認した実コード

1. 通常ルートはJWT・利用者DB・`signed: false`、署名ルートは `dbSuperUser` と `signed: true`。`preHandler` がルート設定から要求の `isSigned` を作る。[index.ts L219–242](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/index.ts#L219-L242)、[index.ts L268–295](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/index.ts#L268-L295)、[index.ts L376–392](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/index.ts#L376-L392)
2. `verifySignedUploadRequest` は署名付きならアップロード用途でバケットとオブジェクトを検査し、`req.upload.owner = payload.owner` と `req.upload.isUpsert = payload.upsert` を設定する。検査済みフラグは要求内にある。IDがある場合のサイズ計算も特権バケット照会の前に同じ検査を呼ぶ。[lifecycle.ts L63–84](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/lifecycle.ts#L63-L84)、[index.ts L107–131](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/index.ts#L107-L131)
3. `onIncomingRequest` では署名の確認が先にあり、通常経路のOPTIONS・HEADはここで書込可否の検査を省く。通常の書込は `uploader.canUpload` へ進む。完了済みHEADでは該当版を検索し、行が見えなければ識別子ヘッダーを付けない。[lifecycle.ts L90–115](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/lifecycle.ts#L90-L115)、[lifecycle.ts L168–179](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/lifecycle.ts#L168-L179)、[lifecycle.ts L376–409](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/lifecycle.ts#L376-L409)
4. URLに埋めるIDからtenantを外し、復元時に `req.upload.tenantId` を前置する。`UploadId` はbucket・keyを検査し、tenantとversionの存在を要求する。ファイル版の保存先は `resolveSecureFilesystemPath` で絶対パス、NUL、ドット要素を拒否し、正規化後のルート配下を確認する。[lifecycle.ts L226–245](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/lifecycle.ts#L226-L245)、[upload-id.ts L21–47](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/tus/upload-id.ts#L21-L47)、[upload-id.ts L73–105](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/tus/upload-id.ts#L73-L105)、[file-store.ts L214–220](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/tus/file-store.ts#L214-L220)、[secure-path.ts L8–43](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/backend/secure-path.ts#L8-L43)

### 設計判断とトレードオフ

再開IDはアップロード位置を示す。長時間の中断後は会員資格や署名が変わり得るため、各要求で有効な資格と対象を対応付ける。署名に含まれる権限は期限まで存続し得るので、退会時に即時停止したいなら別途失効判定を設ける。プロジェクトIDの復元だけでは同一プロジェクト内の組織を分けられない。字句上のパス検査からシンボリックリンクの取扱いまでは判断できず、実際のマウント境界も未確認。

### 検証テスト方法

**上流テストあり**　[tus.test.ts L1436–1455](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/tus.test.ts#L1436-L1455) は同じ署名ルートに届く複数表現で署名欠落を拒否し、存在しないバケットにも同じ結果を期待する。[tus.test.ts L1223–1239](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/tus.test.ts#L1223-L1239)、[tus.test.ts L1292–1308](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/tus.test.ts#L1292-L1308) は所有者と期限、[lifecycle.test.ts L230–263](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/lifecycle.test.ts#L230-L263) は完了ヘッダー、[upload-id.test.ts L18–52](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/tus/upload-id.test.ts#L18-L52) は区切り文字を含むキー、[tus.test.ts L1593–1646](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/tus.test.ts#L1593-L1646) はファイル保存先の検査を扱う。

**今回の確認**　パス解決5条件で通常の相対パスだけを許可し、絶対パス、単一ドット、NUL、親参照は拒否した。TUSの2条件では、署名欠落時のバケット照会が0回、検証スタブ成功時の順序が署名確認→バケット照会で、ownerと上書き不可が引き継がれた。ディスクへの書込みや署名暗号処理は行っていない。

**自製品向けの受入条件**

1. 署名付き開始、途中再開、HEAD、終了・中止を実装が受け付ける各メソッドで確認する。署名欠落・失効・別キーでは特権操作に進まず、既存オブジェクトのハッシュ、所有者、進捗に変化がない。通常HEADでは復旧情報と保護対象のメタデータを区別する。
2. 別プロジェクト間と、同じプロジェクトの組織A・B間を分けて試す。同名キーと同じ進捗でもBはAの領域へ追記できない。上書き不可の委譲は利用者の入力で上書き可に変わらない。
3. ファイル保存を使う場合は隔離したルートで、ネストした通常名とバージョン区切りを含む名前を往復する。不正名は書込前に止まり、外部参照や意図しない既存ファイルの変更が0件であることを確認する。

**普遍原則**　認可方式はマッチしたルートから決める。再開するたびに同じ主体、対象、許可操作を復元し、最後の保存先まで照合する。

<a id="pe-0164"></a>

## PE-0164　再開時の容量制限を守り、確定したS3の実体を再試行で消さない

**領域タグ**　Supabase / RLS / Storage / TUS / MIME / S3 / Idempotency　｜　**重要度**　Critical　｜　**公開前必須度**　P0

**出典**　[supabase/storage](https://github.com/supabase/storage)　｜　直接対応する独立GHSAなし。署名認可は [GHSA-8rrf-w776-x75g](https://github.com/supabase/storage/security/advisories/GHSA-8rrf-w776-x75g) とPE-0163を参照。

- 0バイト上限を明示的に扱う　[PR #1668](https://github.com/supabase/storage/pull/1668) · [74fe874bba39461c71e665537d9f524287e964e4](https://github.com/supabase/storage/commit/74fe874bba39461c71e665537d9f524287e964e4) · [src/http/routes/tus/index.ts](https://github.com/supabase/storage/blob/74fe874bba39461c71e665537d9f524287e964e4/src/http/routes/tus/index.ts)
- MIMEの妥当性・許可型の照合　[PR #1397](https://github.com/supabase/storage/pull/1397) · [e07d10b23d7e644df6ee1133c2d14b679025edb6](https://github.com/supabase/storage/commit/e07d10b23d7e644df6ee1133c2d14b679025edb6) · [src/storage/validators/mime-type.ts](https://github.com/supabase/storage/blob/e07d10b23d7e644df6ee1133c2d14b679025edb6/src/storage/validators/mime-type.ts)
- 中断した再開ストリームを終了　[PR #1669](https://github.com/supabase/storage/pull/1669) · [f870919087e73c42960bdda59e904445e8bd3b76](https://github.com/supabase/storage/commit/f870919087e73c42960bdda59e904445e8bd3b76) · [src/storage/protocols/tus/s3-store.ts](https://github.com/supabase/storage/blob/f870919087e73c42960bdda59e904445e8bd3b76/src/storage/protocols/tus/s3-store.ts)
- バージョンを考慮した書込　[PR #1347](https://github.com/supabase/storage/pull/1347) · [f31599e188d7c9c854b1daa76a11b41c6d179462](https://github.com/supabase/storage/commit/f31599e188d7c9c854b1daa76a11b41c6d179462) · [src/storage/uploader.ts](https://github.com/supabase/storage/blob/f31599e188d7c9c854b1daa76a11b41c6d179462/src/storage/uploader.ts)
- 後片付け失敗時にも元のエラーを保持　[PR #1724](https://github.com/supabase/storage/pull/1724) · [fc2fe9519a6d8aa6fa741b3f051a0afd2dfbd35a](https://github.com/supabase/storage/commit/fc2fe9519a6d8aa6fa741b3f051a0afd2dfbd35a) · [src/storage/uploader.ts](https://github.com/supabase/storage/blob/fc2fe9519a6d8aa6fa741b3f051a0afd2dfbd35a/src/storage/uploader.ts)

### 何が問題だったか

容量上限を0にしたバケットで、TUSライブラリの「0は無制限」という意味が衝突する。さらに、再開処理が既存の断片を読み込む間に入力が切れれば、処理や一時資源が残り得る。最終的にS3保存とDB確定は別の操作であり、DBがコミットした後に応答だけを失うと、単純なエラー時削除で正常なファイルを消してしまう。

### 上流で確認した実コード

- `Math.min(uploadFileSizeLimit, maxUpperLimit ?? uploadFileSizeLimit)` でプロジェクトとバケットの小さい上限を使う。バケットを解決できる場合、`fileSizeLimit === 0` なら明示された長さが文字列の `'0'` の場合だけ通す。作成時に `contentType` と許可リストの両方があればMIMEを検査する。型名を正規化し完全一致または許可側のサブタイプワイルドカードと比較する。ファイル内容の検証をここからは確認できない。[limits.ts L57–67](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/limits.ts#L57-L67)、[index.ts L107–131](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/index.ts#L107-L131)、[lifecycle.ts L286–311](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/lifecycle.ts#L286-L311)、[mime-type.ts L12–33](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/validators/mime-type.ts#L12-L33)、[mime-type.ts L50–69](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/validators/mime-type.ts#L50-L69)
- S3再開では未完了部分をつなぎ、`requestedOffset + bytesUploaded - (incompletePart?.size ?? 0)` で既算入分を引く。`finished(tail, (error) => error && fail(error))` と `pipeline` が途中失敗を拾い、並行中の処理の終了を待つ。[s3-store.ts L21–58](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/tus/s3-store.ts#L21-L58)、[s3-store.ts L125–139](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/tus/s3-store.ts#L125-L139)、[s3-store.ts L165–181](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/tus/s3-store.ts#L165-L181)
- 完了フックはtenant・bucket・keyと対象versionからバックエンドの `headObject` を呼ぶ。`completeUpload` はオブジェクトをロックし、`currentObj?.version === version` なら既に完了したものとして返す。新たに書く場合は `db.asCaller()` を `authorizeUpload` に渡し、最終メタデータでも認可を確認してから更新する。ここでいう呼出者は経路で決まり、署名経路の権限はPE-0163に依存する。[lifecycle.ts L317–364](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/lifecycle.ts#L317-L364)、[uploader.ts L254–317](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/uploader.ts#L254-L317)
- 再完了では通知処理を繰り返さず、置換前の実体削除要求はコミット後に送る。失敗時は対象版の参照を再照会し、未確定と確認できたときだけ後片付けする。照会自体が失敗したらエラーを記録して実体を残す。[uploader.ts L320–363](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/uploader.ts#L320-L363)、[uploader.ts L400–449](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/uploader.ts#L400-L449)

### 設計判断とトレードオフ

削除を保留すれば未参照データの費用が増える。復旧不能な消失を防ぐため、照合できない版を隔離し、後で参照関係を調べる。現行版と一致したときの重複抑止を、過去版への遅延再送や外部通知の完全な一回性にまで拡張しない。実S3でのマルチパート回収時間、DB障害時の残存量、コンテンツ検査は未確認。

### 検証テスト方法

**上流テストあり**　[tus.test.ts L908–969](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/tus.test.ts#L908-L969) は上限を0に変更した後の新規・長さ未確定・再開の413と空ファイルを区別する。[mime-type.test.ts L4–57](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/validators/mime-type.test.ts#L4-L57) はメディア型、[splitter-workaround.test.ts L639–699](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/tus/splitter-workaround.test.ts#L639-L699) はストリームの早期終了を検査。[uploader.test.ts L598–688](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/uploader.test.ts#L598-L688) は既確定・未確定・不明時の後片付け、[uploader.test.ts L1110–1136](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/uploader.test.ts#L1110-L1136) は最終権限、[object-versioning-writes.test.ts L1896–1905](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/object-versioning-writes.test.ts#L1896-L1905) は同じ版での完了再送後に削除なし・現行行1件を確認する。

**今回の確認**　サイズ5条件は上限の小さい側、明示的な長さ0、0上限での非空・長さなし、別tenantの上限を確認した。MIMEは大文字小文字、パラメーター付きの許可型、要求側ワイルドカード、許可外の型、不完全な型の5条件。いずれも期待どおり。ストリーム、S3、DBの処理は実行していない。

**自製品向けの受入条件**

1. 上限の直前・同値・直後、長さを後から宣言する場合、再開前の上限引下げを検査する。宣言長と実バイトの双方を確認し、制限超過では現行版と進捗を壊さない。MIME欠落や内容との不一致は公開せず隔離または拒否する。
2. 途中切断、再開中の切断、S3完了直後のDB失敗、DB確定後の応答喪失を別々に模擬する。再送後は同じ版が1件で、保存ハッシュと実長が一致し、古い完了要求で後発の版が巻き戻らない。
3. 参照確認が失敗したら削除を保留し、回復後に対象版の参照を照合する。未完了の部品、一時ファイル、ロック、未参照バイト数を測り、回収期限と通知の重複防止を検査する。

**普遍原則**　完了の識別には対象とバージョンを使う。結果が分からないときは参照を確認し、判定できない版は後で照合できるよう残す。

<a id="pe-0165"></a>

## PE-0165　S3 SigV4の有効期間と、署名した操作の範囲を両方守る

**領域タグ**　Supabase / RLS / Storage / S3 / SigV4 / Presigned URL / Replay　｜　**重要度**　Critical　｜　**公開前必須度**　P0

**出典**　[supabase/storage](https://github.com/supabase/storage)　｜　[GHSA-2p28-q2vx-mw6w](https://github.com/supabase/storage/security/advisories/GHSA-2p28-q2vx-mw6w) ・ [GHSA-3m3f-pjv4-x2fp](https://github.com/supabase/storage/security/advisories/GHSA-3m3f-pjv4-x2fp)。公式深刻度は順にmediumとhigh。

- ヘッダー署名と事前署名の時間制約　[PR #1578](https://github.com/supabase/storage/pull/1578) · [e827dcb96742339ee38363335d0ae7127d1c76da](https://github.com/supabase/storage/commit/e827dcb96742339ee38363335d0ae7127d1c76da) · [src/storage/protocols/s3/signature-v4.ts](https://github.com/supabase/storage/blob/e827dcb96742339ee38363335d0ae7127d1c76da/src/storage/protocols/s3/signature-v4.ts)
- ルート選択とコピー用ヘッダーの署名範囲　[PR #1662](https://github.com/supabase/storage/pull/1662) · [326b7a78b9d0fdd3307ccb0a480c433269c6d6ab](https://github.com/supabase/storage/commit/326b7a78b9d0fdd3307ccb0a480c433269c6d6ab) · [src/http/routes/s3/index.ts](https://github.com/supabase/storage/blob/326b7a78b9d0fdd3307ccb0a480c433269c6d6ab/src/http/routes/s3/index.ts)、[src/http/routes/s3/commands/signed-header-guard.ts](https://github.com/supabase/storage/blob/326b7a78b9d0fdd3307ccb0a480c433269c6d6ab/src/http/routes/s3/commands/signed-header-guard.ts)

### 何が問題だったか

最初の告知は、正規の要求が許容した期間を越えて再利用され得る問題。次の告知は、署名したアップロードが、意図していない読取を伴う操作としても処理され得る問題である。いずれも署名者が持つ権限が影響の上限になる。REST署名URLのJWTを扱うPE-0162とは検証方式が異なる。

### 上流で確認した実コード

| 検査 | 固定版の分岐と境界 |
|---|---|
| ヘッダー署名 | `MAX_CLOCK_SKEW_MS = 15 * 60 * 1000`。要求が15分より古い場合と15分より先の場合を拒否する。日付をUTCの規定表現へ往復し、正規化で別日になる値も拒否する。[signature-v4.ts L84–85](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/s3/signature-v4.ts#L84-L85)、[signature-v4.ts L151–170](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/s3/signature-v4.ts#L151-L170)、[signature-v4.ts L297–315](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/s3/signature-v4.ts#L297-L315) |
| 事前署名URL | 期限は文字列で必須。先頭ゼロなしの10進整数1〜604800秒を認め、`this.requestAge(longDate) > expiresSec * 1000` で期限超過を拒否する。未来方向のずれにも上限がある。[signature-v4.ts L200–219](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/s3/signature-v4.ts#L200-L219)、[signature-v4.ts L286–315](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/s3/signature-v4.ts#L286-L315) |
| 日付の一貫性 | 資格情報の日付と要求日の先頭8桁を照合する。POSTポリシーにはポリシー自身の期限検査もある。[signature-v4.ts L343–346](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/s3/signature-v4.ts#L343-L346)、[signature-v4.ts L397–424](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/s3/signature-v4.ts#L397-L424)、[signature-v4.ts L608–623](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/s3/signature-v4.ts#L608-L623) |
| 操作の固定 | 検証後に署名対象ヘッダー名を小文字の集合にする。経路を選ぶ機微なヘッダーが存在し `!req.signedHeaders?.has(headerName)` ならルーティング前に拒否する。実際の事前署名方式でのみ対象クエリをヘッダー側へ取り込む。[signature-v4.ts L165–190](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/plugins/signature-v4.ts#L165-L190)、[signature-v4.ts L220–251](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/plugins/signature-v4.ts#L220-L251)、[index.ts L43–65](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/index.ts#L43-L65)、[index.ts L95–143](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/index.ts#L95-L143) |
| 個別操作 | コピー処理も対象ヘッダーの署名を照合する。互換性のために例外を列挙し、バケット作成用には別の条件を持つ。全HTTPヘッダーを一律に署名させる実装ではない。[signed-header-guard.ts L3–40](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/commands/signed-header-guard.ts#L3-L40)、[copy-object.ts L42–52](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/commands/copy-object.ts#L42-L52)、[upload-part-copy.ts L46–49](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/commands/upload-part-copy.ts#L46-L49) |

**版の照合**　冒頭の版差を参照。もう一方の操作範囲の修正は [v1.89.9](https://github.com/supabase/storage/tree/v1.89.9) には含まれず [v1.89.10](https://github.com/supabase/storage/tree/v1.89.10) に含まれる。PE-0161のロール修正版だけを確認してS3の対策も済んだと判断しない。

### 設計判断とトレードオフ

時計のずれを許容すれば端末間の時刻差に強くなる反面、使える時間も広がる。最長7日は上流の受付限界で、自製品が発行するURLの寿命は業務上必要な範囲に縮める。一回だけの操作が必要なら、期限とは別に消費状態と冪等性を管理する。SDK・プロキシによる変換と、本番の時刻差は未確認。

### 検証テスト方法

**上流テストあり**　[signature-v4.test.ts L133–210](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/s3/signature-v4.test.ts#L133-L210) の固定時刻による構文検査、[signature-v4.test.ts L493–566](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/plugins/signature-v4.test.ts#L493-L566) の15分ちょうどと±1ms、1秒と604800秒の境界、[index.test.ts L255–325](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/index.test.ts#L255-L325) と [signed-header-guard.test.ts L7–60](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/commands/signed-header-guard.test.ts#L7-L60) の経路・操作検査がある。[s3-wire.test.ts L119–160](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/acceptance/specs/s3-wire.test.ts#L119-L160)、[s3-wire.test.ts L167–208](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/acceptance/specs/s3-wire.test.ts#L167-L208) にはヘッダー署名・事前署名双方の受入試験があり、後者は403とコピー先の内容不変まで確認する。

**今回の確認**　切り出した `checkExpiration` と `requestAge` を固定時計で9条件、`assertGuardedHeadersSigned` を3条件で検査した。1秒ちょうどの許可と1ms超過の拒否、未来15分の境界、604800秒・上限超過・0・先頭ゼロ・空欄、保護対象の署名有無と例外が期待どおり。HMACやSDKの通信は検査していない。

**自製品向けの受入条件**

1. 時計を固定してヘッダー署名の前後15分とその外側、事前署名の期限ちょうどと1ms後、未指定、形式不正、資格日不一致を比較する。短期資格が先に失効した場合も拒否される。
2. 自製品が使うSDKとゲートウェイを通して、署名した操作・対象・副作用が一致することを確認する。署名外の入力で処理内容が変わるときは実行前に拒否し、元と先のデータ、ACL、メタデータを変えない。
3. 署名者のロールは必要なバケット・操作に限定する。他組織の読取を伴う操作、不要な一覧・削除を許可しない。期限・時計ずれ・署名範囲の各拒否件数を秘密値なしで区別できる。

**普遍原則**　署名の検証後に、いつまで、どの資源へ、どの操作を委任したかを照合する。ルーターが判断に使う値を署名対象に含める。

<a id="pe-0166"></a>

## PE-0166　Icebergの分析ファイルにもサービス専用の認可を適用する

**領域タグ**　Supabase / RLS / Storage / Iceberg / S3 / Service Role / Multi-tenancy　｜　**重要度**　Critical　｜　**公開前必須度**　P1

**出典**　[supabase/storage](https://github.com/supabase/storage)　｜　[GHSA-67rp-h2mf-ph72](https://github.com/supabase/storage/security/advisories/GHSA-67rp-h2mf-ph72)。未採用時は経路の閉鎖を確認する。既に到達可能な場合はP0として扱う。

- Icebergに対するサービスロールの強制　[PR #1491](https://github.com/supabase/storage/pull/1491) · [ba73b08b9b94b1d53fb14c8b34970e7121d4f09b](https://github.com/supabase/storage/commit/ba73b08b9b94b1d53fb14c8b34970e7121d4f09b) · [src/http/routes/s3/index.ts](https://github.com/supabase/storage/blob/ba73b08b9b94b1d53fb14c8b34970e7121d4f09b/src/http/routes/s3/index.ts)、[src/http/plugins/jwt.ts](https://github.com/supabase/storage/blob/ba73b08b9b94b1d53fb14c8b34970e7121d4f09b/src/http/plugins/jwt.ts)
- S3での分析表判定の整理　[PR #1792](https://github.com/supabase/storage/pull/1792) · [6363617c992bb1b12131dccd0d5b9e6eab6ae416](https://github.com/supabase/storage/commit/6363617c992bb1b12131dccd0d5b9e6eab6ae416) · [src/http/plugins/iceberg.ts](https://github.com/supabase/storage/blob/6363617c992bb1b12131dccd0d5b9e6eab6ae416/src/http/plugins/iceberg.ts)
- 未対応のコピーを明示的に拒否　[PR #1729](https://github.com/supabase/storage/pull/1729) · [990440f8b25b45bf500882e224cfb8026515a145](https://github.com/supabase/storage/commit/990440f8b25b45bf500882e224cfb8026515a145) · [src/http/routes/s3/commands/copy-object.ts](https://github.com/supabase/storage/blob/990440f8b25b45bf500882e224cfb8026515a145/src/http/routes/s3/commands/copy-object.ts)

### 何が問題だったか

通常のオブジェクトではDB行のRLSで利用者を判定できる。分析テーブルの実体へ直接アクセスするS3処理では、その行を通らない。告知では、公開anon権限で既存の分析表のファイルを読めたり置き換えたりできた。削除の可否は機能設定にも依存した。カタログ機能を切っても、既存の表をS3の検索処理が解決できれば影響が残るという指摘もある。

### 上流で確認した実コード

- `detectS3IcebergBucket` は予約された接尾辞を持つ対象について、設定モードに応じてバケット単位またはパスを含む位置を使い、`tenantId: req.tenantId` とともにメタストアを照会する。表と内部バケットを確認して `req.isIcebergBucket = true` を設定する。[iceberg.ts L84–143](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/plugins/iceberg.ts#L84-L143)
- S3側で署名検証、DB、対象の判定、ロール制限、Storageの順にプラグインを登録する。`roles: [dbServiceRole]` と `when: (request) => request.isIcebergBucket === true` を組み合わせる。`preHandler` で認証がない、または対象ロールが一致しない場合は403。[index.ts L269–284](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/index.ts#L269-L284)、[jwt.ts L85–108](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/plugins/jwt.ts#L85-L108)
- ルーターでは標準とIcebergで候補を分ける。後続の変更でIcebergの `CopyObject` と `UploadPartCopy` は明示的に `NotSupported` へ進む。これは資格を満たす利用者にも適用される操作制限である。[index.ts L113–143](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/index.ts#L113-L143)、[copy-object.ts L35–44](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/commands/copy-object.ts#L35-L44)、[copy-object.ts L69](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/commands/copy-object.ts#L69)、[upload-part-copy.ts L42–48](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/commands/upload-part-copy.ts#L42-L48)、[upload-part-copy.ts L69](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/commands/upload-part-copy.ts#L69)

### 設計判断とトレードオフ

自製品のブラウザーにサービス用資格を渡さず、分析専用バックエンドが所属・分析権限・対象表を確認したうえで処理する。サービス経路にはRLSが利かない前提で対象範囲を制限する。運用コストは増えるが、表を再構築する際には顧客と版を追跡できる。実配備のS3到達性、残存カタログ、削除設定は未確認。

### 検証テスト方法

**上流テストあり**　[iceberg.test.ts L1069–1107](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/iceberg.test.ts#L1069-L1107) は既存の表への正常アップロード、[iceberg.test.ts L1109–1155](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/iceberg.test.ts#L1109-L1155) はanonのGET・PUTを403にし、保存済み内容が不変であることまで確認する。[router.test.ts L474–494](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/router.test.ts#L474-L494) はIcebergの2種類のコピーが通常アップロードに流れず409となることを検査する。

**今回の確認**　`enforceJwtRole` と実際のルート条件を使い、Fastifyのフック登録とサービスロール名をスタブにして5条件を確認した。分析対象でanon・一般ユーザー・認証なしを拒否し、認証済みサービスは通過。通常対象ではこの追加検査を適用しない。「通過」はこのフックだけの結果であり、S3での操作成功を意味しない。

**自製品向けの受入条件**

1. 未採用ならS3分析経路の外部到達性と、既存カタログ・配信元の有無を棚卸しする。無効化済みの構成で過去のテスト表を参照できず、一般のStorage機能が維持される。
2. 採用時は対象テーブルで未認証、anon、一般会員、許可されたバックエンドを比較する。非許可側は読取・作成・置換・削除とも実体に到達せず、オブジェクトのハッシュと表の参照が変わらない。
3. A・Bに同名の分析表を作る。サービス用資格を使う内部処理でも顧客の指定を再検査し、AからBへの操作と未対応コピーを拒否する。ロール拒否と操作未対応を別のイベントとして記録する。

**普遍原則**　行の認可を経由しない機能を洗い出し、経路ごとに主体と対象を確認する。機能停止時は保存済みのデータへ通じる経路も閉じる。

## 照合記録と検証範囲

各告知について、変更の前後をローカルのタグで照合した。以下は `git merge-base --is-ancestor <変更SHA> <タグ>` による到達性の記録。左側は該当変更を含まない比較タグ、右側は含む比較タグ。隣接する全リリースの網羅、同等変更の別実装、稼働中イメージの判定は含まない。

| 対象 | 変更PRと比較タグ |
|---|---|
| Authの外部ID | #382　v2.5.6 → v2.5.7 ／ #934　v2.46.0 → v2.47.0 ／ #2326　v2.184.0 → v2.185.0 |
| Authのメール | #1808　v2.163.0 → v2.163.1 |
| StorageのRLSとTUS | #1660　v1.89.8 → v1.89.9 ／ #1492　v1.80.1 → v1.80.2 |
| StorageのS3と分析表 | #1578　v1.84.12 → v1.84.13（公式版欄との差は冒頭参照） ／ #1662　v1.89.9 → v1.89.10 ／ #1491　v1.80.0 → v1.80.1 |

- **書誌の検算**　9件のID・製品・公式URL・深刻度・UTC公開日をJSONに照合。事例見出しはPE-0155〜PE-0166の連番。変更41件のうち、PRとコミット双方の候補に16件、PR候補のみ10件、コミット候補のみ9件、Git履歴からの補足6件。変更先パスは延べ48件。各変更のPR番号・完全SHA・変更先パスはGit件名とコミットツリーで確認した。Git履歴から補ったPRはAuth #1162・#1112・#382・#934・#1808とStorage #1039。行番号付きの216リンクは固定版の89ファイルに対応する。
- **検査の内訳**　AuthはPKCEの期待値12組を再計算した。Storageの抜粋実行はDB設定4、URL用途5、パス5、署名付きTUSの処理順2、サイズ5、MIME 5、SigV4の時刻9とヘッダー3、分析経路のロール5で計43条件。検査結果は各節に記した範囲に限る。
- **公開前に残る検証**　フルの上流テスト、実際のAuth・PostgreSQL・プーラー、実IdP・MFA端末、Kong・CDN、実S3の接続試験は未実施。自製品向けの項目は判定基準として残す。以下のチェックは実環境に対応する証跡を得てから付ける。

## Supabase + PostgreSQL RLS + Storage で個人・少人数SaaSが踏み抜く10大本番地雷チェックリスト

- [ ] **1　退会後に更新資格が残る。** 2端末のログアウト範囲、パスワード変更、更新応答の喪失を試し、旧JWTで最後に成功した時刻が業務上の上限内かを記録した。[PE-0155](#pe-0155) · [service.go L543–576](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service.go#L543-L576)、[user.go L515–524](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/user.go#L515-L524)
- [ ] **2　異なる外部IDが同じ利用者になる。** 非2xx・信頼外発行者・対象アプリ違い・未確認メールで、既存利用者への連携と新規セッションの発行が起きない。[PE-0156](#pe-0156)・[PE-0158](#pe-0158) · [provider.go L176–181](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/provider/provider.go#L176-L181)、[token_oidc.go L45–92](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token_oidc.go#L45-L92)、[linking.go L84–124](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/linking.go#L84-L124)
- [ ] **3　認証メールやOAuthの戻り先から認証情報が漏れる。** 送信リンクと最終遷移先を別々に検査し、使用済みstate・コード・OTPを再利用できず、検証子の不一致で発行されない。[PE-0157](#pe-0157)・[PE-0158](#pe-0158) · [request.go L75–111](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/utilities/request.go#L75-L111)、[external.go L233–248](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/external.go#L233-L248)、[middleware.go L321–350](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/middleware.go#L321-L350)、[verify_ott.go L134–150](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/verify_ott.go#L134-L150)
- [ ] **4　MFAを画面だけで強制する。** 直接APIとRLSの両方で必要なAALを要求し、要素解除とJWT更新後に古い強度が復活しない。試行制限の発動と復帰も確認した。[PE-0159](#pe-0159) · [user.go L106–109](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/user.go#L106-L109)、[factor.go L449–463](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/factor.go#L449-L463)、[api.go L323–330](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/api.go#L323-L330)
- [ ] **5　匿名登録やHookの編集だけで会員権限が付く。** 匿名状態と所属を別々に検査し、利用者入力で管理ロールを付与できず、不正なHook出力を発行前に拒否する。[PE-0160](#pe-0160)・[PE-0161](#pe-0161) · [service.go L713–755](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service.go#L713-L755)、[scope.ts L67–76](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/internal/database/postgres/scope.ts#L67-L76)
- [ ] **6　同じDB接続に前の権限が残る。** プール1接続でA→Bを反復し、成功・取消し・例外と特権操作の直後に実効ロール、主体、他組織の不可視性を検査した。[PE-0161](#pe-0161) · [scope.ts L15–24](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/internal/database/postgres/scope.ts#L15-L24)、[pg.ts L302–336](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/database/pg.ts#L302-L336)、[jwt-role.test.ts L159–168](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/jwt-role.test.ts#L159-L168)
- [ ] **7　非公開化や署名期限切れの後も配信される。** 公開・非公開、読取用・書込用、鍵・対象・版を照合し、CORS許可とサーバー認可を個別に確認した。CDN経由でも配信停止時刻を満たす。[PE-0162](#pe-0162) · [getObject.ts L52–77](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/object/getObject.ts#L52-L77)、[object.ts L2047–2079](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/object.ts#L2047-L2079)、[renderer.ts L172–185](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/renderer/renderer.ts#L172-L185)
- [ ] **8　TUS再開で別の保存先や所有者に書ける。** 開始と再開の両方でルートの署名要否を守り、署名と対象、プロジェクト、組織、上書き可否、保存ルートが一致する。[PE-0163](#pe-0163) · [lifecycle.ts L63–103](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/lifecycle.ts#L63-L103)、[lifecycle.ts L226–245](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/lifecycle.ts#L226-L245)、[secure-path.ts L8–43](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/backend/secure-path.ts#L8-L43)
- [ ] **9　容量超過や再送でファイルが壊れる。** 0バイト制限・長さ未確定・MIMEと内容・途中切断・応答喪失を検査し、現行版が一つで参照済みの実体が消えない。[PE-0164](#pe-0164) · [index.ts L118–131](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/index.ts#L118-L131)、[lifecycle.ts L300–304](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/lifecycle.ts#L300-L304)、[uploader.ts L279–299](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/uploader.ts#L279-L299)、[uploader.ts L400–449](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/uploader.ts#L400-L449)
- [ ] **10　S3や分析用の経路で権限が広がる。** 時刻・期限・署名対象ヘッダーと実行操作を照合した。Icebergは認可済みサービスに限定し、未採用なら残存データにも到達できない。[PE-0165](#pe-0165)・[PE-0166](#pe-0166) · [signature-v4.ts L286–315](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/s3/signature-v4.ts#L286-L315)、[index.ts L121–143](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/index.ts#L121-L143)、[index.ts L276–282](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/index.ts#L276-L282)
- `Recover`・`Resend`・`MagicLink`・`Otp`・`Verify` には経路別の試行制限が割り当てられる。送信と照合を別々に追跡できる。[api.go L258–275](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/api.go#L258-L275)
