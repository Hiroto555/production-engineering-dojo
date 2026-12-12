# Papermark 重要PR 10件の深層解剖

公開リンク、外部連携、課金、アーカイブ、AI検索を持つNext.js SaaSの事例集。候補JSONの優先9件に、SQLiteと追加ファイルの履歴から特定したAIチャットのPR #1953を加えた。

各PRの記述は `pull_requests` の `body`・`reviews_json` と、`git show --first-parent -p <merge_commit_sha>` の差分およびマージ時点の関連コードに基づく。重要度と公開前必須度は本資料の評価。**P0** は該当機能の公開を止める検証項目、**P1** は公開前に負荷と障害時の挙動を確認する項目。検証テスト方法は隔離したテスト環境での手順と合格条件を記す。

レビューの観測範囲はSQLite収録分。インラインコメントの収録数／集計値は #1865 が17／43、#2159 が25／26、#1953 が17／24で、一部の本文は1,200文字で途切れている。人間のレビューは収録範囲で特記事項なし。GitHub Code Scanningの記録は #2159 に1件ある。

## PE-0031 データルームの文書認可をリンクの所属先に結び付ける

**領域タグ** `authz` `tenant-isolation` `session` ／ **重要度** 高 ／ **公開前必須度** P0

**出典** Merge SHA `e6536d4b30b836a118f723ec27f6fdc4538e3d95`。 [PR #2032](https://github.com/papermark/papermark/pull/2032)

**主な変更ファイル** `app/api/views-dataroom/route.ts`、`lib/api/links/link-data.ts`

**何が問題だったか** 閲覧セッションの検証は取得済みの `link.dataroomId` を参照していた。新しいセッションの作成、閲覧通知・計測、一部の文書ダウンロード権限照会はリクエスト本文の `dataroomId` を使っていた。本文の欠落やIDの不一致で、同じリンクに対する認可と副作用の対象がずれる。変更後はそれらの処理をDB上のリンクの所属先にそろえ、`processLinkData` は `DATAROOM_LINK` のレスポンスにデータルームIDを保持する。

**Before / After の核心Diff** `app/api/views-dataroom/route.ts` の所属照会。

```diff
-              dataroomId: dataroomId,
+              dataroomId: link.dataroomId,
```

**Reviewerの着眼点** CodeRabbitは `link.dataroomId!` を使う複数箇所に早期のnullチェックを提案した。マージ版のリンク取得直後には不正なリンク種別・欠落IDをまとめて拒否するガードが欠けている。`!` は型検査への表明で、実行時の入力チェックは別途必要になる。

**Vibe Coderの落とし穴と普遍原則** 画面から届く `teamId` や `dataroomId` をそのままPrismaの認可条件に渡すと、同じ操作の中で認可・セッション・監査の対象を取り違えやすい。対象は認証済み主体とDB上の関連から解決し、必要な関連が欠けた時点で処理を止める。

**検証テスト方法** 2チームにそれぞれリンクと文書を作る。正規の閲覧で、セッション作成と通知・計測に同じDB上のルームIDが渡ることをスパイで確認する。本文のIDを省略した場合やDB上の所属と一致しない場合も、別ルームの許可・セッション・通知を発生させない。ルーム関連を欠くテスト行は、セッション発行や文書照会の前に制御された4xxで拒否されることを公開条件にする。

## PE-0032 アップロードと外部取得のURL検証を実行時に適用する

**領域タグ** `input-validation` `ssrf-defense` `webhook` ／ **重要度** 重大 ／ **公開前必須度** P0

**出典** Merge SHA `6898498c982a4965ebd6eaff3f0e790a4aced71d`。 [PR #1829](https://github.com/papermark/papermark/pull/1829)

**主な変更ファイル** `lib/zod/url-validation.ts`、`pages/api/teams/[teamId]/documents/index.ts`、`pages/api/teams/[teamId]/documents/[id]/versions/index.ts`、`pages/api/teams/[teamId]/documents/agreement.ts`、`pages/api/webhooks/services/[...path]/index.ts`

**何が問題だったか** 通常アップロード・版追加・同意書のAPIでは、TypeScriptの型アサーションに入力の形を委ねていた。Webhookでの外部ファイル取込はURL構文の検査にとどまり、サーバーが取得する宛先やレスポンスの種類にも制約が必要だった。変更後は `documentUploadSchema.safeParse` でストレージ上のパス形式と種別、`type` と `contentType` の整合を検査する。WebhookはHTTPSとパス・ホストの安全性を検査し、取得結果のContent-Type欠落やHTMLを保存前に400で拒否する。その他のContent-Type不一致は警告扱い。

**Before / After の核心Diff** `pages/api/webhooks/services/[...path]/index.ts` の `DocumentCreateSchema`。

```diff
-  fileUrl: z.string().url(),
+  fileUrl: webhookFileUrlSchema,
```

**Reviewerの着眼点** CodeRabbitはIPv6リンクローカルの判定、`VERCEL_BLOB_HOST` を許可判定に使う際の設定検証、拡張子からの文書型の二重導出、HTML応答の即時拒否を指摘した。マージ版でIPv6向けの判定分岐、文書型の単一導出、HTMLの拒否を確認した。実際の接続先に対する判定の網羅性は、HTTPクライアントと名前解決を差し替えたテストで確かめる必要がある。

**Vibe Coderの落とし穴と普遍原則** `z.string().url()` は構文、ストレージキーの検証は名前空間、SSRF対策はサーバーの外向き通信を扱う。パスの正規化と二重エンコードの拒否、解決されたアドレスとリダイレクト先のポリシー、応答サイズ・形式の制約を、それぞれの境界で検証する。

**検証テスト方法** 許可されたストレージキーとMIMEの組は受理する。型・ストレージ種別の不整合、禁止パス、複数回エンコードされたパスを分類したフィクスチャは400で拒否し、保存・変換処理が呼ばれないことを確認する。ネットワークをモックし、宛先分類が禁止範囲の場合は接続前に停止、HTMLまたはContent-Type欠落の応答は格納前に停止することを検証する。

## PE-0033 レート制限の閾値と障害時の方針を揃える

**領域タグ** `rate-limit` `redis` `reliability` ／ **重要度** 中 ／ **公開前必須度** P1

**出典** Merge SHA `5dc3d6f92f640d7c6ce7358cea1ea8d98836dc72`。 [PR #1900](https://github.com/papermark/papermark/pull/1900)

**主な変更ファイル** `ee/features/security/lib/ratelimit.ts`

**何が問題だったか** 認証と課金が同じ送信元IPに対して各ウィンドウ3回に制限され、正規のサインインや課金操作の連続利用を妨げやすかった。設定は認証10回／20分、課金5回／30分に緩和された。呼び出し側では `pages/api/auth/[...nextauth].ts` の `signIn` が拒否時に `false` を返し、`pages/api/teams/[teamId]/billing/manage.ts` と `pages/api/teams/[teamId]/billing/upgrade.ts` は429を返す。制限サービスが例外を投げた場合、`checkRateLimit` はログを残して通す方針を採る。

**Before / After の核心Diff** `auth`、`billing` の順に設定値を抜粋。

```diff
-    limiter: Ratelimit.slidingWindow(3, "20 m"),
+    limiter: Ratelimit.slidingWindow(10, "20 m"),

-    limiter: Ratelimit.slidingWindow(3, "30 m"),
+    limiter: Ratelimit.slidingWindow(5, "30 m"),
```

**Reviewerの着眼点** CodeRabbitは課金のコメントが「1時間」と記すのに、実装のウィンドウは30分である点を指摘した。マージ版では課金・認証ともにコメントと実設定が食い違う。

**Vibe Coderの落とし穴と普遍原則** 数値の調整と合わせて、信頼できるプロキシ由来の識別子、共有IPへの影響、機能ごとのキー、依存サービス障害時の許可・拒否、監視指標を決める。Next.jsのサインインコールバックと課金APIでは拒否の返し方が異なるため、それぞれの入口で確認する。

**検証テスト方法** 時刻を固定したテスト用の制限器または隔離Redisで、10件／5件までは許可、続く1件はそれぞれサインイン拒否／429、ウィンドウ経過後は復帰することを確認する。認証と課金が別カウンターになり、同一IPを共有する正規ユーザーに与える影響を確認する。Redis例外を注入し、許可とエラーログが想定どおり発生することを確かめる。

## PE-0034 旧グループと新しい文書単位ACLの移行を支える

**領域タグ** `authz` `acl` `prisma-migration` ／ **重要度** 高 ／ **公開前必須度** P0

**出典** Merge SHA `54a83528496ac3d439501c23811881826839403c`。 [PR #1699](https://github.com/papermark/papermark/pull/1699)

**主な変更ファイル** `lib/api/links/link-data.ts`、`app/api/views-dataroom/route.ts`、`pages/api/links/download/dataroom-document.ts`、`pages/api/links/download/bulk.ts`、`pages/api/teams/[teamId]/datarooms/[id]/permission-groups/index.ts`、`pages/api/teams/[teamId]/datarooms/[id]/permission-groups/[permissionGroupId].ts`、`prisma/migrations/20250612000000_add_permissions_to_link/migration.sql`

**何が問題だったか** 既存の `ViewerGroup` だけでは、リンク別に文書・フォルダーの閲覧とダウンロードを設定する新機能を支えられない。`Link.permissionGroupId` と `PermissionGroupAccessControls` を追加し、表示・単体取得・フォルダー取得・一括取得の経路に新旧両方の参照を加えた。代表経路では `groupId` を優先し、新しいグループしかない場合はそのACLを参照する。グループ指定があり許可行が0件の一覧には空のIDフィルターが掛かる。

**Before / After の核心Diff** `lib/api/links/link-data.ts` の文書一覧の抽出条件。

```diff
-              groupPermissions.length > 0 || groupId
+              groupPermissions.length > 0 || effectiveGroupId
                 ? { id: { in: documentIds } }
                 : undefined,
```

**Reviewerの着眼点** CodeRabbitは `permissionGroupId` の索引と旧グループとの排他性、リンク割当時の対象ルーム確認、ACLの逐次insert、`canDownloadOriginal` の値と変更検知を指摘した。マージ版はACL作成を `createMany` にまとめた。割当時の `Link` 更新はリンクIDとチームで照合しており、ルームの一致も認可条件としてテストする必要がある。

**Vibe Coderの落とし穴と普遍原則** Prismaに新しい外部キーを足すだけでは、既存データへの互換性やアクセスの一貫性は成立しない。未設定・空のACL・旧新両方が存在する場合に加え、グループ削除時の挙動を定義する。リスト表示、直アクセス、単体・一括の各ダウンロードが、操作別に同じポリシーを使うことを確かめる。

**検証テスト方法** 既存データを入れたテストDBにマイグレーションを適用し、旧グループ・新グループ・両方・ACL空の行について、閲覧、ダウンロード、原本ダウンロードの期待結果を表にしてAPIを照合する。ルーム境界に反するACLの割当、グループ削除後のリンク、文書に許可行がない場合の直アクセスを拒否系に含める。ACL登録途中のDBエラーを注入し、グループ・ACL・リンク割当が一緒にロールバックされることも確認する。

## PE-0035 訪問者グループの所属と更新後のアクセスを照合する

**領域タグ** `authz` `tenant-isolation` `state-sync` ／ **重要度** 高 ／ **公開前必須度** P0

**出典** Merge SHA `3a893cd8f03988c9b9a5342e91fb6af7ab575b46`。 [PR #2073](https://github.com/papermark/papermark/pull/2073)

**主な変更ファイル** `app/api/views/route.ts`、`app/api/views-dataroom/route.ts`、`pages/api/links/index.ts`、`pages/api/links/[id]/index.ts`、`prisma/migrations/20260212000000_add_visitor_groups/migration.sql`

**何が問題だったか** 訪問者のメール・ドメインをリンクごとに手作業で管理すると、異動や登録ミスを複数リンクに反映し損ねる。`VisitorGroup` と多対多の `LinkVisitorGroup` を追加し、通常文書とデータルーム双方の閲覧APIで、個別の許可リストとリンクにひも付くグループのメール集合を合成する。DBの中間表は同一リンク・同一グループの重複を制約し、作成・更新APIはグループをチームで絞る。グローバルブロックとリンクの拒否リストも閲覧時の判定に参加する。

**Before / After の核心Diff** `app/api/views/route.ts` と `app/api/views-dataroom/route.ts` に共通する、許可候補の変更。

```diff
-        const isAllowed = link.allowList.some((allowed) =>
+        const isAllowed = combinedAllowList.some((allowed) =>
           isEmailMatched(email, allowed),
```

**Reviewerの着眼点** CodeRabbitは、別チームのグループIDをリンクに関連付ける可能性と、更新レスポンスの `visitorGroups` が古い関連を返す問題を指摘した。マージ版では作成・更新にチーム所属の検査が追加され、更新トランザクションの最後に関連を再取得して返す。

**Vibe Coderの落とし穴と普遍原則** 招待対象のグループと、文書単位のACLは別の条件を表す。中間表の外部キーは存在を検査し、APIはチーム内で関連付けられることを検査する。公開リンクとメンバー0人の制限付きリンクを区別する設計にし、グループ変更が既発行の閲覧セッションに効く時点も定める。

**検証テスト方法** 同一チームのリンク2本を1グループに関連付け、単体メール・ドメインの追加削除、最後の1人の削除、許可と拒否の競合を通常文書・データルームで試す。公開条件は、新規・既存セッション双方で許可変更が定義した期限内に反映されること。別チームのグループ指定は作成・更新とも400でDB変更がなく、正常更新の応答はコミット後の関連と一致することを確認する。

## PE-0036 Slack OAuthの開始から資格情報の保存までを閉じる

**領域タグ** `oauth` `tenant-isolation` `secrets` `reliability` ／ **重要度** 高 ／ **公開前必須度** P0

**出典** Merge SHA `b917984be2f27e98ceb4228740d206b80bcb8da7`。 [PR #1865](https://github.com/papermark/papermark/pull/1865)

**主な変更ファイル** `app/api/integrations/slack/oauth/authorize/route.ts`、`app/api/integrations/slack/oauth/callback/route.ts`、`lib/integrations/slack/install.ts`、`lib/integrations/slack/utils.ts`、`lib/integrations/slack/client.ts`、`lib/integrations/install.ts`、`prisma/schema/integration.prisma`

**何が問題だったか** チームにSlack連携を導入すると、開始したOAuthフローと保存先チームの対応付け、コールバック時点の権限、長期トークンの保管が新たな信頼境界になる。開始側でセッションと所属を検査し、Redisに有効期限付きで `state` とチームIDを保存する。コールバックでもセッションと解決したチームへの所属を照合し、タイムアウト付きのトークン交換後に暗号化したアクセストークンを `teamId_integrationId` でupsertする。

**Before / After の核心Diff** `app/api/integrations/slack/oauth/callback/route.ts` は新設。`state` が解決できない場合の拒否と、解決後の消費を抜粋。

```diff
+    if (!teamId) {
+      return NextResponse.json({ error: "Invalid state" }, { status: 400 });
+    }
+    await redis.del(stateKey);
```

**Reviewerの着眼点** CodeRabbitはコールバックでの再認可と一度限りの `state`、OAuth情報のログ露出、フォーム形式とタイムアウト、429再試行の上限を取り上げた。マージ版ではメンバー照合、`state` の削除、タイムアウト付きのフォーム送信が入った。Redisの状態取得と削除は別操作であり、並行完了時の単回性は検証が必要。`installIntegration` は資格情報を含むDB行を返すため、呼び出し側から返却・ログへ伝播させない境界も確認する。

**Vibe Coderの落とし穴と普遍原則** リダイレクト前のログインは開始時点の証明。コールバックではセッションと対象チームの現在の権限を照合し、`state` を開始者・対象・有効期限に結び付けて単回消費を原子的に扱う。秘密値は保存時に暗号化し、レスポンスとログには公開用のフィールドを明示する。

**検証テスト方法** Redis、Slack API、メール送信をスタブ化する。正常系で想定チームに暗号化済みのデータが1行保存されることを確認し、期限切れ、所属の失効、同じ認可処理の再送・並行完了では新たな副作用を拒否する。タイムアウトと連続429でも規定時間内に処理が終了し、レスポンスやログに認可コード・トークンが現れないことを検査する。

## PE-0037 データルーム凍結とアーカイブ生成の部分失敗を扱う

**領域タグ** `state-transition` `trigger-dev` `s3` `otp` ／ **重要度** 高 ／ **公開前必須度** P0

**出典** Merge SHA `8625d663bb02c3b6ddb860c40c83c07696c900ff`。 [PR #2159](https://github.com/papermark/papermark/pull/2159)

**主な変更ファイル** `app/(ee)/api/teams/[teamId]/datarooms/[id]/freeze/route.ts`、`app/(ee)/api/teams/[teamId]/datarooms/[id]/freeze/download/route.ts`、`app/(ee)/api/teams/[teamId]/datarooms/[id]/freeze/send-token/route.ts`、`ee/features/dataroom-freeze/lib/trigger/dataroom-freeze-archive.ts`、`lib/utils/generate-otp.ts`、`prisma/migrations/20260316000000_add_dataroom_freeze_fields/migration.sql`、`trigger.config.ts`

**何が問題だったか** アーカイブを生成しながらリンクや文書が更新されると、閉鎖時の内容と配布物が一致しない。マージ版はルームの凍結とリンクのアーカイブを同じDBトランザクションで確定し、Trigger.devでZIPを生成する。起動または監視トークン発行で例外が出る経路に、凍結と関連リンクの状態を戻す補償処理がある。ジョブ受付と監視トークン発行は別々に成功するため、補償時には受付済みジョブとの整合も必要になる。ワーカーはLambdaで分割生成したZIPを読み、監査ログ・Q&A・SHA-256マニフェストを含むアーカイブをmultipart uploadし、完了後にPrismaへS3キーとハッシュを保存する。

**Before / After の核心Diff** `lib/utils/generate-otp.ts` の確認コード生成行を抜粋。新設のワーカーからはS3へのアップロード完了を待つ箇所を抜粋。

```diff
-  const randomNumber = Math.floor(Math.random() * 1000000);
+  const randomNumber = randomInt(0, 1_000_000);
```

```diff
+    await archive.finalize();
+    await uploadPromise;
```

**Reviewerの着眼点** GitHub Code Scanning（CodeQL）は、凍結確認OTPに `Math.random()` を使う安全性を指摘した。最終版は `node:crypto` の `randomInt` を使用する。CodeRabbitはダウンロードのロール照合、単一PUTの容量限界、ストリームエラー、中間ZIPの後始末、監査用の `prisma.view.findMany` の無制限取得を指摘した。マージ版にはダウンロードのADMIN／MANAGER照合、multipart upload、失敗時の中間ZIP削除が入った。監査行の全件取得は残り、規模に応じたメモリ検証が必要。

**Vibe Coderの落とし穴と普遍原則** Prismaで原子的にできる範囲はDB内の遷移。ジョブ起動、監視トークン発行、S3保存は個別に失敗しうるので、操作IDによる重複排除と、DBと成果物を照合して回復できる状態を設計する。不可逆操作の確認コードには、暗号学的乱数、対象への紐付け、期限と単回使用を組み合わせる。

**検証テスト方法** 管理権限がある利用者だけが凍結・再生成・署名URL発行を行え、無効・期限切れのOTPでは状態が進まないことを確認する。2件の凍結要求、起動失敗、起動成功後の監視トークン発行失敗、ZIP転送途中の例外、S3成功後のDB失敗を順に注入する。公開条件は、閲覧・書き込みの制限とジョブ状態が矛盾せず、再試行後に参照される成果物とDBのハッシュが一致し、孤立物を検出・削除できること。大きな監査ログと主版が欠けた文書もフィクスチャにする。

## PE-0038 Stripeのプラン変更をサーバー側の利用権限につなぐ

**領域タグ** `stripe` `billing` `entitlements` `webhook` ／ **重要度** 高 ／ **公開前必須度** P0

**出典** Merge SHA `6935d4c31afd97871a4c0ddb62b9949b3b5564bd`。 [PR #2138](https://github.com/papermark/papermark/pull/2138)

**主な変更ファイル** `ee/limits/constants.ts`、`ee/limits/server.ts`、`ee/stripe/utils.ts`、`ee/stripe/webhooks/checkout-session-completed.ts`、`ee/stripe/webhooks/customer-subscription-updated.ts`、`pages/api/teams/[teamId]/billing/upgrade.ts`、`pages/api/teams/[teamId]/datarooms/index.ts`、`lib/trigger/queues.ts`

**何が問題だったか** 新しいUnlimitedプランを契約画面で選べても、Stripeの価格ID、購入・契約更新イベント、`Team.limits`、招待やルーム作成のAPIが同じ意味を持たなければ、支払い後の利用拒否や過剰付与が起きる。変更後は購入完了と契約更新の両経路にUnlimitedの制限テンプレートを追加し、保存値の `null` を無制限として扱う。`getLimits` の一部の上限項目は計算用に `Infinity` に変換され、ルーム作成などの入口も無制限を考慮する。変換ジョブにもプラン名対応のキューが追加された。

**Before / After の核心Diff** `pages/api/teams/[teamId]/datarooms/index.ts` の件数制限と、`ee/stripe/webhooks/checkout-session-completed.ts` に追加したプラン分岐を抜粋。契約更新にも同じテンプレートの分岐がある。

```diff
-      if (limits && dataroomCount >= limits.datarooms) {
+      if (limits && limits.datarooms !== null && dataroomCount >= limits.datarooms) {
```

```diff
+  } else if (plan.slug === "datarooms-unlimited") {
+    planLimits = structuredClone(DATAROOMS_UNLIMITED_PLAN_LIMITS);
```

**Reviewerの着眼点** CodeRabbitは、`ee/limits/server.ts` の既定値経路で `conversationsInDataroom` を `false` に上書きし、保存済み制限が空または読めないチームで会話機能が消える点を指摘した。この上書きはマージ版にもある。モーダルの請求期間の同期とHTTPエラー処理もレビュー対象になった。

**Vibe Coderの落とし穴と普遍原則** プラン名から利用権限と数量を解決する規則は、UI、Stripeイベント、API、バックグラウンド処理で一致させる。`null`・未設定・有限値・0の契約を保存値からAPIまで定義し、イベントの再送・順序差や、既存顧客の制限データを含めて検証する。

**検証テスト方法** Stripeの署名付きテストイベントとテストDBで、購入完了、月次・年次の更新、昇降格、同一イベント再送、順序が逆転したイベントを再生する。プランと制限が最終的な契約状態に一致することをDBからAPIまで確認する。既存の有限上限、数値項目が `null` のUnlimited、制限JSON欠損、数量が変わるイベントを用意し、招待・ルーム作成・会話・キューが想定どおりの権限と容量になるかを照合する。

## PE-0039 リンク複製時に編集可能なACLも複製する

**領域タグ** `authz` `prisma-transaction` `data-integrity` ／ **重要度** 高 ／ **公開前必須度** P0

**出典** Merge SHA `3dd80e45aaa24d70128c1d25623e3bca1f0a788d`。 [PR #1886](https://github.com/papermark/papermark/pull/1886)

**主な変更ファイル** `pages/api/links/[id]/duplicate.ts`

**何が問題だったか** 旧版の複製は `...rest` 経由で元の `permissionGroupId` も引き継いだ。コピーを個別に編集すると共有ACLが変わり、元リンクの利用者の閲覧・ダウンロード権限にも変更が及ぶ。変更後は元リンク・ACLを読んだ後、グループ、ACLの各行、コピー先リンクを同じトランザクションで作る。関連がある場合は新しいグループIDを使い、`canView`、`canDownload`、`canDownloadOriginal` を複製する。

**Before / After の核心Diff** 元グループの参照を一括コピーから外し、新しい参照を明示する。

```diff
-      const { tags, ...rest } = link;
+      const { tags, permissionGroup, permissionGroupId, ...rest } = link;
```

```diff
+            permissionGroupId: newPermissionGroupId,
```

**Reviewerの着眼点** CodeRabbitは `UserTeam` の複合一意性と、末尾固定の `-copy` によるスラッグ衝突を指摘した。マージ時点の `prisma/schema/team.prisma` には `@@id([userId, teamId])` があり、所属照会で使う複合キーを確認できる。`prisma/schema/link.prisma` には `@@unique([domainSlug, slug])` があり、同じドメインでの繰り返し複製に衝突リスクが残る。

**Vibe Coderの落とし穴と普遍原則** Prismaのレコードをスプレッドすると、関連先のIDはそのまま引き継がれる。コピー先から編集される権限は、子レコードと一緒に複製し、新しい参照を明示する。コピーの一意キーと途中失敗を、関係の作成と同じ整合性の問題として扱う。

**検証テスト方法** 3種類の許可フラグとタグを持つリンクを作り、複製直後の値が一致し、グループID・ACL行が独立していることを確認する。片方のACL更新後にもう片方の読み取り結果を比較する。ACL作成後のリンク作成エラーでは孤立行が残らず、同じカスタムドメインで複製を連続・並行実行した場合もスラッグと関連が期待どおりになることを確認する。

## PE-0040 AIチャットの本人性と検索対象の文書権限を照合する

**領域タグ** `ai` `authz` `tenant-isolation` `retrieval` ／ **重要度** 重大 ／ **公開前必須度** P0

**出典** Merge SHA `758b2fa0005fe6af6136320dfd1e7c1f73b82ca0`。 [PR #1953](https://github.com/papermark/papermark/pull/1953)

**主な変更ファイル** `ee/features/ai/lib/permissions/validate-chat-access.ts`、`app/(ee)/api/ai/chat/route.ts`、`app/(ee)/api/ai/chat/[chatId]/route.ts`、`app/(ee)/api/ai/chat/[chatId]/messages/route.ts`、`ee/features/ai/lib/chat/get-filtered-dataroom-document-ids.ts`、`ee/features/ai/lib/chat/send-message.ts`、`app/(ee)/api/ai/store/teams/[teamId]/documents/[documentId]/route.ts`

**何が問題だったか** 新設のAIチャットでは、会話の所有・所属、リンクを閲覧する本人性、検索に使える文書の範囲を揃える必要がある。`validateChatAccess` は内部利用者のチーム所属と、会話に所有者が指定されている場合の一致、外部利用者の会話に紐づくviewerとチームを照合し、失敗時に `false` を返す。会話詳細・削除・メッセージAPIがこの関数を呼ぶ。検索側はデータルームの許可文書IDを計算し、共有ストア内の検索フィルターに渡す処理を追加した。

**Before / After の核心Diff** 新設の `app/(ee)/api/ai/chat/[chatId]/messages/route.ts` から、モデル呼び出し前の会話認可を抜粋。

```diff
+    const hasAccess = await validateChatAccess({
+      chatId,
+      userId,
+      viewerId: viewerId || undefined,
+    });
```

**Reviewerの着眼点** CodeRabbitは、文書インデックスAPIで文書とチームを同時に照合すること、旧新グループが併存すると一方のACLで結果が上書きされること、検索フィルター同士の上書きを指摘した。マージ版のインデックス作成・削除には文書IDとチームIDの条件が入り、検索は文書指定と許可文書集合を優先分岐で扱う。合格条件は、両方が指定されたときの検索対象が許可集合の内側に収まること。

**Vibe Coderの落とし穴と普遍原則** 会話IDやviewer IDは保存済みの関連の照合に使い、本人性は検証済みセッションから確定する。通常のファイル閲覧に適用したポリシーをインデックス登録と検索に適用し、利用者が選んだ絞り込みと許可文書集合の積集合をモデルに渡す。権限変更後は会話履歴や外部プロバイダーの会話継続情報も同じ制約で扱う。

**検証テスト方法** チームA・Bと権限の異なる閲覧者を作り、作成・一覧・詳細・送信・削除・インデックス管理を各主体で照合する。セッション欠落や権限失効時は拒否し、DB書き込みとAI呼び出しが0件であることを確かめる。モデルはスタブ化し、許可文書だけが検索対象になり、指定された文書が許可集合の外にある場合や許可集合が空の場合は検索結果も空になることを確認する。権限取り消し後の履歴と引用についても確認する。

## Next.js + Prisma + Vercel + Trigger.dev 構成で踏みやすい8つの本番地雷チェックリスト

補助資料の `middleware.ts` と `ee/features/billing/` はローカルHEAD `ed19717ec02a1ac79aecf5569159aa9d2d869312` を参照。PR由来の挙動は各マージ時点を根拠とする。

- [ ] **1. ルーティングを通過した後に、API自身で対象と主体を照合する。** `middleware.ts` のmatcherは `/api/` を対象外とする。公開リンクのルームIDはDBの関連から解決し、認可・セッション・通知に同じIDを使う。App RouterとPages Router双方で、不一致のテスト行から副作用が生じないことを確かめる。根拠は PE-0031 の `app/api/views-dataroom/route.ts` と `lib/api/links/link-data.ts`。
- [ ] **2. Zodの形式チェックに加え、サーバーからの取得前に宛先を検証する。** 通常アップロード、版追加、Webhookのそれぞれに実行時スキーマを置く。外部取得は解決先・リダイレクト先を同じ宛先方針で評価し、応答形式とサイズを確認する。根拠は PE-0032 の `lib/zod/url-validation.ts` と `pages/api/webhooks/services/[...path]/index.ts`。
- [ ] **3. 共有IP・プロキシ・Redis障害を含めてレート制限を試す。** Vercel経由の識別子の取得元を確認し、認証と課金のキー、制限窓、拒否レスポンス、Redis障害時の許可・拒否を入口ごとに検証する。根拠は PE-0033 の `ee/features/security/lib/ratelimit.ts`、`lib/utils/ip.ts`、`pages/api/auth/[...nextauth].ts`、`pages/api/teams/[teamId]/billing/upgrade.ts`。
- [ ] **4. ACLの移行・招待の更新・リンク複製を同じ権限表で検査する。** 旧・新・空のACLで表示と実ファイル取得を照合し、同一チーム内のグループ関連、アクセス取り消しの反映期限、複製後の独立性まで確認する。根拠は PE-0034 の `lib/api/links/link-data.ts` と `pages/api/links/download/bulk.ts`、PE-0035 の `pages/api/links/[id]/index.ts`、PE-0039 の `pages/api/links/[id]/duplicate.ts`。
- [ ] **5. OAuthの境界で再認可し、単回処理と秘密管理を確かめる。** 開始・完了の権限、期限付き `state` の原子的な消費、暗号化保存、失敗と再試行の上限をテストする。根拠は PE-0036 の `app/api/integrations/slack/oauth/authorize/route.ts`、`app/api/integrations/slack/oauth/callback/route.ts`、`lib/integrations/slack/client.ts`。
- [ ] **6. DB・Trigger.dev・S3のどこで失敗しても状態を回復できるようにする。** 凍結、起動、保存、DB登録の区切りで失敗を注入する。ジョブの検出設定、重複排除、署名URL、ハッシュ照合、再試行時の掃除、監査ログのメモリ予算を公開条件に含める。根拠は PE-0037 の `trigger.config.ts`、`app/(ee)/api/teams/[teamId]/datarooms/[id]/freeze/route.ts`、`ee/features/dataroom-freeze/lib/trigger/dataroom-freeze-archive.ts`。
- [ ] **7. Stripeの状態変化とAPIの利用権限を突き合わせる。** 署名検証からイベント処理、制限JSON、API許可判定まで追い、再送・順序差・旧レコード・制限なしを検証する。スケジュールされた再開処理も現在の停止状態と期日を照合する。根拠は PE-0038 マージ時の `pages/api/stripe/webhook.ts`、`ee/stripe/webhooks/customer-subscription-updated.ts`、`ee/limits/server.ts` とHEADの `ee/features/billing/cancellation/api/automatic-unpause-route.ts`、`ee/features/billing/cancellation/lib/trigger/unpause-task.ts`。
- [ ] **8. AIの会話・インデックス・検索にファイル閲覧と同等の境界を適用する。** 検証済みの閲覧主体で会話を認可し、登録はチームと文書を照合する。検索時はACLと選択文書の積集合を強制し、許可対象が空ならモデルへ文書を渡さない。根拠は PE-0040 の `ee/features/ai/lib/permissions/validate-chat-access.ts`、`ee/features/ai/lib/chat/get-filtered-dataroom-document-ids.ts`、`ee/features/ai/lib/chat/send-message.ts`。

## 完了セルフチェック

- PE-0031〜PE-0040の10件は、PR番号・URL・Merge SHAをSQLiteに照合し、主な変更ファイルとDiff抜粋を各マージコミットの第一親との差分に照合した。
- Wave 1既出の #2096 と #2127 を除外した。全10件で `reviews_json` を確認した。
- 10件すべてに検証テスト方法を記載し、本番地雷チェックリスト8項目に根拠となるファイルパスを付した。
