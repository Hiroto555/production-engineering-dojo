# RevenueCat iOS SDKに学ぶモバイル課金の本番設計　12事例

**Wave 4 ・ Mobile IAP ・ PE-0131〜PE-0142**　調査日 2026-12-12（日本時間）

月額購入の直後にアプリが落ちた。再起動するとProと表示された。ここで、バックエンドに購入が届いたか、次の更新分まで同期できたか、今の会員にAI利用枠を付けてよいかは、まだ確定しない。以下ではこの三つを、実際の分岐・テストの期待値・自製品の公開条件に分けて追う。

| ポイント | 確認に使う記録 | 単独では判断できないこと |
|---|---|---|
| 購入が成立したか | 検証済みのストア取引、環境、アプリ、商品ID | どの自社会員に何回分を提供したか |
| 何を提供したか | 取引別の検証結果と、重複を排除した自社の提供履歴 | ストアの未完了キューから消えたか |
| 再送が必要か | ストアの未完了ID、端末の残件、サーバーの受理状況 | 現在表示中の人に操作権限があるか |
| 今どこまで使えるか | 本人、検証結果、有効期間、機能ごとのオフライン方針 | 商品一覧やPaywallが取得可能か |

Appleは[購入内容の提供後に行う完了通知](https://developer.apple.com/documentation/storekit/transaction/finish%28%29)と、[未完了取引の列挙](https://developer.apple.com/documentation/storekit/transaction/unfinished)を定義している。本稿ではクラウド推論や追加枠を提供する自製品を想定し、サーバー側で提供結果を再現できることを受入条件に加えた。端末内で完結する機能の判断とは分ける。

## 読み方と根拠

- **資料範囲**　`data/candidates/wave4_revenuecat-ios_prs.json` は実測289件、`data/candidates/wave4_revenuecat-ios_commits.json` は150件。PRのマージSHAとコミットSHAの一致は18件。候補から4領域各3件を選んだ。選定結果は両方に3件、PR側だけに3件、Commit側だけに6件。選んだ12件の番号・マージSHAを[公開リポジトリ](https://github.com/RevenueCat/purchases-ios)のPRとローカルGit履歴でも照合した。
- **固定版**　`data/repos/revenuecat-ios` の調査時HEADは `d4aa5b6153aee636e90da48d8a8741727a48c135`。本文は各PRのマージ時点で読み、同一ファイルでも版が変わればその版の行へリンクした。部分クローンにない本文は対象ファイルだけをGitHubから取得し、Gitのツリーに記録されたblob IDと照合した。
- **変更の性質**　実装を含む9件とテストだけの3件。コード欄は固定版からの連続行の抜粋でインデントのみ調整した。関連する既存実装・既存テストも記載する。PR本文やレビューの動機はコードの分岐と突き合わせた。歴史的な変更を現行版全体の保証には使わない。
- **照合結果**　12件それぞれにPR差分と一致する変更行がある。固定SHAとパスの組は78（うち変更対象46）、行リンクは延べ229か所、実コード抜粋12か所、関数名をリンクした上流テストは59件。テストの関数名だけから期待値を推測せず、検査式も確認した。
- **判定の範囲**　重要度とP0／P1は自製品向けの提案。P0は満たすまで該当機能を公開しない。P1は公開前に検査し、未達時は機能を制限するか代替手段を用意する。テストは定義と検査内容を静的に確認した。XCTest実行、Apple Sandbox、実課金、上流サーバー内部、実被害の件数は未確認。iOS／Android共通の原則は設計上の転用案である。

## 12事例の索引

| ID | 分野 | 固定版のPR | 自製品で確認すること | 判定 |
|---|---|---|---|---|
| [PE-0131](#pe-0131) | 取引同期 | [#8270](https://github.com/RevenueCat/purchases-ios/pull/8270)（テスト） | 付与件数とキュー除去を照合 | P0 |
| [PE-0132](#pe-0132) | 取引同期 | [#8224](https://github.com/RevenueCat/purchases-ios/pull/8224)（テスト） | 未完了IDを復旧前後で突合 | P0 |
| [PE-0133](#pe-0133) | 取引同期 | [#8142](https://github.com/RevenueCat/purchases-ios/pull/8142) | 拒否・同期済み・送信中を区別 | P1 |
| [PE-0134](#pe-0134) | オフライン・信頼性 | [#6073](https://github.com/RevenueCat/purchases-ios/pull/6073) | 未送信データの残存と再送を確認 | P1 |
| [PE-0135](#pe-0135) | オフライン・信頼性 | [#7753](https://github.com/RevenueCat/purchases-ios/pull/7753) | 検証結果ごとに利用範囲を限定 | P0 |
| [PE-0136](#pe-0136) | オフライン・信頼性 | [#6020](https://github.com/RevenueCat/purchases-ios/pull/6020) | 旧版から上書き更新して復元を確認 | P0 |
| [PE-0137](#pe-0137) | 並行処理 | [#7758](https://github.com/RevenueCat/purchases-ios/pull/7758) | 送信者・保存先・通知先を照合 | P0 |
| [PE-0138](#pe-0138) | 並行処理 | [#6276](https://github.com/RevenueCat/purchases-ios/pull/6276) | 書き込み停止中の読み取りを確認 | P0 |
| [PE-0139](#pe-0139) | 並行処理 | [#8084](https://github.com/RevenueCat/purchases-ios/pull/8084) | 世代交代後の逆順応答を再現 | P1 |
| [PE-0140](#pe-0140) | 障害耐性・互換性 | [#8213](https://github.com/RevenueCat/purchases-ios/pull/8213)（テスト） | 失敗種別と試行上限を照合 | P0 |
| [PE-0141](#pe-0141) | 障害耐性・互換性 | [#5707](https://github.com/RevenueCat/purchases-ios/pull/5707) | 拒否と一時障害で表示を切り替え | P1 |
| [PE-0142](#pe-0142) | 障害耐性・互換性 | [#8226](https://github.com/RevenueCat/purchases-ios/pull/8226) | 表示と購入APIのSKUを突合 | P0 |

[オフラインの期限表](#offline-time)　・　[公開前の10項目](#mobile-checklist)　・　[Web SaaSとの5つの違い](#web-differences)

<a id="pe-0131"></a>

## PE-0131　SK1の完了要求が重なっても、消耗品を取引ごとに一度だけ届ける

**領域タグ**　Mobile IAP・StoreKit 1・finishTransaction・消耗品　｜　**重要度**　致命的　｜　**公開前必須度**　P0

**出典**　[PR #8270](https://github.com/RevenueCat/purchases-ios/pull/8270) ・ [Commit `11db169874c04042f0e1e6be5f5de1d58c2f2520`](https://github.com/RevenueCat/purchases-ios/commit/11db169874c04042f0e1e6be5f5de1d58c2f2520) ・ PR・Commit両JSON ・ テストのみ

**上流で確認した問題と変更**　SK1が同じ取引を再通知すると、完了要求のログが複数出るため、回数を1に固定した結合テストが不安定だった。レビューでSK1とSK2の差の説明を求められ、[Tests/BackendIntegrationTests/Helpers/BaseStoreKitIntegrationTests+Verification.swift L165-L188](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Tests/BackendIntegrationTests/Helpers/BaseStoreKitIntegrationTests%2BVerification.swift#L165-L188) に理由が残る。SK1は回数指定を外して[該当ログを待ち](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Tests/BackendIntegrationTests/Helpers/BaseStoreKitIntegrationTests%2BVerification.swift#L209-L226)、SK2は引数の回数（既定1、呼び出し側で変更可）を使う。キューからの除去は別の検査で、[BaseStoreKitIntegrationTests+Verification.swift L36-L48](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Tests/BackendIntegrationTests/Helpers/BaseStoreKitIntegrationTests%2BVerification.swift#L36-L48) は取引IDと商品IDの組が消えるまで最長5秒待つ。

**ユーザーへの影響と設計判断**　月額契約に加えてAI解析10回分を販売する場面を考える。同じ通知を再び加算すると過剰付与になり、付与前に完了させてアプリが落ちると、未完了キューから回収する契機を失う。PRで確認したのは検査の不安定さで、実際の残高消失・二重請求は未確認。

同じ版の [Sources/Purchasing/Purchases/TransactionPoster.swift L158-L178](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Sources/Purchasing/Purchases/TransactionPoster.swift#L158-L178) はレシート取得・POST結果を完了判定へ渡す。[TransactionPoster.swift L233-L285](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Sources/Purchasing/Purchases/TransactionPoster.swift#L233-L285) ではSDKが完了を担う設定かを確認し、オフライン生成時は保留する。オンラインの購読は許可し、非購読で取引IDが既知なら `nonSubscriptions` 内の一致を要求する。商品不明・取引ID不明では許可し得る。さらに [TransactionPoster.swift L332-L356](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Sources/Purchasing/Purchases/TransactionPoster.swift#L332-L356) は `error.finishable` でも終了する。したがって、完了済みから自社台帳への記帳や付与を逆算できない。

**実コード**　[TransactionPoster.swift L257-L261](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Sources/Purchasing/Purchases/TransactionPoster.swift#L257-L261)

```swift
// Don't finish transactions if CustomerInfo was computed offline
guard !customerInfo.isComputedOffline else { return false }

// If we couldn't find the product, we can't determine if it's a consumable
guard let product = product else { return true }
```

[Sources/Purchasing/StoreKit1/StoreKit1Wrapper.swift L144-L158](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Sources/Purchasing/StoreKit1/StoreKit1Wrapper.swift#L144-L158) は同じ取引の待機コールバックを束ね、既存の待機者がいる間はキューへの完了呼び出しを重ねない。[StoreKit1Wrapper.swift L198-L219](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Sources/Purchasing/StoreKit1/StoreKit1Wrapper.swift#L198-L219) は除去通知で待機者を解放する。このプロセス内の合流だけでは再起動をまたぐ付与を守れない。

**上流テストの読解**

- [Tests/BackendIntegrationTests/StoreKitIntegrationTests.swift L354-L374](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Tests/BackendIntegrationTests/StoreKitIntegrationTests.swift#L354-L374) の [`testCanPurchaseConsumableMultipleTimes()` L354](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Tests/BackendIntegrationTests/StoreKitIntegrationTests.swift#L354) は同じ消耗品を2回購入し、履歴が2件あることと各取引の完了を検査する。SK1だけキューからの除去も待つ。
- 同じ版の [Tests/UnitTests/Purchasing/Purchases/TransactionPosterTests.swift L300-L318](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Tests/UnitTests/Purchasing/Purchases/TransactionPosterTests.swift#L300-L318) の [`testShouldNotFinishWithOfflineCustomerInfo()` L300](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Tests/UnitTests/Purchasing/Purchases/TransactionPosterTests.swift#L300) と [`testShouldNotFinishConsumableNotIncludedInNonSubscriptions()` L352-L362](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Tests/UnitTests/Purchasing/Purchases/TransactionPosterTests.swift#L352-L362) は、端末計算と履歴未反映の消耗品で完了を止める。[`testShouldFinishTransactionWithUnknownIdentifier()` L364-L376](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Tests/UnitTests/Purchasing/Purchases/TransactionPosterTests.swift#L364-L376) は未知IDの例外を固定する。

**自製品の受入条件（StoreKitテスト案）**

1. SK1互換経路で消耗品Tを購入し、検証前・台帳コミット直後・完了直前で個別に強制終了する。再起動でTを再配信し、台帳の一意キー（ストア、環境、アプリ、取引ID）で加算が1回、残高がちょうど+10、最終的な未処理件数が0になること。別取引Uの同一SKUは合計+20とする。
2. アプリが完了を所有する構成では、検証と提供の永続化が済むまで成功として完了させない。SDKが所有する構成では二重に完了を呼ばず、SDK側の完了後にもバックエンドで未付与を照合・補正できること。通信失敗を再購入の案内に変えない。

**iOS／Android共通の原則**　取引の受領、商品の提供、ストアへの完了通知を別の記録で検査する。同一商品を何度買えるかと、同じ取引を何度処理してよいかを分ける。

<a id="pe-0132"></a>

## PE-0132　停止中の購入と更新を別々に回収する

**領域タグ**　Mobile IAP・StoreKit 2・未完了取引・オフライン権限　｜　**重要度**　致命的　｜　**公開前必須度**　P0

**出典**　[PR #8224](https://github.com/RevenueCat/purchases-ios/pull/8224) ・ [Commit `0dfc773979e6d0af57561373fa2898eda91f3613`](https://github.com/RevenueCat/purchases-ios/commit/0dfc773979e6d0af57561373fa2898eda91f3613) ・ PR・Commit両JSON ・ テストのみ

**上流で確認した問題と変更**　停止中に月額購入と更新が続くと、個々の終了ログを順番に待つ検査では先に終わった取引を見失う。[Tests/BackendIntegrationTests/OfflineStoreKitIntegrationTests.swift L342-L396](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/BackendIntegrationTests/OfflineStoreKitIntegrationTests.swift#L342-L396) は復旧前にセッションの購入・更新2件と `Transaction.unfinished` のID集合を照合し、サーバー復帰後に `.fetchCurrent`、権限、最長15秒での未完了ゼロ、初回IDとそれ以外のPOST投入ログを確認する。末尾の正規表現だけでは更新IDそのもののサーバー受理までは分からない。

**実コード**　[OfflineStoreKitIntegrationTests.swift L366-L369](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/BackendIntegrationTests/OfflineStoreKitIntegrationTests.swift#L366-L369)

```swift
let expectedTransactionIDs = Set(allTransactions.map { String($0.identifier) })
let unfinishedTransactions = await StoreKit.Transaction.unfinished.extractValues()
let unfinishedTransactionIDs = Set(unfinishedTransactions.map { String($0.underlyingTransaction.id) })
expect(unfinishedTransactionIDs) == expectedTransactionIDs
```

**同じ版の復旧経路**　[Sources/Identity/CustomerInfoManager.swift L462-L523](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Identity/CustomerInfoManager.swift#L462-L523) ではiOS 15以降、検証済みの未完了取引を取り、先頭以外を別タスクに渡す。先頭のPOST成功で呼び出し元に返せる。先頭が失敗すればCustomerInfoのGETに切り替える。残りのPOSTは [CustomerInfoManager.swift L597-L615](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Identity/CustomerInfoManager.swift#L597-L615) のタスクグループで並行実行される。旧OS側はGETへ進む。画面の復帰を早める一方、**画面にProと出た時点でも未完了の更新が残り得る**。

**オフライン起動の分岐**　この事例の `serverDown()` はRevenueCat側の障害を想定している。機内モードで新規ストア決済が成立することは未確認。

1. `.cachedOrFetched` は同じユーザーの保存済み情報を返し、古ければ別途更新する（[CustomerInfoManager.swift L163-L204](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Identity/CustomerInfoManager.swift#L163-L204)、[CustomerInfoManager.swift L570-L593](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Identity/CustomerInfoManager.swift#L570-L593)）。通常GETで端末計算を許す条件は、Test Store以外で当人の保存データがないこと（[CustomerInfoManager.swift L530-L540](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Identity/CustomerInfoManager.swift#L530-L540)、[Sources/OfflineEntitlements/OfflineEntitlementsManager.swift L70-L78](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/OfflineEntitlements/OfflineEntitlementsManager.swift#L70-L78)）。
2. [Sources/Networking/Operations/Handling/CustomerInfoResponseHandler.swift L61-L96](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Networking/Operations/Handling/CustomerInfoResponseHandler.swift#L61-L96) は計算器が存在し `isServerDown` である場合にiOS 15以降で代替計算を試みる。デバッグ時の設定例外もある。[Sources/Networking/HTTPClient/NetworkError.swift L245-L262](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Networking/HTTPClient/NetworkError.swift#L245-L262) と [Sources/Networking/HTTPClient/HTTPStatusCode.swift L98-L100](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Networking/HTTPClient/HTTPStatusCode.swift#L98-L100) ではHTTP 500〜599が該当し、ステータスのない通信エラーはここに入らない。[Sources/OfflineEntitlements/OfflineCustomerInfoCreator.swift L40-L55](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/OfflineEntitlements/OfflineCustomerInfoCreator.swift#L40-L55) はObserver Modeとカスタム計算を除き、[OfflineCustomerInfoCreator.swift L85-L98](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/OfflineEntitlements/OfflineCustomerInfoCreator.swift#L85-L98) は商品と権限の対応表を必須とする。
3. [Sources/OfflineEntitlements/PurchasedProductsFetcher.swift L45-L70](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/OfflineEntitlements/PurchasedProductsFetcher.swift#L45-L70) は未検証取引を除外し、未完了IDとの突合で同期状態を付ける。[PurchasedProductsFetcher.swift L79-L110](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/OfflineEntitlements/PurchasedProductsFetcher.swift#L79-L110) では非空の取引一覧を5分間再利用でき、新規取得時に保留中の消耗品があれば中止する。[Sources/OfflineEntitlements/CustomerInfo+OfflineEntitlements.swift L87-L111](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/OfflineEntitlements/CustomerInfo%2BOfflineEntitlements.swift#L87-L111) は商品を権限に変換して `.verifiedOnDevice` とする。[CustomerInfoManager.swift L268-L290](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Identity/CustomerInfoManager.swift#L268-L290) と [CustomerInfoManager.swift L747-L762](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Identity/CustomerInfoManager.swift#L747-L762) ではこの結果を通常のCustomerInfoキャッシュに保存せず、旧キャッシュを消して通知する。

**上流テストの読解**

- [`testCallToGetCustomerInfoWithPendingPurchaseAndRenewalPostsReceiptAtLeastTwice()` L342-L396](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/BackendIntegrationTests/OfflineStoreKitIntegrationTests.swift#L342-L396) が今回の修正対象。[`testPurchaseWhileServerIsDownSucceedsButDoesNotFinishTransaction()` L163-L172](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/BackendIntegrationTests/OfflineStoreKitIntegrationTests.swift#L163-L172) は購入時の端末検証と未完了の両立、[`testReopeningAppWithOfflineEntitlementsDoesNotReturnStaleCache()` L216-L227](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/BackendIntegrationTests/OfflineStoreKitIntegrationTests.swift#L216-L227) はシングルトン再生成後の権限を確認する。
- [`testPurchasingConsumableInvalidatesOfflineMode()` L495-L513](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/BackendIntegrationTests/OfflineStoreKitIntegrationTests.swift#L495-L513) と [`testOfflineCustomerInfoFailsIfNoEntitlementMapping()` L653-L668](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/BackendIntegrationTests/OfflineStoreKitIntegrationTests.swift#L653-L668) は消耗品・対応表なしの失敗例。[Tests/UnitTests/Identity/CustomerInfoManagerTests.swift L635-L647](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/UnitTests/Identity/CustomerInfoManagerTests.swift#L635-L647) の [`testDoesNotCacheCustomerInfoWithLocalEntitlements()` L635](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/UnitTests/Identity/CustomerInfoManagerTests.swift#L635) は書き込み0回と既存キャッシュ消去を確認する。

**自製品の受入条件（StoreKitテスト案）**

1. `SKTestSession` で月額購入後に強制更新し、検証サーバーだけを503にする。取引TとUを別IDで採取し、復旧時にUの応答だけを保留する。Tの応答時点で全同期済みと表示せず、Uの解放後に台帳で各1件、未完了0件、同時に有効な月額権限1件となること。Tだけ失敗してGETが成功する順序でも欠落を検出する。
2. 別試験として端末を完全にオフラインにして再起動する。既存の有効な検証結果、期限切れ、空、破損、未検証、対応表欠損を分ける。根拠のない新規解放と消耗品の加算は0件。既存ユーザーには確認中・再同期の導線を残し、アクセス期限は[下の時刻別の表](#offline-time)で検査する。

**iOS／Android共通の原則**　権限の読み取りが成功しても、未送信取引の回収は続ける。完了判定には開始時と終了時の取引ID集合を使う。

<a id="pe-0133"></a>

## PE-0133　検証済みJWSの履歴送信を、同じ取引だけ一時停止する

**領域タグ**　Mobile IAP・StoreKit 2・Observer Mode・JWS・再入　｜　**重要度**　高　｜　**公開前必須度**　P1

**出典**　[PR #8142](https://github.com/RevenueCat/purchases-ios/pull/8142) ・ [Commit `1bae5cf915905007ca81c643c3521b589c6e552a`](https://github.com/RevenueCat/purchases-ios/commit/1bae5cf915905007ca81c643c3521b589c6e552a) ・ PR JSON ・ 実装＋テスト

**上流で確認した問題と変更**　Observer Modeのアプリを繰り返しアクティブにすると、バックエンドが一時拒否した古い履歴を送り続け得た。[Sources/Purchasing/StoreKit2/Observer Mode/StoreKit2ObserverModePurchaseDetector.swift L42-L49](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Sources/Purchasing/StoreKit2/Observer%20Mode/StoreKit2ObserverModePurchaseDetector.swift#L42-L49) はactor内に処理中ID集合と5分の待機時間を置く。[StoreKit2ObserverModePurchaseDetector.swift L67-L122](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Sources/Purchasing/StoreKit2/Observer%20Mode/StoreKit2ObserverModePurchaseDetector.swift#L67-L122) は送信前にIDを登録し、`defer` で除去する。特定の拒否 `oldReplayedReceipt`（[Sources/Error Handling/BackendErrorCode.swift L55](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Sources/Error%20Handling/BackendErrorCode.swift#L55) の7934）でだけ、[Sources/Caching/DeviceCache.swift L566-L581](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Sources/Caching/DeviceCache.swift#L566-L581) のUserDefaultsに対象IDと再試行可能時刻を1組保存する。

**実コード**　[StoreKit2ObserverModePurchaseDetector.swift L84-L89](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Sources/Purchasing/StoreKit2/Observer%20Mode/StoreKit2ObserverModePurchaseDetector.swift#L84-L89)

```swift
if let retry = self.deviceCache.cachedSK2ObserverModeReceiptRetry(),
   retry.transactionID == transaction.id,
   now < retry.retryAfter,
   retry.retryAfter.timeIntervalSince(now) <= Self.rejectedReceiptRetryDelay {
    return
}
```

**検証と送信の境界**　同じ版の [Sources/Purchasing/Purchases/PurchasesOrchestrator.swift L2531-L2553](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Sources/Purchasing/Purchases/PurchasesOrchestrator.swift#L2531-L2553) はアクティブ化時、iOS 15以降のSK2かつObserver Modeで履歴検出を呼ぶ。[StoreKit2ObserverModePurchaseDetector.swift L145-L163](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Sources/Purchasing/StoreKit2/Observer%20Mode/StoreKit2ObserverModePurchaseDetector.swift#L145-L163) では `Transaction.all` から検証済みのうち購入日時が最新の1件を選ぶ。その取引とJWSを渡し、[Sources/Purchasing/StoreKit2/StoreKit2TransactionListener.swift L189-L206](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Sources/Purchasing/StoreKit2/StoreKit2TransactionListener.swift#L189-L206) でリスナーへつなぐ。通常の更新処理は [StoreKit2TransactionListener.swift L151-L166](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Sources/Purchasing/StoreKit2/StoreKit2TransactionListener.swift#L151-L166) で未検証をエラーにする。[Sources/Purchasing/Purchases/TransactionPoster.swift L433-L461](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Sources/Purchasing/Purchases/TransactionPoster.swift#L433-L461) では実ストアのSK2でJWSがあれば通常 `.jws`、Xcode環境なら `.sk2receipt` が選ばれる。SK1等の別分岐ではレシートデータを要求する。

**ユーザーへの影響と設計判断**　同じ拒否の反復は通信・待機を増やす。一方、拒否を処理済みにすると後日の再同期を失う。別IDは待たせず、時計の巻き戻しで残り時間が5分を超えた場合も再試行できる。レビューで指摘されたエラー定数化と時計補正の両方が実装にある。actorでも `await` の間に別の呼び出しが入れるため、処理中IDが必要になる。

履歴検出器はdelegateが正常に戻ると、今回列挙した未同期ID群をまとめて登録する。各JWSを個別にサーバーで審査した証拠にはならない。リアルタイム更新への同じ待機規則の適用、バックエンドでの署名検証・全件照合、実際の二重請求は未確認。

**上流テストの読解**　[Tests/StoreKitUnitTests/StoreKit2/StoreKit2ObserverModePurchaseDetectorTests.swift L115-L145](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Tests/StoreKitUnitTests/StoreKit2/StoreKit2ObserverModePurchaseDetectorTests.swift#L115-L145) の [`testRejectedReceiptIsNotSyncedAndCooldownSurvivesRecreation()` L115](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Tests/StoreKitUnitTests/StoreKit2/StoreKit2ObserverModePurchaseDetectorTests.swift#L115) は拒否後に検出器を作り直し、同期済み集合が空のまま、300秒経過後に再送可能となることを検査する。[`testDetectUnobservedTransactionsCallsDelegateUnobservedTransactions()` L58-L83](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Tests/StoreKitUnitTests/StoreKit2/StoreKit2ObserverModePurchaseDetectorTests.swift#L58-L83) はJWSの受け渡し、[`testCooldownForAnotherTransactionDoesNotDelayNewTransaction()` L147-L165](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Tests/StoreKitUnitTests/StoreKit2/StoreKit2ObserverModePurchaseDetectorTests.swift#L147-L165) は別ID、[`testClockCorrectionDoesNotExtendReceiptCooldown()` L167-L191](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Tests/StoreKitUnitTests/StoreKit2/StoreKit2ObserverModePurchaseDetectorTests.swift#L167-L191) は時計補正を扱う。[`testConcurrentDetectionsDoNotPostSameTransactionTwice()` L210-L238](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Tests/StoreKitUnitTests/StoreKit2/StoreKit2ObserverModePurchaseDetectorTests.swift#L210-L238) は最初のdelegateを停止し、2回目を先に返して呼び出し総数1を検査する。

**自製品の受入条件（StoreKitテスト案）**

1. SK2の履歴に検証済みTと未検証Uを与え、アクティブ化を連打する。Tの処理中は追加送信0回、Uによる解放0件。7934を返し、検出器再生成後の299秒では保留、300秒で再試行可能、別の検証済みVは待機なしとする。通常の通信断にはこの専用フラグを立てない。
2. Xcodeのローカル試験とApple Sandboxの試験を分ける。後者では署名・アプリ識別子・環境・商品・取引と会員の対応を検証用バックエンドで照合し、不一致・検証不能なら有料API枠を付与しない。履歴処理と通常更新が重なっても台帳の効果は1回に限る。

**iOS／Android共通の原則**　ストアの購入証明、送信中、再試行待ち、事業者の処理完了は別々に管理する。待機条件を取引とエラー種別に限定する。

<a id="pe-0134"></a>

## PE-0134　オフライン購入の情報を保存し、前景復帰で再送する

**領域タグ**　Mobile IAP・オフライン同期・永続化・Swift Concurrency　｜　**重要度**　高　｜　**公開前必須度**　P1

**出典**　[PR #6073](https://github.com/RevenueCat/purchases-ios/pull/6073) ・ [Commit `5f9143563cb4a58e80a7e2905d3c01b5df15e815`](https://github.com/RevenueCat/purchases-ios/commit/5f9143563cb4a58e80a7e2905d3c01b5df15e815) ・ Commit JSON ・ 実装＋テスト

**上流で確認した問題と変更**　決済後、レシート送信が失敗したりプロセスが終了したりすると、StoreKitから再取得できない購入時のOffering・Paywall情報が端末に残る。[Sources/Purchasing/Purchases/Purchases.swift L2145-L2155](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Sources/Purchasing/Purchases/Purchases.swift#L2145-L2155) は前景復帰時に残件同期を起動する。[PurchasesOrchestrator.swift L209-L217](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Sources/Purchasing/Purchases/PurchasesOrchestrator.swift#L209-L217) にも起動時の呼び出しがある。決済ダイアログで一時的にフォーカスが動くたびに更新しないよう `willEnterForeground` を使う。[Sources/Purchasing/Purchases/PurchasesOrchestrator.swift L948-L989](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Sources/Purchasing/Purchases/PurchasesOrchestrator.swift#L948-L989) は遅延を入れてワーカーへ渡し、処理中フラグで同時実行を抑え、**同期開始時の**ユーザーIDを取り込む。

**実コード**　[PurchasesOrchestrator.swift L965-L970](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Sources/Purchasing/Purchases/PurchasesOrchestrator.swift#L965-L970)

```swift
func performCachedTransactionMetadataSync() async {
    guard self.isSyncingCachedTransactionMetadata.getAndSet(true) == false else {
        Logger.debug(Strings.purchase.cached_transaction_metadata_sync_already_in_progress)
        return
    }
    defer { self.isSyncingCachedTransactionMetadata.value = false }
```

**保存と削除の条件**　[Sources/Purchasing/Purchases/TransactionPoster.swift L369-L406](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Sources/Purchasing/Purchases/TransactionPoster.swift#L369-L406) は購入開始、またはOffering・Paywall情報があるとき、既存データを優先しつつ必要なレシートと文脈を送信前に保存する。[Sources/Purchasing/Purchases/LocalTransactionMetadataStore.swift L40-L76](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Sources/Purchasing/Purchases/LocalTransactionMetadataStore.swift#L40-L76) と [LocalTransactionMetadataStore.swift L95-L113](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Sources/Purchasing/Purchases/LocalTransactionMetadataStore.swift#L95-L113) はApplication Support配下の取引別データを読み、読取例外時は該当キーの削除を試みる。取引ID由来のファイル名だけで内容の真正性を保証できない。

| 経路 | 削除する条件 | 残る論点 |
|---|---|---|
| 通常のPOST（[TransactionPoster.swift L416-L428](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Sources/Purchasing/Purchases/TransactionPoster.swift#L416-L428)） | 対象データがあり、オフライン計算ではない成功、または終了可能なエラー | 端末で権限が出ても送信情報は残る |
| 残件の再送（[TransactionPoster.swift L480-L510](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Sources/Purchasing/Purchases/TransactionPoster.swift#L480-L510)、[TransactionPoster.swift L524-L552](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Sources/Purchasing/Purchases/TransactionPoster.swift#L524-L552)） | `.success` 全般、または終了可能なエラー | こちらには同じオフライン除外条件がない。残件経路に端末計算の成功が届くかは未確認 |

**ユーザーへの影響と設計判断**　再送は保存済みレシートを使い、1件ずつ結果を返して失敗後も次へ進む。先頭が遅いと後続も遅れる。元の購入時と再送時でアカウントが変わる場合、所有者を誤るリスクがある。実際の誤付与は未確認。帰属情報の補完が目的であり、[PE-0132](#pe-0132) のストア未完了取引の回収も別途必要になる。

**上流テストの読解**　[Tests/UnitTests/Purchasing/Purchases/TransactionPosterTests.swift L1309-L1351](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Tests/UnitTests/Purchasing/Purchases/TransactionPosterTests.swift#L1309-L1351) の [`testPostRemainingCachedTransactionMetadataContinuesAfterFailure()` L1309](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Tests/UnitTests/Purchasing/Purchases/TransactionPosterTests.swift#L1309) は通信失敗2件を両方試して削除0件とする。[`testPostReceiptDoesNotClearNewMetadataWhenCustomerInfoIsComputedOffline()` L1072-L1095](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Tests/UnitTests/Purchasing/Purchases/TransactionPosterTests.swift#L1072-L1095) は通常POSTの端末計算時に新規情報を保持する。[Tests/StoreKitUnitTests/PurchasesOrchestratorCommonTests.swift L323-L333](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Tests/StoreKitUnitTests/PurchasesOrchestratorCommonTests.swift#L323-L333) の [`testSyncRemainingCachedTransactionMetadataUsesCurrentAppUserID()` L323](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Tests/StoreKitUnitTests/PurchasesOrchestratorCommonTests.swift#L323) は再送に現在のIDを用いることを検査する。ユーザー変更を挟む検査ではない。

**自製品の受入条件（StoreKitテスト案）**

1. テスト用Paywallから月額と追加枠を購入し、送信前・応答喪失後に強制終了。再起動と前景復帰を重ね、一方だけ失敗させる。確認できた分のみ残件から消え、再試行対象が1件、確認後0件になること。取引ID、商品、購入者、表示元をテスト台帳と照合する。
2. Aで保存し、Bで前景復帰する。会員の対応が確定するまでBの残高を増やさず、必要なら再認証へ進める。テスト用の破損1件を混ぜても他の正常な残件は回収できること。回復不能分は検知し、ストア履歴との照合へ送る。

**iOS／Android共通の原則**　ストアから取り直せる購入事実と、アプリが記録しないと失われる購入時の文脈を分ける。再送は処理結果ごとに残件を更新する。

<a id="offline-time"></a>

### 横断検証　オフライン再起動と前景復帰で、どの時刻を比較するか

[PE-0132](#pe-0132) の固定版（#8224）で再確認した。[PE-0134](#pe-0134) の実装から時期が進み、[Sources/Purchasing/Purchases/Purchases.swift L3251-L3275](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Purchasing/Purchases/Purchases.swift#L3251-L3275) の復帰処理はキャッシュ更新と `transactionMetadataSyncHelper.syncIfNeeded` を呼ぶ。[Purchases.swift L3391-L3414](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Purchasing/Purchases/Purchases.swift#L3391-L3414) ではプレビューやカスタム計算の条件があり、対象のCustomerInfoと対応表は古いときに再取得する。タイマーが必ず定刻に動くという保証はない。

| 判定対象 | 上流の実コード | 自製品の境界試験案 |
|---|---|---|
| CustomerInfoを再取得するか | [Sources/Caching/DeviceCache.swift L216-L226](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Caching/DeviceCache.swift#L216-L226)・[DeviceCache.swift L994-L1006](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Caching/DeviceCache.swift#L994-L1006)。本番前景は5分以上、背景は25時間以上、Sandboxは両方5分以上。時刻なしも古い扱い | 前景299秒と300秒、背景24時間59分59秒と25時間でGET回数を比較。前景復帰時の条件を再評価する |
| 商品と権限の対応表を更新するか | [DeviceCache.swift L506-L515](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Caching/DeviceCache.swift#L506-L515)。時刻なし、または25時間**超**で更新対象 | ちょうど25時間とその1秒後を分ける。初回インストール直後に取得できない場合も試す |
| 権限が有効か | [Sources/Purchasing/EntitlementInfo.swift L246-L258](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Purchasing/EntitlementInfo.swift#L246-L258)・[Sources/Identity/CustomerInfo+ActiveDates.swift L20-L38](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Identity/CustomerInfo%2BActiveDates.swift#L20-L38)・[CustomerInfo+ActiveDates.swift L140-L146](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Identity/CustomerInfo%2BActiveDates.swift#L140-L146)。判定時、`requestDate` から3日以内はその日時、超過後は端末現在時刻を基準とし、期限が基準以上なら有効。期限なしは真 | 取得翌日が期限の例で、72時間時点とその直後に情報を再構築する。1か月先まで有効な例も用意し、3日経過だけで失効させない |
| オフラインの情報源 | [`testReturnsCachedCustomerInfo()` L137-L145](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/BackendIntegrationTests/OfflineStoreKitIntegrationTests.swift#L137-L145) はサーバー由来の保存済み情報、[`testOfflineCustomerInfoWithOnePurchase()` L148-L160](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/BackendIntegrationTests/OfflineStoreKitIntegrationTests.swift#L148-L160) はキャッシュを無効化した後の端末計算 | 画面上の「利用可」が同じでも出所、検証結果、最終確認時刻、同期待ち件数を別々に観測する |

**自製品の方針案**　期限のあるサブスクで、ユーザー・環境・検証状態が一致した場合に限り、事前に定めた期間だけ端末内の既存学習教材や過去の食事記録を利用可能にする。端末時刻の逆行や期限不明で猶予を延ばさない。クラウド推論の新規実行と残高加算はオンラインで自社サーバーが認可する。3日はこの版の比較基準であり、自製品の契約上の猶予には採用していない。一般的な更新方針は[RevenueCatのキャッシュ解説](https://www.revenuecat.com/docs/test-and-launch/debugging/caching)も参照。

<a id="pe-0135"></a>

## PE-0135　本文のない304でも署名と保存済み応答を検証する

**領域タグ**　Mobile IAP・Signing・ETag・Trusted Entitlements　｜　**重要度**　致命的　｜　**公開前必須度**　P0

**出典**　[PR #7753](https://github.com/RevenueCat/purchases-ios/pull/7753) ・ [Commit `f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4`](https://github.com/RevenueCat/purchases-ios/commit/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4) ・ Commit JSON ・ 実装＋テスト

**上流で確認した問題と変更**　静的な代替設定のGETで304が返ると、本文がないため署名用データを作る手前で失敗していた。[Sources/Networking/RemoteConfigSignatureContextProvider.swift L30-L50](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Sources/Networking/RemoteConfigSignatureContextProvider.swift#L30-L50) の変更は304に限ってメッセージを `nil` にする。通常の本文欠損は引き続きエラーであり、主経路の204は [RemoteConfigSignatureContextProvider.swift L16-L22](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Sources/Networking/RemoteConfigSignatureContextProvider.swift#L16-L22) で空の `Data()` を返す。これらを同じ空文字に変換しない。

**実コード**　[RemoteConfigSignatureContextProvider.swift L36-L43](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Sources/Networking/RemoteConfigSignatureContextProvider.swift#L36-L43)

```swift
func responsePayloadForSignature(from body: Data?, statusCode: HTTPStatusCode) throws -> Data? {
    guard statusCode != .notModified else {
        return nil
    }

    guard let body else {
        throw RCContainer.Parser.FormatError.missingBody
    }
```

**ユーザーへの影響と設計判断**　既に有効な購入画面の設定を持っていても、再検証が失敗し表示できないリスクがある。逆に、304なら無条件でローカル設定を採用する実装は改ざん済みキャッシュの再利用につながり得る。今回の修正対象はRemote Configであり、Appleの購入JWS、CustomerInfoの署名、端末ストレージの改ざん防止は別の範囲である。

- 同じ版の [Sources/Security/Signing+ResponseVerification.swift L70-L118](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Sources/Security/Signing%2BResponseVerification.swift#L70-L118) は公開鍵と応答条件を確認し、メッセージの抽出、署名・リクエスト日時の確認を行う。検証器にはパス、ヘッダー、nonce、ETag、日時等を渡す。本文がなくても署名検査は残る。
- [Sources/Networking/HTTPClient/ETagManager.swift L159-L166](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Sources/Networking/HTTPClient/ETagManager.swift#L159-L166) は署名要求時に未検証の保存値をETagに使わず、[ETagManager.swift L320-L339](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Sources/Networking/HTTPClient/ETagManager.swift#L320-L339) は `.failed` と `.verifiedOnDevice` を保存対象から外す。一方、[Sources/Identity/CustomerInfoManager.swift L752-L765](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Sources/Identity/CustomerInfoManager.swift#L752-L765) のCustomerInfoは `.failed` や `.notRequested` も保存対象とする。保存されているという理由だけで有料機能を許可できない。
- [Trusted Entitlementsの公式説明](https://www.revenuecat.com/docs/customers/trusted-entitlements)では、情報提供モードの結果にどう対応するかはアプリが決める。上流テストの強制検証モードが自製品で有効か、保存ファイルを再読込するたびに署名を再検査するかは未確認。

**上流テストの読解**

- [Tests/UnitTests/Networking/SignatureVerificationHTTPClientTests.swift L1230-L1262](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Tests/UnitTests/Networking/SignatureVerificationHTTPClientTests.swift#L1230-L1262) の [`testFallbackRemoteConfigNotModifiedResponseUsesVerifiedCachedResponse()` L1230](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Tests/UnitTests/Networking/SignatureVerificationHTTPClientTests.swift#L1230) は既検証の本文を復元し、署名検査1回、メッセージ・nonce・リクエスト本文なし、日時とETagありを検査する。[`testFallbackRemoteConfigNotModifiedResponseWithInvalidSignatureFailsInEnforcedMode()` L1264-L1291](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Tests/UnitTests/Networking/SignatureVerificationHTTPClientTests.swift#L1264-L1291) は不正署名で強制検証が失敗することを確認する。
- [Tests/BackendIntegrationTests/ProductionRemoteConfigIntegrationTests.swift L221-L239](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Tests/BackendIntegrationTests/ProductionRemoteConfigIntegrationTests.swift#L221-L239) の [`testVerifiesNotModifiedFallbackResponseWhenVerificationIsEnforced()` L221](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Tests/BackendIntegrationTests/ProductionRemoteConfigIntegrationTests.swift#L221) は同じ設定を2回取得し、内容の一致と304のログを確認する。別層の [Tests/UnitTests/Identity/CustomerInfoManagerTests.swift L712-L722](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Tests/UnitTests/Identity/CustomerInfoManagerTests.swift#L712-L722) の [`testCachesCustomerInfoWithFailedVerification()` L712](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Tests/UnitTests/Identity/CustomerInfoManagerTests.swift#L712) は検証失敗の情報を保存し再読込できることを検査する。

**自製品の受入条件（StoreKitテスト案）**

1. SK2の有効な月額契約を用意し、検証用の設定配信で署名済み200→正しい304、署名欠落、署名不一致、ローカル本文欠損、別環境のETagを試す。正しい組だけ再利用し、不一致なら再取得を一度試して安全な固定表示へ移る。設定障害で購入済み商品の所有状態を変更しない。
2. CustomerInfoの `.verified`、`.verifiedOnDevice`、`.failed`、`.notRequested` を保存前後で検査する。未検証・失敗を有料APIの許可に使わず、端末検証済みには限定した端末内機能だけを許す。復旧時はサーバーで再認可し、テスト用に変更した端末キャッシュから無料枠が増えないこと。

**iOS／Android共通の原則**　本文の再利用、応答の真正性、機能の利用許可を別々に判定する。キャッシュには検証状態と検証対象を一緒に持たせる。

<a id="pe-0136"></a>

## PE-0136　旧SDKのキャッシュを読み替え、破損と欠損を区別する

**領域タグ**　Mobile IAP・ローカル保存・旧形式・UserDefaults・移行　｜　**重要度**　高　｜　**公開前必須度**　P0

**出典**　[PR #6020](https://github.com/RevenueCat/purchases-ios/pull/6020) ・ [Commit `d3b845c8e5717215619639e4401a5b6f0d5a8746`](https://github.com/RevenueCat/purchases-ios/commit/d3b845c8e5717215619639e4401a5b6f0d5a8746) ・ Commit JSON ・ 実装＋テスト

**上流で確認した問題と変更**　Documents配下のキャッシュがファイル共有設定等により利用者から見える可能性があった。移動先と旧版との互換性が論点になる。[Sources/Caching/DeviceCache.swift L66-L80](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Sources/Caching/DeviceCache.swift#L66-L80) は過去に大きな値でクラッシュ原因となったUserDefaultsの該当キーを除去し、新キャッシュで読めないときに旧ファイルを探す。UserDefaults内の購入者IDを全消去する処理ではない。

**実コード**　[DeviceCache.swift L855-L861](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Sources/Caching/DeviceCache.swift#L855-L861)

```swift
// Try to load from old location
// If decoding of the file from the old location fails, remove it since the file is corrupt
guard let data = try? Data(contentsOf: oldFileURL),
      let value: Value = try? JSONDecoder.default.decode(jsonData: data, logErrors: true) else {
    try? fileManager.removeItem(at: oldFileURL)
    return nil
}
```

**移行の順序とトレードオフ**

1. [DeviceCache.swift L821-L883](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Sources/Caching/DeviceCache.swift#L821-L883) は `Documents/RevenueCat` 内の対象を遅延移行する。ロック取得後に新形式側を再読込し、既に読めれば旧ファイルの削除を試みる。旧値はデコードできてからCaches側へ移す。[DeviceCache.swift L906-L920](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Sources/Caching/DeviceCache.swift#L906-L920) は旧ディレクトリが空か確かめる。
2. 読み取り失敗とデコード失敗は同じ分岐に入り、どちらも旧ファイルの削除を試みる。移行先URLを作れなければ `nil`、移動時に例外が出ても取得済みの値を返す経路がある。今回読めたことと、次回起動後も読めることは別である。
3. [Sources/Networking/HTTPClient/ETagManager.swift L207-L230](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Sources/Networking/HTTPClient/ETagManager.swift#L207-L230) は再取得可能な旧ETagディレクトリを [ETagManager.swift L28-L33](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Sources/Networking/HTTPClient/ETagManager.swift#L28-L33) の初期化時に削除する。[Sources/Misc/Concurrency/SynchronizedLargeItemCache.swift L53-L89](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Sources/Misc/Concurrency/SynchronizedLargeItemCache.swift#L53-L89) の通常読み込みはデコード失敗で `nil` を返す。場所の移動だけで署名や機密性は保証されない。

**ユーザーへの影響と制約**　上書き更新の直後に対応表や商品構成が読めず、オフラインで有料機能が消えたように見える恐れがある。直後の再購入案内は避けたい。旧データの形式互換とKeychainの比較は下表の別の固定版で確認した。#6020でのUserDefaultsからKeychainへの全面移行や、実ユーザーの購入消失は未確認。

**上流テストの読解**

- [Tests/UnitTests/Caching/DeviceCacheTests.swift L965-L1016](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Tests/UnitTests/Caching/DeviceCacheTests.swift#L965-L1016) の [`testMigratesProductEntitlementMappingFromOldDocumentsDirectory()` L965](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Tests/UnitTests/Caching/DeviceCacheTests.swift#L965) は対応表の内容と旧ファイルの消失を照合する。[`testMigrationOnConcurrentReadsIsThreadSafe()` L1116-L1187](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Tests/UnitTests/Caching/DeviceCacheTests.swift#L1116-L1187) は10並列の読み取り後に新ファイルを再読込する。[`testCachedOfferingsContentsRemovesOldUserDefaultsCache()` L446-L460](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Tests/UnitTests/Caching/DeviceCacheTests.swift#L446-L460) はUserDefaultsの旧キー除去を観測する。
- [Tests/UnitTests/Networking/ETagManagerTests.swift L1088-L1117](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Tests/UnitTests/Networking/ETagManagerTests.swift#L1088-L1117) の [`testDeletesOldETagCacheDirectoryFromDocuments()` L1088](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Tests/UnitTests/Networking/ETagManagerTests.swift#L1088) は初期化後の旧ETag削除、[Tests/UnitTests/Caching/SynchronizedLargeItemCacheTests.swift L95-L105](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Tests/UnitTests/Caching/SynchronizedLargeItemCacheTests.swift#L95-L105) の [`testValueReturnsNilWhenDecodingFails()` L95](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Tests/UnitTests/Caching/SynchronizedLargeItemCacheTests.swift#L95) は通常キャッシュのデコード失敗を扱う。旧ファイル移動中の電源断を実証する検査ではない。

**自製品の受入条件（StoreKitテスト案）**

1. 旧版で匿名／ログイン済みの2通りの購入を作成し、同一Bundle ID・同一データ領域に新版を上書きする。初回をオフラインで起動し、正常、旧新共存、破損、空き容量不足、移動途中の強制終了、同時読込を試す。クラッシュ0、別会員への付与0、再起動2回目も同じ帰属、復旧後に復元操作や再購入をしなくても台帳と一致すること。
2. 自社で認証情報をKeychainに移す場合は、新領域に書き込み、読み戻しと本人照合が済んでから旧値を除去する。一時的なアクセス不能を新規ユーザーに変換しない。失敗後の再実行、旧アプリへの切り戻し、端末交換で処理が重複しないことを検査する。

**iOS／Android共通の原則**　再取得できる情報、本人識別、未処理購入で移行・削除方針を変える。アップデートをまたいだ二度目の起動までを移行試験に含める。

### 横断検証　更新後に同じ会員として復帰できるか

| 保存対象と参照版 | 上流で確認できる挙動 | 失敗時に自製品で確かめること |
|---|---|---|
| CustomerInfo（[PE-0132](#pe-0132)、#8224） | [Sources/Identity/CustomerInfo.swift L386-L398](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Identity/CustomerInfo.swift#L386-L398) はスキーマ2・3を許可する。[CustomerInfo.swift L548-L559](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Identity/CustomerInfo.swift#L548-L559) は検証フィールド欠落を `.notRequested` と読む。[CustomerInfoManager.swift L245-L265](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Identity/CustomerInfoManager.swift#L245-L265) は非互換・デコード失敗でthrowする | 古い検証状態を自動昇格しない。キャッシュ破損で本人情報まで初期化しない |
| テストの期待値（同版） | [`testCachedCustomerInfoParsesVersion2()` L533-L568](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/UnitTests/Identity/CustomerInfoManagerTests.swift#L533-L568) は2の読込成功。[`testCachedCustomerInfoReturnsNilIfDifferentSchema()` L488-L531](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/UnitTests/Identity/CustomerInfoManagerTests.swift#L488-L531) は関数名に `ReturnsNil` とあるが、実際には例外と非互換メッセージを検査する | 欠損と不正データは別の件数で記録し、オンライン復帰で再取得する |
| Keychain（[PE-0137](#pe-0137)、#7758の既存コード） | [Sources/Security/Keychain.swift L214-L258](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Security/Keychain.swift#L214-L258) は `errSecItemNotFound` のみ `nil`、その他の失敗はthrow。追加時の重複は更新する。[Tests/StoreKitUnitTests/KeychainTests.swift L121-L138](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/StoreKitUnitTests/KeychainTests.swift#L121-L138) の [`testReadItemReturnsNilForNonExistentIdentifier()` L121-L123](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/StoreKitUnitTests/KeychainTests.swift#L121-L123) と [`testSaveItemOverwritingExistingItemDoesNotCreateDuplicate()` L167-L174](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/StoreKitUnitTests/KeychainTests.swift#L167-L174) が不在と上書きを検査する | アクセス不能・属性の変更・新旧値の競合をテスト用ストレージで再現する。秘密値や生レシートを記録せず結果だけ監視する |

この表は保存機構ごとの比較である。Keychainに課金台帳やCustomerInfo本体を置いているという根拠には使えない。

<a id="pe-0137"></a>

## PE-0137　ログイン前の購入・復元結果を次のユーザーに渡さない

**領域タグ**　Mobile IAP・認証・購入と復元・リクエスト合流　｜　**重要度**　致命的　｜　**公開前必須度**　P0

**出典**　[PR #7758](https://github.com/RevenueCat/purchases-ios/pull/7758) ・ [Commit `747250d1f82ea637e807085037cf47d0c8c9cbda`](https://github.com/RevenueCat/purchases-ios/commit/747250d1f82ea637e807085037cf47d0c8c9cbda) ・ Commit JSON ・ 実装＋テスト

**上流で確認した問題と変更**　匿名AのCustomerInfo取得が待ち行列にある間にBの `logIn` が完了すると、Aの応答がBの情報に混ざるという報告があった。家族共用端末なら、別会員のPro表示や、支払済み会員が無料状態へ戻るリスクがある。修正は取得、レシート送信、通知の各段階を扱う。

1. **合流時**　[Sources/Networking/CustomerAPI.swift L39-L61](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Networking/CustomerAPI.swift#L39-L61) と [CustomerAPI.swift L172-L184](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Networking/CustomerAPI.swift#L172-L184) でGETとPOST双方のcallbackにIDを保持する。[Sources/Networking/Caching/CustomerInfoCallback.swift L41-L58](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Networking/Caching/CustomerInfoCallback.swift#L41-L58) は同じユーザーの処理中POSTにだけGETを追加する。別ユーザーには別の要求を発行する。
2. **送信時**　[Sources/Purchasing/Purchases/PurchasesOrchestrator.swift L1654-L1668](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Purchasing/Purchases/PurchasesOrchestrator.swift#L1654-L1668) はSK2更新のPOST直前にIDを取り込み、そのIDで結果を扱う。復元を含む同期はSK1で [PurchasesOrchestrator.swift L1857-L1866](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Purchasing/Purchases/PurchasesOrchestrator.swift#L1857-L1866)・[PurchasesOrchestrator.swift L1901-L1914](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Purchasing/Purchases/PurchasesOrchestrator.swift#L1901-L1914)、SK2で [PurchasesOrchestrator.swift L1922-L1935](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Purchasing/Purchases/PurchasesOrchestrator.swift#L1922-L1935)・[PurchasesOrchestrator.swift L2013-L2041](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Purchasing/Purchases/PurchasesOrchestrator.swift#L2013-L2041) が開始時のIDを引き回す。
3. **保存・通知時**　[Sources/Identity/CustomerInfoManager.swift L268-L286](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Identity/CustomerInfoManager.swift#L268-L286) は元のIDに保存できる。[CustomerInfoManager.swift L359-L399](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Identity/CustomerInfoManager.swift#L359-L399) は現在IDが取得でき、かつ異なるとき、最終通知値の更新とobserver通知を見送る。現在IDの読込をロックの外に出している点は [PE-0138](#pe-0138) とつながる。

**実コード**　[CustomerInfoCallback.swift L52-L58](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Networking/Caching/CustomerInfoCallback.swift#L52-L58)

```swift
private func callbacks(ofType type: NetworkOperation.Type, appUserID: String) -> [T] {
    return self
        .cachedCallbacksByKey
        .lazy
        .flatMap(\.value)
        .filter { $0.source == type && $0.appUserID == appUserID }
}
```

**設計判断と制約**　Aの呼び出し元にAの結果を返すことと、現在のBの画面にAの結果を出さないことを両立させている。現在IDの取得から非同期通知の実行までには時間差がある。A→B→AのようにIDが元へ戻る場合や、別の通知経路、サーバーの購入移管方針まで守れるかは未確認。

**上流テストの読解**

- [Tests/BackendIntegrationTests/OtherIntegrationTests.swift L196-L261](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/BackendIntegrationTests/OtherIntegrationTests.swift#L196-L261) の [`testAnonymousCustomerInfoArrivingAfterLogInDoesNotReplaceLoggedInUser()` L196](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/BackendIntegrationTests/OtherIntegrationTests.swift#L196) は一度ログインしてログアウトし、匿名状態で要求をせき止める。再ログイン完了後に匿名GETが始まった順序をログで検査し、匿名側の戻り値・delegate・現在キャッシュを別々に照合する。
- [Tests/StoreKitUnitTests/PurchasesOrchestratorSK2Tests.swift L1034-L1055](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/StoreKitUnitTests/PurchasesOrchestratorSK2Tests.swift#L1034-L1055) の [`testSK2TransactionListenerCachesCustomerInfoForUserThatPostedReceiptIfUserChanges()` L1034](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/StoreKitUnitTests/PurchasesOrchestratorSK2Tests.swift#L1034) はPOST中にユーザーを変更する。[Tests/UnitTests/Identity/CustomerInfoManagerTests.swift L774-L786](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/UnitTests/Identity/CustomerInfoManagerTests.swift#L774-L786) の [`testCacheCustomerInfoDoesNotSendToDelegateIfAppUserIDIsNotCurrent()` L774](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/UnitTests/Identity/CustomerInfoManagerTests.swift#L774) は旧IDへの保存と通知抑制を併せて確認する。
- [Tests/UnitTests/Networking/Backend/BackendGetCustomerInfoTests.swift L50-L97](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/UnitTests/Networking/Backend/BackendGetCustomerInfoTests.swift#L50-L97) の [`testGetCustomerInfoIsAppendedToInFlightPostReceiptForSameUser()` L50-L67](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/UnitTests/Networking/Backend/BackendGetCustomerInfoTests.swift#L50-L67) と [`testGetCustomerInfoIsNotAppendedToInFlightPostReceiptForDifferentUser()` L69-L97](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/UnitTests/Networking/Backend/BackendGetCustomerInfoTests.swift#L69-L97) は同一人物ならHTTP 1回、別人なら2回という対照試験になっている。

**自製品の受入条件（StoreKitテスト案）**

1. 購入・復元・CustomerInfo取得の3経路でAの応答を保留し、`logOut` →Bの `logIn` →Aの応答解放を再現する。旧リクエストに紐づく処理だけがAを受け取り、BのUI・保存領域・有料API認可・推論残高へのA由来の反映は0件とする。
2. A→B→A、通知をメインキューに積んだ後の切替、匿名と既存会員の統合も試す。アプリ側で要求開始時のセッション世代と描画時の世代を比較し、ログインが曖昧ならサーバーで帰属が確定するまで再確認中にする。

**iOS／Android共通の原則**　非同期処理は「誰の要求だったか」を持ち回る。キャッシュの所有者と、今その応答を表示してよい相手を独立に検証する。

<a id="pe-0138"></a>

## PE-0138　UserDefaultsの書き込み中に購入画面を固めない

**領域タグ**　Mobile IAP・デッドロック・Atomic・メインスレッド　｜　**重要度**　高　｜　**公開前必須度**　P0

**出典**　[PR #6276](https://github.com/RevenueCat/purchases-ios/pull/6276) ・ [Commit `5f7ebdb33add0232f89bdeae6643bbf205722309`](https://github.com/RevenueCat/purchases-ios/commit/5f7ebdb33add0232f89bdeae6643bbf205722309) ・ Commit JSON ・ 実装＋テスト

**上流で確認した問題と変更**　PRの再現説明では、背景処理がCustomerInfoManagerのロックを取り、DeviceCacheからUserDefaultsを更新中にメインスレッドとの同期を待つ。メイン側が同じロックを必要とする読み取りに入ると、互いに進めなくなる。決済済みなのに完了画面が止まり、再起動や再試行を誘うリスクがある。発生頻度と実際の再購入件数は未確認。

**修正後の責務**　[Sources/Identity/CustomerInfoManager.swift L22-L34](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Sources/Identity/CustomerInfoManager.swift#L22-L34) で `DeviceCache` を `Atomic<Data>` の外の参照に移し、[CustomerInfoManager.swift L239-L245](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Sources/Identity/CustomerInfoManager.swift#L239-L245)・[CustomerInfoManager.swift L267-L279](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Sources/Identity/CustomerInfoManager.swift#L267-L279) で直接読み書きする。[CustomerInfoManager.swift L664-L690](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Sources/Identity/CustomerInfoManager.swift#L664-L690) の同期対象は直前の通知値とobserver辞書。[CustomerInfoManager.swift L354-L362](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Sources/Identity/CustomerInfoManager.swift#L354-L362) は通知先を取り出して非同期でメインへ渡す。[Sources/Caching/DeviceCache.swift L71](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Sources/Caching/DeviceCache.swift#L71) のOffering用言語設定も個別のAtomicになった（[DeviceCache.swift L221-L226](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Sources/Caching/DeviceCache.swift#L221-L226)、[DeviceCache.swift L250-L257](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Sources/Caching/DeviceCache.swift#L250-L257)）。

**実コード**　[CustomerInfoManager.swift L269-L270](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Sources/Identity/CustomerInfoManager.swift#L269-L270)

```swift
let jsonData = try JSONEncoder.default.encode(customerInfo)
self.deviceCache.cache(customerInfo: jsonData, appUserID: appUserID)
```

**設計判断とトレードオフ**　DeviceCache自身で同期する前提に立ち、外側のロックを永続化の完了まで保持する必要をなくす。一方、読み出し・書き込み・通知を束ねた単一トランザクションは得られない。並行して古い応答が届くときは [PE-0137](#pe-0137) の本人照合や [PE-0139](#pe-0139) の世代管理が別に必要になる。

**上流テストの読解**　[Tests/UnitTests/Identity/CustomerInfoManagerTests.swift L105-L165](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Tests/UnitTests/Identity/CustomerInfoManagerTests.swift#L105-L165) の [`testConcurrentCacheWriteAndReadDoesNotDeadlock()` L105](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Tests/UnitTests/Identity/CustomerInfoManagerTests.swift#L105) はキャッシュ書き込みをセマフォで止めたまま他スレッドから事前の値を読み、3秒以内の読取完了と非nilを検査している。[Tests/UnitTests/Misc/SynchronizedUserDefaultsTests.swift L69-L116](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Tests/UnitTests/Misc/SynchronizedUserDefaultsTests.swift#L69-L116) の [`testNoDeadlockWhenWritingFromBackgroundAndReadingFromMain()` L69](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Tests/UnitTests/Misc/SynchronizedUserDefaultsTests.swift#L69) はメインキューに変更通知を登録するが、ハング時にもタイムアウトできるよう読取自体は背景スレッドで実行する。メインUIの応答性を直接測った試験ではない。

**自製品の受入条件（StoreKitテスト案）**

1. 購入成功または復元直後に、保存アダプターを明示的な信号で一時停止する。旧キャッシュの読取、購読画面の閉じる操作、変更通知内での再読込を並行実行する。書き込みを解放する前に旧値読取が3秒以内に返り、UIイベントを処理できること。3秒はこの回帰試験の監視上限とする。
2. 書き込みの成功・失敗・再入の各順序を試し、必ず待機を解放する。成功後の再取得で最新の権限に収束し、同一取引の加算は1回。障害時はスレッドの待機関係とステップ名だけを採取し、会員情報は残さない。

**iOS／Android共通の原則**　メモリ内の状態変更に必要な時間だけロックを持つ。保存処理や外部コールバックが止まっても読み取りが進むことを検査する。

<a id="pe-0139"></a>

## PE-0139　商品取得を共有しても、呼び出しごとの商品集合を守る

**領域タグ**　Mobile IAP・Request Coalescing・キャッシュ無効化・競合　｜　**重要度**　高　｜　**公開前必須度**　P1

**出典**　[PR #8084](https://github.com/RevenueCat/purchases-ios/pull/8084) ・ [Commit `ed0fd063a3f0aad467a9cc646fc0f441e84c1861`](https://github.com/RevenueCat/purchases-ios/commit/ed0fd063a3f0aad467a9cc646fc0f441e84c1861) ・ PR JSON ・ 実装＋テスト

**上流で確認した問題と変更**　商品要求の途中でキャッシュを消しても遅い応答が古い商品を詰め直し、要求を共有した人には別の呼び出し元のキャッシュ済み商品まで返り得た。[Sources/Purchasing/CachingProductsManager.swift L80-L109](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Sources/Purchasing/CachingProductsManager.swift#L80-L109) は商品辞書、待機中の完了処理、世代を一つのAtomicに置く。[CachingProductsManager.swift L116-L136](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Sources/Purchasing/CachingProductsManager.swift#L116-L136) は正規化したIDから手元にない集合を作り、同じ世代でそのすべてを含む要求にだけ合流する。

**実コード**　[CachingProductsManager.swift L124-L128](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Sources/Purchasing/CachingProductsManager.swift#L124-L128)

```swift
let requestKey = RequestKey(identifiers: missing, generation: state.generation)
let existingKey = state.completionsByRequest.keys.first {
    $0.generation == requestKey.generation && $0.identifiers.isSuperset(of: missing)
}
let key = existingKey ?? requestKey
```

**具体例とユーザーへの影響**　月額Mと年額Yを取得中、別画面がYだけを要求したら、下層の呼び出しは1回でよい。返すのは最初の画面にM・Y、別画面にはYだけ。さらに各画面に既にある別商品は各自の結果にだけ足す。ここが崩れると、購入対象外のプランや古い価格を表示しかねない。確定金額に実害があったかは未確認。

**設計判断とトレードオフ**　[CachingProductsManager.swift L150-L158](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Sources/Purchasing/CachingProductsManager.swift#L150-L158) は現世代と一致した成功だけを再保存し、待機者を辞書から除いてロック外で全員に結果を返す。[CachingProductsManager.swift L166-L171](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Sources/Purchasing/CachingProductsManager.swift#L166-L171) は世代を進め商品を消すが旧要求の完了先を残す。古い呼び出し元には古い結果が届くため、画面側でも注文直前に選択を確認する。PRはSK1の下層取得処理の無効化・再試行まで変更していない。

**上流テストの読解**　[Tests/UnitTests/Purchasing/CachingProductsManagerTests.swift L289-L304](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Tests/UnitTests/Purchasing/CachingProductsManagerTests.swift#L289-L304) の [`testSubsetSharesInFlightRequestAndOnlyReceivesRequestedProducts()` L289](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Tests/UnitTests/Purchasing/CachingProductsManagerTests.swift#L289) が包含関係、[`testSharedRequestPreservesEachCallersCachedProducts()` L341-L359](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Tests/UnitTests/Purchasing/CachingProductsManagerTests.swift#L341-L359) が個別のキャッシュ済み商品を検査する。[`testOldResponseDoesNotOverwriteProductsFetchedAfterClearingCache()` L365-L367](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Tests/UnitTests/Purchasing/CachingProductsManagerTests.swift#L365-L367) と [CachingProductsManagerTests.swift L409-L434](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Tests/UnitTests/Purchasing/CachingProductsManagerTests.swift#L409-L434) は新応答を先に返し、旧呼び出しも完了したうえで次回キャッシュが新商品であることを検査する。[`testFailedSharedRequestCompletesAllCallersAndCanBeRetried()` L369-L389](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Tests/UnitTests/Purchasing/CachingProductsManagerTests.swift#L369-L389) は共有失敗後の再試行も扱う。

**自製品の受入条件（StoreKitテスト案）**

1. ストア商品取得に遅延を入れ、{M,Y}→{Y}、{M,Y}→{Y,Z}、キャッシュ済み商品だけが異なる2要求を発行する。最初の例は下層1回、部分重複だけなら不足分を落とさないこと。応答成功・失敗・空集合で各完了処理は1回、失敗後も再取得可能とする。
2. 商品取得中にストア地域を切り替え、キャッシュを破棄し、新応答→旧応答の順で返す。現画面の通貨・価格・SKUを巻き戻さない。購入ボタンを連打しても購入開始は1回とし、取得の合流とは別に独立した取引の再購入も試す。

**iOS／Android共通の原則**　読み取りの共有は各呼び出し元の結果集合を保つことが前提になる。世代が変わったら過去の応答に現在のキャッシュを書かせない。

### 横断検証　「二重」の意味を操作ごとに決める

[PE-0137](#pe-0137) の固定版（#7758）にある関連実装を比較した。以下はこのPRで全機能を新設したという意味ではない。

| 同時に来た操作 | コードが制御する範囲 | 自製品で観測する値 |
|---|---|---|
| 同一商品の購入完了callback登録 | [PurchasesOrchestrator.swift L1786-L1814](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Purchasing/Purchases/PurchasesOrchestrator.swift#L1786-L1814) はこの登録経路で既に同じ商品があれば `operationAlreadyInProgressError` を返す | 決済UIの起動数と購入意図の数。全購入経路への適用は未確認 |
| SK2の購入POSTとキュー更新 | [PurchasesOrchestrator.swift L806-L822](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Purchasing/Purchases/PurchasesOrchestrator.swift#L806-L822) は商品ごとのタスクを登録し、自分と同じタスクだけを終了時に除去。[PurchasesOrchestrator.swift L1619-L1635](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Purchasing/Purchases/PurchasesOrchestrator.swift#L1619-L1635) と [PurchasesOrchestrator.swift L1108-L1117](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Purchasing/Purchases/PurchasesOrchestrator.swift#L1108-L1117) は既知の更新を除き同一商品の先行購入を待つ | [`testQueueTransactionWaitsForInFlightPurchaseReceiptPostForSameProduct()` L1824-L1890](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/StoreKitUnitTests/PurchasesOrchestratorSK2Tests.swift#L1824-L1890) の期待値は `[.purchase, .queue]` の順で2件。先行側にOfferingがある |
| 同じ取引の複数経路からの到着 | 上記は順序と待機者の制御。自社の残高台帳や課金サーバーの実装は対象外 | 同一取引の付与数は1件。別IDの正規再購入・更新は消さない |

商品情報の取得回数、レシートのHTTP回数、実際に購入した取引数、利用枠を加算した回数を別の列に記録する。

<a id="pe-0140"></a>

## PE-0140　429の再試行とStoreKitによる再配信を別々に数える

**領域タグ**　Mobile IAP・HTTP・再試行・バックオフ・冪等性　｜　**重要度**　高　｜　**公開前必須度**　P0

**出典**　[PR #8213](https://github.com/RevenueCat/purchases-ios/pull/8213) ・ [Commit `ea3596122d10cfc4b7aaf49587d9ff0a30526fa8`](https://github.com/RevenueCat/purchases-ios/commit/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8) ・ PR・Commit両JSON ・ テストのみ

**上流で確認した問題と変更**　SK1で429を返し続ける結合テストが、キュー再配信による別要求まで数えていた。以前は `/v1/receipts` の総数が4という期待値だった。[Tests/BackendIntegrationTests/StoreKitIntegrationTests.swift L1162-L1199](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Tests/BackendIntegrationTests/StoreKitIntegrationTests.swift#L1162-L1199) は `initiation_source == "purchase"` の最初のnonceを保持し、そのnonceに属する `X-Retry-Count` の列だけを検査する。nonceはここでは試験用の相関情報であり、事業者の台帳の一意キーは取引IDである。

**実コード**　[StoreKitIntegrationTests.swift L1197-L1198](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Tests/BackendIntegrationTests/StoreKitIntegrationTests.swift#L1197-L1198)

```swift
expect(purchaseRequest.value.nonce).toNot(beNil())
expect(purchaseRequest.value.retryCounts) == ["0", "1", "2", "3"]
```

**同じ版における失敗分類**　[Sources/Networking/Operations/PostReceiptDataOperation.swift L115-L120](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Sources/Networking/Operations/PostReceiptDataOperation.swift#L115-L120) はレシートPOSTを再試行可能にする。[Sources/Networking/HTTPClient/HTTPClient.swift L41-L57](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Sources/Networking/HTTPClient/HTTPClient.swift#L41-L57)、[HTTPClient.swift L1127-L1166](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Sources/Networking/HTTPClient/HTTPClient.swift#L1127-L1166)、[HTTPClient.swift L1169-L1203](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Sources/Networking/HTTPClient/HTTPClient.swift#L1169-L1203) のステータス別再試行と、[HTTPClient.swift L700-L718](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Sources/Networking/HTTPClient/HTTPClient.swift#L700-L718)・[HTTPClient.swift L1092-L1111](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Sources/Networking/HTTPClient/HTTPClient.swift#L1092-L1111) の代替ホスト試行を分けて読む。

| 入力 | その場の処理 | 読み違えやすい点 |
|---|---|---|
| 再試行可能な要求で429 | 既定の対象コードは429だけ。`Is-Retryable: false` なら止める。待機は数値の `Retry-After` を0〜3,600秒に制限し、なければ0／0.75／3秒 | 初回＋最大3回。固定列であり、この実装から指数バックオフやジッターは確認できない |
| 503、接続先のDNS障害、タイムアウト | 一時的で端末側の通信不能でなく、代替ホストがあればそちらを試せる | 署名失敗・デコード失敗はこの対象外。端末自体が圏外なら接続先変更を抑える（[Sources/Networking/HTTPClient/NetworkError.swift L275-L325](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Sources/Networking/HTTPClient/NetworkError.swift#L275-L325)） |
| 400・401・403等 | 既定の429再試行には入らない | 再認証など個別経路と区別。すべての4xxに同じ待機を課さない |

**ユーザーへの影響と設計判断**　処理中のまま連打を促すと別の購入を起こす危険がある。[Sources/Error Handling/BackendError.swift L210-L217](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Sources/Error%20Handling/BackendError.swift#L210-L217)・[NetworkError.swift L235-L262](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Sources/Networking/HTTPClient/NetworkError.swift#L235-L262)・[Sources/Networking/HTTPClient/HTTPStatusCode.swift L94-L109](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Sources/Networking/HTTPClient/HTTPStatusCode.swift#L94-L109) では `.errorResponse` の非5xxは `finishable` になり得る。HTTPの再試行可否と、取引を終了できるかは別の判定である。上限到達後の実際のStoreKitキュー状態、バックエンドの一意制約、二重請求の有無はこのテストからは未確認。

**上流テストの読解**　[`testVerifyPurchaseDoesntGrantEntitlementsAfter429RetriesExhausted()` L1162-L1199](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Tests/BackendIntegrationTests/StoreKitIntegrationTests.swift#L1162-L1199) が直接確認するのはエラーと試行列で、失敗後の全権限を再取得して残高を検査してはいない。[`testVerifyPurchaseGrantsEntitlementsThroughOnRetryAfter429()` L1132-L1160](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Tests/BackendIntegrationTests/StoreKitIntegrationTests.swift#L1132-L1160) は429を2回返した後に成功する対照例。[Tests/UnitTests/Networking/HTTPClientTests.swift L3886-L3909](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Tests/UnitTests/Networking/HTTPClientTests.swift#L3886-L3909) の [`testCorrectDelaysAreSentToOperationDispatcherForRetries()` L3886](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Tests/UnitTests/Networking/HTTPClientTests.swift#L3886) は既定の待機列、[`testUses1hourBackoffIfServerProvidedBackoffIsGreaterThan1hour()` L3815-L3828](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Tests/UnitTests/Networking/HTTPClientTests.swift#L3815-L3828) は上限、[`testDoesNotIncrementRetryCountOnHostRetry()` L4404-L4414](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Tests/UnitTests/Networking/HTTPClientTests.swift#L4404-L4414) は代替ホスト試行時のカウンタを扱う。

**自製品の受入条件（StoreKitテスト案）**

1. SK1の購入とキュー再配信を重ね、429連続、429→200、再試行禁止、400、503、通信断、サーバー確定後の応答喪失を別々に注入する。論理要求ごとの試行列・接続先の変更・ストア取引ID・台帳を突合し、同一取引の課金効果は最大1回、帰属未確定時の追加枠付与は0回とする。
2. 自社が所有する再送ワーカーで指数バックオフを採用する例では、初回再送を `n=0` とし、`0〜min(30秒, 1秒×2^n)` の一様乱数で分散させる。サーバーの待機指定を尊重し、画面の待機予算を超えたら保留へ移す。擬似時計と固定乱数で上限・終了条件を確認する。SDK内の再試行中にアプリが購入を再発行しないこと。

**iOS／Android共通の原則**　ストア再配信、同一HTTP要求の再送、接続先変更、利用者による再購入を区別する。通信回数と付与回数に別々の上限を設ける。

<a id="pe-0141"></a>

## PE-0141　障害時に保存したOfferingを使える条件を絞る

**領域タグ**　Mobile IAP・Offering・ネットワーク障害・フォールバック　｜　**重要度**　高　｜　**公開前必須度**　P1

**出典**　[PR #5707](https://github.com/RevenueCat/purchases-ios/pull/5707) ・ [Commit `d11c054407df364a4f9e529fe2330fd12277b1d8`](https://github.com/RevenueCat/purchases-ios/commit/d11c054407df364a4f9e529fe2330fd12277b1d8) ・ Commit JSON ・ 実装＋テスト

**上流で確認した問題と変更**　PRの説明では従来のディスク代替は主に5xx向けで、DNS障害や応答のデコード失敗で表示できるはずの商品を失っていた。[Sources/Networking/HTTPClient/NetworkError.swift L233-L259](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Sources/Networking/HTTPClient/NetworkError.swift#L233-L259) はHTTPエラー応答のコードがあればサーバーエラー時だけ、コードを取り出せない列挙値なら `true` にする。[Sources/Error Handling/BackendError.swift L287-L297](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Sources/Error%20Handling/BackendError.swift#L287-L297) はネットワーク以外のBackendErrorも既定で許可する。

**実コード**　[NetworkError.swift L253-L259](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Sources/Networking/HTTPClient/NetworkError.swift#L253-L259)

```swift
var shouldFallBackToCachedOfferings: Bool {
    if let errorStatusCode {
        return errorStatusCode.isServerError
    } else {
        return true
    }
}
```

**商品画面の復旧経路**　[Sources/Purchasing/OfferingsManager.swift L119-L146](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Sources/Purchasing/OfferingsManager.swift#L119-L146) が失敗理由を判定し、[OfferingsManager.swift L193-L224](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Sources/Purchasing/OfferingsManager.swift#L193-L224) は当人のディスクデータから再構築できた場合にメモリへ戻して即座に古い扱いにする。再構築できなければ元のエラーを処理する。[OfferingsManager.swift L232-L267](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Sources/Purchasing/OfferingsManager.swift#L232-L267) は商品ID空・取得商品ゼロを拒否し、一部欠損時は取得方針で分ける。[OfferingsManager.swift L74-L106](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Sources/Purchasing/OfferingsManager.swift#L74-L106) の既存メモリ先行返却は別経路である。

**ユーザーへの影響とトレードオフ**　通信が不安定でも比較画面を表示できる。一方、古い価格・対象外キャンペーンが残るリスクがある。特にこの版の `.signatureVerificationFailed` はステータスなし側に含まれる。この分岐が許すのは保存済みOfferingの参照で、壊れた新応答の採用や購入権限の付与を許す根拠にはならない。保存物の由来や再読込での完全性再検査はここでは未確認。

**上流テストの読解**

- [Tests/UnitTests/Networking/NetworkErrorTests.swift L321-L360](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Tests/UnitTests/Networking/NetworkErrorTests.swift#L321-L360) の [`testShouldFallBackToCachedOfferingsTrue()` L321-L342](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Tests/UnitTests/Networking/NetworkErrorTests.swift#L321-L342) と [`testShouldFallBackToCachedOfferingsFalse()` L344-L360](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Tests/UnitTests/Networking/NetworkErrorTests.swift#L344-L360) で、DNS・デコード・署名失敗・555等は許可、400系・認証エラー・404・429は不許可となる。[PE-0140](#pe-0140) の429再試行と判定目的が異なる。
- [Tests/BackendIntegrationTests/CachedOfferingsUsageIntegrationTest.swift L17-L71](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Tests/BackendIntegrationTests/CachedOfferingsUsageIntegrationTest.swift#L17-L71) の [`testCachedOfferingsAreUsedWhenCachedOfferingsExistsAndServerErrorWith5xx()` L19-L29](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Tests/BackendIntegrationTests/CachedOfferingsUsageIntegrationTest.swift#L19-L29) はリセット後のディスク由来と同じ内容、[`testCachedOfferingsAreNotUsedWhenCachedOfferingsExistsServerReturns4xx()` L44-L71](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Tests/BackendIntegrationTests/CachedOfferingsUsageIntegrationTest.swift#L44-L71) は401での失敗を確認する。[`testCachedOfferingsAreUsedWhenCachedOfferingsExistsAndServerCannotBeReached()` L31-L42](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Tests/BackendIntegrationTests/CachedOfferingsUsageIntegrationTest.swift#L31-L42) も前者と同じ `serverDown()` を使うため、この名前だけで実際の圏外試験済みとは言えない。

**自製品の受入条件（StoreKitテスト案）**

1. 有効な商品情報を取得後、コールド起動とメモリ保持中を分け、503・DNS・401・403・429・署名不一致・ディスク欠損を注入する。表示へ戻せるのは本人、環境、地域、検証状態、鮮度が確かめられた既存設定だけ。認証拒否時は古い購入導線を止め、再認証を案内する。
2. `.storekit` の商品を一部または全部取り除く。価格と期間をストアで照合できない商品は購入不可とし、再読込・復元・閉じる操作を残す。既購入者の権限は商品一覧の取得失敗で消さない。復旧後に新構成で画面と購入先が一致すること。

**iOS／Android共通の原則**　販売設定を表示できる条件と、購入を許可する条件を分離する。障害時の代替表示には出所・期限・復帰経路を持たせる。

<a id="pe-0142"></a>

## PE-0142　iOS 16でシートを閉じても購入プランをすり替えない

**領域タグ**　Mobile IAP・旧iOS・SwiftUI・Paywall・商品選択　｜　**重要度**　致命的　｜　**公開前必須度**　P0

**出典**　[PR #8226](https://github.com/RevenueCat/purchases-ios/pull/8226) ・ [Commit `05faffdd81dc5aa7750841468ccc55c8a0d16a90`](https://github.com/RevenueCat/purchases-ios/commit/05faffdd81dc5aa7750841468ccc55c8a0d16a90) ・ PR JSON ・ 実装＋テスト

**上流で確認した問題と変更**　PRはiOS 16でシートを閉じた後のパッケージ再選択が正しく動かないと報告した。[RevenueCatUI/Templates/V2/EnvironmentObjects/PlanSelectionDefaultPackage.swift L24-L40](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/RevenueCatUI/Templates/V2/EnvironmentObjects/PlanSelectionDefaultPackage.swift#L24-L40) のコメントはiOS 17未満の `onChange` が前の描画時の環境値を捕捉する点を挙げる。表示可否を `Bool` から `() -> Bool` に変え、実際に選択を調整するときに評価する。

**実コード**　[PlanSelectionDefaultPackage.swift L24-L28](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/RevenueCatUI/Templates/V2/EnvironmentObjects/PlanSelectionDefaultPackage.swift#L24-L28)

```swift
/// Checks whether the current selection has a card that can render in its owning scope.
/// Evaluate lazily because pre-iOS 17 `onChange` closures capture the previous render's environment.
private struct SelectedPackageIsVisibleKey: EnvironmentKey {
    static let defaultValue: () -> Bool = { true }
}
```

**手動選択を守る経路**　[RevenueCatUI/Templates/V2/PaywallsV2View.swift L751-L759](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/RevenueCatUI/Templates/V2/PaywallsV2View.swift#L751-L759) が現在の選択とオファー資格から表示の可能性を調べ、[PaywallsV2View.swift L826-L843](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/RevenueCatUI/Templates/V2/PaywallsV2View.swift#L826-L843) は関数を環境に渡す。シートが閉じたときや資格の読込状態が変わったときに再評価する。[RevenueCatUI/Templates/V2/Components/Tabs/TabsComponentView.swift L252-L284](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/RevenueCatUI/Templates/V2/Components/Tabs/TabsComponentView.swift#L252-L284) は手動選択・親の所有・表示可否等の条件がそろえば、タブの選択で親を上書きせずに戻る。シート表示中の再選択も抑止する。

**ユーザーへの影響と設計判断**　月額を選んで年額の案内だけ見た人が、閉じた瞬間に意図しないプランへ誘導されるリスクがある。資格判定が後から届く場合、古い選択を常に保存するだけでは、既に購入対象外の商品も残ってしまう。修正は選択状態の再評価に関するもので、ストアへの発注、価格、実際の誤課金は未確認。

**上流テストの読解**　[Tests/RevenueCatUITests/PaywallsV2/RootViewSheetDismissalTests.swift L52-L107](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/Tests/RevenueCatUITests/PaywallsV2/RootViewSheetDismissalTests.swift#L52-L107) の [`testPW11DismissalRestoresRootChoiceAheadOfTabDefault()` L58](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/Tests/RevenueCatUITests/PaywallsV2/RootViewSheetDismissalTests.swift#L58) は、タブ2の `monthly_xl` →親で手動選択した `$rc_monthly` →シートの `annual_xl` →閉じた後の `$rc_monthly` を検査する。今回の追加検査は手動選択と親の所有状態が途中で保持されること。[`testRestoresSnapshotBeforeDefaultOnDismissal()` L22-L29](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/Tests/RevenueCatUITests/PaywallsV2/RootViewSheetDismissalTests.swift#L22-L29)、[`testFallsBackToDefaultWithoutSnapshot()` L31-L38](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/Tests/RevenueCatUITests/PaywallsV2/RootViewSheetDismissalTests.swift#L31-L38)、[`testReturnsNilWhenSnapshotAndDefaultAreNil()` L40-L46](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/Tests/RevenueCatUITests/PaywallsV2/RootViewSheetDismissalTests.swift#L40-L46) が保存選択優先、既定値、両方なしを区別する。UI状態を使った検査であり実際の決済は呼ばない。

**自製品の受入条件（StoreKitテスト案）**

1. サポート下限、iOS 16、17、現行OSのうち対象の各版で、月額→年額案内→キャンセル→購入を再現する。特典資格の結果を開く前・表示中・閉じた直後に返す。表示上の期間、現地通貨価格、選択パッケージのストア商品ID、購入APIに渡す商品ID、テスト取引のIDに対応する商品が一致すること。
2. 途中で月額が無効になったら購入を一旦止め、別プランには明示的な再選択を求める。既定値なし・連打・タブ往復時も空の購入要求0回、1回の同意で発注は最大1回。操作後の復元導線も残す。

**iOS／Android共通の原則**　古いOSの描画順序でも選択の所有者を明示する。決済直前に利用者が確認した商品と実際の発注商品が一致することを検査する。

<a id="mobile-checklist"></a>

## モバイルサブスクアプリの課金・互換性・オフライン防御チェックリスト（10項目）

Pingo AI／Cal AI型の学習・食事記録アプリを想定した公開前の判定表。実在製品の内部仕様は未確認。月額Pro、従量のAI解析枠、端末内の既存コンテンツを別に扱う。チェック欄は自製品で実測してから埋める。

- [ ] **01　提供と取引完了を照合する（P0）**　購入後の強制終了・再配信でも同一取引の加算は1回、別取引は独立。SDKとアプリの完了担当を一つにする。[PE-0131](#pe-0131) で確認した [完了条件](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Sources/Purchasing/Purchases/TransactionPoster.swift#L252-L285) と [重複要求の処理](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Sources/Purchasing/StoreKit1/StoreKit1Wrapper.swift#L144-L158) を参照。
- [ ] **02　未完了取引を回収する（P0）**　購入と更新を未完了にし、復帰後に両方のIDが台帳へ届き、未処理がゼロになる。先頭だけ成功しても検査を終えない。[PE-0132](#pe-0132) の [並行POSTとGETへの切り替え](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Identity/CustomerInfoManager.swift#L477-L514) を参照。
- [ ] **03　購入証明と再送状態を分ける（P0／P1）**　検証不能なJWSで新規解放しないことをP0、一時拒否の取引だけ待機して別IDを通すことをP1とする。再生成と時計補正も試す。[PE-0133](#pe-0133) の [未検証の扱い](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Sources/Purchasing/StoreKit2/StoreKit2TransactionListener.swift#L154-L166) と [処理中ID・待機期限](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Sources/Purchasing/StoreKit2/Observer%20Mode/StoreKit2ObserverModePurchaseDetector.swift#L81-L119) を参照。
- [ ] **04　オフラインの利用範囲を決める（P0／P1）**　通信断・5xx・失効・対応表欠損を分ける。端末内の既存利用とクラウド推論の認可を分けることをP0、復帰後の購入文脈の再送をP1とする。[PE-0132](#pe-0132) の [時刻比較](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Sources/Identity/CustomerInfo%2BActiveDates.swift#L140-L146)、[PE-0134](#pe-0134) の [再送ループ](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Sources/Purchasing/Purchases/TransactionPoster.swift#L480-L510) を参照。
- [ ] **05　署名失敗を許可へ変換しない（P0）**　正しい304、偽の応答、古い未検証キャッシュを比較し、再起動後も検証失敗から有料権限を作らない。[PE-0135](#pe-0135) の [304分岐](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Sources/Networking/RemoteConfigSignatureContextProvider.swift#L36-L46) と [保存条件](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Sources/Identity/CustomerInfoManager.swift#L760-L764) を参照。
- [ ] **06　旧版から同じ端末に上書きする（P0）**　匿名／ログイン済みで、旧形式・破損・移行中断・Keychainアクセス失敗を検査し、再起動後も購入帰属が変わらない。[PE-0136](#pe-0136) の [移行手順](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Sources/Caching/DeviceCache.swift#L834-L881) と [PE-0137](#pe-0137) の固定版の [Keychainエラー処理](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Security/Keychain.swift#L214-L258) を参照。
- [ ] **07　会員境界で非同期結果を隔離する（P0）**　購入・復元とログイン／ログアウトを競合させる。別ユーザーへの合流、通知、残高反映はゼロ。[PE-0137](#pe-0137) の [合流条件](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Networking/Caching/CustomerInfoCallback.swift#L41-L58) と [通知条件](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Identity/CustomerInfoManager.swift#L372-L398) を参照。
- [ ] **08　待機中の再入と古い応答を試す（P0／P1）**　書き込みを止めてもUIが応答することをP0とし、共有取得の逆順完了でも新商品を保持することをP1とする。[PE-0138](#pe-0138) の [ロック範囲](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Sources/Identity/CustomerInfoManager.swift#L664-L678)、[PE-0139](#pe-0139) の [世代比較と完了処理](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Sources/Purchasing/CachingProductsManager.swift#L150-L170) を参照。
- [ ] **09　通信の上限を試験する（P0）**　429の待機指定、再試行禁止、5xx、4xx、回線断を注入する。試行列、復旧待ち、付与数を区別し、再購入を自動化しない。[PE-0140](#pe-0140) の [再試行判定](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Sources/Networking/HTTPClient/HTTPClient.swift#L1169-L1203) と [代替ホスト条件](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Sources/Networking/HTTPClient/NetworkError.swift#L319-L325) を参照。
- [ ] **10　販売画面が壊れても誤発注しない（P0／P1）**　旧OSでの選択と発注SKUの一致をP0、代替表示と復帰をP1とする。全商品欠損時は購入を止め、復元を残す。[PE-0141](#pe-0141) の [ディスク復元](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Sources/Purchasing/OfferingsManager.swift#L193-L224)、[PE-0142](#pe-0142) の [選択の再評価](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/RevenueCatUI/Templates/V2/Components/Tabs/TabsComponentView.swift#L252-L284) を参照。

<a id="web-differences"></a>

## Web SaaSの課金とモバイルIAPの決定的な5つの違い

自社サーバーが決済事業者と連携する一般的なWeb SaaSと、ストア経由のアプリ内課金を比べる。両方で重複・遅延・再試行は起こり得る。

| 観点 | Web SaaSで主に照合するもの | モバイルIAPで追加するもの |
|---|---|---|
| 1　完了の意味 | 決済事業者のイベント、注文、サービス提供の記録 | OSの未完了キューと完了通知。アプリ終了後も購入と更新を別IDで回収する（[PE-0131](#pe-0131)・[PE-0132](#pe-0132)） |
| 2　信頼する証拠 | 署名を検査した通知やサーバー間照会 | ストアの取引証明、SDK応答の署名、保存済みの検証状態、自社APIの認可を個別に照合する（[PE-0133](#pe-0133)・[PE-0135](#pe-0135)） |
| 3　オフライン利用 | サーバーが要求ごとに現在の会員状態を判定しやすい | 端末には古い情報が残る。既存利用の猶予、再取得時刻、前景復帰時の再送を別々に設計する（[PE-0132](#pe-0132)・[PE-0134](#pe-0134)） |
| 4　本人と並行実行 | 注文を開始した認証済み会員と事業者の顧客ID | ストアアカウント、匿名ID、会員、共有端末が交差する。ログイン中の復元、キュー再配信、通知の再入、商品取得の世代を検査する（[PE-0137](#pe-0137)〜[PE-0140](#pe-0140)） |
| 5　配布済みコードと販売画面 | サーバー配信の購入ページと現行API | 旧バイナリ、旧保存形式、OS別の描画差、遠隔設定とストア商品が共存する。上書き更新と実際の発注SKUを検査する（[PE-0136](#pe-0136)・[PE-0141](#pe-0141)・[PE-0142](#pe-0142)） |
