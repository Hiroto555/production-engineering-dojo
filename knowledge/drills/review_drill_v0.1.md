# 実戦コードレビュー演習 v0.1（実OSSのPR・Advisoryより出題）

ルール：まず **【問題】** のコード・状況だけを見て、「本番に出すと何がどう壊れるか」「どう直すべきか」を30秒〜1分考えてから **【解答】** を開いてください。すべて実在の商用OSSで実際に起きた問題です。

---

## Q1. Next.js ファイルアップロードAPI（出典：Papermark PR #2096）
以下のAPIルートがデプロイされました。何が致命的にまずいでしょうか？（最低2点見つけてください）

```ts
export default function handler(req: NextApiRequest, res: NextApiResponse) {
  const session = getServerSession(req, res, authOptions);
  if (!session) {
    return res.status(401).json({ message: "Unauthorized" });
  }
  return tusServer.handle(req, res); // POST/HEAD/PATCH/DELETE を処理
}
```

<details>
<summary>【解答を見る】</summary>

1. **`await` 忘れによる全面認証バイパス**: `getServerSession` は `Promise` を返すため、`await` がないと `session` は常に truthy。未認証の誰でもアップロード可能になる。
2. **チーム認可・後続メソッド保護・クォータ欠落**: 認証が通っても、ユーザーがリクエスト内 `teamId` に所属しているか、`HEAD`/`PATCH`/`DELETE` で他チームの `uploadId` を触っていないか、課金停止中や容量上限超過でないかをサーバー側で検証していない。
3. **（ボーナス）MIME偽装**: クライアント送信の `metadata.contentType` を信用してファイルサイズ上限を変えると、偽装で上限を突破される。

</details>

---

## Q2. OIDC ログインのメール検証チェック（出典：Zulip GHSA-gfjf-c5f3-846x）
外部IdP（OIDC）の UserInfo レスポンスから検証済みメールだけ許可する以下のPythonコード。本番でどのような条件で突破されるでしょうか？

```python
email = userinfo.get("email")
email_verified = userinfo.get("email_verified")
if email and email_verified:
    return [email]
```

<details>
<summary>【解答を見る】</summary>

- Amazon Cognito 等の非準拠IdPは、仕様上の boolean `false` ではなく **文字列 `"false"`** を返すことがある。
- Pythonでは空でない文字列 `"false"` は truthy になるため、`if email_verified:` を通過し、**未検証メールアドレスでのアカウント乗っ取りログイン**が成立する。
- **修正**: `email_verified is True` のように厳格な型＋値チェックを行う（文字列対応するなら明示的ホワイトリスト変換のみ許可）。

</details>

---

## Q3. Next.js の共有リンク＋権限制御（出典：Papermark PR #2127）
データルーム共有リンク作成フローが以下の2リクエストに分かれています。何が起きますか？

1. `POST /api/links`：リンクを作成し、公開ページのISRキャッシュを生成する。
2. `POST /api/permission-groups`：直後に「このリンクでは特定2ファイルだけ閲覧可」という権限グループを作成し、リンクに紐づける。

<details>
<summary>【解答を見る】</summary>

- 1の時点で `permissionGroupId` が未設定のため、**「全ファイル一覧が表示された状態」のISRキャッシュ**が生成される。
- 2で権限グループを紐づけた際に **ISR再検証（revalidation）を呼ばない** と、キャッシュが切れるまで「隠したはずの全ファイル名」が訪問者に露出し続ける。
- **修正**: 権限グループの作成・更新・削除・適用すべてで紐づく全リンクのキャッシュを確実にパージする（または最初から権限紐づけを単一操作にする／機密一覧をISRに載せない）。

</details>

---

## Q4. 外部Webhookを叩くバックグラウンドワーカー（出典：Healthchecks `a463daa77`）
アラート通知ワーカーを100並列スレッドで動かしています。各スレッドはDBから通知設定を読み取り、ユーザー指定URLへ最大30秒タイムアウトのHTTPリクエストを送信します。どんな本番障害が起きますか？

<details>
<summary>【解答を見る】</summary>

- HTTPリクエストの最大30秒間、各スレッドが **DBコネクションを握ったままブロック** するため、DBの最大接続数・コネクションプールが即座に枯渇し、アプリ全体がDB接続待ちでダウンする。
- **修正**: DBからの読み取りとペイロード組み立てが終わった直後、HTTP送信の直前にDBコネクションを解放（Djangoなら `close_old_connections()`）し、ネットワークI/O中にDB接続を保持しない。

</details>

---

## Q5. 外部ストレージ（S3）障害時のWeb API（出典：Healthchecks `b5d4f2aa7`）
ログ本文取得APIがS3の `GetObject`（タイムアウト10秒）を呼んでいます。S3が10分間障害になったとき、なぜ **S3を一切使わないメイン機能（ログインやPing受信）まで5xxで落ちる** のでしょうか？どう防ぎますか？

<details>
<summary>【解答を見る】</summary>

- クライアントがログ取得APIを連続リクエストすると、全Webワーカープロセスが10秒間のS3タイムアウト待ちで占有され、リクエストバックログが溢れてメイン機能まで処理できなくなる（カスケード障害）。
- **修正（サーキットブレーカー）**: 直近1分間のS3エラー回数が閾値（例：3回）を超えたら、一定時間 `GetObject` を呼ばずに即座に `503` を返す（Fail Fast）。

</details>

---

## Q6. マルチテナントのサブドメイン重複登録の修正レビュー（出典：Zulip PR #40398）
同時登録でサブドメインが重複し `IntegrityError` で500エラーになるバグに対して、ジュニア開発者が **View層** に以下の修正PRを出しました。シニアレビュアーとして何を指摘しますか？

```python
# views/registration.py
try:
    realm = do_create_realm(string_id=subdomain, ...)
except IntegrityError as e:
    if "zerver_realm_string_id_key" in str(e):
        return render_form_with_error("Subdomain already taken")
    raise
```

<details>
<summary>【解答を見る】</summary>

- **責務・抽象化境界の違反**: View層がPostgreSQL固有の内部制約名（`zerver_realm_string_id_key`）を直接覗き込んでいる。DB移行や制約名変更で静かに壊れるし、別の入口（API/CLI）から `do_create_realm` を呼ぶと再び500になる。
- **修正**: `do_create_realm`（ドメイン/アクション層）の中で `with transaction.atomic(durable=True):` で囲み、`IntegrityError` 発生時に該当 `string_id` の存在を確認して **ドメイン固有例外（`RealmSubdomainUnavailableError`）** へ翻訳して送出する。View層はドメイン例外だけをキャッチしてフォーム再描画する。

</details>
