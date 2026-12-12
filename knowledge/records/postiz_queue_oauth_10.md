# Postizの予約投稿・OAuth運用と公開Security Advisory 32件

2026年12月10日照合。Postizは外部SNSの資格情報を組織ごとに保管し、予約投稿をWorkerから公開する。公表された脆弱性では外向き通信のSSRFが8件で最多だった。投稿運用では、TikTokが一時エラーを返したチャンクは同じ範囲を再送し、SNSが公開を受理したか不明なときは自動再投稿を止める。

調査対象は指定スナップショットのAdvisory 32件、候補PR 200件（レビューを含む）、候補コミット120件。PRと修正コミットは修正時点のソースに固定した。Advisoryの件数は公表された脆弱性の件数で、顧客環境での悪用・被害件数、事業のMRRはこれらの資料では未確認。 [公式のAdvisory一覧](https://github.com/gitroomhq/postiz-app/security/advisories) · [Advisory原本](../../data/candidates/wave2_postiz_advisories.json) · [PR原本](../../data/candidates/wave2_postiz_prs.json) · [コミット原本](../../data/candidates/wave2_postiz_commits.json)

## Advisory 32件の分類

公表日の範囲は2025年7月11日から2026年12月1日まで。GHSA IDごとに、最初に破れた制御を一つだけ主分類にした。重大度は公式値で、JSONの `medium` をGitHub画面の `Moderate` と表記する。

ログインや決済通知の真正性・用途を受理側で誤認したものは「認証バイパス」、発行先アプリ、乱数、秘密値の開示は「OAuth/トークン」とした。媒体の申告型を信頼した後にXSSが起きたものは「パストラバーサル/アップロード」。入力がHTML・REST経路・CIの実行コードとして解釈されたものを「XSS/インジェクション」に含めた。クレジット競合、公開メソッドの制限不足、契約引換コードの検証不備は「その他」に置いた。

| 根本原因の主分類 | Critical | High | Moderate | Low | 合計 |
|---|---:|---:|---:|---:|---:|
| SSRF | 0 | 5 | 3 | 0 | 8 |
| XSS/インジェクション | 1 | 4 | 1 | 0 | 6 |
| 認証バイパス | 2 | 2 | 1 | 0 | 5 |
| OAuth/トークン | 1 | 1 | 2 | 0 | 4 |
| パストラバーサル/アップロード | 3 | 0 | 0 | 0 | 3 |
| その他 | 1 | 0 | 1 | 1 | 3 |
| IDOR/マルチテナント認可 | 0 | 0 | 3 | 0 | 3 |
| **合計** | **8** | **12** | **11** | **1** | **32** |

### 件数順の上位5分類と設計上の読み取り

順位は件数順、同数の場合はCritical件数、次にHigh件数の順とした。3件で並ぶ3分類のうち、すべてがCriticalだった「パストラバーサル/アップロード」が5位になる。

1. **SSRF（8件）**。ストリーム、Webhook、RSSなど、サーバーが利用者に代わって接続する機能に繰り返し現れた。登録時のURL検証に加え、転送や名前解決を経た実際の接続先まで、同じ送信先ポリシーを適用する必要がある。
2. **XSS/インジェクション（6件）**。4件がHTML表示、1件がWordPressのREST経路、1件がCIのコード実行。型が文字列であることは共通でも、許可できる値は受け手の解釈ごとに異なる。公開プレビューでは、後から属性を読むUI部品までが表示面に含まれる。
3. **認証バイパス（5件）**。ログイン、組織発行、課金処理で、誰が何の目的で出した証明かを検証する必要があった。一般利用者のセッション、外部の決済通知、内部の管理処理にはそれぞれ別の受理条件を持たせる。
4. **OAuth/トークン（4件）**。発行先アプリの照合、予測できない資格情報の生成、トークンやハッシュを返さないレスポンス設計が含まれる。トークン交換の成否だけを確認するテストでは、発行から返却までの秘密値の扱いを見落とす。
5. **パストラバーサル/アップロード（3件、すべてCritical）**。配信・添付の読み取り・受け入れ時の形式判定という別々の操作で、ファイル本体や実際の保存先を信頼できるかが問題になった。入力時とWorkerが開く時点の双方に検証を置く。

### 全32件の1行一覧

入力JSONの順に、一次資料へのリンクと主原因を示す。同じ機能に関する続報も、別IDで公表されていれば各1件と数えた。

| # | GHSA（公式） | 公表日 | 重大度 | 主分類 | 原因と影響 |
|---:|---|---|---|---|---|
| 1 | [GHSA-p9hv-vqgm-29jj](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-p9hv-vqgm-29jj) | 2026-12-01 | Low | その他 | AI画像クレジットの残高確認と消費が競合し、月間上限を超過できた。 |
| 2 | [GHSA-5p8c-ff57-jhw8](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-5p8c-ff57-jhw8) | 2026-12-01 | High | XSS/インジェクション | 投稿に保存した属性を公開プレビューのツールチップがHTMLとして扱い、閲覧者に影響した。 |
| 3 | [GHSA-p4x5-q7x2-fwgv](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-p4x5-q7x2-fwgv) | 2026-12-01 | High | XSS/インジェクション | ログイン・登録のエラー応答に入力が埋め込まれ、反射型XSSが成立した。 |
| 4 | [GHSA-x3p8-v79m-6r68](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-x3p8-v79m-6r68) | 2026-12-01 | Moderate | XSS/インジェクション | 保存内容のデコードと描画の組み合わせにより、投稿エディターのプレビューでXSSが成立した。 |
| 5 | [GHSA-3v4v-qc6v-4v7c](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-3v4v-qc6v-4v7c) | 2026-12-01 | Moderate | IDOR/マルチテナント認可 | 共有Discordボットの投稿先とワークスペースの所属照合が足りず、他組織のサーバーに投稿できた。 |
| 6 | [GHSA-px3j-4c85-c42f](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-px3j-4c85-c42f) | 2026-12-01 | Moderate | IDOR/マルチテナント認可 | 共有Telegramボットで、接続しようとするチャットを組織が管理することを確認できていなかった。 |
| 7 | [GHSA-f54r-x899-cm8j](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-f54r-x899-cm8j) | 2026-12-01 | High | OAuth/トークン | ソーシャルログインで発行先アプリを照合できておらず、他アプリ向けの資格情報を受理した。 |
| 8 | [GHSA-qvhq-8w7p-6qp5](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-qvhq-8w7p-6qp5) | 2026-12-01 | High | XSS/インジェクション | WordPressの投稿タイプ設定が認証付きREST呼び出しの経路を変え、投稿者の委任範囲を超えた。 |
| 9 | [GHSA-wwhf-37f4-qvmv](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-wwhf-37f4-qvmv) | 2026-12-01 | Moderate | IDOR/マルチテナント認可 | タグ更新にワークスペースの所属条件が欠け、別組織のタグを変更できた。 |
| 10 | [GHSA-fw23-6gv6-pr5p](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-fw23-6gv6-pr5p) | 2026-11-02 | Critical | 認証バイパス | 異なる用途の署名済みデータを認証・権限判定に使えたため、利用者や組織のなりすましにつながった。 |
| 11 | [GHSA-q6r4-5ph8-gr45](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-q6r4-5ph8-gr45) | 2026-11-02 | Critical | パストラバーサル/アップロード | 投稿メディアのパスをアップロード領域に制限できず、サーバー上のファイルが読み取り対象になった。 |
| 12 | [GHSA-jwv2-hpxf-9gwr](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-jwv2-hpxf-9gwr) | 2026-11-02 | Critical | その他 | プロバイダーの公開操作を限定しておらず、内部メソッドの呼び出しからファイルの読み取りやサービス停止が可能になった。 |
| 13 | [GHSA-jhfm-m4vp-jcpc](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-jhfm-m4vp-jcpc) | 2026-11-02 | Moderate | OAuth/トークン | API応答にチャンネルトークンや組織APIキーを含め、操作の許可範囲を超えて資格情報を開示した。 |
| 14 | [GHSA-629m-99qx-356r](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-629m-99qx-356r) | 2026-09-22 | High | 認証バイパス | Enterpriseの契約発行処理で呼び出し元の認証が足りず、上位プランの組織作成とAPIキー開示を許した。 |
| 15 | [GHSA-4hw5-43cf-g9wp](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-4hw5-43cf-g9wp) | 2026-09-22 | Critical | OAuth/トークン | 予測可能な乱数をOAuth資格情報・認可コード・組織APIキーなど、秘匿すべき値の生成に使った。 |
| 16 | [GHSA-5m7p-wphr-xjp7](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-5m7p-wphr-xjp7) | 2026-08-06 | Moderate | その他 | 買い切りプランの引換コードの真正性・使用状態の検証が弱く、恒久的な利用権が付与され得た。 |
| 17 | [GHSA-4hgh-5rhf-4qpm](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-4hgh-5rhf-4qpm) | 2026-08-07 | Critical | パストラバーサル/アップロード | アップロード配信時のパス検証が不十分で、公開対象のディレクトリ外まで読み取りが及んだ。 |
| 18 | [GHSA-j7rp-5mgj-qgg9](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-j7rp-5mgj-qgg9) | 2026-05-23 | High | 認証バイパス | 決済通知の送信元を決済事業者として確かめず、買い切り有料プランを付与できた。 |
| 19 | [GHSA-v4wr-4j8g-4hfj](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-v4wr-4j8g-4hfj) | 2026-05-22 | Moderate | 認証バイパス | 契約変更の呼び出しを承認する証票の用途を照合せず、組織の課金制限を変更できた。 |
| 20 | [GHSA-j77w-h625-56q2](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-j77w-h625-56q2) | 2026-05-22 | Critical | 認証バイパス | Skool連携のデータとログインセッションの用途を分離できず、管理者のなりすましにつながった。 |
| 21 | [GHSA-v975-9h5p-xhm4](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-v975-9h5p-xhm4) | 2026-04-22 | Critical | XSS/インジェクション | 外部から変更できるビルド定義を強い書き込み権限のCIで実行し、リポジトリの認証情報が露出し得た。 |
| 22 | [GHSA-hhxq-3wg7-4rj8](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-hhxq-3wg7-4rj8) | 2026-04-27 | High | XSS/インジェクション | 保存済みの投稿本文を公開プレビューで安全に描画できず、閲覧者に影響するXSSが成立した。 |
| 23 | [GHSA-f7jj-p389-4w45](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-f7jj-p389-4w45) | 2026-04-28 | Moderate | SSRF | URL検証時と接続時で名前解決の結果が変わり得るため、事前に許可した宛先へ接続する保証がなかった。 |
| 24 | [GHSA-44wg-r34q-hvfx](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-44wg-r34q-hvfx) | 2026-04-12 | Critical | パストラバーサル/アップロード | 申告されたMIME型を信頼して能動的なコンテンツを保存・配信し、保存型XSSにつながった。 |
| 25 | [GHSA-34w8-5j2v-h6ww](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-34w8-5j2v-h6ww) | 2026-04-09 | High | SSRF | メディアのストリーム取得で転送先を再検証せず、最初に許可した宛先の範囲を越えた。 |
| 26 | [GHSA-wc9c-7cv8-m225](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-wc9c-7cv8-m225) | 2026-03-29 | Moderate | SSRF | Webhook作成時に送信先の安全性検証がなく、配信処理が許可範囲外の宛先に到達し得た。 |
| 27 | [GHSA-89vp-m2qw-7v34](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-89vp-m2qw-7v34) | 2026-03-29 | Moderate | SSRF | URLからのアップロードで取得先を制限できず、サーバーから非公開リソースに到達し得た。 |
| 28 | [GHSA-mv6h-v3jg-g539](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-mv6h-v3jg-g539) | 2026-03-29 | High | SSRF | 公開ストリーム機能のファイル形式判定では取得先を制限できず、許可範囲外からの応答まで返した。 |
| 29 | [GHSA-jxg2-2cmf-h66m](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-jxg2-2cmf-h66m) | 2026-04-28 | Moderate | OAuth/トークン | 利用者に渡すJWTのペイロードにパスワードハッシュを含め、署名済みトークンの保持者に開示した。 |
| 30 | [GHSA-vj2p-7pgw-g2wf](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-vj2p-7pgw-g2wf) | 2026-03-25 | High | SSRF | サーバーから内部サービスに接続可能と公表された。具体的な機能・入口は当該Advisory本文で未確認。 |
| 31 | [GHSA-89v5-38xr-9m4j](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-89v5-38xr-9m4j) | 2026-03-25 | High | SSRF | Webhook・RSS・URLローダーという複数の外部取得機能で、接続先の制限が不足した。 |
| 32 | [GHSA-48c8-25jq-m55f](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-48c8-25jq-m55f) | 2025-07-11 | High | SSRF | フロントエンドのミドルウェアが信頼できないヘッダーを転送し、サーバー側の外向きリクエストに影響した。 |

## 重要10事例の読み方

外部SNS・OAuth 3件、Queue・Worker 3件、公式Critical / Highの修正4件を選んだ。以下の重要度と公開前必須度は本記録の評価。P0は該当機能の公開を止めて確認する条件、P1は公開前に障害時のふるまいと運用上の見え方を確認する条件とした。実装構造は各リンク先の版に対応する。検証欄の「実施済み」と「提案」で今回の実行範囲を示す。

<a id="pe-0071"></a>

## PE-0071 同時リフレッシュで有効なチャンネルを切断扱いにしない

**領域タグ** `OAuth` `token-rotation` `concurrency` ／ **重要度** 高 ／ **公開前必須度** P0

**出典** 対応するGHSAは未確認。 [PR #2380](https://github.com/gitroomhq/postiz-app/pull/2380) · [マージ 5a131eb01d91eeeb53c76ba6f76a068e89f8ee18](https://github.com/gitroomhq/postiz-app/commit/5a131eb01d91eeeb53c76ba6f76a068e89f8ee18) · [更新失敗時の再照合 878636e8](https://github.com/gitroomhq/postiz-app/commit/878636e827c93b208a53b58265a5b33d8645c769)

**対象ファイル** [libraries/nestjs-libraries/src/integrations/refresh.integration.service.ts L78–157](https://github.com/gitroomhq/postiz-app/blob/5a131eb01d91eeeb53c76ba6f76a068e89f8ee18/libraries/nestjs-libraries/src/integrations/refresh.integration.service.ts#L78-L157)

**何が問題だったか** 同じチャンネルで予約投稿と分析が同時に更新を要求すると、片方がリフレッシュトークンを更新した直後に、もう片方の要求がSNSに拒否される。後者が直ちに再接続フラグを立てると、すでに有効な資格情報を持つチャンネルまで止まる。

**確認した実装構造** `refreshProcess` はSNSへの更新に失敗したら、組織ID・連携IDでDBを即時、約1秒後、約3秒後に読み直す。外部アカウントとプロバイダーが一致し、両トークンが変わり、有効期限が未来の行だけを採用する。削除済み・再接続待ち・接続途中の行は採用しない。有効な更新を見つけられない場合は `refreshNeeded` を立て、その操作で状態が変わったときだけ通知する。

**設計判断とトレードオフ** SNSへの更新要求を増やさず、先に成功した処理のDB書き込みを待てる。失効の確定は最大約3秒遅くなる。再照合の時間を越えて到着した書き込みは、この救済の対象外になる。

**検証テスト方法** 実施済み（3条件）。修正時点の `refreshProcess` にDBとSNSのスタブ、仮想待機を接続した。3回目に有効な新しい組が見えたときは再接続フラグ・通知とも0件。更新が見えないときはフラグと通知が各1件。比較対象が期限切れでフラグも既設定のときは再利用・再通知とも0件。いずれもSNSへの更新要求は1回だった。

**他SaaSに転用できる普遍原則** トークンの更新エラーを利用者の再認証に結び付ける前に、別の処理が同じアカウントの更新に成功していないかを照合する。通知は切断状態に移った時点で送る。

<a id="pe-0072"></a>

## PE-0072 TikTokの429・5xxでは失敗した動画チャンクだけを送り直す

**領域タグ** `TikTok` `rate-limit` `stream` ／ **重要度** 高 ／ **公開前必須度** P1

**出典** 対応するGHSAは未確認。 [PR #2379](https://github.com/gitroomhq/postiz-app/pull/2379) · [マージ d449f7c8b82f52a42f181419622c2d42e4cb5c8f](https://github.com/gitroomhq/postiz-app/commit/d449f7c8b82f52a42f181419622c2d42e4cb5c8f) · [チャンク再送 72cf4ddb](https://github.com/gitroomhq/postiz-app/commit/72cf4ddbba41c036e02303f24272d834de4fc693) · [入力ストリームの解放 e23445bf](https://github.com/gitroomhq/postiz-app/commit/e23445bf77979de38ab3acea0e9607fe0c365389)

**対象ファイル** [libraries/nestjs-libraries/src/integrations/social/tiktok.provider.ts L806–866](https://github.com/gitroomhq/postiz-app/blob/d449f7c8b82f52a42f181419622c2d42e4cb5c8f/libraries/nestjs-libraries/src/integrations/social/tiktok.provider.ts#L806-L866)

**何が問題だったか** 分割アップロード中に一つのPUTが429や5xxになると、動画全体が失敗していた。送信に使ったストリームはすでに消費されており、同じオブジェクトを再利用できない。

**確認した実装構造** `uploadTikTokChunk` は同じアップロード先・同じ `Content-Range` の入力を毎回開き直す。成功扱いは200・201・206。429または500以上のHTTP応答なら5秒待って最大3回再送する（初回込み4試行）。失敗応答と通信例外のどちらでも入力を解放する。通信例外はここで再送せず、呼び出し元へ返す。

**設計判断とトレードオフ** 再送単位をバイト範囲に限定するので、すでに転送した範囲も投稿の公開操作も繰り返さずに済む。固定5秒待機を採用しており、`Retry-After` に応じた待機やジッターはこのメソッドに含まれない。

**検証テスト方法** 実施済み（4条件）。HTTP、入力ストリーム、時計を差し替えた。429→503→201では同じ範囲を3回送り、入力は毎回別、失敗した2本は解放。429が続くと4試行で停止し、403と通信例外は各1試行で停止した。各ケースで待機回数と解放回数も一致した。

**他SaaSに転用できる普遍原則** 外部APIのリトライ単位は、相手が同じ操作として扱える最小単位にする。再送条件と上限に加え、入力を再生成し、前の試行の資源を解放できることを確かめる。

<a id="pe-0073"></a>

## PE-0073 OAuthの開始時に空いていたチャンネル枠を保存時に再確認する

**領域タグ** `OAuth` `state` `entitlement` ／ **重要度** 高 ／ **公開前必須度** P0

**出典** 対応するGHSAは未確認。 [PR #2517](https://github.com/gitroomhq/postiz-app/pull/2517) · [マージ 2e628a9227ff42eb55306aded7281c83f65cd28e](https://github.com/gitroomhq/postiz-app/commit/2e628a9227ff42eb55306aded7281c83f65cd28e)

**対象ファイル** [apps/backend/src/api/routes/integrations.controller.ts L284–289](https://github.com/gitroomhq/postiz-app/blob/2e628a9227ff42eb55306aded7281c83f65cd28e/apps/backend/src/api/routes/integrations.controller.ts#L284-L289) · [apps/backend/src/api/routes/no.auth.integrations.controller.ts L66–85](https://github.com/gitroomhq/postiz-app/blob/2e628a9227ff42eb55306aded7281c83f65cd28e/apps/backend/src/api/routes/no.auth.integrations.controller.ts#L66-L85) · [同ファイル L281–311](https://github.com/gitroomhq/postiz-app/blob/2e628a9227ff42eb55306aded7281c83f65cd28e/apps/backend/src/api/routes/no.auth.integrations.controller.ts#L281-L311)

**何が問題だったか** OAuthの往復中にも他の接続は完了する。開始時に空きがあった組織でも、コールバックで新しいチャンネルを保存する時点には契約枠が埋まっていることがある。一方、既存チャンネルの再接続は枠が満杯でも必要になる。

**確認した実装構造** 通常のOAuth経路では開始時に `state` に対応する組織IDと `codeVerifier` をRedisへ3,600秒保存し、コールバックで取得する。必要な値を解決できなければ保存前に止まる。検証情報を消費した後、SNSから返ったアカウントIDが当該組織に登録済みかを照合。今回加えた処理は、新規のときだけ `Create / CHANNEL` の利用権を再確認し、許可された場合に保存へ進む。

**設計判断とトレードオフ** 再接続の互換性を保ちつつ、認可画面を開いてから契約枠が変わる時間差を扱える。`state` の取得・削除は別操作で、枠の確認と行作成も別操作。残り1枠への厳密な同時受理制限には、枠の予約またはDB上の直列化が必要になる。PRレビューでも後者が指摘された。

**検証テスト方法** 提案。Redis・契約判定・保存先をスタブにする。有効な `state` と空き枠なら該当組織に1行、開始後に満杯なら新規行0件、同じ組織の既存チャンネルなら満杯でも同じ行に戻ることを確認する。期限切れでは保存0件。残り1枠での同時完了は別試験とし、契約上の上限を厳密に保証できるかは未確認。

**他SaaSに転用できる普遍原則** `state` はどの接続手続きを完了するかを示す。保存の可否は、その組織・その外部アカウント・完了時点の利用権から決める。

<a id="pe-0074"></a>

## PE-0074 Temporalの公開操作とSNSの完了待ちを分離する

**領域タグ** `Temporal` `scheduled-publish` `idempotency` ／ **重要度** 重大 ／ **公開前必須度** P0

**出典** 対応するGHSAは未確認。 [PR #1813](https://github.com/gitroomhq/postiz-app/pull/1813) · [マージ e7ad24a77e2c5df1cc5ebe4066b92e4687a47a66](https://github.com/gitroomhq/postiz-app/commit/e7ad24a77e2c5df1cc5ebe4066b92e4687a47a66)

**対象ファイル** [apps/orchestrator/src/workflows/post-workflows/post.workflow.v1.0.6.ts L31–55](https://github.com/gitroomhq/postiz-app/blob/e7ad24a77e2c5df1cc5ebe4066b92e4687a47a66/apps/orchestrator/src/workflows/post-workflows/post.workflow.v1.0.6.ts#L31-L55) · [同ファイル L274–352](https://github.com/gitroomhq/postiz-app/blob/e7ad24a77e2c5df1cc5ebe4066b92e4687a47a66/apps/orchestrator/src/workflows/post-workflows/post.workflow.v1.0.6.ts#L274-L352) · [同ファイル L467–486](https://github.com/gitroomhq/postiz-app/blob/e7ad24a77e2c5df1cc5ebe4066b92e4687a47a66/apps/orchestrator/src/workflows/post-workflows/post.workflow.v1.0.6.ts#L467-L486)

**何が問題だったか** PRにはYouTubeで二重投稿が起きたと記録されている。SNSへの公開と処理完了待ちを一つのActivityに入れていたため、公開が受理された直後のタイムアウトで、リトライが公開操作まで巻き戻していた。

**確認した実装構造** `postWorkflowV106` は公開・確定用の `postSocialPending` と `finalizePost` のTemporal最大試行数を1回、読み取り用の `checkPostStatus` を3回にした。`pending` はワークフローに戻し、通常20秒待ちながら上限90回のループで状態を照会する。最初の公開Activityがタイムアウトした分岐では、`ERROR` と結果未確認の通知を残して自動再投稿を止める。

**設計判断とトレードオフ** 応答が失われてもSNSでは投稿済みの可能性がある。自動再投稿を止めると人による確認が必要になるが、同じ投稿を二度公開するリスクを抑えられる。`maximumAttempts: 1` は個々のActivityの設定である。レビューでも指摘されたとおり、公開前後の成否を分類できない例外には外側のループが次の試行へ進み得る経路がある。全プロバイダーの一回限りの公開保証は未確認。

**検証テスト方法** 提案。Temporalのテスト環境と偽SNSで、公開の受付直後に応答だけ失われるケースを作る。公開Activityのタイムアウト後は公開呼び出し1回、結果未確認の通知1件を期待する。別途、`pending` が数回続いて完了するケースでは、照会回数だけ増え、公開呼び出しは1回のまま、最終的に外部投稿IDが反映されることを確認する。

**他SaaSに転用できる普遍原則** 外部に副作用を起こす操作と、その結果を読む操作には別の再試行方針を持たせる。応答が失われたときの利用者表示と照合手順まで決めておく。

<a id="pe-0075"></a>

## PE-0075 滞留投稿の再起動直前に、まだ予約中かをDBで読む

**領域タグ** `Temporal` `reconciliation` `scheduler` ／ **重要度** 高 ／ **公開前必須度** P1

**出典** 対応するGHSAは未確認。 [PR #2392](https://github.com/gitroomhq/postiz-app/pull/2392) · [マージ a08559620f9a46e45c91900ad8a0662ba49eba16](https://github.com/gitroomhq/postiz-app/commit/a08559620f9a46e45c91900ad8a0662ba49eba16)

**対象ファイル** [apps/orchestrator/src/activities/post.activity.ts L116–152](https://github.com/gitroomhq/postiz-app/blob/a08559620f9a46e45c91900ad8a0662ba49eba16/apps/orchestrator/src/activities/post.activity.ts#L116-L152) · [libraries/nestjs-libraries/src/database/prisma/posts/posts.repository.ts L66–75](https://github.com/gitroomhq/postiz-app/blob/a08559620f9a46e45c91900ad8a0662ba49eba16/libraries/nestjs-libraries/src/database/prisma/posts/posts.repository.ts#L66-L75)

**何が問題だったか** 滞留投稿の一覧を取得し、順番に処理する間に、元のワークフローが完了することがあった。終了後の `signalWithStart` は新規実行を始めるため、すでに公開済みの投稿が「投稿済み」エラーとして上書きされ、カレンダー上で失敗に見えていた。

**確認した実装構造** 候補ごとに `getPostState` が `deletedAt: null` の行から `state` だけを再取得する。`QUEUE` のときだけ投稿IDに基づくワークフローIDで `signalWithStart` を呼び、実行中なら `USE_EXISTING` で合流する。レビューで指摘された論理削除も、再照会の条件に含まれている。

**設計判断とトレードオフ** 候補1件につき小さなDB読み取りが1回増える一方、古い一覧が正しいと仮定する時間は大幅に短くなる。再照会とTemporal起動の間の競合は残るため、状態遷移を原子的に保証する修正としては扱えない。

**検証テスト方法** 実施済み（3条件）。固定版のActivityに候補一覧と状態の再照会結果、Temporalクライアントをスタブで渡した。`QUEUE` は同じ投稿IDと `USE_EXISTING` で1回起動要求。`PUBLISHED` と、削除等で再照会できない行は0回だった。実際のDBとTemporal間の競合頻度は未確認。

**他SaaSに転用できる普遍原則** 定期回復ジョブが拾った一覧は処理候補である。実行直前に永続状態を読み、完了済みの仕事を失敗へ戻さない遷移規則を持たせる。

<a id="pe-0076"></a>

## PE-0076 長時間の投稿Activityが何を待っていたかを残す

**領域タグ** `Temporal` `heartbeat` `observability` ／ **重要度** 中 ／ **公開前必須度** P1

**出典** 対応するGHSAは未確認。 [PR #1965](https://github.com/gitroomhq/postiz-app/pull/1965) · [マージ 027d4f75f282b68847ca8536493217a12dc45604](https://github.com/gitroomhq/postiz-app/commit/027d4f75f282b68847ca8536493217a12dc45604)

**対象ファイル** [libraries/nestjs-libraries/src/temporal/temporal.heartbeat.ts L18–79](https://github.com/gitroomhq/postiz-app/blob/027d4f75f282b68847ca8536493217a12dc45604/libraries/nestjs-libraries/src/temporal/temporal.heartbeat.ts#L18-L79) · [apps/orchestrator/src/activities/post.activity.ts L333–394](https://github.com/gitroomhq/postiz-app/blob/027d4f75f282b68847ca8536493217a12dc45604/apps/orchestrator/src/activities/post.activity.ts#L333-L394) · [libraries/nestjs-libraries/src/integrations/social.abstract.ts L18–25](https://github.com/gitroomhq/postiz-app/blob/027d4f75f282b68847ca8536493217a12dc45604/libraries/nestjs-libraries/src/integrations/social.abstract.ts#L18-L25)

**何が問題だったか** 稼働中のWorkerへ投稿Activityが配られても、30分の `StartToClose` タイムアウトまで手掛かりが残らない事例がPRに記録されている。メディア読み取り、SNSの公開応答待ち、内部処理のどこで止まったかを判別できなかった。

**確認した実装構造** `setHeartbeatDetails` がActivity固有の `Context` に直前の待機段階を記録し、`withHeartbeat` が15秒間隔で最新値を送る。`finally` でタイマーを解除する。契約照会、メディア解決、プロバイダーの公開などの直前に値を更新する。HTTPの診断用URLは `stripQuery` で有効なURLのoriginとpathnameに絞る。

**設計判断とトレードオフ** 既存の定期送信に便乗し、処理段階が変わるたびにTemporalへ通信する費用を避けた。最初の送信より早く終わるActivityには詳細が残らないことがある。これは待機箇所を調べる変更で、停止原因の解消や送信の再開には別の判断が要る。

**検証テスト方法** 提案。偽時計と独立した2つのActivityコンテキストを使う。一方をメディア待ち、他方をSNS応答待ちにし、15秒後に各履歴へ対応する段階だけが届くことを確認する。URLのクエリ値を履歴に出さず、正常終了・例外終了の両方でタイマーが停止することも合格条件にする。

**他SaaSに転用できる普遍原則** 長い外部待機には、処理単位で最後の段階を記録する。調査用の情報を残す経路にも、資格情報を渡さない契約を設ける。

<a id="pe-0077"></a>

## PE-0077 署名済みデータの用途を分け、セッション権限をDBで確定する

**領域タグ** `authentication` `JWT` `tenant-isolation` ／ **重要度** 重大 ／ **公開前必須度** P0

**出典** 公開PR番号は未確認。 [GHSA-fw23-6gv6-pr5p（Critical）](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-fw23-6gv6-pr5p) · [修正 a5affe62c74e39c1e7ac960d50d8418b807d532c](https://github.com/gitroomhq/postiz-app/commit/a5affe62c74e39c1e7ac960d50d8418b807d532c) · [v2.25.3](https://github.com/gitroomhq/postiz-app/releases/tag/v2.25.3)

**対象ファイル** [apps/backend/src/services/auth/auth.middleware.ts L40–61](https://github.com/gitroomhq/postiz-app/blob/a5affe62c74e39c1e7ac960d50d8418b807d532c/apps/backend/src/services/auth/auth.middleware.ts#L40-L61) · [apps/backend/src/api/routes/no.auth.integrations.controller.ts L441–452](https://github.com/gitroomhq/postiz-app/blob/a5affe62c74e39c1e7ac960d50d8418b807d532c/apps/backend/src/api/routes/no.auth.integrations.controller.ts#L441-L452)

**何が問題だったか** セッションと別用途のデータに署名の信頼がまたがり、トークンに載った利用者情報を権限判断に使っていた。公式Advisoryは、利用者や組織の乗っ取りに至り得るとしてCriticalと評価した。

**確認した実装構造** 修正版では接続設定の一部を暗号化して保存する。認証ミドルウェアは署名の検証後、利用者IDが文字列であることを確認してDBから本人を取得し、存在と有効化状態を確認する。管理者判定には再取得した利用者を使い、通常の組織選択もDB上の有効な所属に基づく。

**設計判断とトレードオフ** リクエスト時のDB照会は増えるが、セッション発行後に変わったアカウント状態や権限を反映できる。認証に使える証明と連携設定の保存値を別の用途として扱うため、発行側と受理側の両方を見直す必要がある。

**検証テスト方法** 提案。署名検証とユーザーリポジトリをスタブにし、正規セッションを受けた後に、DB上でロールを変更した利用者、無効化した利用者、削除した利用者を順に評価する。現在のロールの反映、無効・削除済みの拒否、設定保存がセッションを発行しないことを確認する。

**他SaaSに転用できる普遍原則** 本人確認に使える証明の用途を発行時に限定し、受け手で検証する。誰の権限で動くかは、検証済みの識別子とサーバーが管理する現在の所属・状態から決める。

<a id="pe-0078"></a>

## PE-0078 メディア転送先が変わるたびに外向き通信を再承認する

**領域タグ** `SSRF` `HTTP-redirect` `egress` ／ **重要度** 高 ／ **公開前必須度** P0

**出典** 公開PR番号は未確認。 [GHSA-34w8-5j2v-h6ww（High）](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-34w8-5j2v-h6ww) · [修正 30e8b777098157362769226d1b46d83ad616cb06](https://github.com/gitroomhq/postiz-app/commit/30e8b777098157362769226d1b46d83ad616cb06) · [v2.21.5](https://github.com/gitroomhq/postiz-app/releases/tag/v2.21.5)

**対象ファイル** [apps/backend/src/api/routes/public.controller.ts L180–217](https://github.com/gitroomhq/postiz-app/blob/30e8b777098157362769226d1b46d83ad616cb06/apps/backend/src/api/routes/public.controller.ts#L180-L217) · [libraries/nestjs-libraries/src/dtos/webhooks/webhook.url.validator.ts L59–105](https://github.com/gitroomhq/postiz-app/blob/30e8b777098157362769226d1b46d83ad616cb06/libraries/nestjs-libraries/src/dtos/webhooks/webhook.url.validator.ts#L59-L105)

**何が問題だったか** 公開メディアの取得で最初のURLは審査されても、HTTPクライアントが転送を自動追跡すると次の接続先は別になる。最初の宛先に与えた許可が、検証していない宛先にも及んでいた。

**確認した実装構造** 修正コミットのコードコメントが当該GHSAを名指ししている。`redirect: 'manual'` で転送を受け取り、相対参照を現在のURLから解決する。初回と各転送先で `isSafePublicHttpsUrl` を呼び、許可を確認してから取得する。転送は最大5回。許可判定に失敗した場合や上限後も転送が続く場合は処理を止める。

**設計判断とトレードオフ** 一般的なCDN転送を維持できる一方、転送ごとに検証のコストがかかる。この修正が扱うのはHTTPの転送先。名前解決時に検証した宛先と実接続先を一致させる課題は、一覧の別のAdvisoryにも記録されている。

**検証テスト方法** 提案。ポリシー判定とHTTPクライアントをスタブ化し、許可済みの相対転送では検証→取得が順番に呼ばれることを確認する。次の宛先をポリシーが拒否したら、そこへの取得回数は0。転送の上限でも停止することを仮の宛先だけで検査する。

**他SaaSに転用できる普遍原則** サーバーが外部データを読むときは、実際に接続する各宛先にポリシーを適用する。転送回数と拒否時の処理をHTTPクライアントの設定まで含めて定める。

<a id="pe-0079"></a>

## PE-0079 投稿メディアをWorkerが開く直前にも保存領域を検証する

**領域タグ** `path-traversal` `media-storage` `worker` ／ **重要度** 重大 ／ **公開前必須度** P0

**出典** 公開PR番号は未確認。 [GHSA-q6r4-5ph8-gr45（Critical）](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-q6r4-5ph8-gr45) · [修正 12db9bd2f428b628a62809669c3d76297e07750a](https://github.com/gitroomhq/postiz-app/commit/12db9bd2f428b628a62809669c3d76297e07750a) · [v2.25.3](https://github.com/gitroomhq/postiz-app/releases/tag/v2.25.3)

**対象ファイル** [libraries/nestjs-libraries/src/database/prisma/posts/posts.service.ts L616–637](https://github.com/gitroomhq/postiz-app/blob/12db9bd2f428b628a62809669c3d76297e07750a/libraries/nestjs-libraries/src/database/prisma/posts/posts.service.ts#L616-L637) · [libraries/nestjs-libraries/src/integrations/social.abstract.ts L345–366](https://github.com/gitroomhq/postiz-app/blob/12db9bd2f428b628a62809669c3d76297e07750a/libraries/nestjs-libraries/src/integrations/social.abstract.ts#L345-L366)

**何が問題だったか** 投稿に保存されたメディア参照をSNSへ渡すとき、Workerがサーバーのローカルファイルを開く。添付がアップロード領域内にあることを保証できず、投稿者にサーバー上のファイルを読ませるおそれがあった。

**確認した実装構造** 投稿サービスは `isAllowedMediaPath` で添付を選別する。プロバイダーの共通処理 `localMediaPath` でも、対象と `UPLOAD_DIRECTORY` を絶対パスに正規化し、ディレクトリ区切りを含めて配下であることを照合する。基底が未設定、または範囲外なら `BadBody` で読み取りを止める。

**設計判断とトレードオフ** 読取側にも検査を置くことで、すでに予約・保存済みの添付にも同じ規則が効く。入力側では添付の除外、読取側では投稿失敗という違いがある。利用者が修正すべき添付を判別できるよう、この差をテスト対象にする。

**検証テスト方法** 提案。ストレージをスタブにし、許可されたテスト画像とポリシー上の範囲外参照に対し、正規化後の参照・I/O呼び出し回数を確認する。保存済み投稿の読み取りも対象とし、許可済みだけが読み取られ、未設定の保存領域や拒否された参照ではI/Oが0回になることを期待する。

**他SaaSに転用できる普遍原則** ディスクを開く権限は実行プロセスにある。入力時に検査した値や古い保存値も、読み取りを実行する境界でストレージの許可範囲に照合する。

<a id="pe-0080"></a>

## PE-0080 公開プレビューで、後段のUIが解釈するHTML属性まで制限する

**領域タグ** `stored-XSS` `public-preview` `sanitization` ／ **重要度** 高 ／ **公開前必須度** P0

**出典** 公開PR番号は未確認。 [GHSA-5p8c-ff57-jhw8（High）](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-5p8c-ff57-jhw8) · [修正 11c325045ae55cbb0573c106bd6def217cd633a3](https://github.com/gitroomhq/postiz-app/commit/11c325045ae55cbb0573c106bd6def217cd633a3) · [v2.26.1](https://github.com/gitroomhq/postiz-app/releases/tag/v2.26.1)

**対象ファイル** [libraries/helpers/src/utils/sanitize.post.content.ts L19–59](https://github.com/gitroomhq/postiz-app/blob/11c325045ae55cbb0573c106bd6def217cd633a3/libraries/helpers/src/utils/sanitize.post.content.ts#L19-L59)

**何が問題だったか** 投稿本文を処理した後も入力由来の属性が残り、公開プレビューのツールチップがその値をHTMLとして解釈していた。閲覧者が開く画面で、保存された内容に二度目の解釈が起きる。

**確認した実装構造** 共通の `sanitizePostContent` がDOMPurifyに表示用タグ・属性の許可表を渡す。`ALLOW_DATA_ATTR: false` で任意のデータ属性を許可する既定動作を止め、エディターが使うメンションのID・ラベルは明示して残す。利用者の入力が後段へ持ち越せる属性をここで限定した。

**設計判断とトレードオフ** 任意の装飾用属性を残せなくなるが、メンションや通常のリンクといった既存機能は維持できる。プレビューに機能を足すたび、必要な属性と、その値を受け取るコンポーネントの扱いを一緒に確認する必要がある。

**検証テスト方法** 提案。段落・リンク・メンションに無害な独自データ属性を一つ添えた文書を保存し、公開プレビューのDOMを比較する。本文と許可したメンション属性が残り、許可表にない属性が消え、ツールチップに入力由来のHTMLが渡らないことを確認する。

**他SaaSに転用できる普遍原則** リッチテキストの安全性は、保存するHTMLと、それを再解釈するUIの組み合わせで決まる。公開画面が必要とするタグ・属性・値だけを引き渡す。

## 完了セルフチェック

- 入力JSONと照合日に取得した公式GitHub APIで、32件すべてのGHSA ID・重大度・公表日・URLが一致した。1行一覧の重複・欠落は0件。主分類の合計は8＋6＋5＋4＋3＋3＋3＝32、重大度の合計は8＋12＋11＋1＝32。
- PE-0071〜PE-0080の10件は連番。実装PR 6件は公式のマージ状態・SHA・URLを照合し、セキュリティ修正4件はGHSA・コミット・リリースタグの対応を照合した。4コミットともGitHubの関連PR一覧は0件だった。PE-0078はAdvisoryが示す修正版への収録と、修正コード内のGHSA IDから対応を確認した。
- 記載したPostizの13個のコミットSHAと、版とファイルの組み合わせ17件（14パス）をGitのツリーで確認した。すべてのコードリンクで指定行が存在し、部分クローンに内容がないファイルは固定SHAの原本を個別に取得してGitのblobハッシュと照合した。比較に使ったPapermarkの3件も公式PRのマージ記録と既存記録のSHAが一致した。
- PE-0071・0072・0075では該当SHAから対象メソッドを取り出して実行し、DB、SNS、Temporal、時計のうち各メソッドが使う依存先をスタブ化した。合計10条件（3＋4＋3）が成功。残る7件のテスト方法は提案で、実SNS、フルアプリのE2E、運用環境での修正効果は未確認。

## 調査結果の要約

**32件の傾向**　SSRFが8件（25%）。Critical 8件とHigh 12件を合わせて20件（62.5%）で、ファイル関連3件はすべてCriticalだった。多さから優先する外向き通信と、影響の大きさから優先するファイル処理の両方が見える。

**抽出した10件**

| 領域 | 事例 |
|---|---|
| 外部SNS・OAuth | [PE-0071](#pe-0071) トークン更新競合 ／ [PE-0072](#pe-0072) TikTokチャンク再送 ／ [PE-0073](#pe-0073) OAuthコールバックの契約枠 |
| Queue・Worker | [PE-0074](#pe-0074) Temporalの公開と完了待ち ／ [PE-0075](#pe-0075) 滞留投稿の状態再照会 ／ [PE-0076](#pe-0076) 長時間Activityの待機箇所 |
| セキュリティ | [PE-0077](#pe-0077) セッション用途と権限 ／ [PE-0078](#pe-0078) 転送先の再検証 ／ [PE-0079](#pe-0079) メディアの保存領域 ／ [PE-0080](#pe-0080) 公開プレビューの属性 |

**Papermarkとの比較で見えたTypeScript SaaS共通教訓3点**　Papermark側は既存記録と対応するマージ済みPRを参照した。 [Papermarkの10事例](./papermark_deep_10.md)

1. **OAuthを完了する組織と権限を、保存する時点で決める。** Postizは `state` から組織を引き、新規チャンネルの契約枠を保存直前に確認する（PE-0073）。PapermarkのSlack連携も `state` からチームを引き、コールバックで現在の所属を確認してトークンを保存する。認可画面を開いていた時間に変わり得る条件を列挙すると、再照合すべき項目が決まる。 [Papermark PR #1865](https://github.com/papermark/papermark/pull/1865)
2. **URLを受け取った後も、接続先と保存する内容を検証する。** Postizはメディア取得の各転送先を審査する（PE-0078）。PapermarkはWebhook経由の文書取り込みで取得先を検査し、Content-Typeが欠けた応答やHTMLを保存前に拒否する。TypeScript上の `string` やURL構文の検証だけでは、接続先や取得物の性質は決まらない。 [Papermark PR #1829](https://github.com/papermark/papermark/pull/1829)
3. **DBの外で成功し得る操作に、照合できる途中状態を設ける。** PostizはSNSに受理された後の投稿を `pending` として照会する（PE-0074）。Papermarkのデータルーム凍結ではDB更新、Trigger.devの起動、S3へのZIP保存が別々に完了し、起動後のエラーには補償が伴う。操作IDと外部の成果物を照合すれば、操作を再実行するか、完了済みの結果の記録だけを回復するかを判断できる。 [Papermark PR #2159](https://github.com/papermark/papermark/pull/2159)
