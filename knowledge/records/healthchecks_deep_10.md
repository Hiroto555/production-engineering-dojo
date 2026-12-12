# Healthchecks の高負荷・信頼性・DB運用 10事例

候補 JSON から6件、Git 履歴から4件を採録した。全件をローカルクローンのコミットと `lab.sqlite` の `commits`・`stage1_flags` に照合し、CVE は `security_advisories` でも確認した。日付は Git の著者日。重要度と P0（該当機能の公開前に必要）・P1（運用規模や提供条件に応じて必要）は、この資料での評価。

## 重要コミット 10件

### PE-0021 SQLite の書き込みロックをトランザクション開始時に取得する

- **領域タグ** `SQLite` / `Database` / `Concurrency`
- **重要度／公開前必須度** 高 / **P0**（SQLite で同時書き込みがある構成）
- **出典** `fd0c428e29a906245fb3a31bfaf6c877167a5a50`（2024-09-09）。[コミット](https://github.com/healthchecks/healthchecks/commit/fd0c428e29a906245fb3a31bfaf6c877167a5a50)
- **変更ファイル** `CHANGELOG.md`、`hc/settings.py`。
- **本番問題** セルフホスト環境で Ping の `Check.save()` が散発的に `OperationalError: database is locked` となり、HTTP 500 を返していた。開発者は並行度2でもエラーを再現した。[障害報告と開発者の検証](https://github.com/healthchecks/healthchecks/issues/1057)
- **核心Diff（Before / After）** SQLite の接続設定に待機時間とトランザクション開始モードを追加した。

  ```diff
           "ENGINE": "django.db.backends.sqlite3",
           "NAME": os.getenv("DB_NAME", BASE_DIR / "hc.sqlite"),
  +        "OPTIONS": {
  +            "init_command": "PRAGMA busy_timeout = 5000;",
  +            "transaction_mode": "IMMEDIATE",
  +        },
  ```

- **設計判断とトレードオフ** 書き込みロックの取り合いをトランザクションの入口へ移す。途中で読み取りから書き込みに昇格するときの即時失敗を避け、待機できる競合では最大5秒待つ。SQLite の同時ライターは引き続き1つで、長いトランザクションは後続の応答を遅らせる。コミット本文は「"transaction_mode IMMEDIATE" starts transactions in read/write mode, required to make busy_timeout work.」と説明する。
- **テストでの証明方法** パッチにテスト変更はない。同時点の `hc/api/tests/test_ping.py` の `PingTestCase.test_it_works` は正常応答、`Check` 更新と `Ping` 保存を検証する。設定変更による競合改善は、同時 HTTP Ping を送る開発者の修正前後の比較で裏づけられる。その試験では修正後にロックエラーが出なかった。[開発者の修正前後の比較](https://github.com/healthchecks/healthchecks/issues/1057)
- **普遍原則** ロック競合を扱う際は、タイムアウト値とロックを取得する時点を一緒に設計する。通常の保存テストに加えて、独立接続が競合する条件で確かめる。

### PE-0022 Ping 受信回数に合わせてチェックごとの履歴を間引く

- **領域タグ** `Ping ingestion` / `Retention` / `Database`
- **重要度／公開前必須度** 高 / **P1**（継続的にイベントが蓄積する構成）
- **出典** `e1f51093f1cc913fc71d5507038de7787dafafae`（2021-10-21）。[コミット](https://github.com/healthchecks/healthchecks/commit/e1f51093f1cc913fc71d5507038de7787dafafae)
- **変更ファイル** `CHANGELOG.md`、`README.md`、`hc/api/models.py`、`hc/api/tests/test_check_model.py`。削除は `hc/api/management/commands/prunepings.py`、`hc/api/management/commands/prunepingsslow.py`、`hc/api/tests/test_prunepings.py`、`hc/api/tests/test_prunepingsslow.py`。
- **本番問題** Ping と通知が蓄積し続け、古いログを取り除く運用が別途必要だった。SQLite 利用者からは大量削除後も DB ファイルが縮まないという報告があった。[運用報告と実装の説明](https://github.com/healthchecks/healthchecks/issues/556)
- **核心Diff（Before / After）** 独立した全体整理コマンドから、受信したチェックの保存直後に回数を見て整理する処理へ移した。

  ```diff
           ping.save()
  +
  +        # Every 100 received pings, prune old pings and notifications:
  +        if self.n_pings % 100 == 0:
  +            self.prune()
  ```

- **設計判断とトレードオフ** 100受信ごとに、そのチェックの `n_pings - ping_log_limit` 以前の Ping と、残った最古の Ping より古い通知を削除する。保存のたびに削除クエリを発行するコストと別ジョブの運用を抑えられる。整理が走るリクエストには同期削除のコストが乗り、次の節目までは保持件数を超えうる。ここで抑えるのは論理行数で、SQLite ファイルの縮小には別途領域回収が関わる。
- **テストでの証明方法** 追加された `hc/api/tests/test_check_model.py` の `CheckModelTestCase.test_it_prunes` は `prune()` を直接呼び、古い Ping と通知が消え、最新 Ping が残ることを検証する。100件の起動境界とリクエスト遅延は、このテストと別の検証対象。
- **普遍原則** 高頻度イベントはチェックやテナントごとに保持量を決め、削除コストを分散する。まれに削除が走るリクエストも、末尾レイテンシの測定に含める。

### PE-0023 最古の Ping を求める並び順で PostgreSQL の索引選択を改善する

- **領域タグ** `PostgreSQL` / `Query planning` / `Index`
- **重要度／公開前必須度** 高 / **P1**（テーブルが大きくチェック単位の検索が頻繁な構成）
- **出典** `b0f8c730f5bc297aaf85aa350826f132b26cd90e`（2023-12-21）。[コミット](https://github.com/healthchecks/healthchecks/commit/b0f8c730f5bc297aaf85aa350826f132b26cd90e)
- **変更ファイル** `hc/api/models.py`。
- **本番問題** 古い通知の削除境界を求める `Check.prune()` が、チェックで絞って最古の Ping を1件取得する際、主キーの索引を選ぶと対象外の行を大量に読む可能性があった。
- **核心Diff（Before / After）** 最古の時刻を求めるクエリで `earliest()` の並び順を変更した。コメントは省略。

  ```diff
  -            ping = self.ping_set.earliest("id")
  +            ping = self.ping_set.earliest("created")
  ```

- **設計判断とトレードオフ** 著者の環境では `api_ping.owner_id` の索引で対象チェックの少数行を絞り、その中で時刻順を評価できた。コミット本文は旧式について「Postgres may decide to use the index for the api_ping.id column and scan almost the entire table.」と説明する。プランは統計やデータ分布に依存する。ID 順と時刻順がずれるデータでは、古さを時刻で定義すること自体も仕様判断になる。
- **テストでの証明方法** パッチにテスト変更はない。同時点の `hc/api/tests/test_check_model.py` の `CheckModelTestCase.test_it_prunes` は保持・削除の挙動を検証する。性能の検証には、代表的な行数とチェックごとの偏りを持つ PostgreSQL 上で、この取得クエリの `EXPLAIN (ANALYZE, BUFFERS)` を比較し、走査行数とバッファ読み取りを確認する。
- **普遍原則** 大きなテーブルの `WHERE`・`ORDER BY`・`LIMIT` は一つのアクセスパターンとして扱う。行の意味を決めたうえで、実際のプランを見て索引設計を決める。

### PE-0024 成功 Ping の表現をデータ移行で NULL にそろえる

- **領域タグ** `Data migration` / `Data integrity` / `Ping history`
- **重要度／公開前必須度** 高 / **P0**（既存データを持つ環境で新しい不変条件を適用する場合）
- **出典** `39aeaa27863d0cd656b875962d1e117e630930b9`（2025-12-17）。[コミット](https://github.com/healthchecks/healthchecks/commit/39aeaa27863d0cd656b875962d1e117e630930b9)
- **変更ファイル** `hc/api/migrations/0120_fix_ping_kind.py`、`hc/api/models.py`、`hc/front/tests/test_ping_details.py`。
- **本番問題** 成功を表す `Ping.kind` に `NULL` と空文字が混在しうる。従来の表示は既知の種類に該当しない値を「Success」として扱うため、将来の不正値も成功扱いになる余地があった。
- **核心Diff（Before / After）** 先に保存済みの空文字を正規化し、表示側の成功分岐で `None` を検証する。

  ```diff
  +    Ping = apps.get_model("api", "Ping")
  +    Ping.objects.filter(kind="").update(kind=None)
  ```

  ```diff
  +        assert self.kind is None
           return "Success"
  ```

- **設計判断とトレードオフ** マイグレーションの履歴モデルで該当行だけを集合更新する。再適用しても変換済みの行は対象外で、逆方向は `RunPython.noop` のため元の空文字を復元しない。大量に該当する環境では単一 UPDATE のロック時間と WAL 量が移行コストになる。著者は CHECK 制約を見送り、「I don't want to risk any performance impact and so instead added an assert」と明記した。アサーションの検知範囲は表示経路に限られる。
- **テストでの証明方法** `hc/front/tests/test_ping_details.py` の `PingDetailsTestCase.test_it_displays_duration` が成功 Ping の fixture を `None` に変更し、開始から成功までの5分が表示されることを確認する。マイグレーション自体を証明するには旧状態に空文字、`NULL`、失敗種別を投入し、移行後に空文字の行だけが変換されたことを検証する。
- **普遍原則** 既存行の正規化を先に実施し、新しい不変条件を適用する。変更対象と逆方向で失われる情報を移行時点で明示する。

### PE-0025 Webhook の一回の待機時間と総試行回数を設計する

- **領域タグ** `Webhook` / `Timeout` / `Retry`
- **重要度／公開前必須度** 高 / **P0**（外部 HTTP 通知を提供する場合）
- **出典** `28af3720f4010ddadbb74dc99bbfa1f036cea25b`（2024-09-11）。[コミット](https://github.com/healthchecks/healthchecks/commit/28af3720f4010ddadbb74dc99bbfa1f036cea25b)
- **変更ファイル** `CHANGELOG.md`、`hc/api/tests/test_notify_webhook.py`、`hc/api/transports.py`、`templates/integrations/webhook_form.html`。
- **本番問題** 受信先の応答が遅く、配信済みの通知が手動テスト画面で失敗扱いになるという報告があった。その報告を受けて2021年に待機時間を5秒から10秒へ延ばし、採録コミットではさらに30秒へ延ばした。[先行の運用報告](https://github.com/healthchecks/healthchecks/issues/569) [10秒化のコミット](https://github.com/healthchecks/healthchecks/commit/6158f9c5398bbbe6a389228d72467a47e4618a7b)
- **核心Diff（Before / After）** 一試行の許容時間を延ばし、試行後の経過時間による打ち切りを削除した。

  ```diff
  -                timeout=10,
  +                timeout=30,
  ```

  ```diff
  -                if tries_left == 0 or time.time() - start > 15:
  +                if tries_left == 0:
                       raise e
  ```

- **設計判断とトレードオフ** 実通知は一時的な失敗なら最大3回、恒久エラーは即終了、手動テスト通知は1回。遅い連携先の完了を待てる一方、通常配送の HTTP 待ちがワーカーを長く占有し、送信結果が不明なまま再試行すると同じ副作用が起きうる。コミット本文は「a single webhook delivery can take up to 3*30=90 seconds.」と記し、HTTP 試行時間の上限を示す。手動テストを1回に抑える方針は2020年に導入された。[手動テストの再試行を止めたコミット](https://github.com/healthchecks/healthchecks/commit/0b685e8b5ab625a9fc77d60f83cc9b7566b886fd)
- **テストでの証明方法** `hc/api/tests/test_notify_webhook.py` の `NotifyWebhookTestCase.test_webhook` に `timeout=30` のアサーションを追加した。同じファイルの `test_webhooks_handle_curl_errors` と `test_webhooks_handle_500` は3試行、`test_webhooks_dont_retry_when_sending_test_notifications` は1試行を検証する。これらはモックによる引数と回数の確認で、実時間の測定は含まない。
- **普遍原則** 試行ごとの制限、配送全体の期限、失敗種別、手動検証の待ち時間を明示する。副作用を持つ通知の再試行には、受信側で重複を扱う契約も設ける。

### PE-0026 メールアドレス変更の確定直前に使用状況を再確認する

- **領域タグ** `Account integrity` / `Concurrency` / `Email change`
- **重要度／公開前必須度** 高 / **P0**（メールアドレスをアカウント識別に使う場合）
- **出典** `438c94efb7287b7d90674e0c0680a53e212b0cc6`（2022-07-21）。[コミット](https://github.com/healthchecks/healthchecks/commit/438c94efb7287b7d90674e0c0680a53e212b0cc6)
- **変更ファイル** `CHANGELOG.md`、`hc/accounts/tests/test_change_email_verify.py`、`hc/accounts/views.py`。
- **本番問題** 変更申請から確認リンクの処理までの間に、変更先が別のアカウントに使われる場合がある。コミット本文では、一意制約がある環境では確定時に500、制約のない環境ではアドレスが重複する、と説明している。
- **核心Diff（Before / After）** 認証済みの変更処理で、新しい値を保存する直前に再照会する。

  ```diff
           if new_email:
  +            if User.objects.filter(email=new_email).exists():
  +                request.session["bad_link"] = True
  +                return redirect("hc-login")
  +
               user.email = new_email
  ```

- **設計判断とトレードオフ** 利用者の操作待ちをまたいだ大きな競合窓を、確定時の照会と保存の間まで狭める。変更先が既に使われていれば元のアドレスを保持する。著者は「Currently this is not done in a transaction block, so the race condition still exists in theory」と明記した。一意性の厳密な保証には DB 制約と、競合時の制約違反を通常の失敗応答に変換する処理が要る。
- **テストでの証明方法** `hc/accounts/tests/test_change_email_verify.py` の追加テスト `ChangeEmailVerifyTestCase.test_it_handles_unavailable_email` が変更先を使用済みにした状態で確定し、ログイン画面への誘導、失敗メッセージ、元のアドレスの保持を検証する。照会と保存を同時に競わせるテストとは別。
- **普遍原則** 人が確認リンクを開くまで待つ処理は、確定時に業務条件を再評価する。システム全体の一意性は DB に保証させる。

### PE-0027 メールの登録有無を公開画面の応答に出さない

- **領域タグ** `Privacy` / `Authentication` / `CVE-2023-0440`
- **重要度／公開前必須度** 中（アドバイザリでは Medium） / **P0**（公開の登録・メールログインを提供する場合）
- **出典** `359edbd2709e27b60687061a32e19322bc971c1f`（2023-01-23）。修正版 v2.6。[コミット](https://github.com/healthchecks/healthchecks/commit/359edbd2709e27b60687061a32e19322bc971c1f) [GHSA-frxj-v529-jv6w](https://github.com/healthchecks/healthchecks/security/advisories/GHSA-frxj-v529-jv6w)
- **変更ファイル** `CHANGELOG.md`、`hc/accounts/forms.py`、`hc/accounts/tests/test_login.py`、`hc/accounts/tests/test_signup.py`、`hc/accounts/views.py`、`templates/accounts/login_link_sent.html`、`templates/accounts/signup_result.html`。
- **本番問題** 登録・メールログインの公開応答にアカウントの有無が反映され、登録情報の機密性が損なわれていた。[公式アドバイザリ](https://github.com/healthchecks/healthchecks/security/advisories/GHSA-frxj-v529-jv6w)
- **核心Diff（Before / After）** 登録確認画面の案内をアカウント作成結果から切り離し、入力エラーのない場合の共通案内に変更した。ログイン確認画面にも共通のメール確認案内を出す。

  ```diff
   {% for error in form.identity.errors %}
   <p class="text-danger">{{ error }}</p>
  -{% endfor %}
  -
  -{% if created %}
  -<p class="text-success">Account created, please check your email!</p>
  -{% endif %}
  +{% empty %}
  +<p class="text-success">Please check your email!</p>
  +{% endfor %}
  ```

- **設計判断とトレードオフ** 文言変更に加え、フォームからアカウント有無を公開に伝えるエラーを除き、有効な入力の画面遷移や Cookie をそろえた。アカウント作成とメール配送の判断は内部に残し、入力形式のエラーは引き続き伝える。画面が利用者に知らせる情報を一般化する分、登録済みかどうかを利用者がその場で診断できる情報も減る。
- **テストでの証明方法** 追加された `hc/accounts/tests/test_login.py` の `LoginTestCase.test_it_handles_unknown_email` は共通の確認画面への遷移と Cookie、送信抑止を検証する。更新された `hc/accounts/tests/test_signup.py` の `SignupTestCase.test_it_handles_existing_users` は共通案内と Cookie を確認し、不要なメールが送られないことを検証する。
- **普遍原則** 本人確認前に使える入力フォームでは、機密な内部状態に応じて公開応答を変えない。文言・遷移・Cookie の契約と、内部の副作用の契約をテストする。

### PE-0028 課金履歴に返金の符号と取引種別を表示する

- **領域タグ** `Billing` / `Refunds` / `Presentation`
- **重要度／公開前必須度** 中 / **P0**（返金を含む顧客向け課金履歴を公開する場合）
- **出典** `080e44f7ba2d3c5016060fdd19f4c559d671e2fc`（2019-06-04）。[コミット](https://github.com/healthchecks/healthchecks/commit/080e44f7ba2d3c5016060fdd19f4c559d671e2fc)
- **変更ファイル** `hc/payments/tests/test_billing_history.py`、`static/css/billing.css`、`templates/payments/billing_history.html`。
- **本番問題** Braintree の返金取引が通常の請求と同様の金額・請求書リンクで表示され、入出金の方向と書類の関係を履歴から判断しにくかった。
- **核心Diff（Before / After）** 通貨ごとの接頭辞を付ける分岐を、取引種別で金額の符号を決める分岐へ変更した。

  ```diff
  -                {% if tx.currency_iso_code == "USD" %}
  -                    ${{ tx.amount }}
  -                {% elif tx.currency_iso_code == "EUR" %}
  -                    €{{ tx.amount }}
  +                {% if tx.type == "credit" %}
  +                -{{ tx.amount }} {{ tx.currency_iso_code }}
  ```

- **設計判断とトレードオフ** `credit` 行は負号付き、`Type` 列でも明示し、PDF Invoice リンクを表示対象から外す。この修正は決済結果のテンプレート表示に閉じている。表示ロジックは決済事業者の種別を直接参照するため、事業者を追加する場合は取引種別と符号の対応を揃える必要がある。この履歴画面は採録時点の実装で、2023年に OSS 側の課金機能の大半が整理された。[後続の課金コード整理](https://github.com/healthchecks/healthchecks/commit/a308997b3a8617cbe970ffe701156265c5b8ab68)
- **テストでの証明方法** `hc/payments/tests/test_billing_history.py` の `BillingHistoryTestCase.test_it_works` では `created_at` をモックに足し、画面に金額と取引 ID が出ることを確認する。返金の表示契約を証明するには、請求と `credit` の両方を fixture に含め、符号・種別・該当行の請求書リンクを検証する。
- **普遍原則** 金額の方向は決済事業者の明示的な取引種別から決める。履歴の回帰テストには正負両方の取引を入れ、金額と関連書類を行単位で確かめる。

### PE-0029 ntfy の宛先ごとに RDB の TokenBucket で送信量を抑える

- **領域タグ** `Rate limiting` / `Token bucket` / `ntfy`
- **重要度／公開前必須度** 中 / **P1**（同じ外部宛先に通知が集中する連携）
- **出典** `d58a7a6cf7a21c2064335a4a8e23998835bab024`（2025-09-09）。[コミット](https://github.com/healthchecks/healthchecks/commit/d58a7a6cf7a21c2064335a4a8e23998835bab024)
- **変更ファイル** `hc/api/models.py`、`hc/api/tests/test_notify_ntfy.py`、`hc/api/transports.py`。
- **本番問題** 多数のチェックが同じ ntfy の宛先へ送る場合、短時間に外向き通知が集中しうる。送信前に宛先を単位として抑制する仕組みを加えた。
- **核心Diff（Before / After）** `Ntfy.notify()` の入口で送信可否を判断し、超過を配送エラーとして扱う。

  ```diff
  +        if not TokenBucket.authorize_ntfy(ntfy.url, ntfy.topic):
  +            raise TransportError("Rate limit exceeded")
  ```

  ```diff
  +        return TokenBucket.authorize(f"ntfy-{hashed}", 6, 60)
  ```

- **設計判断とトレードオフ** サーバー URL とトピックのソルト付きハッシュをキーとして、ワーカー間で DB 行を共有する。コミット本文の設計値は「6 messages for a single topic per minute」。実装は容量6、60秒で容量分が補充されるトークンバケットなので、固定窓の厳密な上限とは意味が異なる。既存の `TokenBucket.authorize()` のコメントにある通り、同時更新によるトークン消費の取りこぼしも許容する。
- **テストでの証明方法** 追加された `hc/api/tests/test_notify_ntfy.py` の `NotifyNtfyTestCase.test_it_obeys_rate_limit` は対象バケットを空にして通知し、`Notification.error` に `Rate limit exceeded` が記録されることを検証する。呼び出し回数や並行時の正確な上限は、このテストと別の検証対象。
- **普遍原則** 外部サービスの制限単位に合わせてキーを決め、送信前に判断する。概算の流量抑制と厳密な課金・契約上限では、必要な同時更新保証が異なる。

### PE-0030 外向き HTTP の許可プロトコルと接続先 IP を制限する

- **領域タグ** `SSRF defense` / `Outbound HTTP` / `Network policy`
- **重要度／公開前必須度** 高 / **P0**（利用者設定の宛先へサーバーが接続する場合）
- **出典** `64bb43f74f91290d36fa0fab19192a20b072a19b`（2022-08-16）。[コミット](https://github.com/healthchecks/healthchecks/commit/64bb43f74f91290d36fa0fab19192a20b072a19b)
- **変更ファイル** `CHANGELOG.md`、`docker/.env.example`、`hc/lib/curl.py`、`hc/settings.py`、`templates/docs/self_hosted_configuration.html`、`templates/docs/self_hosted_configuration.md`。
- **本番問題** Webhook などで利用者が宛先を設定できる場合、サーバー側のネットワークから意図しないサービスに接続するリスクがある。既定の接続ポリシーを共通 HTTP クライアントに組み込んだ。
- **核心Diff（Before / After）** URL 設定に HTTP(S) の許可リストと、実接続先を評価するコールバックを追加した。

  ```diff
       c.setopt(c.URL, url)
  +    c.setopt(c.PROTOCOLS, c.PROTO_HTTP | c.PROTO_HTTPS)
  +    c.setopt(c.OPENSOCKETFUNCTION, opensocket)
  ```

- **設計判断とトレードオフ** ソケット生成時の接続先アドレスにポリシーを適用し、既定で private IP への接続を拒否する。内部サービス連携が必要なセルフホスト環境のため設定を用意した。適用範囲はこのクライアントを使う通信で、後続の Apprise 用システムチェックは独自クライアントにも接続ポリシーの確認が要ることを示している。[Apprise 用システムチェック](https://github.com/healthchecks/healthchecks/commit/6780ed82b57b4c43c8cfe292f83fd7d75800ea9c)
- **テストでの証明方法** パッチにテスト変更はない。翌日の `1f10aedf6cc0d56dc686f547f51625b375a430f3` が `hc/lib/tests/test_curl.py` に `CurlTestCase.test_it_rejects_private_ip` と `test_it_accepts_private_ip` を追加し、モックで既定の拒否と許可設定時の挙動を確認している。これはクライアントのポリシー分岐を検証する単体テスト。[テスト追加コミット](https://github.com/healthchecks/healthchecks/commit/1f10aedf6cc0d56dc686f547f51625b375a430f3)
- **普遍原則** 外向き通信は共通クライアントの接続時とネットワークの出口で制御する。新しい連携が別クライアントを持ち込むときは同じ接続ポリシーを適用する。

## 少人数・1日1.7億 Ping を支える簡素化アーキテクチャの5原則

Healthchecks.io の運営者は1名で、公式の2026年12月1日更新値は **1日1億7,300万件の処理済み Ping**。2025年7月に運営者が公表したホスト版の構成では、受信を非公開の Go ハンドラーが担い、PostgreSQL にバッチで書く。OSS には Django の受信実装と Docker の起動構成がある。以下の行番号はローカル OSS の `486b7b1911277690937a81568a7751dead47e1d2` に固定した。[Healthchecks.io の運営・統計](https://healthchecks.io/about/) [Go 受信処理と PostgreSQL バッチ化](https://blog.healthchecks.io/2025/07/throughput-upgrade-with-train-illustrations/)

### 1. Ping 受信では状態とイベントを短いトランザクションで確定する

`ping()` が入力を検証して `Check.ping()` を呼ぶ。状態、次回判定時刻、カウンターの更新と `Ping` の作成を一つの DB トランザクションに収めることで、通知処理が更新済みの状態と未保存の Ping を同時に読む窓を閉じる。OSS ではこの基本形を使い、ホスト版では Go プロセス内で仕事を集めて PostgreSQL の `SELECT`・パイプライン化した `UPDATE`・`COPY` を一つのトランザクションで行う。運営者は2025年7月の記事で1.1万件/秒超のスパイクをログで観測したと報告している。時刻境界に負荷が集中するなら、まず DB 往復回数とバックログが解消するまでの時間を測り、受信経路の変更を判断できる。[hc/api/views.py:198–261](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/api/views.py#L198-L261) [hc/api/models.py:493–564](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/api/models.py#L493-L564) [ホスト版の計測とバッチ構成](https://blog.healthchecks.io/2025/07/throughput-upgrade-with-train-illustrations/)

### 2. 通知と定期処理の作業リストを RDB から取得する

`Check.alert_after` と未処理の `Flip` を使い、部分索引でワーカーが探す対象に絞る。常駐の `sendalerts` は SQL で期限到来と未処理を調べ、最大同時数をセマフォで制限し、空振り時は2秒待つ。`sendreports --loop` も次回送信日を DB から選ぶ。これで通知・定期処理のための Celery ブローカーを個別に運用するコストを省ける。送信前に処理済みを記録するため、プロセス停止時の配送欠落はありうる。配送継続が要件なら、再取得と外部送信の重複を扱う設計が要る。[hc/api/models.py:222–237](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/api/models.py#L222-L237) [hc/api/models.py:1363–1386](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/api/models.py#L1363-L1386) [sendalerts.py:91–139](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/api/management/commands/sendalerts.py#L91-L139) [sendalerts.py:194–215](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/api/management/commands/sendalerts.py#L194-L215) [sendreports.py:34–67](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/api/management/commands/sendreports.py#L34-L67)

### 3. 履歴件数と大きなペイロードに別々の上限を設ける

受信側で保存本文を `PING_BODY_LIMIT` までに切り詰める。S3 を構成した OSS では、100バイトを超える本文をオブジェクトに回して DB にサイズを残す。アップロードは DB コミット後に行うため DB ロックの範囲を広げずに済むが、同じリクエスト内の I/O であり、DB 行と本文の両方が揃うまでに時間差がある。履歴の整理はチェック単位で行い、全体を整理する運用コマンドも逐次処理にしている。[hc/api/views.py:225–228](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/api/views.py#L225-L228) [hc/settings.py:271–277](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/settings.py#L271-L277) [hc/api/models.py:553–610](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/api/models.py#L553-L610) [prunepingsslow.py:14–34](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/api/management/commands/prunepingsslow.py#L14-L34)

### 4. 入口の流量制限はプロキシ、アプリ固有の制限は既存 DB に置く

公開されたホスト版構成では HAProxy と NGINX が入口の負荷を絞る。OSS の通知先などのアプリ固有の制限には、キーあたり1行の `TokenBucket` を再利用し、古い行を `prunetokenbucket` で削除できる。概算の制限で足りる箇所に絞れば、共有カウンター用に Redis を運用するコストが要らない。精度や同一キーへの更新集中が問題になる場合は、そのキーの競合と DB 負荷を計測して次の構成を決める。[ホスト版の入口構成](https://blog.healthchecks.io/2025/07/throughput-upgrade-with-train-illustrations/) [hc/api/models.py:1440–1468](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/api/models.py#L1440-L1468) [prunetokenbucket.py:12–20](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/api/management/commands/prunetokenbucket.py#L12-L20)

### 5. 同じアプリを Web と常駐処理に分け、復旧対象を絞る

OSS の参照 Docker 構成は1つのイメージから Gunicorn、`sendalerts`、`sendreports` を別プロセスとして起動する。Web ワーカー数は設定で変えられ、DB は SQLite の既定値から PostgreSQL に切り替えられる。起動スクリプトは子プロセスの終了を検知して終了コードを返すため、コンテナの再起動は実行環境が担う。ホスト版の公開情報ではアプリサーバーを負荷分散し、PostgreSQL にホットスタンバイと日次の完全バックアップを持つ。切り替え判断を人が担うため、復旧時間は運用者の対応にも依存する。[docker/run.sh:14–31](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/docker/run.sh#L14-L31) [docker/gunicorn.conf.py:8–19](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/docker/gunicorn.conf.py#L8-L19) [hc/settings.py:205–240](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/settings.py#L205-L240) [ホスト版の可用性と復旧](https://healthchecks.io/about/#reliability-guarantees)

## 完了セルフチェック

- 10件すべてを `git show` で確認し、SHA・著者日・変更パスを Git と `lab.sqlite` に照合した。削除ファイルは親コミットで確認した。
- Wave 1 の PE-0004〜PE-0007 にある DB 接続解放、S3 サーキットブレーカー、`sendalerts` の CAS・Poison Pill 対処、Webhook ヘッダの CRLF 対策との重複はゼロ。
- テストの確認はコードと Diff の静的照合。テスト変更のない3件は、既存テストまたは後続のテストと、そこで検証される範囲を記載した。

| ID | Commit SHA |
| --- | --- |
| PE-0021 | `fd0c428e29a906245fb3a31bfaf6c877167a5a50` |
| PE-0022 | `e1f51093f1cc913fc71d5507038de7787dafafae` |
| PE-0023 | `b0f8c730f5bc297aaf85aa350826f132b26cd90e` |
| PE-0024 | `39aeaa27863d0cd656b875962d1e117e630930b9` |
| PE-0025 | `28af3720f4010ddadbb74dc99bbfa1f036cea25b` |
| PE-0026 | `438c94efb7287b7d90674e0c0680a53e212b0cc6` |
| PE-0027 | `359edbd2709e27b60687061a32e19322bc971c1f` |
| PE-0028 | `080e44f7ba2d3c5016060fdd19f4c559d671e2fc` |
| PE-0029 | `d58a7a6cf7a21c2064335a4a8e23998835bab024` |
| PE-0030 | `64bb43f74f91290d36fa0fab19192a20b072a19b` |

### 最重要の教訓3点

1. 状態更新とイベント記録を短い DB トランザクションで確定し、通知や外部 I/O はその外へ出す。
2. 保持件数、試行時間、ワーカー数に上限を置き、平均負荷に加えてスパイクからの回復を測る。
3. RDB の索引と常駐コマンドを活かし、負荷が集中する箇所を実測してから受信経路や構成を変える。
