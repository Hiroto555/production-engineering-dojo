# 実戦コードレビュー演習 v3.0（52問）

レビューコメントには、問題が起きる入力と順序、修正を置く層、合格を示す観測値の三つを書いてから解答を開く。Beforeは論点を抜き出した教材用のコード・設定である。「実出典」は上流の変更または試験を示し、「回帰テストの合格条件」は自分の製品で確かめる結果を示す。[178件の出典台帳](../bible/production_engineering_bible_v3.0.md#ledger)・[3層本番開発標準](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md)

[Q01〜20　Wave 1の既存演習](#drill-wave1) ／ [Q21〜23　Lago](#drill-lago) ／ [Q24〜26　LiteLLM](#drill-litellm) ／ [Q27〜28　CloudNativePG](#drill-cnpg) ／ [Q29〜30　Postiz](#drill-postiz)

[Q31〜32　Ghost](#drill-ghost) ／ [Q33〜34　Discourse](#drill-discourse) ／ [Q35〜36　Langfuse](#drill-langfuse) ／ [Q37〜38　Argo CD](#drill-argo-cd) ／ [Q39〜40　Plausible](#drill-plausible)

[Q41〜43　RevenueCat](#drill-revenuecat) ／ [Q44〜46　Dify](#drill-dify) ／ [Q47〜49　Supabase Auth / Storage](#drill-supabase) ／ [Q50〜52　LiveKit Agents / Server](#drill-livekit)

**採点方法**　1問3点。①不具合が起きる順序、②修正する場所と理由、③正常系・異常系を区別する観測値に各1点。3点でその問を合格とする。全52問で156点満点。Beforeと試験用の件数・価格・時刻は演習用に設定した。解答では出典で確認できる範囲を示し、自製品に追加する保証を合格条件に置いた。[CIの判定例](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#gate-tests)

**Wave 4の使い方**　Q41〜52は各3問。出典の版と実際に確かめた範囲を読み、追加で必要な試験を[特化領域のCI](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#special-tests)と照合する。実サービスへの接続は不要。

<a id="drill-wave1"></a>

<a id="q01"></a>

## Q01　再開可能なアップロードを受け付ける

**難易度**　中級　　**領域**　認証・認可／ファイルアップロード／課金　　**事例**　[PE-0001](../bible/production_engineering_bible_v3.0.md#pe-0001)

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

<a id="q02"></a>

## Q02　外部IdPのメール確認フラグを読む

**難易度**　初級　　**領域**　認証／入力検証　　**事例**　[PE-0002](../bible/production_engineering_bible_v3.0.md#pe-0002)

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

<a id="q03"></a>

## Q03　共有リンクに閲覧グループを適用する

**難易度**　中級　　**領域**　キャッシュ・ISR／認可／並行処理　　**事例**　[PE-0003](../bible/production_engineering_bible_v3.0.md#pe-0003)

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

<a id="q04"></a>

## Q04　通知ワーカーを100並列に増やす

**難易度**　中級　　**領域**　DB／外部I/O／信頼性　　**事例**　[PE-0004](../bible/production_engineering_bible_v3.0.md#pe-0004)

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

<a id="q05"></a>

## Q05　ログ本文の保存先が一時停止する

**難易度**　中級　　**領域**　タイムアウト／エラー処理／障害分離　　**事例**　[PE-0005](../bible/production_engineering_bible_v3.0.md#pe-0005)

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

<a id="q06"></a>

## Q06　同じサブドメインを同時に登録する

**難易度**　上級　　**領域**　並行処理／DB／エラー処理　　**事例**　[PE-0009](../bible/production_engineering_bible_v3.0.md#pe-0009)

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

<a id="q07"></a>

## Q07　Botを新しい所有者に引き継ぐ

**難易度**　中級　　**領域**　認可／秘密管理／失効　　**事例**　[PE-0013](../bible/production_engineering_bible_v3.0.md#pe-0013)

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

<a id="q08"></a>

## Q08　同意した利用者のメッセージを出力する

**難易度**　上級　　**領域**　認可／プライバシー／データ出力　　**事例**　[PE-0016](../bible/production_engineering_bible_v3.0.md#pe-0016)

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

<a id="q09"></a>

## Q09　支払方法の変更を決済事業者に委ねる

**難易度**　中級　　**領域**　課金／認可／Webhook　　**事例**　[PE-0018](../bible/production_engineering_bible_v3.0.md#pe-0018)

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

<a id="q10"></a>

## Q10　一覧のタイトルをツールチップにも表示する

**難易度**　初級　　**領域**　入力・出力境界／フロントエンド　　**事例**　[PE-0019](../bible/production_engineering_bible_v3.0.md#pe-0019)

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

<a id="q11"></a>

## Q11　SQLiteの待機時間を5秒にする

**難易度**　上級　　**領域**　DB／並行処理／SQLite　　**事例**　[PE-0021](../bible/production_engineering_bible_v3.0.md#pe-0021)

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

<a id="q12"></a>

## Q12　最古の1行だけを取得する

**難易度**　中級　　**領域**　DB／PostgreSQL／性能　　**事例**　[PE-0023](../bible/production_engineering_bible_v3.0.md#pe-0023)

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

<a id="q13"></a>

## Q13　成功を表す値を統一する

**難易度**　中級　　**領域**　DB移行／互換性／テスト　　**事例**　[PE-0024](../bible/production_engineering_bible_v3.0.md#pe-0024)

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

<a id="q14"></a>

## Q14　Webhook送信のタイムアウトを延ばす

**難易度**　中級　　**領域**　Webhook／タイムアウト／再試行　　**事例**　[PE-0025](../bible/production_engineering_bible_v3.0.md#pe-0025)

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

<a id="q15"></a>

## Q15　外部通知の残り枠を数える

**難易度**　初級　　**領域**　流量制限／外部I/O　　**事例**　[PE-0029](../bible/production_engineering_bible_v3.0.md#pe-0029)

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

<a id="q16"></a>

## Q16　外部から文書を取り込む

**難易度**　中級　　**領域**　入力検証／ファイルアップロード／外部I/O　　**事例**　[PE-0032](../bible/production_engineering_bible_v3.0.md#pe-0032)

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

<a id="q17"></a>

## Q17　OAuth連携の完了を二度受け取る

**難易度**　上級　　**領域**　認証・認可／秘密管理／並行処理　　**事例**　[PE-0036](../bible/production_engineering_bible_v3.0.md#pe-0036)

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

<a id="q18"></a>

## Q18　凍結したデータルームをアーカイブする

**難易度**　上級　　**領域**　非同期処理／部分失敗／オブジェクトストレージ　　**事例**　[PE-0037](../bible/production_engineering_bible_v3.0.md#pe-0037)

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

<a id="q19"></a>

## Q19　新プランの契約をAPIの利用枠へ反映する

**難易度**　上級　　**領域**　課金・クォータ／Webhook／互換性　　**事例**　[PE-0038](../bible/production_engineering_bible_v3.0.md#pe-0038)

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

<a id="q20"></a>

## Q20　共有文書をAIチャットの検索対象にする

**難易度**　上級　　**領域**　認可／テナント分離／AI検索　　**事例**　[PE-0040](../bible/production_engineering_bible_v3.0.md#pe-0040)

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

<a id="q21"></a>

## Q21　前払いの利用イベントを受け付ける

**難易度**　上級　　**領域**　課金／冪等性／DB・キュー　　**事例**　[PE-0041](../bible/production_engineering_bible_v3.0.md#pe-0041)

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

<a id="q22"></a>

## Q22　締めた月の利用イベントが翌月に届く

**難易度**　上級　　**領域**　従量計量／期間境界／冪等性　　**事例**　[PE-0042](../bible/production_engineering_bible_v3.0.md#pe-0042)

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

<a id="q23"></a>

## Q23　部分クレジットの税を最終回で合わせる

**難易度**　中級　　**領域**　課金台帳／部分返金／端数処理　　**事例**　[PE-0045](../bible/production_engineering_bible_v3.0.md#pe-0045)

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

<a id="q24"></a>

## Q24　残り1ドルで何件の推論を通せるか

**難易度**　上級　　**領域**　AI FinOps／予算予約／並行処理　　**事例**　[PE-0052](../bible/production_engineering_bible_v3.0.md#pe-0052)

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

<a id="q25"></a>

## Q25　ストリーム末尾に入力0が届く

**難易度**　中級　　**領域**　AI FinOps／ストリーミング／使用量計測　　**事例**　[PE-0053](../bible/production_engineering_bible_v3.0.md#pe-0053)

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

<a id="q26"></a>

## Q26　代替モデルの資格と原価を引き継ぐ

**難易度**　上級　　**領域**　AI Gateway／認可／フォールバック原価　　**事例**　[PE-0055](../bible/production_engineering_bible_v3.0.md#pe-0055)・[PE-0059](../bible/production_engineering_bible_v3.0.md#pe-0059)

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

<a id="q27"></a>

## Q27　DBの更新失敗からどの時点へ戻るか

**難易度**　上級　　**領域**　DR／PITR／メジャー更新の切り戻し　　**事例**　[PE-0062](../bible/production_engineering_bible_v3.0.md#pe-0062)・[PE-0065](../bible/production_engineering_bible_v3.0.md#pe-0065)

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

<a id="q28"></a>

## Q28　署名済みイメージに添付されたSBOMを承認する

**難易度**　上級　　**領域**　Supply Chain／CI・配備／SBOM　　**事例**　[PE-0068](../bible/production_engineering_bible_v3.0.md#pe-0068)・[PE-0069](../bible/production_engineering_bible_v3.0.md#pe-0069)・[PE-0070](../bible/production_engineering_bible_v3.0.md#pe-0070)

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

<a id="q29"></a>

## Q29　OAuth更新に失敗したチャンネルを切断する

**難易度**　上級　　**領域**　OAuth／秘密管理／テナント分離・並行処理　　**事例**　[PE-0071](../bible/production_engineering_bible_v3.0.md#pe-0071)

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

<a id="q30"></a>

## Q30　SNS投稿を、どの単位で再試行するか

**難易度**　上級　　**領域**　キュー／外部APIリトライ／冪等性　　**事例**　[PE-0072](../bible/production_engineering_bible_v3.0.md#pe-0072)・[PE-0074](../bible/production_engineering_bible_v3.0.md#pe-0074)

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

<a id="drill-ghost"></a>

<a id="q31"></a>

## Q31　昨日まで読めた売上統計を今日も返してよいか

**難易度**　中級　　**領域**　キャッシュ／認可／HTTP　　**事例**　[PE-0082](../bible/production_engineering_bible_v3.0.md#pe-0082)

同じサイトの売上統計を何度も開くので、権限検査を省けるようにしたというPR。初回の閲覧後に担当者が異動する。キャッシュキーに利用者IDを足せば承認できるだろうか。

**Before**

```ts
async function sales(viewer, site, range) {
  const key = [site.id, viewer.id, range].join("/");
  const hit = await cache.get(key);
  if (hit) return hit;
  await requireMemberRead(viewer, site);
  return cache.fill(key, () => computeSales(site, range));
}
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　異動しても同じ利用者IDで旧値に命中する。入力の期間と対象を正規化し、現在のサイトへの所属と統計に必要な会員閲覧権限を毎回確定してからキャッシュに触れる。共有できる範囲を決めるのはその後になる。HTTPのVaryを減らす場合も応答が同一になる項目に限定する。

**実出典**　Ghostの統計の修正は、エンドポイントが要求する権限とキャッシュ読取の前に検査する順序を別々に扱う。元記録の限定検証では権限喪失後の読取は0回だった。[統計の要求権限](https://github.com/TryGhost/Ghost/blob/7c14206d03e4ed3922377258795caf6041b08cc0/ghost/core/server/api/endpoints/stats.js#L97-L108)・[パイプラインの順序](https://github.com/TryGhost/Ghost/blob/7486a472def08e84f11d15988ab0e546667070b1/packages/api-framework/src/pipeline.ts#L353-L370)・[回帰試験](https://github.com/TryGhost/Ghost/blob/7486a472def08e84f11d15988ab0e546667070b1/packages/api-framework/test/pipeline.test.ts#L596-L639)

**回帰テストの合格条件**　同じ利用者・期間で許可中に2回取得し、集計は1回。権限剥奪後の3回目は拒否し、キャッシュ読取と集計の追加はともに0回。別サイトの同名ロールにも値を返さず、再許可後は正しい範囲だけを返す。

</details>

<a id="q32"></a>

## Q32　支払いの完了通知が三度届く

**難易度**　上級　　**領域**　Webhook／課金／冪等性・並行処理　　**事例**　[PE-0086](../bible/production_engineering_bible_v3.0.md#pe-0086)・[PE-0087](../bible/production_engineering_bible_v3.0.md#pe-0087)

署名と対象組織の照合は済んでいる。同じCheckoutセッションSに、未入金の完了、遅延入金成功、さらに別の配送IDで入金済みの通知が届く。後ろの2件は並行する。何を一意にして、何を再試行するか。

**Before**

```ts
async function handle(event) {
  const s = event.session;
  if (await seen(event.id)) return 200;
  await donations.insert({ session: s.id, amount: s.amount });
  await notifyStaff(s);
  await remember(event.id);
  return 200;
}
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　最初の通知は支払いが未確定で、後続の2件は同じ入金を表す。対象イベント種別、決済モード、金額・通貨と入金状態を確認する。配送の記録に加え、決済元・組織・セッションで定まる寄付に一意制約を置く。同じキーの金額違いは照合待ちへ回す。通知保証が必要なら記帳と同時に送信予定を保存する。一時的な順序の逆転と、再送しても変わらない拒否に別の結果を記録する。

**実出典**　Ghostの寄付では支払済みの判定とセッションIDの一意制約を併用する。記帳後の通知失敗はログに残す。別の請求処理では初回の会員不在と更新時の不在で再送判断を変えている。[入金判定](https://github.com/TryGhost/Ghost/blob/960bb060f8017aae053ee499c1b666ffb16e5975/ghost/core/server/services/stripe/webhook/webhook-event.ts#L254-L268)・[寄付の記録](https://github.com/TryGhost/Ghost/blob/960bb060f8017aae053ee499c1b666ffb16e5975/ghost/core/server/services/stripe/services/webhook/donation-checkout.ts#L36-L98)・[一意制約](https://github.com/TryGhost/Ghost/blob/960bb060f8017aae053ee499c1b666ffb16e5975/ghost/core/server/data/migrations/versions/6.82/2026-12-07-07-50-04-add-stripe-checkout-session-id-to-donation-payment-events.ts#L1-L8)・[請求の再試行判断](https://github.com/TryGhost/Ghost/blob/0920a5a2390b683a5f48974bc84cf02f7b16bb30/ghost/core/server/services/stripe/services/webhook/invoice.ts#L25-L64)

**回帰テストの合格条件**　未入金時は寄付0・通知0。同じ入金を2接続で競わせても寄付1件で、通知保証を採る場合は送信予定も1件。通知先停止後の再開で記帳は増えず、別セッションなら追加1件。異なる金額や別列の制約違反は処理済みにしない。

</details>

<a id="drill-discourse"></a>

<a id="q33"></a>

## Q33　非公開化のあとに古いサイドバーが戻る

**難易度**　上級　　**領域**　キャッシュ失効／並行処理／負荷制御　　**事例**　[PE-0091](../bible/production_engineering_bible_v3.0.md#pe-0091)・[PE-0092](../bible/production_engineering_bible_v3.0.md#pe-0092)

匿名向けの読取Aが旧データを取得して一時停止する。その間に管理者がセクションを非公開にし、続いてAが完了する。下の条件を外して毎回キーを消す修正だけで十分だろうか。失効直後に読者が集中する場合も考える。

**Before**

```python
def save(section, patch):
    section.update(patch)
    if section.public:
        cache.delete("anonymous-sidebar")

def read_sidebar():
    return cache.get_or_set("anonymous-sidebar", render_public_items)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　変更後の公開フラグだけを見ているので非公開化が抜ける。毎回消してもAが古い計算結果を再保存できる。変更前の状態と対象を確保し、確定した公開世代を使う。Aは開始時の世代にしか書けないようにし、即時失効が必要なら返却直前にも世代を照合する。重い再生成は同じ可視範囲・世代で束ね、状態照会の時刻を分散する。分散だけでは計算回数を制限できない。

**実出典**　Discourseのサイドバー更新は変更前の公開状態を記録し、匿名向けデータを世代で管理する。埋め込みでは短い状態照会とランダムな待ちを採用する。上流の保存試験だけでは同時ミスを1回にまとめた証明にはならない。[更新前の状態](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/services/sidebar_section_updater.rb#L15-L30)・[匿名向け世代](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/models/site.rb#L272-L315)・[非公開化の試験](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/requests/sidebar_sections_controller_spec.rb#L1149-L1214)・[待機間隔](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/frontend/discourse/scripts/js/embed-application.js#L28-L58)・[照会の試験](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/requests/embed_controller_spec.rb#L913-L965)

**回帰テストの合格条件**　バリアでAを止め、非公開化の確定後にAを解放する。以後の匿名応答に旧タイトル・リンクが0件。管理者には必要な項目が残る。単一プロセス内で同じ新世代の20要求を1回の再生成に束ねる契約なら、生成回数1回、失敗時の待機者残数0件まで測る。

</details>

<a id="q34"></a>

## Q34　匿名化とCSV書出しが同じ日に走る

**難易度**　上級　　**領域**　Privacy／匿名化／非同期認可・期限削除　　**事例**　[PE-0093](../bible/production_engineering_bible_v3.0.md#pe-0093)・[PE-0094](../bible/production_engineering_bible_v3.0.md#pe-0094)

外部認証だけに残る別メールがある。管理者のCSV出力を受け付け、利用者の匿名化と管理者の降格が先に終わった。既に別のZIPも配布済みである。どの時点で何を照合するか。

**Before**

```python
def anonymize(user):
    unlink_external_accounts(user.id)
    queue.push("replace_history", user.email)

def export(job):
    if job.was_admin:
        publish_zip(build_csv(), expires_in_days=2)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　連携解除前に対象の旧名・メールの集合を確定し、保持してよい監査項目だけを残す。旧値を運ぶ仕事にもアクセス制限と期限を設ける。生成側では現在の役割と出力種別を再認可し、不許可なら成果物を作らない。配布済みZIPは別に追跡し、取得時の認可、リンク失効、実体回収、再試行の完了時刻を記録する。

**実出典**　Discourseの匿名化では通常と外部認証のメールを集め、履歴の一致列を扱う。CSVはジョブ実行時に権限を確認する。作成から2日を超えた出力が日次の回収対象になり、48時間ちょうどの物理削除までは保証しない。[旧メールの収集](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/services/user_anonymizer.rb#L20-L29)・[履歴の試験](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/services/user_anonymizer_spec.rb#L474-L509)・[生成前の認可](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/jobs/regular/export_csv_file.rb#L61-L99)・[回収条件](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/models/user_export.rb#L3-L30)・[回収ジョブ](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/jobs/scheduled/clean_up_exports.rb#L3-L10)

**回帰テストの合格条件**　通常メール、外部メール、旧名を対象欄から除き、無関係な列と他人の値は保存。降格後のジョブは出力行・ZIP・通知が0件。配布済みの旧リンクを拒否する。2日ちょうどとその直後を試し、保存先エラー中は回収未完了、復旧後は対象実体0件を確認する。

</details>

<a id="drill-langfuse"></a>

<a id="q35"></a>

## Q35　キャッシュ書込みの内訳を料金表に掛ける

**難易度**　上級　　**領域**　AI FinOps／トークン内訳／価格キャッシュ　　**事例**　[PE-0101](../bible/production_engineering_bible_v3.0.md#pe-0101)・[PE-0102](../bible/production_engineering_bible_v3.0.md#pe-0102)

入力1,000の中に書込み600があり、そのうち30分が200、12時間が300。出力は50。100万トークン当たりのUSD単価は通常入力5、共通書込み8、30分6.25、12時間12.5、出力30とする。正しい原価はいくらか。組織別の価格改定時に必要な証跡も挙げる。

**Before**

```python
p = price_cache[model]
cost = (1000*p.input + 600*p.write + 200*p.short
        + 300*p.long + 50*p.output) / 1_000_000
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　親の量と内訳を重ねている。通常入力は400、共通書込みは100。したがって `(400×5 + 100×8 + 200×6.25 + 300×12.5 + 50×30) / 1,000,000 = 0.009300 USD`。組織、モデル、料金階層と価格の世代をそろえて参照し、採用価格と版を明細に残す。欠損と単価0を分け、内訳が親を超えた場合は確定を保留する。

**実出典**　Langfuseの使用量の正規化は保持時間別の値を引いた残差だけを共通欄に残す。モデル選択には組織の範囲と世代が関わる。ここでの金額は演習用の価格による。[正規化](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/ingestion/types.ts#L153-L205)・[原価計算](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts#L112-L139)・[内訳の試験](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/ingestion/types.test.ts#L4-L132)・[価格選択](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/packages/shared/src/server/ingestion/modelMatch.ts#L368-L425)・[キャッシュキー](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/packages/shared/src/server/ingestion/modelMatch.ts#L561-L566)

**回帰テストの合格条件**　入力側の4区分の和は1,000、原価は0.009300 USD。共通単価だけが0なら0.008500 USD。親600で内訳合計601なら保留。別組織の価格と混ざらず、改定後にも旧明細を当時の単価で再現できる。

</details>

<a id="q36"></a>

## Q36　トレース削除後に同じ時間帯を再精算する

**難易度**　上級　　**領域**　FinOps／保持期限／ClickHouse・外部メーター　　**事例**　[PE-0103](../bible/production_engineering_bible_v3.0.md#pe-0103)・[PE-0104](../bible/production_engineering_bible_v3.0.md#pe-0104)・[PE-0105](../bible/production_engineering_bible_v3.0.md#pe-0105)

同じ組織の1時間に観測5、トレース3、スコア2、要約4がある。契約では全単位メーターと、内数である観測メーターを報告する。最初の送信だけ成功して応答が消え、本文の保持期限後に同じ時間窓を再実行する。

**Before**

```python
events = read_current_traces(org, start, end)
all_units = len(events)
observations = count_observations(events)
send("all", all_units + observations, id=random_id())
send("observations", observations, id=random_id())
mark_done(org, start)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　本文が消えると再計算が変わり、観測は全体に二度含まれる。台帳には計量に必要なプロジェクト・種別・イベントID・受信時刻を残し、独自の保持期限を設定する。半開区間で重複排除し、当時の組織対応と計量結果を確定する。メーター名・組織・窓の開始から安定した送信IDを作り、外部の重複排除期限と照会手段を確認する。両方を照合して進捗を確定する。

**実出典**　Langfuseの集計は作成時刻の48時間条件と窓の直前24時間の重複除外を分ける。全体と観測は別のメーターで、上流のモック試験に5と14の例がある。保持処理は派生データにも及ぶ。[請求窓](https://github.com/langfuse/langfuse/blob/e6e7e35f800c80236af854394f1d53718ff125aa/packages/shared/src/server/repositories/billable-events.ts#L39-L67)・[本文削除後の試験](https://github.com/langfuse/langfuse/blob/e6e7e35f800c80236af854394f1d53718ff125aa/worker/src/__tests__/billableEvents.test.ts#L178-L230)・[外部送信ID](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/handleCloudUsageMeteringJob.ts#L28-L37)・[5と14の試験](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/__tests__/handleCloudUsageMeteringJob.test.ts#L309-L348)・[期限削除](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/ee/dataRetention/handleDataRetentionProcessingJob.ts#L72-L116)

**回帰テストの合格条件**　送信値は全体14・観測5で、合計19を請求しない。本文を期限削除しても同じ窓とIDで各メーターの外部計上は1回。終了時刻ちょうどの行は次の窓だけに入る。片方が未確認なら窓全体を完了にしない。

</details>

<a id="drill-argo-cd"></a>

<a id="q37"></a>

## Q37　旧版が一度動いたのに再び新版へ進む

**難易度**　上級　　**領域**　Rollback／GitOps／Sync保護　　**事例**　[PE-0111](../bible/production_engineering_bible_v3.0.md#pe-0111)・[PE-0112](../bible/production_engineering_bible_v3.0.md#pe-0112)・[PE-0113](../bible/production_engineering_bible_v3.0.md#pe-0113)

ApplicationSet管理下のアプリを履歴ID 42へ戻す。Gitは障害の起きた新版を指し、以前の配備ではDB移行フックを使った。担当者は子アプリだけを一時停止し、同じ操作で余剰資源も消す予定だという。

**Before**

```yaml
spec:
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - PruneLast=true
# 子の自動同期を一時停止 → 履歴42を適用 → 直ちに再開
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　この設定では自動同期が有効。親が子を再生成する経路も含めて停止し、実効値、権限、進行中の操作を再確認する。停止だけが成功した場合の監視担当を決める。履歴の全ソースとリビジョン、現行の同期設定、DB互換性を事前照合する。履歴適用で移行フックの逆実行は期待できない。削除を切り離し、必要なものだけ今回の承認を要求する。Git上の望ましい版を直し、実際の配備物と業務データを確認して再開する。

**実出典**　Argo CDの履歴適用は現行の同期オプションを利用する。サーバーは自動同期中の要求を拒否する。PruneLastは順序を変え、Prune=confirmは承認を要求する。[履歴選択](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/server/application/application.go#L2394-L2447)・[フックの条件](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context.go#L1021-L1028)・[受付の条件](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/server/application/application.go#L2380-L2401)・[親管理時の注意](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/user-guide/auto_sync.md#L29-L35)・[削除順](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context.go#L1140-L1188)・[承認時刻](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/pkg/apis/application/v1alpha1/types.go#L4694-L4704)

**回帰テストの合格条件**　自動同期中・別操作中は履歴適用0件。停止後の失敗は検知される。履歴の一部欠落やDB非互換なら適用前に停止し、古い承認では対象資源の削除0件。親の再生成と自動照合を経ても承認した全ソース・稼働版が維持され、直近の確定取引を読める。

</details>

<a id="q38"></a>

## Q38　署名が正しいのに部品表の中身が違う

**難易度**　上級　　**領域**　Supply Chain／ビルド来歴／SBOM　　**事例**　[PE-0114](../bible/production_engineering_bible_v3.0.md#pe-0114)・[PE-0115](../bible/production_engineering_bible_v3.0.md#pe-0115)・[PE-0116](../bible/production_engineering_bible_v3.0.md#pe-0116)

リリースのイメージはダイジェストD1で署名済み。後から同じタグがD2を指した。SBOMアーカイブにも署名があり、CLIは別ジョブで生成する。下の昇格判定に不足する照合を挙げる。

**Before**

```python
builder = resolve_action("org/build@v3")
image = build_and_sign(builder, source)
sbom = generate_sbom("registry.example/app:release")
if signature_valid(image) and signature_valid(sbom):
    promote("registry.example/app:release")
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　タグの移動でSBOMの解析対象と配備対象だけがD2になり得る。外部Actionを審査済みの完全SHAで固定し、対象ソースに適用した検証方針、署名者・発行者・ビルダー・ソースSHAを制約する。イメージD1、CLI、SBOMアーカイブの各ハッシュをそれぞれの来歴と照合し、さらにSBOMが実際に解析した対象をD1と結ぶ。CPU別の子を使う場合は検証済み索引との関係と子の対象情報を確認する。昇格には検査済みダイジェストを渡す。

**実出典**　Argo CDのGit検証は方針の適用に依存する。イメージ署名はビルド出力を参照し、各種の来歴は別ジョブで作られる。部品表生成にはタグ参照を使う箇所がある。ここでのタグ移動は演習の条件である。[方針の選択](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/sourceintegrity/source_integrity.go#L43-L95)・[ビルド入力](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/image-reuse.yaml#L46-L102)・[署名対象](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/image-reuse.yaml#L175-L204)・[CLI来歴](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L195-L221)・[SBOM来歴](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L287-L313)・[部品表の入力](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L254-L285)

**回帰テストの合格条件**　方針未適用、可変Action、正規だが別の署名者、CLI証明の遅延、D2を解析したSBOM、別CPUの部品表でそれぞれ配備開始0回。全証拠がD1のリリースに対応する場合だけ1回進み、稼働中の実体もD1または承認済みの子と一致する。

</details>

<a id="drill-plausible"></a>

<a id="q39"></a>

## Q39　日付をまたぐ2 PVを何人と数えるか

**難易度**　中級　　**領域**　Privacy-by-Design／日次ソルト／セッション集計　　**事例**　[PE-0121](../bible/production_engineering_bible_v3.0.md#pe-0121)・[PE-0122](../bible/production_engineering_bible_v3.0.md#pe-0122)

同じサイトで23時59分と翌0時01分に1回ずつページビューがあり、0時にソルトが更新された。継続窓は30分。日次の照合範囲を保ちながら訪問の分断を防ぎたい。障害調査のために下のログを残す提案も評価する。

**Before**

```python
uid = daily_id(current_salt, site, request.ip, request.agent)
session = sessions.find(site, uid) or sessions.new(site, uid)
save_event(user_id=uid, session_id=session.id)
log.info("visit", ip=request.ip, uid=uid, url=request.url)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　更新直後は現世代だけで直前の訪問が見つからない。対象サイトと時間窓を限定し、現世代で見つからない場合に前世代で継続中の訪問を照合する。継続時はイベントとセッションで確定した同じIDを使う。期限を超えたら現世代で開始する。IPは必要な入口処理だけに使い、旧新IDの対応や生URLを診断ログへ常設しない。鍵の廃棄と更新遅延も監視する。この集計は実人数や法的な匿名性を証明しない。

**実出典**　Plausibleの通常経路は現・前世代の順に探す。上流試験はソルト更新を挟む2 PVのIDとセッションを確認し、別の記録では分析表に保存する列を点検している。[鍵の回転](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/salts.ex#L63-L95)・[継続判定](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/cache_store.ex#L72-L97)・[IDの確定](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/persistor/embedded.ex#L18-L37)・[日付境界の試験](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible_web/controllers/api/external_controller_test.exs#L1281-L1297)・[イベントの保存列](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/clickhouse_event_v2.ex#L9-L59)

**回帰テストの合格条件**　最初の2 PVは1セッション、利用者IDは1種類。最後のPVから31分後の再訪は別セッション・現世代ID。別サイトのセッション参照0件。ノード間の更新をずらしてもイベントとセッションでIDが一致し、生IPや世代間の対応をログに残さない。

</details>

<a id="q40"></a>

## Q40　受理済みの行はどこまで永続化されたか

**難易度**　上級　　**領域**　ClickHouse／大量取込／障害復旧・並行処理　　**事例**　[PE-0126](../bible/production_engineering_bible_v3.0.md#pe-0126)・[PE-0127](../bible/production_engineering_bible_v3.0.md#pe-0127)・[PE-0128](../bible/production_engineering_bible_v3.0.md#pe-0128)

イベント行とセッション更新は別バッファに入る。低流量時に未送信行が残り、片側の書込み成功後に応答を失った。さらに同じキュー上のファイル清掃だけが失敗した。どの単位で回復し、完了を何で判定するか。

**Before**

```python
def accept(batch):
    event_buffer.extend(batch.events)
    session_buffer.extend(batch.session_updates)
    if len(event_buffer) >= 1000:
        send_both()
    mark_complete(batch.id)

def on_job_failure(job):
    discard_import(job.import_id)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　行数だけの排出では低流量と幅の広い行を扱えず、メモリ上の受理直後に完了している。再読可能な入力を確保し、バイト数・時間・停止時に排出する。未送信量に上限と流入抑制を設ける。イベントとセッションの確定位置を別に記録し、応答消失時は安定したIDで照合する。業務上の完了は両方の整合後とする。セッションは旧状態の取消しと新状態を一組で照合する。補償は対象と失敗したジョブを特定してから行う。

**実出典**　Plausibleのバッファはバイト数とタイマーで送信し、リンク先の終了を扱う。セッション更新は旧状態を負、新状態を正の行で追記する。清掃例外は取込失敗の処理から外す。両方の表に対する永続的な再送保証は自製品に追加する条件である。[送信条件](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/write_buffer.ex#L89-L115)・[終了時の試験](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/ingestion/write_buffer_test.exs#L10-L45)・[更新の組](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/cache_store.ex#L49-L97)・[符号付き集計](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/stats/sql/expression.ex#L457-L472)・[対象ジョブの識別](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/import_analytics.ex#L9-L29)・[清掃失敗の試験](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/workers/import_analytics_test.exs#L361-L395)

**回帰テストの合格条件**　しきい値5バイトで3バイトを保持中にリンク先が終了し、次の2バイトで計5バイトを1回送る。少量は次のタイマーで排出する。片側成功後の停止・再開で元の2 PVは2件、符号付きセッション数1、同セッションのPV合計2。清掃失敗で完了統計の削除0件、回収待ちだけが残る。

</details>

<a id="drill-revenuecat"></a>

<a id="q41"></a>

## Q41　購入完了のログが2回出たら、10回分を何度付与するか

**難易度**　中級　　**領域**　RevenueCat／Mobile IAP／冪等性　　**事例**　[PE-0131](../bible/production_engineering_bible_v3.0.md#pe-0131)・[PE-0140](../bible/production_engineering_bible_v3.0.md#pe-0140)

10回分の消耗品を購入した。最初の要求は429になり、再送で残高を更新した直後に応答を失った。再起動後に同じ取引が届く。さらに同じ商品をもう一度買った場合を含め、何を同一と判定するか。

**Before**

```swift
func receive(_ tx: Purchase) async throws {
    try await tx.finish()
    try await credit(sku: tx.productID, units: 10, key: UUID())
    assert(finishLogCount(tx.productID) == 1)
}
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　先に完了させると、提供を確定する前に落ちた場合に未完了一覧から回収できない。毎回新しいキーでは再送が別扱いになり、商品IDだけに変えると正規の再購入も消える。検証済みの環境・アプリ・取引IDを一意にし、会員へのひも付けと付与を同時に確定する。再送時は同じ結果を照会し、別会員からなら拒否する。アプリが完了を担う構成では提供を確認してから完了を要求する。

**実出典**　RevenueCatの変更はどちらもテスト。SK1で完了ログの回数指定を外し、別の検査でキューからの除去を待つ。429試験では同じnonceに属する送信を数える。自社の残高はこれらの検査範囲に含まれない。 [SK1とSK2の期待値](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Tests/BackendIntegrationTests/Helpers/BaseStoreKitIntegrationTests%2BVerification.swift#L165-L188)・[キュー照合](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Tests/BackendIntegrationTests/Helpers/BaseStoreKitIntegrationTests%2BVerification.swift#L36-L48)・[同じ要求の再送試験](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Tests/BackendIntegrationTests/StoreKitIntegrationTests.swift#L1162-L1199)

**回帰テストの合格条件**　付与前と確定直後の両方で停止させる。同一取引を2並列で再送しても増分は計10、別会員は0。別取引で同じ商品を買うと計20。各取引の提供記録1件と復旧後の未完了0件を照合する。 [CI M1・M3](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#suite-mobile)

</details>

<a id="q42"></a>

## Q42　オフラインで購入したAの応答がBの画面に届く

**難易度**　上級　　**領域**　RevenueCat／オフライン復旧／会員切替　　**事例**　[PE-0132](../bible/production_engineering_bible_v3.0.md#pe-0132)・[PE-0134](../bible/production_engineering_bible_v3.0.md#pe-0134)・[PE-0137](../bible/production_engineering_bible_v3.0.md#pe-0137)

サーバー停止中にAの購入T1と更新T2が発生した。Aで起動して前景に戻り、同期中にBがログインする。保存情報の1件目は通信に失敗し、2件目だけ成功した。どのデータを消し、誰に通知するか。

**Before**

```swift
func resume() async {
    for item in pending {
        let info = try? await post(item, user: currentID)
        if let info { cache[currentID] = info }
        if let info { show(info) }
    }
    pending.removeAll()
}
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　ループの途中やawaitの前後でcurrentIDが変わる。購入時に確定した所有者と同期開始時の世代を使い、所有者が不明な残件は照合待ちにする。開始と前景復帰をまとめ、照合できた項目だけを個別に確定する。保存はAの領域、通知は現在もAの同じ世代のときに限る。ストアの未完了取引と、端末にある購入時情報は別の集合として追う。

**実出典**　RevenueCatは停止中の購入と更新をIDで照合し、別の試験で保存情報の一部失敗と、ログイン前の応答が通知先に及ぼす影響を検査する。サーバー側の会員別受理は追加の確認点。 [購入と更新の回収](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/BackendIntegrationTests/OfflineStoreKitIntegrationTests.swift#L342-L396)・[失敗時の保存](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Tests/UnitTests/Purchasing/Purchases/TransactionPosterTests.swift#L1309)・[遅れて届く匿名応答](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/BackendIntegrationTests/OtherIntegrationTests.swift#L196)・[送信した会員への保存](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/StoreKitUnitTests/PurchasesOrchestratorSK2Tests.swift#L1034)

**回帰テストの合格条件**　1回目の同期後に残る購入時情報はT1だけ。Bのキャッシュ・通知・付与の変化は全て0。Aで復旧後にT1、T2の受理を各1件、残件と未完了取引を各0件とし、再起動後も変化がない。 [CI M3](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#suite-mobile)

</details>

<a id="q43"></a>

## Q43　旧SDKから更新した端末で、月額の選択が年額に戻る

**難易度**　上級　　**領域**　RevenueCat／旧版互換／商品キャッシュ　　**事例**　[PE-0136](../bible/production_engineering_bible_v3.0.md#pe-0136)・[PE-0139](../bible/production_engineering_bible_v3.0.md#pe-0139)・[PE-0142](../bible/production_engineering_bible_v3.0.md#pe-0142)

旧版から更新した直後に月額を選んだ。年額を勧めるシートを閉じる間に商品を再読込し、失効前の応答が最後に届く。旧キャッシュの欠損・破損でも同じコードを使う。購入直前にどの情報を信頼するか。

**Before**

```swift
func dismissSheet() async throws {
    let plans = (try? readLegacyPlans()) ?? []
    if plans.isEmpty { clearAllUserData() }
    products = try await fetchProducts()
    selected = products.first
}
func buy() { checkout(selected?.sku ?? defaultSKU) }
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　旧データが空という理由で会員情報と未送信取引まで消している。移行対象のキャッシュを分け、正常な移行を再読で確認する。商品取得には世代を付けて、旧世代から現在値を上書きさせない。シート終了時の選択を復元し、現在の候補に残っていることと、本人が確認した価格・期間・商品IDを照合する。選択不能なら発注を止めて再選択を求める。

**実出典**　RevenueCatでは並行移行、過去の応答による再保存、iOS 16でのシート終了を別の変更で扱う。画面試験が扱うのは選択状態までである。 [同時移行後の再読](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Tests/UnitTests/Caching/DeviceCacheTests.swift#L1116-L1187)・[旧応答の到着順](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Tests/UnitTests/Purchasing/CachingProductsManagerTests.swift#L365-L367)・[表示状態の再評価](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/RevenueCatUI/Templates/V2/EnvironmentObjects/PlanSelectionDefaultPackage.swift#L24-L40)・[シート終了の試験](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/Tests/RevenueCatUITests/PaywallsV2/RootViewSheetDismissalTests.swift#L58)

**回帰テストの合格条件**　正常・欠損・破損を各2回起動しても会員と未送信取引の消失0件。旧OSと現行対応OSの両方で、月額が有効なら表示と購入APIは月額で1件、無効なら再同意まで発注0件。 [CI M2](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#suite-mobile)

</details>

<a id="drill-dify"></a>

<a id="q44"></a>

## Q44　ツール登録のテスト通信とコード実行を許可する

**難易度**　上級　　**領域**　Dify／SSRF／Sandbox／AISVS C9　　**事例**　[PE-0143](../bible/production_engineering_bible_v3.0.md#pe-0143)・[PE-0145](../bible/production_engineering_bible_v3.0.md#pe-0145)

利用者が登録したツールの定義をサーバーが読み込み、試験ジョブを実行する。定義の取得先は転送を返せる。新しいランナーでは必須のファイル制限が適用できない場合がある。公開を止める判定をどこに置くか。

**Before**

```python
def preview_tool(actor, spec):
    require_login(actor)
    definition = http.fetch(spec.url, follow_redirects=True)
    if not worker.apply_file_policy():
        log.warning("limited worker")
    return worker.preview(definition, network=True)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　ログイン、定義取得先、実行できるツール、ランナーの隔離には別々の検査が要る。登録と本実行に共通の通信方針を使い、自動転送を止める。必要な転送先は再判定し、判定できない場合も中止する。隔離を適用できなければ入力を実行せず、ジョブ専用領域、通信先、CPU・メモリ・時間・出力量の上限を実際のランナーで検査する。

**実出典**　Difyのリモート取得の認証、定義取得経路、LandlockのABI選択は別の変更。別系統のコードノードに同じファイル制限が効くかは調査記録から判断できない。 [取得時の認証](https://github.com/langgenius/dify/pull/32236)・[定義取得](https://github.com/langgenius/dify/blob/ae0d6ee21466bb0b8799c80619a6977f3fb285f2/api/services/tools/api_tools_manage_service.py#L233-L235)・[通信方針の試験](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/docker/ssrf_proxy/test_ssrf_proxy_config.sh#L175-L183)・[ファイル制限](https://github.com/langgenius/dify/blob/5b63b2940e97beddadb7cf40ce4ea5b85cd1b56a/dify-agent-runtime/internal/landlock/landlock_linux.go#L15-L52)・[コード実行の設定](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/core/helper/code_executor/code_executor.py#L77-L106)

**回帰テストの合格条件**　隔離環境で無害なテストデータを使う。正規の取得は受信1件・起動1回。匿名、禁止宛先、許可先から禁止先への転送では禁止先の受信0件。制限設定に失敗した場合は起動0回。制限時間に達した処理は終了し、子プロセスを残さない。 [CI A1・A2](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#suite-ai)

</details>

<a id="q45"></a>

## Q45　同じ組織なら検索ルーターが選んだ資料を使えるか

**難易度**　中級　　**領域**　Dify／RAG／テナント分離／AISVS C5・C8　　**事例**　[PE-0146](../bible/production_engineering_bible_v3.0.md#pe-0146)・[PE-0147](../bible/production_engineering_bible_v3.0.md#pe-0147)

営業担当者に許可した集合は同じ組織の営業資料D1だけ。ルーターは同じ組織の人事資料D2を返す場合がある。別組織のD3も存在する。検索結果、件数、引用に同じ認可が効いているか。

**Before**

```python
def answer(user, query, candidates):
    chosen = router.pick(query, candidates)
    dataset = datasets.get(org=user.org, id=chosen)
    hits = retrieve(dataset, query)
    return generate(hits), count_bindings(dataset.api_id)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　組織の一致だけではD2が通る。本人が今読める集合とアプリが許した集合の積をサーバーで求め、選択結果が含まれなければ取得前に止める。空集合も同じ扱いにする。件数にも所属と対象条件を付け、検索後に権限が変わったら生成・引用・プレビューへ進む前に再評価する。

**実出典**　Difyの先行試験は候補外の選択でSQLが実行されないことを調べる。後続版は候補を再照会するため、版をまたぐ検査では許可外データの利用を測る。外部APIの件数集計には別の所属条件がある。 [件数の絞込み](https://github.com/langgenius/dify/blob/b90fe73c9650fdaf6de58539e07557571675f555/api/services/external_knowledge_service.py#L151-L167)・[ファイルのプレビュー](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/controllers/console/files.py#L190-L201)・[候補外の先行試験](https://github.com/langgenius/dify/blob/8ba1adfbc414292c4b4e84a8514e0262cc3257b5/api/tests/unit_tests/core/rag/retrieval/test_dataset_retrieval.py#L5112-L5154)・[選択先の照合](https://github.com/langgenius/dify/blob/5d50d5fe8d92389db5d88655c72331e8e0410dff/api/services/knowledge/retrieval/application.py#L172-L191)

**回帰テストの合格条件**　D1の識別語だけが正常時の回答と引用に出る。D2・D3・空集合なら対象の本文取得とモデル送信は0件。D1取得後に閲覧権を外せば以後の新規送信・引用0件。別組織の関連付けを増やしても表示件数は変わらない。 [CI A3](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#suite-ai)

</details>

<a id="q46"></a>

## Q46　出力だけを直す再試行で、外部処理が増える

**難易度**　上級　　**領域**　Dify／Agent再試行・停止／AISVS C9・C12　　**事例**　[PE-0152](../bible/production_engineering_bible_v3.0.md#pe-0152)・[PE-0154](../bible/production_engineering_bible_v3.0.md#pe-0154)

1回の依頼でツール呼出しの上限は3回。最初の試行で2回使い、出力が2回連続で型検査に落ちる。停止を押した直後、外部から遅れてタスクIDが届いた。どの状態を試行間で引き継ぐか。

**Before**

```python
for attempt in range(3):
    agent = Agent(history=initial, tool_limit=3)
    result = agent.run()
    if stop_requested():
        return "stopped"
    if valid(result):
        return result
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　新しいAgentごとに枠と履歴が戻るため、最大9回を許す計算になる。論理実行IDに累積予約、最新の履歴、外部操作の識別子、失敗理由、総期限を保存する。残り枠の確保は並列でも一度に行い、同一操作の確定結果を再利用する。停止要求は外部IDがなくても永続化し、ID到着時に取消を手配する。確認できるまでは再発行しない。

**実出典**　Difyは出力再試行へ累積枠と会話状態を渡す。外部Agentの処理では、停止意図を残してから応答が遅れて届く場合を別に扱う。 [累積枠の引継ぎ](https://github.com/langgenius/dify/blob/53304bf6e8736ba3b7056b50a28a19c054a42d82/api/core/workflow/nodes/agent_v2/agent_node.py#L380-L401)・[予約の試験](https://github.com/langgenius/dify/blob/53304bf6e8736ba3b7056b50a28a19c054a42d82/dify-agent/tests/local/dify_agent/runtime/test_tool_call_limits.py#L17-L107)・[停止の記録](https://github.com/langgenius/dify/blob/2f0923470bc50e92dcd7cd298ee345cb9c2b273c/api/services/external_agents/invocation_agg.py#L365-L419)・[遅れて届く応答](https://github.com/langgenius/dify/blob/2f0923470bc50e92dcd7cd298ee345cb9c2b273c/api/services/external_agents/invocation_agg.py#L173-L189)

**回帰テストの合格条件**　残り1枠を2要求で競い、新規許可は1回、全試行の合計は3回以下。既存IDの再加算0件。停止後に届いたIDを追跡し、取消要求を受理しただけなら状態は未確認、再発行0件。相手が確定を返した場合にだけ終端状態を反映する。 [CI A4](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#suite-ai)

</details>

<a id="drill-supabase"></a>

<a id="q47"></a>

## Q47　応答を失った端末とMFAを解除した端末の扱い

**難易度**　上級　　**領域**　Supabase Auth／更新トークン・MFA／セッション失効　　**事例**　[PE-0155](../bible/production_engineering_bible_v3.0.md#pe-0155)・[PE-0159](../bible/production_engineering_bible_v3.0.md#pe-0159)

端末Aが更新に成功して応答を失い、直前の資格で再試行した。別の試験では紛失端末を失効させた後、またはMFA解除後に、発行済みJWTで機密ファイルのURLを求めた。高権限操作は変更後すぐに止める仕様とする。

**Before**

```python
def refresh(session, token):
    if token.counter != session.counter:
        revoke_all(session.user)
        return deny()
    return rotate(session)

def sign_private_link(jwt):
    return issue_link() if valid(jwt) and jwt.aal == "aal2" else deny()
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　応答消失を一律に全端末失効へつなげると、正当な再試行で他端末まで止まる。現行セッションと世代、許した猶予、昇格・失効の境界を照合し、許可した再試行だけを同じ更新結果へ収束させる。URL発行では現在のセッション、認証強度、対象の所属と閲覧権を再検査する。既存URLの停止期限は別に試す。

**実出典**　Supabase Authのカウンター方式は許可した再利用と範囲外の処理を分ける。MFA成功では更新カウンターを2進める仕組みがあり、解除ではセッション降格を扱う。即時に高権限操作を止める要件はこの演習の条件。 [世代差による更新判断](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service.go#L481-L585)・[ログアウトの範囲](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/logout.go#L25-L64)・[MFA成功時の更新](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token.go#L405-L428)・[降格の対象](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/factor.go#L432-L463)

**回帰テストの合格条件**　通常の更新応答を1回落としても許可された再取得で余分な世代増分0、他端末の失効0件。対象端末を失効した直後、またはMFAを解除した直後の旧JWTではURL発行0件。再認証して必要な強度を満たした本人だけが、自組織の対象を1件取得できる。 [CI R2・R3](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#suite-rls)

</details>

<a id="q48"></a>

## Q48　組織Aの行だけが見えれば、RLS試験は合格か

**難易度**　上級　　**領域**　Supabase Storage／PostgreSQL RLS／プール接続　　**事例**　[PE-0160](../bible/production_engineering_bible_v3.0.md#pe-0160)・[PE-0161](../bible/production_engineering_bible_v3.0.md#pe-0161)

一つのプロジェクト内で会員AとBが異なる組織に属する。管理者でデータを準備し、APIが組織条件を付けた一覧を1回確認して試験を終えている。権限と更新後の所属を検査できる試験に作り替える。

**Before**

```sql
-- データ準備に使った表所有者の接続をそのまま使用
BEGIN;
SELECT id FROM docs WHERE org_id = 'A';
-- 期待した1件を返せば合格
ROLLBACK;
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　このSQLは自分で表示範囲を狭めており、表所有者の接続で行制御が適用された証拠もない。非所有者・非特権の実ロールで行制御の有効性を確かめ、アプリ側の絞込みを外しても隠れるかを見る。既存行のUSINGと新しい所属のWITH CHECKを検査する。未ログインのanonと、匿名サインインしたauthenticatedを分ける。設定をトランザクション内に限定し、エラー後の再利用も調べる。

**実出典**　SupabaseのAuthは匿名状態をクレームに持つ。StorageはDBの実効ロールとトランザクション内の設定を扱い、上流試験では行制御の有効性とコピー先も確認する。組織別の方針は自製品で定義する。 [クレーム作成](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service.go#L713-L757)・[接続の権限設定](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/internal/database/postgres/scope.ts#L59-L87)・[実効ロールの試験](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/jwt-role.test.ts#L95-L129)・[書込先の検査](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/object-versioning-rls.test.ts#L342-L367)

**回帰テストの合格条件**　AはAの行だけ、BはBの行だけを読み書きできる。AからBへの新規作成と所属変更は拒否、既存B行の更新・削除は0件。未ログインと匿名サインインでは会員専用行の読書き0件。同じ接続でA→エラー→B→未ログインと処理しても主体の残存0件。 [CI R1・R2](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#suite-rls)

</details>

<a id="q49"></a>

## Q49　再開したアップロードを完了した直後に応答を失う

**難易度**　上級　　**領域**　Supabase Storage／署名付きTUS・確定と清掃　　**事例**　[PE-0163](../bible/production_engineering_bible_v3.0.md#pe-0163)・[PE-0164](../bible/production_engineering_bible_v3.0.md#pe-0164)

ファイルの作成開始時に署名を確認した。途中で上限が変わり、別の接続からアップロードを再開できる。DBの確定後に応答だけ失う場合と、DBの状態を読めない場合の両方を考える。

**Before**

```typescript
async function resume(uploadId: string, chunk: Chunk) {
  const part = await loadProgress(uploadId)
  await append(part, chunk)
  if (!part.complete) return
  try {
    await publishVersion(part)
  } catch (error) {
    await removeObject(part.key)
    throw error
  }
}
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　保存済みの進捗だけでは今回の操作を許可できない。ルートごとの認証方式、署名の用途と期限、主体、バケット、キー、上書き可否、合計サイズを再開ごとに照合する。完了は版ごとに一度だけ反映する。失敗時はその版のDB参照を再読し、未確定と確認できた実体だけを回収する。照会不能なら保存して再照合へ回す。

**実出典**　Supabase Storageは署名付き経路の判定とアップロード対象の照合を行う。別の変更では、同じ版の再完了とDB照会に失敗したときの清掃を検査する。 [ルートの属性](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/index.ts#L376-L392)・[署名と対象の検証](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/lifecycle.ts#L63-L84)・[失敗後の参照確認](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/uploader.ts#L400-L449)・[同じ版の再完了試験](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/object-versioning-writes.test.ts#L1896-L1905)

**回帰テストの合格条件**　上限ちょうどの正当な再開だけを通し、期限切れ・別組織・新上限超過で追記0バイト、既存ハッシュ不変。確定直後に切断して再実行しても現行版1件・通知1件、実体削除0件。照会不能時は回収保留となり、未確定を確認できた版だけを削除する。 [CI R3](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#suite-rls)

</details>

<a id="drill-livekit"></a>

<a id="q50"></a>

## Q50　接続は生きているのに声が返らない

**難易度**　中級　　**領域**　LiveKit Agents／初出力タイムアウト・音声計量　　**事例**　[PE-0168](../bible/production_engineering_bible_v3.0.md#pe-0168)・[PE-0170](../bible/production_engineering_bible_v3.0.md#pe-0170)

主系が1秒ごとに使用量だけを送る。予備系はすぐ応答できる。初出力の予算は試行ごとに2秒、ターン全体で6秒。音声を0.5秒だけ送信し、接続終了にさらに1秒かかる場合の計量も検討する。

**Before**

```python
started = clock()
while True:
    chunk = await wait_for(stream.next(), timeout=2)
    if chunk.text:
        await speak(chunk.text)
    if chunk.done:
        break
await stream.close()
meter.audio_seconds += clock() - started
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　受信のたびに2秒へ戻るので利用量の通知だけで待ち続ける。単調時計で最初の有効出力までの絶対期限を決め、文またはツール呼出しを区別して記録する。生成途中の失敗で確定済みの呼出しを複製しない。全体の残り時間内だけ予備を使い、最初の音声到達を別に測る。音声秒は送信成功したフレームから計算する。

**実出典**　LiveKit Agentsの初出力タイムアウトは設定が必要で、使用量のみのチャンクは対象外。別の音声認識プラグインでは終了待ちを音声秒へ加算しないことを試験する。 [試行の期限](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/livekit-agents/livekit/agents/llm/fallback_adapter.py#L259-L279)・[出力の定義](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/livekit-agents/livekit/agents/llm/llm.py#L89-L96)・[無出力の試験](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/tests/test_llm_fallback.py#L640-L650)・[送信後の加算](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py#L660-L665)・[遅い終了の試験](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/tests/test_plugin_deepgram_stt.py#L659-L663)

**回帰テストの合格条件**　仮想時計で通知のみなら主系は2秒で打ち切り、予備への切替1回、6秒以内に完了または停止。1秒で文が届けば切替0回。ツールだけが届いた場合は初音の到達を記録しない。終了待ちを変えても送信音声は0.5秒。 [CI V1](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#suite-voice)

</details>

<a id="q51"></a>

## Q51　言い直しの瞬間に外部予約が確定した

**難易度**　上級　　**領域**　LiveKit Agents／割り込み・ツール結果・再試行　　**事例**　[PE-0167](../bible/production_engineering_bible_v3.0.md#pe-0167)・[PE-0172](../bible/production_engineering_bible_v3.0.md#pe-0172)

利用者が発話中のエージェントに割り込んだ。予約APIの応答は遅れ、先方では既に処理が確定した。再接続後にモデルが同じ依頼へ新しいcall_idを割り当てる。発話と実行結果をどう扱うか。

**Before**

```python
result = await reservations.create(args, key=call.id)
if speech.interrupted or not socket.connected:
    return
history.append(call.id, result)
await speech.play(result.message)
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　発話の中断で予約の記録が落ち、新しいcall_idで二重予約になり得る。実行前に業務操作IDを保存して外部に渡し、結果を発話と独立に記録する。応答消失時は元のIDで照会し、不明の間は成功を読み上げない。割り込み確定時は旧世代の再生権を外し、最新の文字起こしと確定結果を次の生成へ渡す。誤検出の場合の再開も分ける。

**実出典**　LiveKit Agentsは先行生成をやり直すタイミングと、割り込み待ち後のツール結果を試験する。上流の履歴1件という保証を外部予約の実行回数へ拡張するには、自製品の台帳と模擬APIが必要になる。 [生成の再評価](https://github.com/livekit/agents/blob/47433c785b01fb9af74c77eb965307e0541871ef/livekit-agents/livekit/agents/voice/agent_activity.py#L2931-L2986)・[履歴の試験](https://github.com/livekit/agents/blob/47433c785b01fb9af74c77eb965307e0541871ef/tests/test_agent_interruptions.py#L825-L839)・[結果の反映](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/livekit-agents/livekit/agents/voice/agent_activity.py#L4989-L5008)・[割り込み待ちの試験](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/tests/test_interrupt_timeout_release_tool.py#L112-L167)

**回帰テストの合格条件**　外部確定の直前・直後、結果受信の直前・直後で中断する。確定した予約は1件、終端履歴も1件。再接続時の別call_idで追加予約0件。割り込み確定後に旧世代へ新たに渡す音声0、次の生成は最新の入力に対し1回。 [CI V2](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#suite-voice)

</details>

<a id="q52"></a>

## Q52　購読を解除した参加者が再接続するとデータが届く

**難易度**　上級　　**領域**　LiveKit Server／WebSocket・再接続・購読失効　　**事例**　[PE-0173](../bible/production_engineering_bible_v3.0.md#pe-0173)・[PE-0174](../bible/production_engineering_bible_v3.0.md#pe-0174)・[PE-0176](../bible/production_engineering_bible_v3.0.md#pe-0176)

登録前に権限を調べ、配信元へ追加した時点で処理が中断した。この間に管理者が強制退出させ、別ノードへの再接続が集中する。再入室の資格、購読の残存、満杯のキューを別々に評価する。

**Before**

```go
func subscribe(p *Peer, track Track) {
    if !p.CanSubscribe() { return }
    track.Attach(p)
    p.Record(track)
}
func remove(p *Peer) {
    p.DetachRecorded()
    p.CloseSocket()
}
```

<details>
<summary>解答と出典を開く</summary>

**レビュー判断**　配信元への登録と管理側の記録の間に退出すると、記録からたどれない配信先が残る。権限世代を更新して旧資格を無効にし、登録完了時にも現在の世代を検査する。失効時は両側のメディア・データを解除し、配信直前にも旧世代を排除する。失効保存の失敗は未確定として再参加を保留する。キューをあふれた変更は印を付け、最新の許可済み希望から再照合する。

**実出典**　LiveKit Serverの退出と失効基準の保存、登録途中の撤回、購読キューの回復は異なる変更。全ノードで再参加を保留する判断は即時失効を求める本問の条件。 [退出と失効記録](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/roomservice.go#L251-L277)・[失効ストア障害の試験](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/tokenrevocation_test.go#L266-L282)・[登録中の撤回](https://github.com/livekit/livekit/blob/04f7cb71e3eed5264c773841a910f1ebe8227b90/pkg/rtc/subscriptionmanager_test.go#L860-L919)・[満杯時の再照合](https://github.com/livekit/livekit/blob/b955b799531b7972606ca3de99b9cd97a0ae4461/pkg/rtc/subscriptionmanager.go#L709-L767)・[一斉購読試験](https://github.com/livekit/livekit/blob/b955b799531b7972606ca3de99b9cd97a0ae4461/pkg/rtc/subscriptionmanager_test.go#L492-L575)

**回帰テストの合格条件**　登録前・配信元追加後・管理側登録後の各時点で撤回する。撤回確定後に新たに送ったメディア・データは0件、両側の登録残数0。2ノードで旧資格の新規参加・再開は各0件。解除対象外は容量＋10件の集中後にも全員が希望どおり購読できる。 [CI V3](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#suite-voice)

</details>
