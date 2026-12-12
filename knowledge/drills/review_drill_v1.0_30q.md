# 実戦コードレビュー演習 v1.0（30問）

レビューコメントには、問題が起きる入力と順序、修正を置く層、合格を示す観測値の三つを書いてから解答を開く。Beforeは論点を抜き出した教材用のコード・設定である。「実出典」は上流の変更または試験を示し、「回帰テストの合格条件」は自分の製品で確かめる結果を示す。[80件の出典台帳](../bible/production_engineering_bible_v1.0.md#ledger)・[3層本番開発標準](../standards/PRODUCTION_STANDARDS_3LAYER_v1.0.md)

[Q01〜20　Wave 1の既存演習](#drill-wave1) ／ [Q21〜23　Lago](#drill-lago) ／ [Q24〜26　LiteLLM](#drill-litellm) ／ [Q27〜28　CloudNativePG](#drill-cnpg) ／ [Q29〜30　Postiz](#drill-postiz)

<a id="drill-wave1"></a>

## Q01　再開可能なアップロードを受け付ける

**難易度**　中級　　**領域**　認証・認可／ファイルアップロード／課金　　**事例**　[PE-0001](../bible/production_engineering_bible_v1.0.md#pe-0001)

レビュー対象はセッションが非同期で取得されるアップロード処理です。この分岐が確かめている値は何でしょう。作成時と続行時に照合する対象を挙げてください。

**Before**

```ts
const session = loadSession();
if (session) {
  dispatchUpload(operation);
}
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　分岐が受け取るのはPromiseで、利用者の確定結果はまだ得られていない。セッションをawaitし、解決済みの利用者IDを要求する。作成時には対象チームへの所属、契約の停止、件数・サイズ上限を調べる。再開・状態照会・取消は保存済みアップロードの所属を解決し直す。

**実出典**　Papermarkは認証結果を待つようにし、作成と続行のフックに検査を置いた。CodeRabbitはクライアント申告MIMEをサイズ判定に使う点と、件数の照会と作成の間に競合が残る点を指摘した。 [Papermark PR #2096](https://github.com/papermark/papermark/pull/2096)・[サイズ判定のレビュー](https://github.com/papermark/papermark/pull/2096#discussion_r2870660894)・[件数上限のレビュー](https://github.com/papermark/papermark/pull/2096#discussion_r2870660897)

**回帰テストの合格条件**　所有チームの正規操作は成功、未認証・他チームの操作は保存0件、停止契約の新規作成は0件とする。残り枠1を同時に使う場合は、受理した合計が1になることも確かめる。

</details>

## Q02　外部IdPのメール確認フラグを読む

**難易度**　初級　　**領域**　認証／入力検証　　**事例**　[PE-0002](../bible/production_engineering_bible_v1.0.md#pe-0002)

メール確認の根拠を外部プロバイダーから受け取ります。型が違うフラグと、クレームそのものが省略される場合に、この判定をどう扱いますか。

**Before**

```python
def accepts_email(claims):
    return bool(claims.get("email_verified"))
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　文字列の一般的な真偽変換では、否定を表す空でない文字列も真になる。受け付ける型と値をプロバイダーの契約に列挙し、それ以外は拒否する。省略時に別の証明を必須にするか、管理者が信頼する発行者の契約に委ねるかも明記する。

**実出典**　Zulipの汎用OIDCでは、管理者が設定した単一のIdPに限って省略を従来どおり受理する。修正は明示値をbooleanのtrueまたは互換用の文字列「true」に限定した。 [GHSA-gfjf-c5f3-846x](https://github.com/zulip/zulip/security/advisories/GHSA-gfjf-c5f3-846x)・[Zulipの修正差分](https://github.com/zulip/zulip/commit/abe306f93525ec949f1db78b9e7cfca33796a3dd)

**回帰テストの合格条件**　booleanの真偽、互換用の真・偽文字列、未知の値、省略を別々の入力にする。明示的な否定では確認済みメールが0件になり、省略時は採用したIdPポリシーに一致すること。

</details>

## Q03　共有リンクに閲覧グループを適用する

**難易度**　中級　　**領域**　キャッシュ・ISR／認可／並行処理　　**事例**　[PE-0003](../bible/production_engineering_bible_v1.0.md#pe-0003)

共有ページの初回表示は保存され、権限グループは後からリンクに適用されます。権限を絞った直後の次の閲覧で、どの一覧が表示されますか。

**Before**

```ts
const link = await createLink();
await renderAndCache(link);
await assignPermissionGroup(link, group);
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　初回表示に含まれた文書名を共有キャッシュが返し続け得る。グループを作る・編集する・外す・適用する各処理から影響する全リンクを特定する。再生成が完了するまで古い一覧を配れない設計なら、現行権限で再判定して応答する。

**実出典**　Papermarkの修正はリンクの再検証を各更新経路から呼び出す。ヘルパーには設定欠落時の早期終了や取得例外のログ処理があり、呼出し自体で即時失効を証明することはできない。Code Scanningの指摘対象はログの書式だった。 [Papermark PR #2127](https://github.com/papermark/papermark/pull/2127)・[再検証ヘルパー](https://github.com/papermark/papermark/blob/f145ef9643b3db6d3ac11ef152024b345f628d6d/lib/api/links/revalidate.ts)・[Code Scanningの指摘](https://github.com/papermark/papermark/pull/2127#discussion_r3004707938)

**回帰テストの合格条件**　2リンクを先に閲覧してキャッシュを作り、共有グループの許可を一件取り消す。通常の閲覧経路で双方の一覧から消えることを調べ、再検証失敗時にも非公開にした名前・IDが返らないことを確認する。

</details>

## Q04　通知ワーカーを100並列に増やす

**難易度**　中級　　**領域**　DB／外部I/O／信頼性　　**事例**　[PE-0004](../bible/production_engineering_bible_v1.0.md#pe-0004)

送信先によって応答に30秒かかります。プールの接続数がワーカー数より少ないとき、通知と無関係なDB処理にどんな待ちが生じますか。

**Before**

```python
with pool.connection() as db:
    payload = build_notification(db, event)
    remote.send(payload, timeout=30)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　外部応答を待つ間も各ワーカーが接続を占有する。必要な関連の取得と本文の組み立てを完了し、トランザクションと接続のスコープを閉じてから送信する。送信結果の保存には短い新しいスコープを使う。

**実出典**　Healthchecksは本文とヘッダを準備した後、HTTPの直前でDjangoのclose_old_connections()を呼ぶようにした。プールへの実際の返却条件はドライバと接続設定に依存する。 [Healthchecks a463daa77](https://github.com/healthchecks/healthchecks/commit/a463daa77584fd29e2667f1d3781ca9313616910)

**回帰テストの合格条件**　遅い送信スタブを待機させている間、小さなテスト用プールから別の処理が接続を借りられること、送信側で遅延ロードによる再取得が起きないことを確かめる。

</details>

## Q05　ログ本文の保存先が一時停止する

**難易度**　中級　　**領域**　タイムアウト／エラー処理／障害分離　　**事例**　[PE-0005](../bible/production_engineering_bible_v1.0.md#pe-0005)

本文取得には個別のタイムアウトがあります。ストレージの障害が10分間続いたとき、本文と無関係なリクエストの待ち時間まで増える理由を説明してください。

**Before**

```python
def show_body(ref):
    return storage.read(ref, timeout=10)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　タイムアウトが切れるまでは各要求がワーカーを使う。読出しの到着が続くと、正常な機能にも空きが回らない。依存先の最近の失敗を共有し、障害中の本文取得を即座に短絡する。利用可能に戻ったことを試す機会も設ける。

**実出典**　Healthchecksは既存のTokenBucketを使い、S3の読出し失敗が重なったとき本文取得APIを503にする。存在しないオブジェクトと依存先のエラーは区別している。 [Healthchecks b5d4f2aa7](https://github.com/healthchecks/healthchecks/commit/b5d4f2aa74a50afefe3807354d07e97978a96eea)

**回帰テストの合格条件**　時刻とS3をスタブにする。連続失敗後の本文は503、遮断中の追加S3呼出しは0回、独立した要求は成功し、回復後には本文を再取得できることを確認する。

</details>

## Q06　同じサブドメインを同時に登録する

**難易度**　上級　　**領域**　並行処理／DB／エラー処理　　**事例**　[PE-0009](../bible/production_engineering_bible_v1.0.md#pe-0009)

DBに一意制約があります。次の登録画面向け修正案を、APIからも使える形にどう直しますか。別の制約違反も起き得ます。

**Before**

```python
try:
    create_organization(name)
except IntegrityError as error:
    if matches_database_constraint_name(error):
        return form_error("使用済み")
    raise
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　一意性の確定はDBが担う。書込みを行う関数でトランザクションを張り、その境界の外で捕捉して、対象名の競合だけを業務例外へ変換する。画面とAPIはその業務例外を各々の形式へ写す。

**実出典**　Zulipのbenprewは、ViewがDBエラーを解析する初案に変更を要求した。マージ版ではdo_create_realmがロールバック後に対象名の存在を調べ、該当時はRealmSubdomainUnavailableErrorを送出する。 [Zulip PR #40398](https://github.com/zulip/zulip/pull/40398)・[benprewのレビュー](https://github.com/zulip/zulip/pull/40398#discussion_r4459031326)・[ドメイン関数のテスト要求](https://github.com/zulip/zulip/pull/40398#discussion_r4459290970)

**回帰テストの合格条件**　独立接続で同名を作成し、組織は1行、片側は成功、もう片側は安定した重複応答とする。別のDBエラーが「使用済み」に化けないことと、画面以外の呼出元でも同じ業務例外になることを確認する。

</details>

## Q07　Botを新しい所有者に引き継ぐ

**難易度**　中級　　**領域**　認可／秘密管理／失効　　**事例**　[PE-0013](../bible/production_engineering_bible_v1.0.md#pe-0013)

Botの移管を検証するテストです。所有者が変わるとBotの実効権限も変わる製品では、何の寿命がこのテストから抜けていますか。

**Before**

```python
transfer_bot(bot, new_owner)
assert bot.refresh().owner == new_owner
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　旧所有者が保持するAPIキーの寿命が抜けている。通常移管と、無効化済みBotを別所有者で復帰させる経路を分ける。移管を許せる人、旧キーを失効させる時点、新所有者に通知する内容を決める。

**実出典**　Zulipは通常移管を組織管理者に限定し、旧所有者がキーを知り得ることを新所有者へ通知した。所有者変更を伴う再有効化ではキーを再発行した。 [GHSA-fphq-r53h-f8qj](https://github.com/zulip/zulip/security/advisories/GHSA-fphq-r53h-f8qj)・[再有効化時の修正](https://github.com/zulip/zulip/commit/0c99ae12efc6a048568d235a03fc1f6e372d3079)

**回帰テストの合格条件**　管理者以外の移管は状態変更0件。再有効化を伴う所有者変更後は新キーで許可操作が成功し、旧キーは拒否されること。通常移管については製品が定めた通知・失効の両方を検証する。

</details>

## Q08　同意した利用者のメッセージを出力する

**難易度**　上級　　**領域**　認可／プライバシー／データ出力　　**事例**　[PE-0016](../bible/production_engineering_bible_v1.0.md#pe-0016)

合成データの出力テストには、同意済みで現在も購読中の人だけが登場します。過去の購読行を保存するサービスでは、どの組合せを追加しますか。

**Before**

```python
fixture.subscribe(reader, private_channel)
fixture.record_consent(reader)
archive = export_for(reader)
assert visible_message in archive.messages
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　同意、アクティブな購読、チャンネルの履歴公開方針を組み合わせる。ほかに有効な同意者がいない元購読者の非公開チャンネルは対象から外し、許可された本文集合から添付やメタデータも導く。

**実出典**　Zulipの同意付き出力で、脱退済み購読の非公開メッセージと添付が含まれた。修正は以前の購読を対象決定から除き、出力のテストも更新した。 [GHSA-m9rx-7c4r-chrc](https://github.com/zulip/zulip/security/advisories/GHSA-m9rx-7c4r-chrc)・[対象選定とテストの修正](https://github.com/zulip/zulip/commit/2fe9886829896083c075265a0eb47afe46a90b8f)

**回帰テストの合格条件**　現在購読／脱退／除名と履歴共有／保護を組み合わせる。許可される本文と添付のID集合を比較し、対象外チャンネル由来の本文・添付・関連項目はアーカイブで0件とする。

</details>

## Q09　支払方法の変更を決済事業者に委ねる

**難易度**　中級　　**領域**　課金／認可／Webhook　　**事例**　[PE-0018](../bible/production_engineering_bible_v1.0.md#pe-0018)

決済事業者から戻る通知は署名を確認します。このテストで、誰が支払方法を変更してよいかまで証明できますか。

**Before**

```python
session = start_card_update(billing_owner, company)
event = payment_stub.signed_notice(session)
assert apply_notice(event).company == company
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　署名は通知の送信元を確かめる。社内の実行者が支払方法を変えてよいかは、外部セッションを作る前に、対象テナントと請求権限で判断する。通知を受ける側でも顧客・操作記録を照合する。

**実出典**　ZulipのAdvisoryと修正は、カード更新セッション発行時の請求権限確認を扱う。Webhookの再送処理までの検証は、自製品で追加する受入条件にあたる。 [GHSA-vhhx-84f7-rc8j](https://github.com/zulip/zulip/security/advisories/GHSA-vhhx-84f7-rc8j)・[権限検査と上流テスト](https://github.com/zulip/zulip/commit/bf28c82dc9b1f630fa8e9106358771b20a0040f7)

**回帰テストの合格条件**　請求担当者は1セッション、一般メンバーと別テナントの担当者は外部セッション0件。追加試験では同じ有効通知を二度渡し、支払方法の更新は一度だけとする。

</details>

## Q10　一覧のタイトルをツールチップにも表示する

**難易度**　初級　　**領域**　入力・出力境界／フロントエンド　　**事例**　[PE-0019](../bible/production_engineering_bible_v1.0.md#pe-0019)

一覧で正しく表示できる文字列を、装飾付きツールチップにも使います。文字列比較だけで描画の安全性を証明できますか。

**Before**

```ts
const title = "企画 <第2版>";
const tooltip = previewTitle(title);
expect(tooltip.sourceText).toBe(title);
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　入力が保存されていることと、表示先がそれをテキストとして描くことは別の性質。利用者入力はテキストノードに設定する。装飾が必要なら構造をテンプレートで固定し、その文脈に合わせて文言をエスケープする。

**実出典**　Zulipは開発版と一部ベータ版のトピック・ツールチップについてAdvisoryを公表し、描画用のJavaScriptとテンプレートを修正した。 [GHSA-4r83-8f94-hrph](https://github.com/zulip/zulip/security/advisories/GHSA-4r83-8f94-hrph)・[描画とテンプレートの修正](https://github.com/zulip/zulip/commit/3ca131743b00f42bad8edbac4ef92656d954c629)

**回帰テストの合格条件**　山括弧と引用符を含む無害なタイトルでツールチップを実表示する。表示文字が原文と一致し、利用者入力由来のDOM要素や属性が0件であることを確かめる。

</details>

## Q11　SQLiteの待機時間を5秒にする

**難易度**　上級　　**領域**　DB／並行処理／SQLite　　**事例**　[PE-0021](../bible/production_engineering_bible_v1.0.md#pe-0021)

2接続が同じ時期にイベントを受信し、それぞれ先に読み取ります。busy_timeoutだけを設定したこの処理で、後半の書込みが即座に失敗する場合を説明してください。

**Before**

```python
db.execute("PRAGMA busy_timeout = 5000")
with deferred_transaction(db):
    check = load_check(db, key)
    save_ping(db, check)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　遅延開始だと、両方が読取りを始めた後で書込みへ昇格しようとする。ロック取得の順番によっては待っても解決できず、待機時間を使い切る前に失敗する。書込みが前提なら開始時に書込み権を確保し、トランザクションを短く保つ。

**実出典**　HealthchecksはSQLite向けにIMMEDIATEと5秒のbusy_timeoutを併用した。変更は設定と更新履歴で、並行度2での修正前後の比較は開発者のIssue報告にある。 [Healthchecks fd0c428e2](https://github.com/healthchecks/healthchecks/commit/fd0c428e29a906245fb3a31bfaf6c877167a5a50)・[開発者の比較](https://github.com/healthchecks/healthchecks/issues/1057)

**回帰テストの合格条件**　一つのファイルDBへの独立した2接続を用意する。短い競合で双方のPingが保存されること、長い競合では定めた期限で失敗を扱うこと、同一接続の直列試験で済ませていないことを確認する。

</details>

## Q12　最古の1行だけを取得する

**難易度**　中級　　**領域**　DB／PostgreSQL／性能　　**事例**　[PE-0023](../bible/production_engineering_bible_v1.0.md#pe-0023)

履歴が大きく、一部のチェックだけが多数の行を持ちます。「LIMIT 1相当なので速い」というレビューに、どんな根拠を求めますか。

**Before**

```python
oldest = pings.filter(owner_id=owner).order_by("id").first()
if oldest:
    prune_notifications_before(oldest.created)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　主キー順に探して対象チェックの最初の行に当たるまで、大量に読み得る。削除境界の意味を最古の作成時刻として定め、その定義に沿った並びで、条件・順序・件数をまとめてプラン評価する。

**実出典**　Healthchecksはearliestの並びをidからcreatedへ変えた。著者の環境では所有者索引で絞るプランを取りやすくなった。コミットには新しい性能テストは含まれていない。 [Healthchecks b0f8c730f](https://github.com/healthchecks/healthchecks/commit/b0f8c730f5bc297aaf85aa350826f132b26cd90e)

**回帰テストの合格条件**　作成時刻とIDの順が異なる小さなデータで保持・削除結果を固定する。別に本番相当の偏りを持つ検証用PostgreSQLで両クエリの実行計画、実走査行数、バッファ読み取りを比較する。

</details>

## Q13　成功を表す値を統一する

**難易度**　中級　　**領域**　DB移行／互換性／テスト　　**事例**　[PE-0024](../bible/production_engineering_bible_v1.0.md#pe-0024)

過去の行には空文字とNULLの両方で成功が保存されています。表示分岐を先に厳しくする案を、リリース順と逆移行の観点でレビューしてください。

**Before**

```python
def label(ping):
    if ping.kind in known_kinds:
        return labels[ping.kind]
    assert ping.kind is None
    return "Success"
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　旧データの空文字が新しい分岐で失敗する。稼働中の旧版が空文字を再び書く可能性を調べ、必要なら互換読取りと書込み統一を先に出す。履歴モデルで該当行だけ正規化し、検査を厳しくする。一度NULLにまとめると旧値の区別は消える。

**実出典**　Healthchecksの移行は空文字の行だけをNULLに更新し、逆方向をnoopにした。表示側のアサーションと既存表示テストのfixture変更が入った。DB全体へのCHECK制約はこの修正には含まれない。 [Healthchecks 39aeaa278](https://github.com/healthchecks/healthchecks/commit/39aeaa27863d0cd656b875962d1e117e630930b9)

**回帰テストの合格条件**　旧スキーマから空文字・NULL・既知の失敗値を用意し、移行を通して該当行だけが変わること、再実行で追加変更0件になること、旧版へ戻す計画が正規化後の値を読めることを確認する。

</details>

## Q14　Webhook送信のタイムアウトを延ばす

**難易度**　中級　　**領域**　Webhook／タイムアウト／再試行　　**事例**　[PE-0025](../bible/production_engineering_bible_v1.0.md#pe-0025)

遅い連携先に合わせて一試行を30秒にします。次のコードで、手動テストと通常配送に同じ待ち時間を許してよいでしょうか。

**Before**

```python
def deliver(payload):
    for attempt in range(3):
        if send_with_timeout(payload, seconds=30):
            return "delivered"
    return "failed"
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　一試行の改善はワーカー占有を増やす。恒久エラーは即終了し、通常の一時失敗だけ上限付きで再試行する。手動テストの待ち時間は別に決める。返答が消えた場合には受信側で処理済みの可能性があるため、送信IDと重複処理の契約も必要になる。

**実出典**　Healthchecksは一試行を10秒から30秒へ延ばし、通常の一時失敗を最大3試行、手動を1試行とする。3×30秒はHTTP試行だけの上限目安。引数と試行回数を確認するモック試験がある。 [Healthchecks 28af3720f](https://github.com/healthchecks/healthchecks/commit/28af3720f4010ddadbb74dc99bbfa1f036cea25b)・[手動を1試行にした修正](https://github.com/healthchecks/healthchecks/commit/0b685e8b5ab625a9fc77d60f83cc9b7566b886fd)

**回帰テストの合格条件**　受信先をスタブ化し、通常の一時失敗は3回まで、手動は1回、恒久エラーは1回で終わること。期限の引数と配送全体の経過時間は別々に検証する。

</details>

## Q15　外部通知の残り枠を数える

**難易度**　初級　　**領域**　流量制限／外部I/O　　**事例**　[PE-0029](../bible/production_engineering_bible_v1.0.md#pe-0029)

複数のチェックが同じ外部通知先を共有します。制限器のキーをチェックIDにするとどうなりますか。このカウンターを請求上限に転用できますか。

**Before**

```python
if bucket.consume(key=check.id):
    deliver(destination, notice)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　同じ宛先に複数のバケットができ、宛先全体に集中する量を抑えられない。外部サービスの制限単位に合わせてキーを作り、全ワーカーで共有する。金額や契約上限に使うなら並行消費を原子的に確定する必要がある。

**実出典**　HealthchecksはntfyのサーバーURLとトピックからキーを作り、容量6・60秒で満量を補充するRDBバケットを採用した。既存実装は同時更新で消費を取りこぼす可能性を許す。 [Healthchecks d58a7a6cf](https://github.com/healthchecks/healthchecks/commit/d58a7a6cf7a21c2064335a4a8e23998835bab024)

**回帰テストの合格条件**　同じ宛先を使う二つのチェックでバケットを共有し、空のとき配送呼出し0回、別宛先は配送可、時間経過後は再開することを調べる。

</details>

## Q16　外部から文書を取り込む

**難易度**　中級　　**領域**　入力検証／ファイルアップロード／外部I/O　　**事例**　[PE-0032](../bible/production_engineering_bible_v1.0.md#pe-0032)

外部ファイル取込のテストはURLの形式と保存の成功だけを見ています。アプリが検査すべき通信と内容の境界を挙げてください。

**Before**

```ts
const url = parseUrl(fixture.url);
const response = await testTransport.get(url);
await storeDocument(response.body);
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　構文、信頼できるストレージ名前空間、接続を許す宛先、保存してよい実際の応答形式・サイズを別々に判定する。転送を許す場合は遷移先にも同じ宛先方針を適用する。先に検証した宛先と実際の接続先を結び付ける。

**実出典**　PapermarkはURL・文書属性の実行時スキーマとWebhook取込時の応答検査を追加した。CodeRabbitが指摘したHTML応答の早期拒否がマージ版に入り、Content-Type欠落も拒否する。その他の型不一致には警告扱いのものもある。 [Papermark PR #1829](https://github.com/papermark/papermark/pull/1829)・[応答を保存前に検査するレビュー](https://github.com/papermark/papermark/pull/1829#discussion_r2296082865)

**回帰テストの合格条件**　ネットワークをスタブ化し、許可宛先の正しい文書だけを保存する。禁止先には接続0回、形式不明・HTML・製品で定めた上限超過の応答は保存0件とする。

</details>

## Q17　OAuth連携の完了を二度受け取る

**難易度**　上級　　**領域**　認証・認可／秘密管理／並行処理　　**事例**　[PE-0036](../bible/production_engineering_bible_v1.0.md#pe-0036)

チームとの連携開始から、外部の認可画面を経て呼出しが戻ります。次の処理をほぼ同時に二つ開始した場合と、開始者が途中でチームを離れた場合を考えてください。

**Before**

```ts
const pending = await stateStore.read(state);
await stateStore.remove(state);
await finishInstallation(pending);
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　二つがともに状態を読んでから消す順序がある。開始者・チーム・期限を照合し、必要権限を完了時に再確認してから、条件付き更新などで一件だけが進めるようにする。トークン交換の失敗も、消費済み状態を再利用せず新しい認可フローから回復できる設計にする。

**実出典**　Papermarkはコールバックのチーム照合、期限付きstateの削除、トークンの暗号化保存を実装した。CodeRabbitは単回使用と所属照合を指摘した。マージ版の状態の読取りと削除は別操作で、原子的な単回消費は追加の設計判断になる。 [Papermark PR #1865](https://github.com/papermark/papermark/pull/1865)・[単回使用のレビュー](https://github.com/papermark/papermark/pull/1865#discussion_r2346853285)・[完了時の所属照合](https://github.com/papermark/papermark/pull/1865#discussion_r2346853288)

**回帰テストの合格条件**　独立した二つの完了処理では最大1件だけが交換・保存へ進むこと。退会済み・期限切れなら外部交換0回、保存0件とし、正常時もログ・公開応答に秘密値が現れないこと。

</details>

## Q18　凍結したデータルームをアーカイブする

**難易度**　上級　　**領域**　非同期処理／部分失敗／オブジェクトストレージ　　**事例**　[PE-0037](../bible/production_engineering_bible_v1.0.md#pe-0037)

DBで凍結した後にジョブを受付済みですが、進捗表示用のトークン発行だけが失敗しました。catch節で一律に元へ戻すと、どんな矛盾が残りますか。

**Before**

```ts
await freezeRoom(room);
try {
  const job = await archiveQueue.submit(room);
  return await progressToken(job);
} catch (error) {
  await unfreezeRoom(room);
  throw error;
}
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　受理済みジョブは動き続け得る。編集を再開したルームと、凍結時点のはずの成果物が食い違う。凍結世代と操作IDを持ち、未受付・受付済み・保存済みを照合して、監視再開、必要な再実行、補償の対象を決める。

**実出典**　Papermarkは凍結とリンクの変更を同じDBトランザクションに入れ、起動等の例外に補償を置いた。CodeRabbitはS3成功後のPrisma更新失敗で後始末が抜ける経路を指摘した。受付後に残るジョブとの照合が、追加の設計課題になる。 [Papermark PR #2159](https://github.com/papermark/papermark/pull/2159)・[S3成功後の失敗に関するレビュー](https://github.com/papermark/papermark/pull/2159#discussion_r3100586706)

**回帰テストの合格条件**　ジョブ受付後の監視失敗と、S3保存後のDB失敗を個別に注入する。再開後に正しい凍結世代の成果物が1件参照され、ハッシュが一致し、一時ファイルが回収されること。

</details>

## Q19　新プランの契約をAPIの利用枠へ反映する

**難易度**　上級　　**領域**　課金・クォータ／Webhook／互換性　　**事例**　[PE-0038](../bible/production_engineering_bible_v1.0.md#pe-0038)

新プランでは無制限が有効な値です。購入時だけ制限値を書き、古い契約にも同じ数値比較を適用する案をレビューしてください。

**Before**

```ts
if (event.kind === "checkoutCompleted") {
  await saveLimits(team, catalog[event.plan]);
}
const canCreate = currentCount < storedLimits.rooms;
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　購入完了と契約更新の両方から同じ利用権限を導く。0、有限、無制限、旧データでの欠損を区別し、画面・API・ジョブで同じ解釈を使う。再送と順序逆転では永続化したイベントや最新の契約状態を照合する。

**実出典**　Papermarkは購入・更新双方にUnlimitedを追加し、保存値のnullを無制限として件数判定を更新した。CodeRabbitは既存チーム用の既定値で会話機能を失う点を指摘した。イベントの完全な重複排除はこの変更からは立証できない。 [Papermark PR #2138](https://github.com/papermark/papermark/pull/2138)・[既定値のレビュー](https://github.com/papermark/papermark/pull/2138#discussion_r3051386051)

**回帰テストの合格条件**　有限枠の直前・上限、0、明示した無制限、制限JSON欠損で各APIの結果を比較する。署名済みテストイベントを再送・順不同で渡しても、最終契約と利用可否が一致すること。

</details>

## Q20　共有文書をAIチャットの検索対象にする

**難易度**　上級　　**領域**　認可／テナント分離／AI検索　　**事例**　[PE-0040](../bible/production_engineering_bible_v1.0.md#pe-0040)

利用者が対象を絞り込める検索です。会話を開いてよいことと、モデルに渡す各文書を読んでよいことは、この分岐でどう関係付けられていますか。

**Before**

```ts
const allowed = await readableDocuments(viewer);
const scope = selectedIds.length ? selectedIds : allowed;
return searchStub.collect(scope);
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　指定がある側の分岐で許可集合の制約が消える。本人と会話の関係を検証し、テナント内で現在許可されている文書集合を得る。選択時はその積集合、選択なしは許可集合、許可集合が空なら検索対象0件とする。

**実出典**　Papermarkは会話のアクセス検査と文書フィルターを導入した。CodeRabbitが複数フィルターの上書きを指摘し、マージ版の分岐が常に期待する積集合を返すかを別途確認する必要がある。 [Papermark PR #1953](https://github.com/papermark/papermark/pull/1953)・[検索フィルターのレビュー](https://github.com/papermark/papermark/pull/1953#discussion_r2600067901)・[文書とチームの照合](https://github.com/papermark/papermark/pull/1953#discussion_r2600067888)

**回帰テストの合格条件**　許可集合をA・B、選択集合をB・Cとした合成データで、モデル用スタブに届く文書IDはBだけ。会話の権限失効後はモデル呼出し0回。許可集合が空でも全件検索にならないこと。

</details>

<a id="drill-lago"></a>

## Q21　前払いの利用イベントを受け付ける

**難易度**　上級　　**領域**　課金／冪等性／DB・キュー　　**事例**　[PE-0041](../bible/production_engineering_bible_v1.0.md#pe-0041)

同じ契約で取引を二度課金しないため、一意制約を追加した。最初のDB保存は成功し、前払ジョブを受け付ける直前にキュー接続が切れた。同じ取引を送り直した利用者の料金はどうなるか。

**Before**

```python
def accept_usage(event):
    if events.insert_unique(event.organization, event.contract, event.transaction_id):
        prepaid_queue.enqueue(event)
    return "accepted"
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　再送は既存行に当たりジョブへ進まないため、受理済みのイベントに前払料金が付かない。一意制約は受付の重複を防ぐ。配送も保証するなら、イベントと送信予定を同じDBトランザクションで保存し、再送可能な配送側・料金側も同じ業務キーで重複を抑える。応答消失やプロセス停止後は未完了の行から再開する。

**実出典**　Lagoの修正はキュー投入例外で今回の挿入行を物理削除し、同じキーで再試行できるようにした。上流は既存キーと投入例外を個別に検査した。プロセス停止にも耐える送信予定の永続化は、この演習で問う設計案である。[Lago PR #6319](https://github.com/getlago/lago-api/pull/6319)・[投入例外の試験](https://github.com/getlago/lago-api/blob/1c9f290d1dd6323b9d2de010c3f5941f6dc13990/spec/services/events/create_service_spec.rb#L59-L82)・[既存キーの試験](https://github.com/getlago/lago-api/blob/1c9f290d1dd6323b9d2de010c3f5941f6dc13990/spec/services/events/create_service_spec.rb#L100-L120)

**回帰テストの合格条件**　独立した2接続から同じ組織・契約・取引IDを送り、投入前停止と、投入成功後の応答消失を別々に挟む。再開後、イベント1行、確定料金1回分、未処理0件。別契約で取引IDだけ同じ対照例は両方に1回ずつ課金する。

</details>

## Q22　締めた月の利用イベントが翌月に届く

**難易度**　上級　　**領域**　従量計量／期間境界／冪等性　　**事例**　[PE-0042](../bible/production_engineering_bible_v1.0.md#pe-0042)

継続利用量の教材用データを使う。3月末の保存値は10単位。4月には通常の5単位に加え、①3月分10単位の同一内容の再送、または②3月発生の新規7単位の初着が来る。次の集計は両方を正しく扱えるか。

**Before**

```python
def current_usage(snapshot, receipts):
    later = [r for r in receipts if r.received_at > snapshot.as_of]
    return snapshot.units + sum(r.units for r in later)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　受信時刻だけで加算すると①を再び計上する。逆に前月発生の入力をすべて落とすと②を失う。組織・契約・計量指標・取引・発生時刻を突き合わせ、保存値を作った時点までに処理した入力かを判別する。再送で値や料金フィルターが変わり得る場合は、対象料金の全履歴を再集計して差分計算と突き合わせる。

**実出典**　LagoはClickHouseの受信履歴と基準時刻を使い、疑わしい差分では保存値を使わずに再計算する。上流には再送時に4月の明細が18単位になる例と、遅延初着で28単位になる別の例がある。いずれも継続利用の後続請求を調べている。[Lago PR #7177](https://github.com/getlago/lago-api/pull/7177)・[再送シナリオ](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/spec/scenarios/fees/recurring_aggregation_snapshots_spec.rb#L283-L304)・[遅延初着シナリオ](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/spec/scenarios/fees/recurring_aggregation_snapshots_spec.rb#L204-L222)

**回帰テストの合格条件**　設問の独立した二つの入力では①15単位、②22単位。単価100セントなら対象明細は1,500と2,200セントになる。どちらも全履歴からの再計算と一致し、同じデータで集計を繰り返しても増えない。

</details>

## Q23　部分クレジットの税を最終回で合わせる

**難易度**　中級　　**領域**　課金台帳／部分返金／端数処理　　**事例**　[PE-0045](../bible/production_engineering_bible_v1.0.md#pe-0045)

請求書には本体200セント・税6セントが記帳済みで、最初のクレジット52セント（うち税2セント）を発行した。残額すべてを取り消す処理について、請求時に丸めた税と各クレジットの整合をどう判定するか。

**Before**

```python
def credit_line(line, amount):
    tax = round(amount * current_tax_rate(line))
    return credits.append(net=amount, tax=tax)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　税率から部分額を毎回丸めると、請求単位の端数配分を再現できない。元伝票に記帳した管轄別・明細別の税と発行済み累計を読み、残りを割り当てる。元請求を参照する明細、税、合計を同じ更新単位で確定する。同時申請は残額の予約または直列化で上限を守る。

**実出典**　Lagoは記帳税額から各明細に配分し、端数が残るときは配分後の合計を合わせる。上流試験は順番に発行した2件の総額と税を検査する。同時発行の直列化は別の受入条件になる。[Lago PR #6479](https://github.com/getlago/lago-api/pull/6479)・[税額の配分](https://github.com/getlago/lago-api/blob/43f91212c1b07969b179b87f05e8cb88a007c6ef/app/models/invoice.rb#L616-L638)・[最終回の試験](https://github.com/getlago/lago-api/blob/43f91212c1b07969b179b87f05e8cb88a007c6ef/spec/services/credit_notes/create_service_provider_tax_rounding_spec.rb#L79-L99)

**回帰テストの合格条件**　最終回は154セント（税4）、累計は206セント（税6）、残額は0。最後の残額への同時申請でも発行総額が206を超えず、同じ指示の再送で返金・相殺が増えない。

</details>

<a id="drill-litellm"></a>

## Q24　残り1ドルで何件の推論を通せるか

**難易度**　上級　　**領域**　AI FinOps／予算予約／並行処理　　**事例**　[PE-0052](../bible/production_engineering_bible_v1.0.md#pe-0052)

この期間のチーム上限は1.00ドルで、既存の支出・予約は0。この経路の実効出力上限から各要求の最大原価を0.20ドルと算定できる。2台のプロキシに計10要求が同時に届き、受付中は上流の完了を保留する。何を共有し、どの時点で受付を決めるか。

**Before**

```python
def handle(req):
    if ledger.settled_spend(req.team) < req.team.limit:
        return provider.call(req)
    return rejected()
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　確定済み支出だけを読むと、全員が同じ残り1ドルを観測する。実効上限と料金表から上限費用を計算し、同一キー・チーム・期間の共有枠を上流送信前に確保する。複数の枠の一部だけ確保できたら解放する。完了は実費、取消は上流の受付状態に応じて精算し、同じ通知への調整を二重に行わない。

**実出典**　LiteLLMではエンドポイントが実際に採用する出力上限を見積もりに使う。上流の並行単体試験は1ドル・10要求で実効上限に応じ5許可、別条件で1許可となった。複数プロキシの共有ストアと実費精算までの確認は自製品向けの試験である。[LiteLLM PR #51752](https://github.com/BerriAI/litellm/pull/51752)・[並行受付の試験](https://github.com/BerriAI/litellm/blob/748b06dcf3fa2f8c9c5ffac95e6337bcddd8d0c3/tests/unit/proxy/spend_tracking/test_budget_reservation.py#L1464-L1509)・[予約の精算](https://github.com/BerriAI/litellm/blob/748b06dcf3fa2f8c9c5ffac95e6337bcddd8d0c3/litellm/rust/crates/callbacks-budgets/src/engine.rs#L433-L469)

**回帰テストの合格条件**　設問の共有枠で許可5・拒否5・上流5回、保留中の予約1.00ドル。許可5件の実費が各0.12ドルなら、完了通知の二重配送後も確定支出0.60ドル、予約残0、利用可能残0.40ドル。厳格設定で予約不能なら上流送信0回。

</details>

## Q25　ストリーム末尾に入力0が届く

**難易度**　中級　　**領域**　AI FinOps／ストリーミング／使用量計測　　**事例**　[PE-0053](../bible/production_engineering_bible_v1.0.md#pe-0053)

このプロバイダーの開始イベントは通常入力10、キャッシュ読取20、仮の出力2を報告した。末尾では通常入力0がプレースホルダーで、キャッシュ欄は欠損し、出力0だけが確定値である。教材用単価はそれぞれ3・1・7マイクロドルとする。

**Before**

```python
usage = stream.last_event.usage
cost = usage.input * 3 + (usage.cache_read or 0) + usage.output * 7
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　末尾だけを読むと入力原価を失い、一律に「0は無視」とすると仮の出力2を誤計上する。プロバイダーの項目別仕様に従い、入力・キャッシュの既報値を保持し、出力の確定0を採用する。累積値を表す再通知は加算しない。

**実出典**　LiteLLMのAnthropic互換経路では原価計算とリミッター向けの使用量再構成の双方を修正した。上流試験は末尾の入力欠損・0と出力の確定0を扱う。PR記録では末尾の任意の原価表示に差が残る条件もあり、保存原価とクライアント表示には別の観測点が要る。[LiteLLM PR #57279](https://github.com/BerriAI/litellm/pull/57279)・[原価の試験](https://github.com/BerriAI/litellm/blob/bc23c46729f34615fce9218dc35833d65716172c/litellm/rust/crates/inference-messages/src/pricing.rs#L1522-L1554)・[使用量の試験](https://github.com/BerriAI/litellm/blob/bc23c46729f34615fce9218dc35833d65716172c/litellm/rust/crates/gateway-inference/src/stream_event.rs#L128-L157)

**回帰テストの合格条件**　設問の使用量は通常入力10・キャッシュ20・出力0、合計50マイクロドル。別ケースで末尾の出力が5なら85マイクロドル。末尾を二度受けても同額とし、末尾前の切断では既知の入力費と未確定分を区別して明細に残す。

</details>

## Q26　代替モデルの資格と原価を引き継ぐ

**難易度**　上級　　**領域**　AI Gateway／認可／フォールバック原価　　**事例**　[PE-0055](../bible/production_engineering_bible_v1.0.md#pe-0055)・[PE-0059](../bible/production_engineering_bible_v1.0.md#pe-0059)

モデルAで一部処理した後に失敗し、管理画面で保存した代替先Bを選ぶ。Bは別契約・別単価である。どこで呼出者の権限を判定し、運用者はどの金額を突き合わせるか。

**Before**

```python
authorize(caller, primary)
reply = router.call_with_fallback(primary, saved_fallback, request)
costs.record(request.id, price(primary, reply.usage))
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　代替先を選んだ時点で元のキー・チームがBを使えるかを確認する。権限を取得できなければその候補には送らない。論理要求IDに各試行IDを結び、実際のデプロイ・契約単価で、費用が発生した失敗試行も含めて原価を確定する。

**実出典**　LiteLLMの認可修正は保存済み候補にも権限検査を適用する。別の原価修正は、直前に失敗したデプロイがロガーに残っても、現在の試行のIDを価格計算へ渡す。上流の観測点は許可判定と単価検索の入力である。[代替候補の認可PR](https://github.com/BerriAI/litellm/pull/46127)・[照会失敗時の試験](https://github.com/BerriAI/litellm/blob/0976c0889a66bbdd51c77edc1876315c8e754493/tests/unit/proxy/auth/test_fallback_model_access.py#L58-L67)・[価格決定のPR](https://github.com/BerriAI/litellm/pull/57490)・[デプロイIDの試験](https://github.com/BerriAI/litellm/blob/8fcfcae91429ba6caf40b6d82fe3bf0c55003b72/tests/unit/rust_bridge/host/routes/test_messages.py#L4305-L4345)

**回帰テストの合格条件**　Aだけを許した呼出者ではBへの送信0件。Bも許した別ケースでスタブの原価をAの失敗試行0.02ドル・Bの成功0.12ドルにすると、要求原価は0.14ドル。キー別・チーム別の各小計も0.14ドルで、元の明細は一要求分である。

</details>

<a id="drill-cnpg"></a>

## Q27　DBの更新失敗からどの時点へ戻るか

**難易度**　上級　　**領域**　DR／PITR／メジャー更新の切り戻し　　**事例**　[PE-0062](../bible/production_engineering_bible_v1.0.md#pe-0062)・[PE-0065](../bible/production_engineering_bible_v1.0.md#pe-0065)

リンク方式のDB更新に二つの失敗時点を用意した。①新版の起動前に必要な拡張が足りず停止した。②新版は起動・書き込み済みで、独立バックアップから時刻Tへ復元する判断になった。次の運用テストで両方を承認できるか。

**Before**

```yaml
on_upgrade_failure:
  image: previous
accept_when:
  cluster_ready: true
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　①では旧データで再起動できることを確かめ、更新Jobと状態を整理して旧版・業務データを照合する。②では新版の起動によって旧データファイルも変更され得る。T以前のベースバックアップと連続したWALを使い、外部副作用を止めた別クラスタへ復元する。T以後に成功応答した取引を記録して再適用の可否を決める。

**実出典**　CloudNativePGの更新中止E2Eは旧版復帰、更新Jobの消滅、タイムラインの維持を確認する。時刻指定の別のE2Eはスナップショット後に4行を書き、2形式の時刻指定で復元結果が2行になることを検査する。次のID照合と業務再開時間は自社演習の観測点である。[更新中止のPR](https://github.com/cloudnative-pg/cloudnative-pg/pull/10104)・[旧版への復帰試験](https://github.com/cloudnative-pg/cloudnative-pg/blob/5b7b799c6c4ceed6058bb24a069053066821b048/tests/e2e/cluster_major_upgrade_test.go#L610-L623)・[PITRのPR](https://github.com/cloudnative-pg/cloudnative-pg/pull/8981)・[復元先の検査](https://github.com/cloudnative-pg/cloudnative-pg/blob/40d26b00c4481335d242e87b3d8a0a8717d77956/tests/e2e/volume_snapshot_test.go#L313-L365)

**回帰テストの合格条件**　①は旧メジャー版、更新Job終了、更新前の代表取引の読取成功。②はDB時計を基準にT前後でコミットした識別用取引のうち、前のIDが1件、後のIDが0件。障害時刻と障害直前までに復元可能だった最新コミット時刻の差をRPOと照合する。復旧開始から業務APIの読取成功までの時間はRTOと照合し、意図してT以後を除いた取引は別に記録する。

</details>

## Q28　署名済みイメージに添付されたSBOMを承認する

**難易度**　上級　　**領域**　Supply Chain／CI・配備／SBOM　　**事例**　[PE-0068](../bible/production_engineering_bible_v1.0.md#pe-0068)・[PE-0069](../bible/production_engineering_bible_v1.0.md#pe-0069)・[PE-0070](../bible/production_engineering_bible_v1.0.md#pe-0070)

公開物にはOCI索引とamd64・arm64の子マニフェストがある。配備先はarm64の子ダイジェストを直接指定する。別リリースにも同じ名前のSBOMがあるとき、何を照合して昇格を許すか。

**Before**

```yaml
build_base: runtime:stable
approve_when:
  index_signature_present: true
  sbom_filename: image.spdx.json
deploy: arm64_manifest_digest
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　ビルド用・実行用ベースおよび実際の上書き入力を固定する。期待した発行者と公開ワークフローの署名を検証し、索引から対象CPUのダイジェストを解決する。子を直接配備して署名を検査する運用では子の署名も確認する。SBOMのsubjectと子ダイジェストを照合し、署名済み索引の参照または署名済み来歴でそのSBOMの真正性をたどる。

**実出典**　CloudNativePGはベースの固定と、索引から子への再帰署名を別々に導入した。元記録ではv1.31.0-rc2の索引・CPU別署名を検証し、別のv1.30.0でCPU別SBOMのsubjectとマニフェストを照合している。[ベース固定のPR](https://github.com/cloudnative-pg/cloudnative-pg/pull/11998)・[再帰署名のPR](https://github.com/cloudnative-pg/cloudnative-pg/pull/11971)・[v1.30.0の公開リリース](https://github.com/cloudnative-pg/cloudnative-pg/releases/tag/v1.30.0)・[上流の検証手順](https://github.com/cloudnative-pg/cloudnative-pg/blob/4b5e244a7d031f67e025c83c1555e7726ecbbfa1/docs/src/installation_upgrade.md#L456-L480)

**回帰テストの合格条件**　承認済みのarm64成果物だけをそのダイジェストで昇格できる。署名者のリリース参照、SBOMのCPU、ビルド入力をそれぞれ一つだけ取り違えたケースと、SBOM欠落のケースはすべて配備0回になる。

</details>

<a id="drill-postiz"></a>

## Q29　OAuth更新に失敗したチャンネルを切断する

**難易度**　上級　　**領域**　OAuth／秘密管理／テナント分離・並行処理　　**事例**　[PE-0071](../bible/production_engineering_bible_v1.0.md#pe-0071)

同じ連携を二つのワーカーが更新した。片方はSNSから新しいトークンを受け取り、DB保存の直前で一時停止している。もう片方の旧トークンによる更新が失敗した時点で、チャンネルを切断と判定してよいか。

**Before**

```python
try:
    rotate(integration)
except ProviderRefreshError:
    connections.require_reconnect(integration)
    notices.send_reconnect(integration)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　失敗は古い世代のトークンについての結果である。組織・連携IDを限定してDBを有界に再読し、同じプロバイダー・外部アカウントで、有効期限内の新しい組が保存されたかを確認する。削除・再接続待ちの行を採用しない。更新を確認できない場合にだけ状態を変更し、変更が成立したときに一度通知する。

**実出典**　Postizは更新失敗後に即時、約1秒後、約3秒後に再照合する。元記録のスタブ検証では、新しい組が3回目に見えた場合に再接続通知0件、回復しなければ1件だった。実SNSの遅延分布はこの確認の対象外である。[Postiz PR #2380](https://github.com/gitroomhq/postiz-app/pull/2380)・[更新時の再照合](https://github.com/gitroomhq/postiz-app/blob/5a131eb01d91eeeb53c76ba6f76a068e89f8ee18/libraries/nestjs-libraries/src/integrations/refresh.integration.service.ts#L78-L157)

**回帰テストの合格条件**　先行処理の正当な更新が期限内に見えれば再接続フラグ・通知はともに0件。別組織、別アカウント、失効済みトークンは採用0件。有効な更新が現れなければ再接続への遷移と通知が各1件。すでに同じ状態なら再通知0件とし、トークン値をログに出さない。

</details>

## Q30　SNS投稿を、どの単位で再試行するか

**難易度**　上級　　**領域**　キュー／外部APIリトライ／冪等性　　**事例**　[PE-0072](../bible/production_engineering_bible_v1.0.md#pe-0072)・[PE-0074](../bible/production_engineering_bible_v1.0.md#pe-0074)

動画のアップロード中には一部のチャンクだけが429になり、公開APIではサービス側の受付直後に応答だけを失うことがある。この二つに同じ再試行方針を適用すると何が起きるか。

**Before**

```python
def publish_job(post):
    upload_all_chunks(post)
    ticket = social.publish(post)
    return social.wait_for_completion(ticket)

workflow.run(publish_job, retry_on_timeout=True)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　送信範囲を特定できるチャンクは、入力を開き直し、その範囲だけを契約上許された回数まで再送できる。公開は成否が不明でも外部で成立している可能性がある。受付IDと状態を保存し、読取りの状態照会を期限付きで再試行する。受付IDが取得できない場合は結果不明として照合へ回す。Activity設定と外側のワークフローの両方で再投稿条件を確認する。

**実出典**　Postizのチャンク再送は429・5xxの場合に初回込み最大4試行。公開ワークフローでは公開・確定Activityの最大試行数を1とし、読み取りの状態照会を分離した。元記録には外側の例外経路に再試行の余地が残るとのレビューもある。[チャンク転送のPR](https://github.com/gitroomhq/postiz-app/pull/2379)・[公開ワークフローのPR](https://github.com/gitroomhq/postiz-app/pull/1813)・[公開と状態照会の分岐](https://github.com/gitroomhq/postiz-app/blob/e7ad24a77e2c5df1cc5ebe4066b92e4687a47a66/apps/orchestrator/src/workflows/post-workflows/post.workflow.v1.0.6.ts#L274-L352)

**回帰テストの合格条件**　429→503→201のチャンクは同じ範囲を3回送り、成功済みの別チャンクは1回のまま。公開受付直後に応答を失ったケースでは、ワーカー再起動後も外部公開は計1回、照合前は結果不明として残る。受付IDがあるpendingのケースでは、増えるのは状態照会だけで、最後の投稿IDが保存される。

</details>
