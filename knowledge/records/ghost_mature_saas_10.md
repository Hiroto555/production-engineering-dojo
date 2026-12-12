# Ghostの本番運用から学ぶ10事例とSecurity Advisory全96件

Wave 3・Task 12 ｜ PE-0081〜PE-0090 ｜ 調査日 2026-12-12（JST）

**公開前にまず確かめたいのは、状態が変わった後の挙動だ。** 権限を失った人にキャッシュ済みの応答を返さないか。会員を削除した後に何が残るか。配信や入金処理を途中からやり直したとき、宛先と金額は合うか。以下では各問いを、実装と検証可能な合格条件に分けた。

## 1. Advisoryの分類と深刻度

指定JSONの**96件・異なるGHSA 96 ID**を数えた。最多は**認可18件（18.75%）**。一方、CriticalとHighを合わせると、XSS/テーマ注入が12件で最も多い。Critical 3件は、停止アカウントの復帰、共有キャッシュ経由のXSS、Content APIのSQL注入に各1件ある。

| 主カテゴリ | Critical | High | Medium | Low | 合計 |
|---|---:|---:|---:|---:|---:|
| 認可 | 1 | 3 | 14 | 0 | 18 |
| XSS/テーマ注入 | 1 | 11 | 3 | 0 | 15 |
| 認証 | 0 | 6 | 8 | 0 | 14 |
| SQLi/入力検証 | 1 | 4 | 8 | 1 | 14 |
| ファイル/パストラバーサル | 0 | 4 | 7 | 1 | 12 |
| その他 | 0 | 2 | 9 | 1 | 12 |
| SSRF | 0 | 0 | 10 | 1 | 11 |
| 合計 | 3 | 30 | 59 | 4 | 96 |

### Node.js / TypeScriptの成熟SaaSで繰り返す問題 上位4分類

| 順位 | 主カテゴリ | 繰り返した問題と、他製品で最初に試すこと |
|---|---|---|
| 1 | 認可 18件 | 本文は隠しても抜粋・統計・キャッシュ済み応答には情報が残る。公開範囲を狭めた後、同じ記事の全表現と権限別の統計応答を照合する（台帳12・15・37・39）。 |
| 2 | XSS/テーマ注入 15件 | 取込、埋め込み、プレビュー、テーマで扱うデータが実行可能になる。同じ素材の編集・公開・メール表示を別々に検証し、テンプレートが参照できるオブジェクトを絞る（3・19・20・29・71）。 |
| 同率3 | 認証 14件 | ログイン先の同一性、招待・認証コードの対応先、再設定後に残るセッションで本人確認が崩れる。発行と使用の間に利用者・メール・状態を変えて確かめる（2・4・35・47・51・79）。 |
| 同率3 | SQLi/入力検証 14件 | 絞り込みや並べ替え、ネストした更新項目まで含めると、返却列を隠すだけでは足りない。読取・検索・更新で個別の許可リストを試す（5・10・30・77・81・86・91）。明示的なSQL注入はこのうち2件。 |

この4分類で61/96件（63.5%）。対象はGhostの指定スナップショットで、公開日は2021-04-29〜2026-12-10（UTC）。製品の全運用年数にわたる発生率や、Node.js製品全体の順位には一般化できない。

### 分類の境界

- 1件1主カテゴリ。公式の `severity` はそのまま採用した。主カテゴリは本記録の判断で、`description` の原因と影響を読み、`summary` と `cwes` で補った。CWEの空配列は23件。重複する影響を加算しない。
- 本人・セッション・招待の結び付けは認証、既知の主体の権限・対象・状態による許可は認可。たとえば台帳36は停止解除の権限、34は既存会員の本人確認を優先した。クエリ演算や代入項目の検証に原因を絞れる場合は入力検証に置いた。43はCWE-943、67は開示の仕組みを本文で特定できず「その他」とした。
- 保存範囲、ファイル実体、配信MIMEの選択はファイル系（22・26・76など）。SVGの無害化、実行可能な表示・テンプレートはXSS系。33は翻訳ファイルの読込範囲、92は[依存元のパス逸脱](https://www.cve.org/CVERecord?id=CVE-2022-24785)を優先した。71は共有範囲を誤ったプレビュー出力によるXSSとして集計した。
- 外部取得先の制限はSSRF。題名が同じ69と74は、69の本文が先行修正の不完全さと別件であることを明記しており両方数えた。「その他」には資源枯渇、平文転送、応答差、CSRF、画像処理ライブラリ自体の実行問題などを含めた。全件の判断は末尾の台帳で追える。

## 2. 事例の読み方と一覧

- **上流**は各固定SHA時点の実装、テスト本文、PR・Advisoryで確認した内容。複数の変更を扱う場合は役割を分けた。Advisoryとコードの対応は修正バージョンの前後のタグと処理内容から照合した。表中の「—」は直接対応するGHSAをこの資料で確認していないことを示す。
- **重要度と公開前必須度**は同じ機能を持つ自製品への提案。重大はアクセス逸脱・不正計上・復元不能につながるもの、高は欠配・誤った完了報告・運用停止につながるもの。P0は該当機能の公開前に合格が必要。P1は安全な代替動作と監視を確認すれば最適化を後送できる。
- **今回の限定検証**はNode.js v24.20.0で引用元の関数や判定部分を切り出し、必要な依存をメモリ上の代替実装に置き換えたもの。**上流テスト**は存在と内容を確認した。上流スイートは未実行。**自製品向け検証条件**は今後の受入試験で、今回の実測値には含めない。

| ID | 事例 | 公開前 | 主な確認点 |
|---|---|---|---|
| [PE-0081](#pe-0081) | 下書き削除・公開停止・プレビューの失効範囲 | P0 | 公開範囲の縮小後も本文が共有されない |
| [PE-0082](#pe-0082) | 統計キャッシュの認可順序とVaryの整理 | P0 | キャッシュ命中時も認可を実行する |
| [PE-0083](#pe-0083) | 削除後の宛先保持と購読解除時の処理停止 | P0 | 残る履歴と停止するジョブを特定できる |
| [PE-0084](#pe-0084) | 個人情報CSVの部分出力と失敗通知 | P0 | 部分ファイルを成功扱いしない |
| [PE-0085](#pe-0085) | 大量メールのバッチ作成中断と再開 | P0 | 再実行後の宛先集合が一致する |
| [PE-0086](#pe-0086) | 遅延決済と重複する寄付通知の整合 | P0 | 支払済みの同一セッションで寄付1件 |
| [PE-0087](#pe-0087) | Stripe請求の到着順とWebhook再試行 | P1 | 応答200でも未反映を追跡できる |
| [PE-0088](#pe-0088) | 会員ビュー移行とロールバック時のデータ保全 | P0 | 旧版への再格納を確認してから削除する |
| [PE-0089](#pe-0089) | 別環境へのDB復元と契約ビューの実行権限 | P0 | 復元先でアプリ権限の契約照会が通る |
| [PE-0090](#pe-0090) | 停止中スタッフのパスワード再設定制御 | P0 | 停止後の再設定で有効状態に戻らない |

## 3. 重要10事例

<a id="pe-0081"></a>

### PE-0081　記事の公開状態に応じて失効範囲を変え、プレビューを隔離する

**領域タグ**　Caching / Publishing / Privacy ｜ **重要度**　重大 ｜ **公開前必須度**　P0

**出典**

- 記事・固定ページの削除 [PR #22523](https://github.com/TryGhost/Ghost/pull/22523) ・ [`40261a8a7c9d6fae34bab07ffa560ac98fa5f897`](https://github.com/TryGhost/Ghost/commit/40261a8a7c9d6fae34bab07ffa560ac98fa5f897)
  - [`ghost/core/core/server/api/endpoints/posts.js` L269-330](https://github.com/TryGhost/Ghost/blob/40261a8a7c9d6fae34bab07ffa560ac98fa5f897/ghost/core/core/server/api/endpoints/posts.js#L269-L330) ・ [`ghost/core/core/server/api/endpoints/pages.js` L230-273](https://github.com/TryGhost/Ghost/blob/40261a8a7c9d6fae34bab07ffa560ac98fa5f897/ghost/core/core/server/api/endpoints/pages.js#L230-L273)
- 関連するフロント側の共有制御 [PR #27774](https://github.com/TryGhost/Ghost/pull/27774) ・ [`84c4f3f099455f6f151ebfa2708ae69cfc9e0345`](https://github.com/TryGhost/Ghost/commit/84c4f3f099455f6f151ebfa2708ae69cfc9e0345)
  - [`ghost/core/core/frontend/web/middleware/frontend-caching.js` L46-78](https://github.com/TryGhost/Ghost/blob/84c4f3f099455f6f151ebfa2708ae69cfc9e0345/ghost/core/core/frontend/web/middleware/frontend-caching.js#L46-L78)
- GHSA　[GHSA-62q6-4hv4-vjrw](https://github.com/TryGhost/Ghost/security/advisories/GHSA-62q6-4hv4-vjrw)

**何が問題だったか（上流）**　下書きを消すだけでサイト全体のキャッシュが消えていた。一方、プレビューにはリクエスト固有の表示が含まれる。共有キャッシュがそれを別の閲覧者へ返し得ることがCriticalとして公表された。管理画面と公開サイトのドメインが同じ場合にスタッフアカウントまで影響し得る。GHSAに対応するのは後者の #27774（6.37.0）で、下書き削除の #22523 とは別の変更。

**確認した実コード（上流）**　下の順に、一括削除時の全件判定と、プレビューを先に除外する分岐。単件も削除前の状態を見る。[既存の更新イベント判定](https://github.com/TryGhost/Ghost/blob/40261a8a7c9d6fae34bab07ffa560ac98fa5f897/ghost/core/core/server/api/endpoints/posts.js#L29-L45)と[ヘッダー設定](https://github.com/TryGhost/Ghost/blob/40261a8a7c9d6fae34bab07ffa560ac98fa5f897/ghost/core/core/server/api/endpoints/posts.js#L222-L230)では、公開済み更新・非公開化は `/*`、下書き・予約の更新はプレビューURL本体と anonymous / free / paid の3種が対象。公開状態での[新規作成](https://github.com/TryGhost/Ghost/blob/40261a8a7c9d6fae34bab07ffa560ac98fa5f897/ghost/core/core/server/api/endpoints/posts.js#L176-L180)も全体を失効させる。

```js
// posts.js  L287–292
const allDraft = postsToDelete.length > 0 && postsToDelete.every((post) => {
    return post.get('status') === 'draft';
});
if (allDraft) {
    frame.setHeader('X-Cache-Invalidate', '');
}

// frontend-caching.js  L47–49
if (req.header?.(preview._PREVIEW_HEADER_NAME)) {
    return shared.middleware.cacheControl('noCache')(req, res, next);
}
```

**設計判断とトレードオフ**　下書きだけと確認できた場合に限り失効指示を空にする。混在・空集合では抑止しないため、余分な失効の削減には状態の事前読取が必要になる。会員キャッシュを有効化した場合、単一の有効購読または無料層には `X-Member-Cache-Tier` を返し、複数の有効購読は private とする。ヘッダー設定後のCDNの区分・削除完了、事前読取と削除の間の競合は未確認。下書き削除の負荷最適化単独ならP1、限定情報の分離はP0とした。

**検証テスト方法**

- **上流テスト**　あり。[記事の単件・一括削除](https://github.com/TryGhost/Ghost/blob/40261a8a7c9d6fae34bab07ffa560ac98fa5f897/ghost/core/test/e2e-webhooks/site.test.js#L127-L225)と[固定ページ](https://github.com/TryGhost/Ghost/blob/40261a8a7c9d6fae34bab07ffa560ac98fa5f897/ghost/core/test/e2e-webhooks/site.test.js#L227-L325)で、下書き時の `site.changed` 非送出と公開済み削除の `X-Cache-Invalidate: /*` を確認。前者は待ち時間を設けた観測。[フロントの単体テスト](https://github.com/TryGhost/Ghost/blob/84c4f3f099455f6f151ebfa2708ae69cfc9e0345/ghost/core/test/unit/frontend/web/middleware/frontend-caching.test.js#L35-L106)はプレビュー、非公開、会員区分を検査する。
- **今回の限定検証**　イベント4種と削除対象6パターン、フロント7条件の分岐を確認。URL生成、tier読取とヘッダー設定は代替実装で、HTTPキャッシュは介していない。
- **自製品向け検証条件**　共有キャッシュに同一記事の公開版を入れ、有料限定化・非公開化・削除の各操作後に匿名、無料、有料、失効会員で本文・抜粋を再取得する。失効完了後は旧本文の越権表示0件、プレビューから匿名版への混入0件とする。下書きのみで全体失効0回、混在削除で公開分の失効漏れ0件をCDN側でも確認する。

**普遍原則**　変更前後で誰の表示が変わるかを列挙する。個別表示を共有対象から外し、公開範囲が広いまま残る経路を先に塞ぐ。

<a id="pe-0082"></a>

### PE-0082　キャッシュを読む前に認可し、応答を変えないVaryだけを外す

**領域タグ**　Caching / Authorization / HTTP ｜ **重要度**　重大 ｜ **公開前必須度**　P0

**出典**

- APIの実行順 [PR #32707](https://github.com/TryGhost/Ghost/pull/32707) ・ [`7486a472def08e84f11d15988ab0e546667070b1`](https://github.com/TryGhost/Ghost/commit/7486a472def08e84f11d15988ab0e546667070b1)
  - [`packages/api-framework/src/pipeline.ts` L353-370](https://github.com/TryGhost/Ghost/blob/7486a472def08e84f11d15988ab0e546667070b1/packages/api-framework/src/pipeline.ts#L353-L370)
- 統計の権限定義 [PR #32706](https://github.com/TryGhost/Ghost/pull/32706) ・ [`7c14206d03e4ed3922377258795caf6041b08cc0`](https://github.com/TryGhost/Ghost/commit/7c14206d03e4ed3922377258795caf6041b08cc0)
  - [`ghost/core/server/api/endpoints/stats.js` L97-108](https://github.com/TryGhost/Ghost/blob/7c14206d03e4ed3922377258795caf6041b08cc0/ghost/core/server/api/endpoints/stats.js#L97-L108)
- 別変更のAPI応答ヘッダー [PR #34109](https://github.com/TryGhost/Ghost/pull/34109) ・ [`8ff9259c1a6231f94f4c2b513e53fb99d1d447fa`](https://github.com/TryGhost/Ghost/commit/8ff9259c1a6231f94f4c2b513e53fb99d1d447fa)
  - [`ghost/core/server/web/api/middleware/api-version-compatibility/index.ts` L4-14](https://github.com/TryGhost/Ghost/blob/8ff9259c1a6231f94f4c2b513e53fb99d1d447fa/ghost/core/server/web/api/middleware/api-version-compatibility/index.ts#L4-L14)
- GHSA　[GHSA-vh3j-4gg7-7vjw](https://github.com/TryGhost/Ghost/security/advisories/GHSA-vh3j-4gg7-7vjw)

**何が問題だったか（上流）**　売上統計の一部に会員の閲覧権限が要求されず、オプションの統計キャッシュが有効な場合には命中時に権限検査も抜けた。既定ではキャッシュは無効。6.76.0に入った #32706 と #32707 がこの2点に対応する。別途 #34109 は、すでに応答を変えない `Accept-Version` が `Vary` に残り、値ごとにキャッシュが分断される問題を扱う。

**確認した実コード（上流）**　統計の一例は `docName: 'members'` と `method: 'browse'` を要求する。パイプラインはキーを計算した後で入力検証・変換・認可を待ち、それから共有応答を読む。APIのバージョン用ミドルウェアは `Content-Version` を維持する。

```ts
// pipeline.ts  L363–372
await STAGES.validation.input(apiUtils, apiConfig, apiImpl, frame);
await STAGES.serialisation.input(apiUtils, apiConfig, apiImpl, frame);
await STAGES.permissions(apiUtils, apiConfig, apiImpl, frame);

if (apiImpl.cache) {
  const response = await apiImpl.cache.get(cacheKey, getResponse);
  if (response) {
    return response;
  }
}

// index.ts  L10–14
export const contentVersion: RequestHandler = (req, res, next) => {
  res.header('Content-Version', `v${ghostVersion.safe}`);

  next();
};
```

**設計判断とトレードオフ**　権限判定は命中時にもコストがかかる。ロールをキーに足すだけでは、権限変更後の同一利用者を再評価できない。他方、無関係なキーを外すには全応答が同一だという根拠が要る。#34109 による実環境のヒット率改善幅は未確認。GHSAは統計側のみに対応。

**検証テスト方法**

- **上流テスト**　あり。[Ownerの応答を他の3ロールに返さない検査](https://github.com/TryGhost/Ghost/blob/7486a472def08e84f11d15988ab0e546667070b1/packages/api-framework/test/pipeline.test.ts#L596-L639)と[認可完了待ち](https://github.com/TryGhost/Ghost/blob/7486a472def08e84f11d15988ab0e546667070b1/packages/api-framework/test/pipeline.test.ts#L667-L690)では拒否時にキャッシュを読まない。[APIテスト](https://github.com/TryGhost/Ghost/blob/7c14206d03e4ed3922377258795caf6041b08cc0/ghost/test/e2e-api/admin/stats.test.js#L406-L436)は収益関連6経路で403、許された集計で200。[通常のVary](https://github.com/TryGhost/Ghost/blob/8ff9259c1a6231f94f4c2b513e53fb99d1d447fa/ghost/test/legacy/api/content/posts.test.js#L162-L164)と[別形式のVary](https://github.com/TryGhost/Ghost/blob/8ff9259c1a6231f94f4c2b513e53fb99d1d447fa/ghost/test/legacy/api/content/posts.test.js#L310-L312)に `Accept-Encoding` 等が残る。57ファイル・1,119テスト通過は #34109 のPR本文にある著者報告。
- **今回の限定検証**　判定部分のキャッシュと権限処理を代替し、同じキーで初回取得、再取得、権限喪失後の拒否を順に実行。元データの照会は計1回、拒否時のキャッシュ読取は0回。Gitで両方の統計修正が6.75.0に含まれず6.76.0に含まれることも確認した。
- **自製品向け検証条件**　Ownerで温めた同一キーを権限のない利用者と降格直後の同一利用者で読む。いずれも403、拒否した要求からの `cache.get` 呼出し0回とする。別途、同一権限・同一エンコーディングで無関係なバージョン値だけを変えても応答は同一で、キャッシュの派生数が増えないことを確かめる。

**普遍原則**　共有応答を読める人の判定を毎回行う。HTTPの表現差と、アプリケーションの閲覧権限を別々にテストする。

<a id="pe-0083"></a>

### PE-0083　会員削除後に残る配信履歴と、購読解除後に止める処理を分ける

**領域タグ**　Privacy / Retention / Email ｜ **重要度**　重大 ｜ **公開前必須度**　P0

**出典**

- 会員削除後の宛先照合 [PR #30980](https://github.com/TryGhost/Ghost/pull/30980) ・ [`4a43a30903f0ea36db034f12a24d0cd6a2866df9`](https://github.com/TryGhost/Ghost/commit/4a43a30903f0ea36db034f12a24d0cd6a2866df9)
  - [`ghost/core/core/server/services/members/service.js` L100-123](https://github.com/TryGhost/Ghost/blob/4a43a30903f0ea36db034f12a24d0cd6a2866df9/ghost/core/core/server/services/members/service.js#L100-L123) ・ [`ghost/core/core/server/services/verification-trigger.js` L186-228](https://github.com/TryGhost/Ghost/blob/4a43a30903f0ea36db034f12a24d0cd6a2866df9/ghost/core/core/server/services/verification-trigger.js#L186-L228)
- 自動メールの購読解除 [PR #29959](https://github.com/TryGhost/Ghost/pull/29959) ・ [`81cb22e49ee60f511f1098dea0ed0e4205f9b90e`](https://github.com/TryGhost/Ghost/commit/81cb22e49ee60f511f1098dea0ed0e4205f9b90e)
  - [`ghost/core/core/server/services/automations/poll.ts` L145-183](https://github.com/TryGhost/Ghost/blob/81cb22e49ee60f511f1098dea0ed0e4205f9b90e/ghost/core/core/server/services/automations/poll.ts#L145-L183)
- GHSA　—

**何が問題だったか（上流）**　会員削除とともに作成イベントも消えるため、新規会員数だけでは、登録・送信・削除を繰り返すサイトの送信実態が分からなかった。ニュースレターの受信記録には旧アドレスが残る。別の自動配信では、購読解除後に送信を省いても後続ステップの処理が続いていた。

**確認した実コード（上流）**　#30980 は直近30日のメールの `email_count` 合計を先に確認し、必要時のみ現会員に一致しないアドレスを重複排除して最大「閾値＋1」件まで数える。削除とアドレス変更がともに対象。#29959 は会員不在・明示的な受信停止などでステップを終了する。[設定未指定時](https://github.com/TryGhost/Ghost/blob/81cb22e49ee60f511f1098dea0ed0e4205f9b90e/ghost/core/core/server/services/automations/poll.ts#L62-L71)だけ他のニュースレターの購読有無を使う。

```ts
// service.js  L113–120
const rows = await db
  .knex('email_recipients as er')
  .distinct('er.member_email')
  .join('emails as e', 'e.id', 'er.email_id')
  .leftJoin('members as m', 'm.email', 'er.member_email')
  .where('e.created_at', '>', since)
  .whereNull('m.id')
  .limit(limit);

// verification-trigger.js  L219–228
const removedRecipients = await this._countRemovedEmailRecipients(since, threshold + 1);
if (removedRecipients > threshold) {
  await this._startVerificationProcess({
    amount: removedRecipients,
    threshold,
    method: 'removed_recipients',
    throwOnTrigger: false,
    source: 'removed_recipients',
  });
}

// poll.ts  L179–182
if (!hasUpdatesAndAnnouncementsEnabled(member)) {
    await automationsApi.markStepTerminal(step, 'member unsubscribed');
    return null;
}
```

**設計判断とトレードオフ**　検証済みサイト・検証要求済み・閾値未設定では詳細照合を省く。観測しているのは現在の会員に対応しない宛先数で、削除人数や配信成功数とは一致しない。30日は照合の対象期間。履歴が30日で消えるか、バックアップ・外部配信先からも消えるかは未確認。自動配信の停止と保存済みデータの消去には別の完了条件が要る。

**検証テスト方法**

- **上流テスト**　あり。[管理APIのE2E](https://github.com/TryGhost/Ghost/blob/4a43a30903f0ea36db034f12a24d0cd6a2866df9/ghost/core/test/e2e-api/admin/members.test.js#L4295-L4385)は閾値2で2人削除時は要求なし、3人目のアドレス変更後は配信時403と `EMAIL_VERIFICATION_NEEDED`。[閾値の単体テスト](https://github.com/TryGhost/Ghost/blob/4a43a30903f0ea36db034f12a24d0cd6a2866df9/ghost/core/test/unit/server/services/verification-trigger.test.js#L575-L654)と、[不在・解除後に送信せず後続も積まないテスト](https://github.com/TryGhost/Ghost/blob/81cb22e49ee60f511f1098dea0ed0e4205f9b90e/ghost/core/test/unit/server/services/automations/poll.test.ts#L246-L280)がある。
- **今回の限定検証**　受信可否の判定4条件、配信履歴の件数を代替した閾値判定4条件を確認。閾値2で2件なら要求なし、3件以上なら検証を要求した。削除処理・配信ジョブ・外部保管先への反映は未実行。
- **自製品向け検証条件**　テスト会員を配信予約してから、削除、アドレス変更、購読解除を別々に行う。イベント、宛先表、待機中ジョブ、外部配信先、バックアップごとに、残る項目・目的・期限・消去担当を記録する。解除確定後の対象配信と次ジョブは0件、再取込・復元後の意図しない再購読も0件とする。期限後は保持が認められた最小項目以外の平文を照合できないことまで確認する。

**普遍原則**　削除は保存先ごと、購読解除は送信目的ごとに完了を判定する。集計の対象期間とデータの保存期限を個別に定める。

<a id="pe-0084"></a>

### PE-0084　会員CSVの途中失敗を利用者まで伝える

**領域タグ**　Privacy / Export / Node.js Streams ｜ **重要度**　高 ｜ **公開前必須度**　P0

**出典**

- 会員エクスポート [PR #29607](https://github.com/TryGhost/Ghost/pull/29607) ・ [`1a065a5cf8a3981ff4a840928fb1a8a469660372`](https://github.com/TryGhost/Ghost/commit/1a065a5cf8a3981ff4a840928fb1a8a469660372)
  - [`ghost/core/core/server/services/members/import-export/export/exporter.ts` L150-178](https://github.com/TryGhost/Ghost/blob/1a065a5cf8a3981ff4a840928fb1a8a469660372/ghost/core/core/server/services/members/import-export/export/exporter.ts#L150-L178)
- GHSA　—

**何が問題だったか（上流）**　従来の[親コミットの実装](https://github.com/TryGhost/Ghost/blob/58745e9b3f59016319defe7c4315425ef7f26916/ghost/core/core/server/services/members/import-export/export/exporter.ts#L165-L171)はDBの読取ストリームを2つの `.pipe()` で接続していた。読取元の例外が返却側に届かず、処理が待ち続けるか未処理エラーになり得た。対象は管理用の会員CSVで、[氏名・メール・メモ・Stripe顧客ID等](https://github.com/TryGhost/Ghost/blob/1a065a5cf8a3981ff4a840928fb1a8a469660372/ghost/core/core/server/services/members/import-export/export/exporter.ts#L115-L124)を扱う。本人向け開示手続全体の実装までは確認していない。

**確認した実コード（上流）**　対象を絞る場合は候補IDを解決して `whereIn` を適用する。DB読取、バッチ化、行変換を `pipeline` につなぎ、失敗をログに残し、末尾の `processingTransform` を呼出元へ返す。[列定義](https://github.com/TryGhost/Ghost/blob/1a065a5cf8a3981ff4a840928fb1a8a469660372/ghost/core/core/server/services/members/import-export/export/exporter.ts#L180-L183)は開始時に一度読み、途中で列数が変わるのを防ぐ。

```ts
// exporter.ts  L169–177
pipeline(membersQuery.stream(), batchingTransform, processingTransform, (err) => {
    if (err) {
        logging.error({event: {name: 'members-export.stream.error'}, err}, 'Members export stream failed');
    } else {
        logging.info('[MembersExporter] Total time taken for member export: ' + (Date.now() - start) / 1000 + 's');
    }
});

return processingTransform;
```

**設計判断とトレードオフ**　ストリーム全体に失敗を伝えられる一方、すでに渡したバイトは取り戻せない。列の固定は全行の同一時点性まで保証しない。ダウンロード中断後のファイル削除、HTTPでの完了判定、権限再確認、対象IDの大量展開時のメモリ上限は未確認。

**検証テスト方法**

- **上流テスト**　関連テストあり。[購読・顧客ID](https://github.com/TryGhost/Ghost/blob/1a065a5cf8a3981ff4a840928fb1a8a469660372/ghost/core/test/e2e-api/admin/members-exporter.test.js#L262-L326)と[異なる関連データの混在](https://github.com/TryGhost/Ghost/blob/1a065a5cf8a3981ff4a840928fb1a8a469660372/ghost/core/test/e2e-api/admin/members-exporter.test.js#L330-L379)を検査する既存E2Eがある。当該コミットの変更は実装1ファイルのみ。DB読取途中の例外を注入する上流回帰テストは確認した範囲では見つからない。
- **今回の限定検証**　DBの代わりに合成Readable、2段の変換にPassThroughを使い、実装の `pipeline` 部分を実行。正常時に2断片を受領し、1断片生成後に例外を投げた場合は末尾で同じ例外とエラーログのイベント名を確認した。
- **自製品向け検証条件**　A社の担当者がA社の選択行だけを出す正常系と、0行、途中のDB切断、途中の権限喪失を用意する。正常系は行ID集合・許可列が一致し、B社の行は0件。異常系では完了通知・完成品URLを発行せず、一時ファイルとログへの個人情報残存を検査する。直接配信方式なら受信側が不完全と検知できることを合格条件にする。

**普遍原則**　個人情報の出力は対象範囲と完了判定を一組で検証する。途中まで読めるファイルを成功と扱わない。

<a id="pe-0085"></a>

### PE-0085　ニュースレターのバッチ作成を区分別の最小IDから再開する

**領域タグ**　Bulk Email / Retry / Idempotency ｜ **重要度**　高 ｜ **公開前必須度**　P0

**出典**

- バッチ作成と再開 [PR #30230](https://github.com/TryGhost/Ghost/pull/30230) ・ [`e24e6c0b92c9a572a013bf9df973c5ad03a7926a`](https://github.com/TryGhost/Ghost/commit/e24e6c0b92c9a572a013bf9df973c5ad03a7926a)
  - [`ghost/core/core/server/services/email-service/batch-sending-service.js` L377-380](https://github.com/TryGhost/Ghost/blob/e24e6c0b92c9a572a013bf9df973c5ad03a7926a/ghost/core/core/server/services/email-service/batch-sending-service.js#L377-L380)
- GHSA　—

**何が問題だったか（上流）**　受信者のバッチを作っている途中にコンテナが再起動すると、既存バッチが1つでもあれば作成済みと扱った。残りの宛先が一度もバッチ化されないまま、見積件数を持ったメールが提出済みになり得た。

**確認した実コード（上流）**　常に `createBatches` を呼ぶ。[宛先とバッチの結合](https://github.com/TryGhost/Ghost/blob/e24e6c0b92c9a572a013bf9df973c5ad03a7926a/ghost/core/core/server/services/email-service/batch-sending-service.js#L573-L591)で配信ID・区分ごとに件数と最小会員IDを取得。[既存件数を引き継ぎ](https://github.com/TryGhost/Ghost/blob/e24e6c0b92c9a572a013bf9df973c5ad03a7926a/ghost/core/core/server/services/email-service/batch-sending-service.js#L428-L441)、[ID降順で境界未満](https://github.com/TryGhost/Ghost/blob/e24e6c0b92c9a572a013bf9df973c5ad03a7926a/ghost/core/core/server/services/email-service/batch-sending-service.js#L455-L485)の続きだけを作る。[バッチと宛先の保存](https://github.com/TryGhost/Ghost/blob/e24e6c0b92c9a572a013bf9df973c5ad03a7926a/ghost/core/core/server/services/email-service/batch-sending-service.js#L634-L686)は同じトランザクションを使用し、[実数と配信ドメイン別件数](https://github.com/TryGhost/Ghost/blob/e24e6c0b92c9a572a013bf9df973c5ad03a7926a/ghost/core/core/server/services/email-service/batch-sending-service.js#L534-L562)を補正する。

```js
// batch-sending-service.js  L379–380
const batches = await this.createBatches({ email, newsletter, post, existingBatches });
await this.sendBatches({ email, batches, post, newsletter });

// batch-sending-service.js  L459–460
const segmentCoverage = coverage.get(segment ?? null);
let lastId = segmentCoverage ? segmentCoverage.minMemberId : email.id;

// batch-sending-service.js  L477
const filter = segmentFilter + `+id:<'${lastId}'`;
```

**設計判断とトレードオフ**　最小IDが再開位置になるのは、降順で連続した範囲が保存されているとき。途中に穴がある場合や対象条件が変わった場合には、最小IDだけで完全性を証明できない。終了要求時にはバッチ境界で止める。複数ワーカーの同時作成、送信業者が受理した直後の応答消失、メールの実到達が一度だけになるかは未確認。

**検証テスト方法**

- **上流テスト**　あり。[20人のうち上位10人作成済み、全件作成済み、初回](https://github.com/TryGhost/Ghost/blob/e24e6c0b92c9a572a013bf9df973c5ad03a7926a/ghost/core/test/unit/server/services/email-service/batch-sending-service.test.js#L821-L897)、[作成中の停止](https://github.com/TryGhost/Ghost/blob/e24e6c0b92c9a572a013bf9df973c5ad03a7926a/ghost/core/test/unit/server/services/email-service/batch-sending-service.test.js#L897-L960)、[停止理由に応じた submitting の維持](https://github.com/TryGhost/Ghost/blob/e24e6c0b92c9a572a013bf9df973c5ad03a7926a/ghost/core/test/unit/server/services/email-service/batch-sending-service.test.js#L2564-L2600)がある。
- **今回の限定検証**　`createBatches` 本体に2区分11人＋9人、バッチ上限4、主ドメイン枠6を与え、DB検索と書込みを代替した。停止指定7通りのうち6通りで中断、1通りは作成完了。全7通りで再開と再実行の計14回、区分ごとのID列が一致し、合計20人・主ドメイン6人を維持した。
- **自製品向け検証条件**　固定した候補集合で各コミット直前・直後にワーカーを終了する。再開後は対象と永続化した宛先の差集合が双方向とも空、同じ配信・区分内の重複0件とする。途中の解除、区分変更、同時ワーカー、送信業者の受理後タイムアウトを別試験にし、件数だけで欠配を判定しない。

**普遍原則**　再開位置は完了済みの範囲から求める。宛先の作成、送信要求、実際の配達にはそれぞれ別の証拠が要る。

<a id="pe-0086"></a>

### PE-0086　Stripeの寄付を入金後に一度だけ記録する

**領域タグ**　Stripe / Webhook / Idempotency ｜ **重要度**　重大 ｜ **公開前必須度**　P0

**出典**

- 決済イベントの解釈と寄付処理 [PR #30118](https://github.com/TryGhost/Ghost/pull/30118) ・ [`960bb060f8017aae053ee499c1b666ffb16e5975`](https://github.com/TryGhost/Ghost/commit/960bb060f8017aae053ee499c1b666ffb16e5975)
  - [`ghost/core/server/services/stripe/webhook/webhook-event.ts` L450-496](https://github.com/TryGhost/Ghost/blob/960bb060f8017aae053ee499c1b666ffb16e5975/ghost/core/server/services/stripe/webhook/webhook-event.ts#L450-L496) ・ [`ghost/core/server/services/stripe/services/webhook/donation-checkout.ts` L36-98](https://github.com/TryGhost/Ghost/blob/960bb060f8017aae053ee499c1b666ffb16e5975/ghost/core/server/services/stripe/services/webhook/donation-checkout.ts#L36-L98)
- 既存テーブルへの列追加 [PR #30118](https://github.com/TryGhost/Ghost/pull/30118) ・ [`960bb060f8017aae053ee499c1b666ffb16e5975`](https://github.com/TryGhost/Ghost/commit/960bb060f8017aae053ee499c1b666ffb16e5975)
  - [`ghost/core/server/data/migrations/versions/6.82/2026-12-07-07-50-04-add-stripe-checkout-session-id-to-donation-payment-events.ts` L1-8](https://github.com/TryGhost/Ghost/blob/960bb060f8017aae053ee499c1b666ffb16e5975/ghost/core/server/data/migrations/versions/6.82/2026-12-07-07-50-04-add-stripe-checkout-session-id-to-donation-payment-events.ts#L1-L8)
- GHSA　—

**何が問題だったか（上流）**　決済方法によってはCheckoutが完了しても未入金のままになる。従来はその時点で寄付とスタッフ通知を作り、後から届く入金成功を扱わなかった。さらに同じ通知の再送でも寄付行とメールが増えた。

**確認した実コード（上流）**　`payment` モードの寄付・ギフトは [支払状態が paid](https://github.com/TryGhost/Ghost/blob/960bb060f8017aae053ee499c1b666ffb16e5975/ghost/core/server/services/stripe/webhook/webhook-event.ts#L254-L268) のときだけ処理する。完了イベントと遅延入金成功を同じ判定に通す。寄付を保存する前の既存確認に加え、`stripe_checkout_session_id` に一意制約を追加。並行処理ではこの列の一意違反だけを処理済みにする。

```ts
// webhook-event.ts  L490–492
if (!paid) {
  return ignored(gift ? 'gift_not_paid' : 'donation_not_paid');
}

// donation-checkout.ts  L42–44
if (await deps.donationRepository.existsByCheckoutSessionId(sessionId)) {
  return { result: 'handled' };
}

// donation-checkout.ts  L78–81
if (uniqueViolationColumn(err, DONATIONS_TABLE) === SESSION_COLUMN) {
  return { result: 'handled' };
}
throw err;
```

**設計判断とトレードオフ**　再送時の事前確認で無駄な処理を減らし、同時実行はDBで裁定する。既存行には対応IDがなく、新列はNULL可で過去分は埋めない。入金記録後の通知失敗はログに残して処理済みとするため、メールの再送保証はない。移行前の寄付への遅い再通知、実DBのインデックス作成中の停止時間は未確認。

**検証テスト方法**

- **上流テスト**　あり。[WebhookのE2E](https://github.com/TryGhost/Ghost/blob/960bb060f8017aae053ee499c1b666ffb16e5975/ghost/test/e2e-api/members/stripe-webhook-outcomes.test.ts#L1791-L1902)は同一セッション再送、遅延入金、後着の未払い完了、支払失敗、同額別寄付を区別して件数を確認する。[単体テスト](https://github.com/TryGhost/Ghost/blob/960bb060f8017aae053ee499c1b666ffb16e5975/ghost/test/unit/server/services/stripe/services/webhooks/donation-checkout.test.ts#L34-L133)は通知失敗、同じセッションの競合、別の一意制約エラーを分ける。
- **今回の限定検証**　`recordDonation` をメモリ上の一意制約・メール代替で実行。同じセッションで2回の保存試行から通知1回、再送で追加なし。別セッションは別件になり、別列の競合は例外、通知失敗はログ1回で再送時の二重記録なし。決済網・実DBの競合試験は未実行。
- **自製品向け検証条件**　テスト用の決済イベントを未払い→成功→未払いの順と逆順で送り、別イベントIDでも同じセッションなら寄付行1件、別セッションの同額2件なら2件を要求する。失敗のみでは0件。保存後に通知先を停止し、再計上なしで通知だけを回復できるかを別に照合する。旧行と遅延再送の突合も移行手順に含める。

**普遍原則**　入金の確定条件、業務上の一意キー、付随通知の再送条件を独立して定義する。

<a id="pe-0087"></a>

### PE-0087　同じ「会員なし」でも初回請求と更新請求で再試行を分ける

**領域タグ**　Stripe / Billing / Webhook / Observability ｜ **重要度**　高 ｜ **公開前必須度**　P1

**出典**

- 請求の解釈と業務判断 [PR #33422](https://github.com/TryGhost/Ghost/pull/33422) ・ [`0920a5a2390b683a5f48974bc84cf02f7b16bb30`](https://github.com/TryGhost/Ghost/commit/0920a5a2390b683a5f48974bc84cf02f7b16bb30)
  - [`ghost/core/server/services/stripe/webhook/webhook-event.ts` L170-184](https://github.com/TryGhost/Ghost/blob/0920a5a2390b683a5f48974bc84cf02f7b16bb30/ghost/core/server/services/stripe/webhook/webhook-event.ts#L170-L184) ・ [`ghost/core/server/services/stripe/services/webhook/invoice.ts` L25-64](https://github.com/TryGhost/Ghost/blob/0920a5a2390b683a5f48974bc84cf02f7b16bb30/ghost/core/server/services/stripe/services/webhook/invoice.ts#L25-L64)
- HTTP応答と拒否の記録 [PR #33422](https://github.com/TryGhost/Ghost/pull/33422) ・ [`0920a5a2390b683a5f48974bc84cf02f7b16bb30`](https://github.com/TryGhost/Ghost/commit/0920a5a2390b683a5f48974bc84cf02f7b16bb30)
  - [`ghost/core/server/services/stripe/webhook-controller.ts` L74-109](https://github.com/TryGhost/Ghost/blob/0920a5a2390b683a5f48974bc84cf02f7b16bb30/ghost/core/server/services/stripe/webhook-controller.ts#L74-L109)
- GHSA　—

**何が問題だったか（上流）**　既知の業務上の拒否を例外として返し、一度受け取った内容では解消しない拒否まで再配送されていた。逆に、初回請求が先に届くと、会員を作るCheckoutがまだ反映されていない可能性がある。[Stripeのイベント順序の説明](https://docs.stripe.com/webhooks#event-ordering)も到着順を保証していない。

**確認した実コード（上流）**　自サイトの商品に対応する契約で会員が見つからないとき、`billing_reason` が `subscription_cycle` の場合だけ更新と判定。更新以外は `retry: true` で404、更新は `refused` のまま200を返す。会員あり・金額0では入金記録を作らない。[応答処理](https://github.com/TryGhost/Ghost/blob/0920a5a2390b683a5f48974bc84cf02f7b16bb30/ghost/core/server/services/stripe/webhook-controller.ts#L185-L202)では予期しない例外を別に扱う。

```ts
// invoice.ts  L59–64
return {
  result: 'refused',
  reason: 'no_member_for_customer',
  owner: 'site',
  retry: !renewal,
};

// webhook-controller.ts  L88–90
function statusOf(outcome: WebhookOutcome): number {
  return outcome.result === 'refused' && outcome.retry ? RETRY_STATUS[outcome.reason] : 200;
}
```

**設計判断とトレードオフ**　繰り返しても変わらない拒否の再送を減らせるが、200だけを監視すると未反映が隠れる。実装は `stripe.webhook.refused` に理由、再試行可否、取得できたイベントID等を残す。更新の会員不在が後から回復しないという前提は製品依存。自動照合ジョブや請求記録自体の重複排除までは未確認。 二重計上防止と未反映の照合をP0で確保済みなら、再試行を減らす最適化はP1とする。

**検証テスト方法**

- **上流テスト**　あり。[Webhook E2E](https://github.com/TryGhost/Ghost/blob/0920a5a2390b683a5f48974bc84cf02f7b16bb30/ghost/test/e2e-api/members/stripe-webhook-outcomes.test.ts#L2308-L2335)は初回請求を2度試して404、更新は200、いずれも同じ拒否理由で再試行フラグが異なる。[0額請求](https://github.com/TryGhost/Ghost/blob/0920a5a2390b683a5f48974bc84cf02f7b16bb30/ghost/test/e2e-api/members/stripe-webhook-outcomes.test.ts#L2254-L2271)も検査する。
- **今回の限定検証**　`recordInvoicePayment` と `statusOf` をつなぎ、会員・商品・契約・記録先を代替した。会員不在の非更新は404、会員不在の更新は拒否かつ200、会員ありの有額・0額はともに200。入金記録が増えたのは有額の1回のみ。
- **自製品向け検証条件**　初回請求を先に送り、会員作成後の再送で入金記録が1件になることを確認する。更新の紐付け欠落では応答200でも未反映件数が1件増え、運用担当がイベントIDから照合できること。DB停止時の異常応答も別に数え、署名不正時は書込み0件を要求する。

**普遍原則**　次の配送までに変わり得る状態を明示する。配送確認のHTTPステータスと、売上が反映されたかを別に記録する。

<a id="pe-0088"></a>

### PE-0088　保存ビューを新テーブルへ移し、旧形式に収まらなければ巻き戻しを止める

**領域タグ**　DB Migration / Rollback / Compatibility ｜ **重要度**　重大 ｜ **公開前必須度**　P0

**出典**

- 6.79のトランザクション移行 [PR #33240](https://github.com/TryGhost/Ghost/pull/33240) ・ [`c43929815882cc87dfdbeda09f0e523af422c4eb`](https://github.com/TryGhost/Ghost/commit/c43929815882cc87dfdbeda09f0e523af422c4eb)
  - [`ghost/core/server/data/migrations/versions/6.79/2026-11-23-18-10-40-move-saved-member-views-to-segments.ts` L178-274](https://github.com/TryGhost/Ghost/blob/c43929815882cc87dfdbeda09f0e523af422c4eb/ghost/core/server/data/migrations/versions/6.79/2026-11-23-18-10-40-move-saved-member-views-to-segments.ts#L178-L274)
- GHSA　—

**何が問題だったか（上流）**　会員の保存ビューは投稿用と同じ `shared_views` 設定のJSONに入り、独立したIDがなかった。新しい `segments` 表では名前が一意になる。逆方向では新しいデータが旧列に入りきらず、旧版が新しい操作履歴を解釈できない場合もある。

**確認した実コード（上流）**　会員用の有効な項目に新IDと元順序を付ける。名前は先に全件を元の名前で試し、DB照合上の重複は後から連番で再試行する。投稿用や移せなかった項目を設定に残す。逆移行は[履歴を旧形式に変換](https://github.com/TryGhost/Ghost/blob/c43929815882cc87dfdbeda09f0e523af422c4eb/ghost/core/server/data/migrations/versions/6.79/2026-11-23-18-10-40-move-saved-member-views-to-segments.ts#L123-L146)し、設定の読取可否と[65,535バイトの上限](https://github.com/TryGhost/Ghost/blob/c43929815882cc87dfdbeda09f0e523af422c4eb/ghost/core/server/data/migrations/versions/6.79/2026-11-23-18-10-40-move-saved-member-views-to-segments.ts#L31-L35)を確認してから保存・行削除する。

```ts
// 2026-11-23-18-10-40-move-saved-member-views-to-segments.ts  L263–271
const value = JSON.stringify([...entries, ...views]);
if (Buffer.byteLength(value) > VALUE_BYTES) {
  throw new errors.InternalServerError({
    message:
      'The saved views setting cannot hold every segment, so segments cannot be moved back to it',
  });
}
await storeValue(knex, value);
await knex(TABLE).del();
```

**設計判断とトレードオフ**　有効な設定に戻すときも、新IDや履歴の粒度は失われる。設定の識別情報がない分岐には履歴の削除と警告がある。後段の失敗時にはトランザクションの巻き戻しが重要。PRレビューでは保存結果の確認が論点となったが、[更新関数](https://github.com/TryGhost/Ghost/blob/c43929815882cc87dfdbeda09f0e523af422c4eb/ghost/core/server/data/migrations/versions/6.79/2026-11-23-18-10-40-move-saved-member-views-to-segments.ts#L103-L104)と `down` の呼出元に更新件数や保存内容の再読照合はない。競合時の実際の損失は未確認。PRは移行と格納先変更を同時に適用する前提で、旧新の同時書込みや無停止切替の保証は未確認。

**検証テスト方法**

- **上流テスト**　あり。[統合テスト](https://github.com/TryGhost/Ghost/blob/c43929815882cc87dfdbeda09f0e523af422c4eb/ghost/test/integration/migrations/move-saved-member-views.test.ts#L60-L208)は順序、非対象項目、名前衝突、再実行、逆移行、履歴変換を検査。[単体テスト](https://github.com/TryGhost/Ghost/blob/c43929815882cc87dfdbeda09f0e523af422c4eb/ghost/test/unit/server/data/migrations/move-saved-member-views.test.ts#L116-L144)は読めない設定と長過ぎるデータで逆移行を拒否し、新テーブルの行が残ることを確認する。
- **今回の限定検証**　逆移行の直列化・容量判定・保存と削除の呼出し部分を切り出し、日本語を含む合成JSONで65,535バイトなら保存→削除、65,536バイトなら例外で両呼出し0回を確認。履歴変換と実トランザクションは代替試験の対象外。
- **自製品向け検証条件**　新表追加→互換読取と変更の同期→差分照合→読取切替→旧版停止の順で、各段階に旧版・新版の読み書きを重ねる。旧IDを持つブラウザ、同名・濁点・アクセント、空設定、容量境界、更新0行を含める。逆移行では旧版で再読した集合・順序・履歴が期待どおりになるまで新表を消さない。回復不能なら書込みを保護し切替を中止する。

**普遍原則**　戻し先の容量、識別子、履歴の解釈までがロールバックの条件になる。消す前に旧版で読めることを確かめる。

<a id="pe-0089"></a>

### PE-0089　MySQLの復元先で契約ビューを読み続けられるようにする

**領域タグ**　DB Migration / Disaster Recovery / Stripe ｜ **重要度**　高 ｜ **公開前必須度**　P0

**出典**

- ビュー生成と既存環境の修復 [PR #28989](https://github.com/TryGhost/Ghost/pull/28989) ・ [`4b8d8cf648397a087f60875250fea08a54b02cf9`](https://github.com/TryGhost/Ghost/commit/4b8d8cf648397a087f60875250fea08a54b02cf9)
  - [`ghost/core/core/server/data/schema/commands.js` L543-552](https://github.com/TryGhost/Ghost/blob/4b8d8cf648397a087f60875250fea08a54b02cf9/ghost/core/core/server/data/schema/commands.js#L543-L552) ・ [`ghost/core/core/server/data/migrations/versions/6.50/2026-06-30-09-00-00-set-members-resolved-subscription-view-security-invoker.js` L6-25](https://github.com/TryGhost/Ghost/blob/4b8d8cf648397a087f60875250fea08a54b02cf9/ghost/core/core/server/data/migrations/versions/6.50/2026-06-30-09-00-00-set-members-resolved-subscription-view-security-invoker.js#L6-L25)
- GHSA　—

**何が問題だったか（上流）**　6.45で導入された `members_resolved_subscription` がMySQLの既定の `SQL SECURITY DEFINER` に依存した。別ユーザーの環境へ復元すると、元の定義者が存在せず照会時に失敗する。PR本文はStripeの購読Webhook経路への影響を説明している。PRの最終コミットは別の変更を含むため、ここでは修復を入れた直前のコミットを固定した。

**確認した実コード（上流）**　MySQLでは呼出しユーザーの権限で評価する `INVOKER` を明示し、他のDBでは既存のビルダーを使う。6.50の `up` は同名のビューを置き換える。`down` は既定のセキュリティ設定に戻す。先にDROPする区間を設けない構成で、移行自体は `createNonTransactionalMigration` を使う。

```js
// commands.js  L543–552
async function createViewOrReplace(name, viewSql, transaction = db.knex) {
    if (DatabaseInfo.isMySQL(transaction)) {
        await transaction.raw(`CREATE OR REPLACE SQL SECURITY INVOKER VIEW \`${name}\` AS ${viewSql}`);
        return;
    }

    await transaction.schema.createViewOrReplace(name, function (view) {
        view.as(transaction.raw(viewSql));
    });
}

// 2026-06-30-09-00-00-set-members-resolved-subscription-view-security-invoker.js  L18
await commands.createViewOrReplace('members_resolved_subscription', views.members_resolved_subscription, knex);
```

**設計判断とトレードオフ**　実行可否が旧環境のアカウントに依存しにくくなる一方、実行ユーザーには参照先の適切な権限が要る。巻き戻すと定義者への依存が再発し得る。`INVOKER` だけでダンプから定義者表記が必ず消えるとは判断しない。DDL待機時間、無停止性、実際の別環境復元は未確認。

**検証テスト方法**

- **上流テスト**　あり。[MySQL限定の統合テスト](https://github.com/TryGhost/Ghost/blob/4b8d8cf648397a087f60875250fea08a54b02cf9/ghost/core/test/integration/migrations/view-security.test.js#L26-L69)は新規構築、旧設定を再現して6.50の実移行を通すケース、定義者不在で失敗する別ビューの修復を分ける。新規構築だけでは修復経路を検証できないというPRレビューの論点が、固定版のテストで扱われている。
- **今回の限定検証**　`createViewOrReplace` に代替接続を渡し、MySQL側で期待するSQLを生成し、他方でビルダー経由になる2分岐を確認した。SQLの発行先は代替で、MySQL上の権限確認はしていない。
- **自製品向け検証条件**　元の定義者がいない隔離DBへ旧版のダンプを復元する。最小権限のアプリユーザーで修復前後の契約照会、既知の課金イベントの反映、再実行、逆移行を試す。置換中は連続読取でエラー件数、最大待機時間、Webhook滞留を測り、読取失敗0件かつ事前の遅延予算内で切替可とする。

**普遍原則**　復元の完了は業務ユーザーの権限で判定する。新規構築と、既存の壊れた定義を直す経路を別々に通す。

<a id="pe-0090"></a>

### PE-0090　パスワード再設定で停止中のスタッフを復帰させない

**領域タグ**　Security / Authorization / Account Lifecycle ｜ **重要度**　重大 ｜ **公開前必須度**　P0

**出典**

- スタッフ状態と再設定処理 [PR #30403](https://github.com/TryGhost/Ghost/pull/30403) ・ [`de06ef5dc73f0c1559406e99b142e94c5924762c`](https://github.com/TryGhost/Ghost/commit/de06ef5dc73f0c1559406e99b142e94c5924762c)
  - [`ghost/core/core/server/models/user.js` L220-224](https://github.com/TryGhost/Ghost/blob/de06ef5dc73f0c1559406e99b142e94c5924762c/ghost/core/core/server/models/user.js#L220-L224) ・ [`ghost/core/core/server/services/auth/passwordreset.js` L46-59](https://github.com/TryGhost/Ghost/blob/de06ef5dc73f0c1559406e99b142e94c5924762c/ghost/core/core/server/services/auth/passwordreset.js#L46-L59)
- GHSA　[GHSA-q734-xjgc-vpj9](https://github.com/TryGhost/Ghost/security/advisories/GHSA-q734-xjgc-vpj9)

**何が問題だったか（上流）**　管理者が停止したスタッフがセルフサービスの再設定で有効状態に戻れた。影響範囲は元のロールに依存する。公式AdvisoryはCritical、修正版は6.62.0。更新後には、意図せず復帰したスタッフとその活動の点検も推奨している。

**確認した実コード（上流）**　発行時点で `isInactive()` を検査し、使用時も[トランザクション内で利用者行を再取得](https://github.com/TryGhost/Ghost/blob/de06ef5dc73f0c1559406e99b142e94c5924762c/ghost/core/core/server/services/auth/passwordreset.js#L100-L116)して[パスワード変更と有効化の前](https://github.com/TryGhost/Ghost/blob/de06ef5dc73f0c1559406e99b142e94c5924762c/ghost/core/core/server/services/auth/passwordreset.js#L140-L155)に拒否する。モデル上は `inactive` のみを停止と判定し、パスワード回復を認める `locked` と区別する。

```js
// user.js  L222–224
isInactive: function isInactive() {
  return this.get('status') === 'inactive';
},

// passwordreset.js  L140–142
if (user.isInactive()) {
  throw new errors.NoPermissionError({ message: tpl(messages.userSuspended) });
}
```

**設計判断とトレードオフ**　発行時と使用時の両方で同じ判定が必要になる。使用時の再読取とロックは状態変更との整合性を高めるが、待機が発生し得る。別認証経路の一律適用、既存セッションや外部トークンの失効、更新前に復帰したアカウントの実態は未確認。

**検証テスト方法**

- **上流テスト**　あり。[停止後の発行拒否](https://github.com/TryGhost/Ghost/blob/de06ef5dc73f0c1559406e99b142e94c5924762c/ghost/core/test/e2e-api/admin/authentication.test.js#L38-L68)、[ロック中の回復と発行後に停止された場合の拒否](https://github.com/TryGhost/Ghost/blob/de06ef5dc73f0c1559406e99b142e94c5924762c/ghost/core/test/e2e-api/admin/authentication.test.js#L154-L201)を検査する。後者の停止ケースは403と状態・パスワード不変まで確認する。
- **今回の限定検証**　モデルの判定を `active`、`locked`、`inactive` の3状態で確認。Gitで変更が6.61.0に含まれず6.62.0に含まれることも照合。実アカウントや稼働環境は使用していない。
- **自製品向け検証条件**　隔離した自製品のテストで、停止中の発行拒否、発行後に停止した場合の使用拒否、通常ロックの正当な回復を検証する。停止が先に確定したケースでは資格情報・ロール・停止状態を維持し、新しい認証済みセッションを発行しない。監査記録から管理者が明示的に承認した復帰だけを抽出できることを確認する。

**普遍原則**　本人確認が成功しても、管理者による停止は解除しない。状態を変える直前に、その遷移を認める権限を再確認する。

## 4. 調査範囲とセルフチェック

- [Advisory 96件](../../data/candidates/wave3_ghost_advisories.json)、[マージ済みPR 200件とレビュー](../../data/candidates/wave3_ghost_prs.json)、[コミット候補120件](../../data/candidates/wave3_ghost_commits.json)を起点に、[部分クローン](../../data/repos/ghost)の履歴で補完した。PR・コミット候補は全履歴の一覧ではない。選定基準は、公開状態・同意・支払・移行の前後で利用者に起こる変化を、実装とテストで追跡できること。
- 部分クローンの自動取得を止め、必要なパスだけ固定SHAで読み、Gitのblobハッシュを各ツリーと照合した。14件の変更コミットとPRを対応付け、親版の比較用1件を含めて計15コミット・40組のコミットとパスを確認した。同じパスの別時点は別に数えた。#29607 と #30118 はGitHubのコミットに関連するPR情報で、#28989 はPRの最終SHAの親で照合した。
- 公式の修正版と対応変更の収録は [6.36.0 → 6.37.0](https://github.com/TryGhost/Ghost/compare/v6.36.0...v6.37.0)、[6.75.0 → 6.76.0](https://github.com/TryGhost/Ghost/compare/v6.75.0...v6.76.0)、[6.61.0 → 6.62.0](https://github.com/TryGhost/Ghost/compare/v6.61.0...v6.62.0) で照合した。各PRの全変更が同じ脆弱性の修正だとまでは判断していない。
- Pythonで台帳のID集合・重複・深刻度・全28セル・行列合計を入力と照合した。96行、重複0、欠落0、余分なID 0。事例はPE-0081〜PE-0090の10件。抜粋の先頭コメントは出典表示のために付加し、インデントを整えた。
- 上流テストの確認とローカルの限定検証を分けた。実CDN、実メール送信、Stripe実決済、MySQLの実移行・ロールバック、障害時の無停止性は未検証。以下の分類は、稼働中の特定サイトが影響を受けることを示すものではない。

### 他のSaaSに持ち帰る3点

1. **状態が変わったら、応答を渡す直前に権限を確かめる。** 公開停止、会員資格の失効、スタッフ停止を、キャッシュや発行済みリンクにも反映する。
2. **処理の完了を、後から突合できる単位で記録する。** 会員と履歴、CSVの部分出力と完成品、宛先と配達、入金と通知は、それぞれ別の記録で確かめる。
3. **復旧試験は途中から始める。** 作成済みのバッチ、先に到着した請求、旧版に戻らないデータ、定義者がいない復元先を初期状態にする。

## 付録　全96件の分類台帳

番号は入力JSONの先頭を1とした順番。IDから公式Advisoryを開ける。右端は主カテゴリを選んだ理由の要約で、公式の分類ラベルは深刻度のみ。

| 番号 | GHSA ID | 公開日（UTC） | 深刻度 | 主カテゴリ | 判断の根拠 |
|---:|---|---|---|---|---|
| 1 | [GHSA-c6j2-xrh8-9xph](https://github.com/TryGhost/Ghost/security/advisories/GHSA-c6j2-xrh8-9xph) | 2026-12-10 | medium | その他 | 認証前の大きなリクエスト本文の解析でメモリを消費 |
| 2 | [GHSA-q4hr-cp7f-fcwh](https://github.com/TryGhost/Ghost/security/advisories/GHSA-q4hr-cp7f-fcwh) | 2026-12-10 | medium | 認証 | DB照合とログインリンク送付で同一アドレスの判定が不一致 |
| 3 | [GHSA-9p4q-fw28-pgx8](https://github.com/TryGhost/Ghost/security/advisories/GHSA-9p4q-fw28-pgx8) | 2026-12-10 | high | XSS/テーマ注入 | テーマから内部オブジェクトを参照でき、秘密情報や実行環境に影響 |
| 4 | [GHSA-g4rv-qg34-mh56](https://github.com/TryGhost/Ghost/security/advisories/GHSA-g4rv-qg34-mh56) | 2026-12-10 | high | 認証 | 失効相当の会員セッションでCheckoutの本人確認が不十分 |
| 5 | [GHSA-2chc-cxmr-j4p3](https://github.com/TryGhost/Ghost/security/advisories/GHSA-2chc-cxmr-j4p3) | 2026-12-10 | high | SQLi/入力検証 | プロフィールの更新可能プロパティの制限不足（CWE-915/1321） |
| 6 | [GHSA-8jqq-qq46-c657](https://github.com/TryGhost/Ghost/security/advisories/GHSA-8jqq-qq46-c657) | 2026-11-13 | medium | 認可 | コンテンツ取込権限からOwner付与まで可能 |
| 7 | [GHSA-m978-hrwp-8xg5](https://github.com/TryGhost/Ghost/security/advisories/GHSA-m978-hrwp-8xg5) | 2026-11-13 | medium | その他 | Checkout応答の違いから会員登録の有無が分かる |
| 8 | [GHSA-p6x5-mfv9-84qx](https://github.com/TryGhost/Ghost/security/advisories/GHSA-p6x5-mfv9-84qx) | 2026-11-13 | low | その他 | メディア取込時の平文HTTPで転送内容の完全性を確保できない |
| 9 | [GHSA-9wp5-gvxp-8wv6](https://github.com/TryGhost/Ghost/security/advisories/GHSA-9wp5-gvxp-8wv6) | 2026-11-13 | medium | その他 | Revue取込の正規表現によるCPU枯渇 |
| 10 | [GHSA-9c5c-w94h-xp32](https://github.com/TryGhost/Ghost/security/advisories/GHSA-9c5c-w94h-xp32) | 2026-11-13 | medium | SQLi/入力検証 | 非表示・削除済みコメントの本文をフィルタの照合対象に含めた |
| 11 | [GHSA-86pw-gh6f-cpmg](https://github.com/TryGhost/Ghost/security/advisories/GHSA-86pw-gh6f-cpmg) | 2026-11-13 | medium | 認可 | 他者のメディアのサムネイルを置換できる |
| 12 | [GHSA-vh3j-4gg7-7vjw](https://github.com/TryGhost/Ghost/security/advisories/GHSA-vh3j-4gg7-7vjw) | 2026-11-13 | medium | 認可 | 売上統計の権限指定とキャッシュ命中時の権限検査が不足 |
| 13 | [GHSA-299g-j426-ff48](https://github.com/TryGhost/Ghost/security/advisories/GHSA-299g-j426-ff48) | 2026-11-13 | medium | その他 | テーマ描画エンジンで処理が終了しない |
| 14 | [GHSA-q58f-57cg-xfw5](https://github.com/TryGhost/Ghost/security/advisories/GHSA-q58f-57cg-xfw5) | 2026-11-13 | medium | 認証 | プライベートサイトのアクセスコード試行制限が不十分 |
| 15 | [GHSA-994c-84qf-j7q9](https://github.com/TryGhost/Ghost/security/advisories/GHSA-994c-84qf-j7q9) | 2026-11-13 | medium | 認可 | 会員限定ブロックの制約が平文・抜粋に伝播しない |
| 16 | [GHSA-fxxr-gqx3-p253](https://github.com/TryGhost/Ghost/security/advisories/GHSA-fxxr-gqx3-p253) | 2026-11-13 | high | 認証 | 並行時を含めログイン・認証コードの試行制限に抜け |
| 17 | [GHSA-fwh9-qg68-vxp4](https://github.com/TryGhost/Ghost/security/advisories/GHSA-fwh9-qg68-vxp4) | 2026-10-01 | medium | その他 | コンテンツ取込時の正規表現によるCPU枯渇 |
| 18 | [GHSA-9m4w-fmjw-fvjq](https://github.com/TryGhost/Ghost/security/advisories/GHSA-9m4w-fmjw-fvjq) | 2026-10-01 | medium | その他 | 外部メディア埋込時の正規表現によるCPU枯渇 |
| 19 | [GHSA-hqq2-xqr2-fmx2](https://github.com/TryGhost/Ghost/security/advisories/GHSA-hqq2-xqr2-fmx2) | 2026-10-01 | medium | XSS/テーマ注入 | インポートしたSVGのスクリプト無害化漏れ |
| 20 | [GHSA-69qc-f5m6-889c](https://github.com/TryGhost/Ghost/security/advisories/GHSA-69qc-f5m6-889c) | 2026-10-01 | high | XSS/テーマ注入 | 埋込カードのプレビューで外部スクリプトを隔離しきれない |
| 21 | [GHSA-788w-68h3-cvxp](https://github.com/TryGhost/Ghost/security/advisories/GHSA-788w-68h3-cvxp) | 2026-10-01 | high | その他 | 画像処理ライブラリのSVG処理でサーバー側コード実行 |
| 22 | [GHSA-cr6m-qrr6-q3j8](https://github.com/TryGhost/Ghost/security/advisories/GHSA-cr6m-qrr6-q3j8) | 2026-10-01 | high | ファイル/パストラバーサル | アップロード画像の内容確認不足で脆弱な画像処理に到達 |
| 23 | [GHSA-r7f2-6fj8-6fg2](https://github.com/TryGhost/Ghost/security/advisories/GHSA-r7f2-6fj8-6fg2) | 2026-09-24 | medium | SSRF | IPv6移行アドレスの内部向け判定不足 |
| 24 | [GHSA-322m-ff4g-9vx9](https://github.com/TryGhost/Ghost/security/advisories/GHSA-322m-ff4g-9vx9) | 2026-09-24 | medium | SSRF | ブックマーク取得先の検証時と接続時の不整合 |
| 25 | [GHSA-8575-cr6v-7jh4](https://github.com/TryGhost/Ghost/security/advisories/GHSA-8575-cr6v-7jh4) | 2026-09-24 | high | XSS/テーマ注入 | サムネイル等のSVGに無害化漏れ |
| 26 | [GHSA-gfjp-2p8f-94qv](https://github.com/TryGhost/Ghost/security/advisories/GHSA-gfjp-2p8f-94qv) | 2026-09-17 | high | ファイル/パストラバーサル | ローカル保存時に配信Content-Typeの制約が外れる |
| 27 | [GHSA-4pvx-fwjj-8gpc](https://github.com/TryGhost/Ghost/security/advisories/GHSA-4pvx-fwjj-8gpc) | 2026-09-17 | medium | 認可 | 編集者が同格ロールを付与できる |
| 28 | [GHSA-347q-26qq-h2p6](https://github.com/TryGhost/Ghost/security/advisories/GHSA-347q-26qq-h2p6) | 2026-09-17 | high | XSS/テーマ注入 | ブックマークの画像欄に能動的なHTMLを保存 |
| 29 | [GHSA-v3xr-g6p2-fvgv](https://github.com/TryGhost/Ghost/security/advisories/GHSA-v3xr-g6p2-fvgv) | 2026-09-17 | high | XSS/テーマ注入 | oEmbed写真応答由来のスクリプトを保存 |
| 30 | [GHSA-53vv-xm9f-mm82](https://github.com/TryGhost/Ghost/security/advisories/GHSA-53vv-xm9f-mm82) | 2026-09-17 | low | SQLi/入力検証 | 機密列による並び順が観測可能（ハッシュ値の直接開示ではない） |
| 31 | [GHSA-v6q3-xqxm-6f5v](https://github.com/TryGhost/Ghost/security/advisories/GHSA-v6q3-xqxm-6f5v) | 2026-09-17 | high | SQLi/入力検証 | 招待トークンがクエリ経由で推測可能（CWE-943） |
| 32 | [GHSA-m382-6jw4-fmp6](https://github.com/TryGhost/Ghost/security/advisories/GHSA-m382-6jw4-fmp6) | 2026-09-17 | medium | ファイル/パストラバーサル | ロケール指定によるテーマディレクトリ外のJSON参照 |
| 33 | [GHSA-jj74-hc2q-xrvm](https://github.com/TryGhost/Ghost/security/advisories/GHSA-jj74-hc2q-xrvm) | 2026-09-17 | high | ファイル/パストラバーサル | テーマ翻訳ファイルの読込範囲逸脱（CWE-22） |
| 34 | [GHSA-qppx-rw6v-xjqf](https://github.com/TryGhost/Ghost/security/advisories/GHSA-qppx-rw6v-xjqf) | 2026-09-03 | high | 認証 | 未認証Checkoutで既存会員との本人対応を確認せず変更 |
| 35 | [GHSA-xcgh-2828-cvmx](https://github.com/TryGhost/Ghost/security/advisories/GHSA-xcgh-2828-cvmx) | 2026-09-03 | medium | 認証 | スタッフ招待の宛先と登録アドレスの結び付け不足 |
| 36 | [GHSA-q734-xjgc-vpj9](https://github.com/TryGhost/Ghost/security/advisories/GHSA-q734-xjgc-vpj9) | 2026-09-03 | critical | 認可 | 停止中のスタッフにパスワード再設定による復帰を許可 |
| 37 | [GHSA-rv92-9vfp-2826](https://github.com/TryGhost/Ghost/security/advisories/GHSA-rv92-9vfp-2826) | 2026-09-03 | medium | 認可 | アクセス権のない記事の抜粋を返す |
| 38 | [GHSA-x3mg-q38v-m562](https://github.com/TryGhost/Ghost/security/advisories/GHSA-x3mg-q38v-m562) | 2026-09-03 | medium | 認可 | 執筆者が他者の投稿を削除できる |
| 39 | [GHSA-rcx7-6m7p-xw5c](https://github.com/TryGhost/Ghost/security/advisories/GHSA-rcx7-6m7p-xw5c) | 2026-09-11 | high | 認可 | Content APIで限定記事の閲覧制約が欠落 |
| 40 | [GHSA-ffmj-3ppp-cj4r](https://github.com/TryGhost/Ghost/security/advisories/GHSA-ffmj-3ppp-cj4r) | 2026-09-11 | high | その他 | 公開メタデータの応答差からスタッフ情報を推定可能 |
| 41 | [GHSA-jj85-wvj2-r86m](https://github.com/TryGhost/Ghost/security/advisories/GHSA-jj85-wvj2-r86m) | 2026-08-20 | medium | 認可 | スタッフトークン経由で投稿編集の権限が過大 |
| 42 | [GHSA-5ppm-p957-x46r](https://github.com/TryGhost/Ghost/security/advisories/GHSA-5ppm-p957-x46r) | 2026-08-20 | medium | 認可 | 非公開サイトのコメントを未認証で閲覧できる |
| 43 | [GHSA-ghq6-q78f-2cpg](https://github.com/TryGhost/Ghost/security/advisories/GHSA-ghq6-q78f-2cpg) | 2026-08-20 | medium | SQLi/入力検証 | パスワードハッシュがクエリ経由で推測可能（CWE-943） |
| 44 | [GHSA-6v8p-3jx9-8chr](https://github.com/TryGhost/Ghost/security/advisories/GHSA-6v8p-3jx9-8chr) | 2026-08-13 | medium | ファイル/パストラバーサル | テーマ配信の拡張子チェックとURL正規化にずれ |
| 45 | [GHSA-8vhf-xxpj-4qrg](https://github.com/TryGhost/Ghost/security/advisories/GHSA-8vhf-xxpj-4qrg) | 2026-08-13 | high | XSS/テーマ注入 | oEmbedプレビューで外部スクリプトの隔離が不足 |
| 46 | [GHSA-5pxf-whwv-g54g](https://github.com/TryGhost/Ghost/security/advisories/GHSA-5pxf-whwv-g54g) | 2026-08-13 | high | ファイル/パストラバーサル | 管理iframeの相対パス検証不足（CWE-23） |
| 47 | [GHSA-v9vj-6fq5-99xj](https://github.com/TryGhost/Ghost/security/advisories/GHSA-v9vj-6fq5-99xj) | 2026-08-13 | medium | 認証 | パスワード再設定後にも既存セッションが残る |
| 48 | [GHSA-5685-hwm9-62cg](https://github.com/TryGhost/Ghost/security/advisories/GHSA-5685-hwm9-62cg) | 2026-08-13 | medium | 認可 | 初期設定用APIが未認証者にも所有者メールを返す |
| 49 | [GHSA-q98w-jm4q-wch7](https://github.com/TryGhost/Ghost/security/advisories/GHSA-q98w-jm4q-wch7) | 2026-08-12 | medium | 認可 | 低権限スタッフにAPIキーを開示 |
| 50 | [GHSA-vf9h-87xm-g767](https://github.com/TryGhost/Ghost/security/advisories/GHSA-vf9h-87xm-g767) | 2026-08-12 | medium | 認証 | 招待の一回限りの消費を並行処理で保証できない |
| 51 | [GHSA-q55r-w7fh-rmh6](https://github.com/TryGhost/Ghost/security/advisories/GHSA-q55r-w7fh-rmh6) | 2026-08-13 | high | 認証 | 利用者切替後にメール2FAの状態を引き継げる |
| 52 | [GHSA-vm82-r49m-224q](https://github.com/TryGhost/Ghost/security/advisories/GHSA-vm82-r49m-224q) | 2026-08-13 | medium | 認可 | フィードバックAPIで会員情報の閲覧権限を確認しない |
| 53 | [GHSA-mf3j-vxq2-vmc4](https://github.com/TryGhost/Ghost/security/advisories/GHSA-mf3j-vxq2-vmc4) | 2026-08-13 | medium | その他 | ページ遷移だけでフィードバックが確定するCSRF |
| 54 | [GHSA-pv24-pfvg-vr83](https://github.com/TryGhost/Ghost/security/advisories/GHSA-pv24-pfvg-vr83) | 2026-08-11 | high | 認可 | 通知機能を経由したスタッフ権限の昇格 |
| 55 | [GHSA-354h-gmhv-mr9c](https://github.com/TryGhost/Ghost/security/advisories/GHSA-354h-gmhv-mr9c) | 2026-08-11 | low | SSRF | Webhook送信先の内部ネットワーク制約不足 |
| 56 | [GHSA-qrh6-cwg3-343x](https://github.com/TryGhost/Ghost/security/advisories/GHSA-qrh6-cwg3-343x) | 2026-08-11 | medium | SQLi/入力検証 | コメント評価の削除条件の検証不足（CWE-943） |
| 57 | [GHSA-6q6j-f24j-p477](https://github.com/TryGhost/Ghost/security/advisories/GHSA-6q6j-f24j-p477) | 2026-08-11 | medium | SQLi/入力検証 | コメントの取得条件の検証不足（CWE-943） |
| 58 | [GHSA-83rp-q473-j88c](https://github.com/TryGhost/Ghost/security/advisories/GHSA-83rp-q473-j88c) | 2026-08-11 | low | ファイル/パストラバーサル | 画像サイズ取得時の保存領域外参照 |
| 59 | [GHSA-4wx2-7gvj-qfq3](https://github.com/TryGhost/Ghost/security/advisories/GHSA-4wx2-7gvj-qfq3) | 2026-07-30 | medium | 認可 | 終了したオファーに利用資格を認める |
| 60 | [GHSA-7mpp-r37j-x5wh](https://github.com/TryGhost/Ghost/security/advisories/GHSA-7mpp-r37j-x5wh) | 2026-07-30 | medium | 認証 | ログイン成功時にセッションを更新しない |
| 61 | [GHSA-2gx6-7gx2-wwcf](https://github.com/TryGhost/Ghost/security/advisories/GHSA-2gx6-7gx2-wwcf) | 2026-07-30 | medium | XSS/テーマ注入 | 汎用取込で投稿内容の無害化が不十分 |
| 62 | [GHSA-cjc9-q5gf-327p](https://github.com/TryGhost/Ghost/security/advisories/GHSA-cjc9-q5gf-327p) | 2026-07-30 | medium | ファイル/パストラバーサル | テーマ展開時に保存先ディレクトリ外へ書込み可能 |
| 63 | [GHSA-x5mm-wm4g-j5xv](https://github.com/TryGhost/Ghost/security/advisories/GHSA-x5mm-wm4g-j5xv) | 2026-07-30 | medium | SSRF | 外部要求の内部向け通信対策に抜け |
| 64 | [GHSA-pr22-p9rp-2cqv](https://github.com/TryGhost/Ghost/security/advisories/GHSA-pr22-p9rp-2cqv) | 2026-07-30 | medium | XSS/テーマ注入 | アイキャッチ画像のキャプションからスクリプト実行 |
| 65 | [GHSA-cj62-hvv2-2q5h](https://github.com/TryGhost/Ghost/security/advisories/GHSA-cj62-hvv2-2q5h) | 2026-07-30 | medium | ファイル/パストラバーサル | DBバックアップ経由で所定範囲外のファイルを上書き |
| 66 | [GHSA-gcvv-72q8-9v76](https://github.com/TryGhost/Ghost/security/advisories/GHSA-gcvv-72q8-9v76) | 2026-07-30 | medium | SSRF | 画像取得で内部ホストへの要求が可能 |
| 67 | [GHSA-jm22-3w23-5q7w](https://github.com/TryGhost/Ghost/security/advisories/GHSA-jm22-3w23-5q7w) | 2026-07-30 | medium | その他 | 管理APIの応答からハッシュを推定可能。具体的な演算は本文で未確認 |
| 68 | [GHSA-xm43-3m56-w3wf](https://github.com/TryGhost/Ghost/security/advisories/GHSA-xm43-3m56-w3wf) | 2026-06-23 | medium | SQLi/入力検証 | 寄付とギフトの支払内容と付与対象の照合不足 |
| 69 | [GHSA-rrq6-9r3c-7w26](https://github.com/TryGhost/Ghost/security/advisories/GHSA-rrq6-9r3c-7w26) | 2026-09-09 | medium | SSRF | 画像寸法の再取得先の制約不足。74番の修正後も残った別報 |
| 70 | [GHSA-mp9q-4q6m-44f5](https://github.com/TryGhost/Ghost/security/advisories/GHSA-mp9q-4q6m-44f5) | 2026-09-08 | high | XSS/テーマ注入 | JSON-LD出力のエスケープ不足 |
| 71 | [GHSA-62q6-4hv4-vjrw](https://github.com/TryGhost/Ghost/security/advisories/GHSA-62q6-4hv4-vjrw) | 2026-05-28 | critical | XSS/テーマ注入 | リクエスト固有のプレビュー出力が共有されXSSを拡散 |
| 72 | [GHSA-ch52-px8q-f22j](https://github.com/TryGhost/Ghost/security/advisories/GHSA-ch52-px8q-f22j) | 2026-06-10 | medium | SSRF | DNS解決時と接続時の宛先が不一致 |
| 73 | [GHSA-wvp2-4qqp-4h3r](https://github.com/TryGhost/Ghost/security/advisories/GHSA-wvp2-4qqp-4h3r) | 2026-06-10 | medium | SSRF | IPv4を表現するIPv6の宛先検査不足 |
| 74 | [GHSA-g366-23fw-ggp6](https://github.com/TryGhost/Ghost/security/advisories/GHSA-g366-23fw-ggp6) | 2026-06-10 | medium | SSRF | 投稿再描画時の画像寸法取得先を制限しない |
| 75 | [GHSA-chgm-3698-jm42](https://github.com/TryGhost/Ghost/security/advisories/GHSA-chgm-3698-jm42) | 2026-06-10 | medium | その他 | マジックリンク要求の応答差から会員の有無が分かる |
| 76 | [GHSA-944x-pm95-3jpr](https://github.com/TryGhost/Ghost/security/advisories/GHSA-944x-pm95-3jpr) | 2026-06-10 | medium | ファイル/パストラバーサル | 外部ストレージに渡すファイルのContent-Typeを信用 |
| 77 | [GHSA-jx35-x7fj-vgpr](https://github.com/TryGhost/Ghost/security/advisories/GHSA-jx35-x7fj-vgpr) | 2026-06-10 | medium | SQLi/入力検証 | 公開APIのフィルタ制限が私有フィールドまで及ばない |
| 78 | [GHSA-xpp7-93x6-v29m](https://github.com/TryGhost/Ghost/security/advisories/GHSA-xpp7-93x6-v29m) | 2026-06-10 | high | XSS/テーマ注入 | ActivityPubの外部投稿由来のJavaScriptを実行 |
| 79 | [GHSA-9m84-wc28-w895](https://github.com/TryGhost/Ghost/security/advisories/GHSA-9m84-wc28-w895) | 2026-03-04 | high | 認証 | ワンタイムコードと発行元ログインセッションの紐付け不足 |
| 80 | [GHSA-cgc2-rcrh-qr5x](https://github.com/TryGhost/Ghost/security/advisories/GHSA-cgc2-rcrh-qr5x) | 2026-03-02 | high | XSS/テーマ注入 | テーマ内のコードがサーバー側で実行される |
| 81 | [GHSA-w52v-v783-gw97](https://github.com/TryGhost/Ghost/security/advisories/GHSA-w52v-v783-gw97) | 2026-02-16 | critical | SQLi/入力検証 | Content APIでSQLの構造と利用者入力を分離できない |
| 82 | [GHSA-gv6q-2m97-882h](https://github.com/TryGhost/Ghost/security/advisories/GHSA-gv6q-2m97-882h) | 2026-01-27 | high | XSS/テーマ注入 | Portalプレビューリンク由来のスクリプト実行 |
| 83 | [GHSA-9xg7-mwmp-xmjx](https://github.com/TryGhost/Ghost/security/advisories/GHSA-9xg7-mwmp-xmjx) | 2026-01-08 | high | 認可 | スタッフセッション限定の操作をトークンにも許可 |
| 84 | [GHSA-5fp7-g646-ccf4](https://github.com/TryGhost/Ghost/security/advisories/GHSA-5fp7-g646-ccf4) | 2026-01-08 | high | 認証 | スタッフのメール2FAを強制できない |
| 85 | [GHSA-vmc4-9828-r48r](https://github.com/TryGhost/Ghost/security/advisories/GHSA-vmc4-9828-r48r) | 2026-01-08 | medium | SSRF | 外部メディア埋込が内部サービスに到達可能 |
| 86 | [GHSA-gjrp-xgmh-x9qq](https://github.com/TryGhost/Ghost/security/advisories/GHSA-gjrp-xgmh-x9qq) | 2026-01-08 | medium | SQLi/入力検証 | 会員アクティビティ取得でSQL注入 |
| 87 | [GHSA-f7qg-xj45-w956](https://github.com/TryGhost/Ghost/security/advisories/GHSA-f7qg-xj45-w956) | 2025-09-14 | medium | SSRF | oEmbedブックマークから内部サービスに到達可能 |
| 88 | [GHSA-78x2-cwp9-5j42](https://github.com/TryGhost/Ghost/security/advisories/GHSA-78x2-cwp9-5j42) | 2024-08-20 | medium | 認証 | 会員操作APIの本人認証不足 |
| 89 | [GHSA-9c9v-w225-v5rg](https://github.com/TryGhost/Ghost/security/advisories/GHSA-9c9v-w225-v5rg) | 2023-08-15 | medium | ファイル/パストラバーサル | 取込時のシンボリックリンク経由で保存領域外を参照 |
| 90 | [GHSA-r97q-ghch-82j9](https://github.com/TryGhost/Ghost/security/advisories/GHSA-r97q-ghch-82j9) | 2023-05-03 | high | SQLi/入力検証 | 公開APIのフィルタ検証不足で私有列を推定可能 |
| 91 | [GHSA-9gh8-wp53-ccc6](https://github.com/TryGhost/Ghost/security/advisories/GHSA-9gh8-wp53-ccc6) | 2022-11-28 | high | SQLi/入力検証 | ネストしたオブジェクトの検証漏れでニュースレター設定を書換え |
| 92 | [GHSA-7v28-g2pq-ggg8](https://github.com/TryGhost/Ghost/security/advisories/GHSA-7v28-g2pq-ggg8) | 2022-06-15 | medium | ファイル/パストラバーサル | ロケール指定による依存ライブラリのパス逸脱（CVE-2022-24785） |
| 93 | [GHSA-65p7-pjj8-ggmr](https://github.com/TryGhost/Ghost/security/advisories/GHSA-65p7-pjj8-ggmr) | 2021-09-23 | medium | 認証 | 会員メール変更で現在のアカウントの本人確認が不足 |
| 94 | [GHSA-wfrj-qqc2-83cm](https://github.com/TryGhost/Ghost/security/advisories/GHSA-wfrj-qqc2-83cm) | 2021-09-17 | medium | SQLi/入力検証 | sendmail利用時の依存ライブラリによるコマンド注入 |
| 95 | [GHSA-j5c2-hm46-wp5c](https://github.com/TryGhost/Ghost/security/advisories/GHSA-j5c2-hm46-wp5c) | 2021-07-20 | medium | 認可 | 制限サービス導入時に管理者用キーの閲覧範囲が拡大 |
| 96 | [GHSA-9fgx-q25h-jxrg](https://github.com/TryGhost/Ghost/security/advisories/GHSA-9fgx-q25h-jxrg) | 2021-04-29 | high | XSS/テーマ注入 | テーマプレビューの未使用経路でDOM XSS |
