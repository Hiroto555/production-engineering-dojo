# 実戦コードレビュー演習 v0.2（20問）

Q01〜Q06はv0.1と同じ6事例・同じ順序。Q07〜Q20は追加30事例から選んだ14問で、ZulipのAdvisoryが4問、Healthchecksのコミットが5問、PapermarkのPRが5問ある。Healthchecksの設問は著者のコミットと関連する試験・Issueを、PRの設問は差分と実際のレビューコメントを根拠にした。[v0.1の6問](review_drill_v0.1.md)・[40件の事例台帳](../bible/production_engineering_bible_v0.2.md)

解答を開く前に、①どんな条件で問題が起きるか、②どの層で直すか、③何を観測すれば修正を証明できるか、の3点をレビューコメントにしてみてください。Beforeは論点を切り出した教材用の短いコードで、実装案とテスト案の両方を含みます。解答の「実出典」には上流で確認できた変更・指摘を、「合格条件」には自製品で試すべき結果を記しました。

## Q01　再開可能なアップロードを受け付ける

**難易度**　中級　　**領域**　認証・認可／ファイルアップロード／課金　　**事例**　[PE-0001](../bible/production_engineering_bible_v0.2.md#pe-0001)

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

**難易度**　初級　　**領域**　認証／入力検証　　**事例**　[PE-0002](../bible/production_engineering_bible_v0.2.md#pe-0002)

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

**難易度**　中級　　**領域**　キャッシュ・ISR／認可／並行処理　　**事例**　[PE-0003](../bible/production_engineering_bible_v0.2.md#pe-0003)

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

**難易度**　中級　　**領域**　DB／外部I/O／信頼性　　**事例**　[PE-0004](../bible/production_engineering_bible_v0.2.md#pe-0004)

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

**難易度**　中級　　**領域**　タイムアウト／エラー処理／障害分離　　**事例**　[PE-0005](../bible/production_engineering_bible_v0.2.md#pe-0005)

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

**難易度**　上級　　**領域**　並行処理／DB／エラー処理　　**事例**　[PE-0009](../bible/production_engineering_bible_v0.2.md#pe-0009)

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

**難易度**　中級　　**領域**　認可／秘密管理／失効　　**事例**　[PE-0013](../bible/production_engineering_bible_v0.2.md#pe-0013)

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

**難易度**　上級　　**領域**　認可／プライバシー／データ出力　　**事例**　[PE-0016](../bible/production_engineering_bible_v0.2.md#pe-0016)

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

**難易度**　中級　　**領域**　課金／認可／Webhook　　**事例**　[PE-0018](../bible/production_engineering_bible_v0.2.md#pe-0018)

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

**難易度**　初級　　**領域**　入力・出力境界／フロントエンド　　**事例**　[PE-0019](../bible/production_engineering_bible_v0.2.md#pe-0019)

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

**難易度**　上級　　**領域**　DB／並行処理／SQLite　　**事例**　[PE-0021](../bible/production_engineering_bible_v0.2.md#pe-0021)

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

**難易度**　中級　　**領域**　DB／PostgreSQL／性能　　**事例**　[PE-0023](../bible/production_engineering_bible_v0.2.md#pe-0023)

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

**難易度**　中級　　**領域**　DB移行／互換性／テスト　　**事例**　[PE-0024](../bible/production_engineering_bible_v0.2.md#pe-0024)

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

**難易度**　中級　　**領域**　Webhook／タイムアウト／再試行　　**事例**　[PE-0025](../bible/production_engineering_bible_v0.2.md#pe-0025)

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

**難易度**　初級　　**領域**　流量制限／外部I/O　　**事例**　[PE-0029](../bible/production_engineering_bible_v0.2.md#pe-0029)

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

**難易度**　中級　　**領域**　入力検証／ファイルアップロード／外部I/O　　**事例**　[PE-0032](../bible/production_engineering_bible_v0.2.md#pe-0032)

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

**難易度**　上級　　**領域**　認証・認可／秘密管理／並行処理　　**事例**　[PE-0036](../bible/production_engineering_bible_v0.2.md#pe-0036)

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

**難易度**　上級　　**領域**　非同期処理／部分失敗／オブジェクトストレージ　　**事例**　[PE-0037](../bible/production_engineering_bible_v0.2.md#pe-0037)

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

**難易度**　上級　　**領域**　課金・クォータ／Webhook／互換性　　**事例**　[PE-0038](../bible/production_engineering_bible_v0.2.md#pe-0038)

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

**難易度**　上級　　**領域**　認可／テナント分離／AI検索　　**事例**　[PE-0040](../bible/production_engineering_bible_v0.2.md#pe-0040)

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
