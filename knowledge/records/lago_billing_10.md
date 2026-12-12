# Lagoの従量課金を検証する10事例

利用イベントが二度届いたとき、正しさを判定するのはイベントの行数だけではない。利用者A・A・Bを前払いで受け付ける実例では、正しい結果は**イベント3件、利用者2人、確定請求書3枚、合計500セント**になる。以下では、どの行を同一とみなし、どの金額が一致すべきかを、受け付けから返金・残高補正まで追う。 [確定額を検査する上流シナリオ](https://github.com/getlago/lago-api/blob/f2beb916844ad6608d018ff2af6b2d4dc0d1ff34/spec/scenarios/pay_in_advance_charges_spec.rb#L498-L520)

**根拠の読み方**　各事例の実装とテストは、リンク先のマージコミットに固定した。10件のPRとローカルGitのSHAを照合し、2件のAdvisoryは公式公表と照合した。上流RSpecはソースと期待値を確認した。今回ローカルで実行したのはPE-0045の端数配分とPE-0046の通貨換算のRuby検算で、RSpec統合試験および実決済は未実施。P0は該当機能の公開前に確認すべき項目、P1は既存データの運用・補正時に確認すべき項目とする。重要度と必須度は本記録の評価である。 [候補コミット](../../data/candidates/wave2_lago_commits.json) · [PR・レビュー](../../data/candidates/wave2_lago_prs.json) · [Advisory](../../data/candidates/wave2_lago_advisories.json)

## PE-0041　同じ取引IDを再送できる条件を、DBとキューの両方で守る

**領域タグ**　従量イベント・冪等性・非同期ジョブ　｜　**重要度**　高　｜　**公開前必須度**　P0

**出典**　[PR #6319](https://github.com/getlago/lago-api/pull/6319) · [コミット 1c9f290d1dd6323b9d2de010c3f5941f6dc13990](https://github.com/getlago/lago-api/commit/1c9f290d1dd6323b9d2de010c3f5941f6dc13990) · [app/services/events/create_service.rb L19–45](https://github.com/getlago/lago-api/blob/1c9f290d1dd6323b9d2de010c3f5941f6dc13990/app/services/events/create_service.rb#L19-L45)

**何が問題だったか**　PostgreSQLへのイベント保存に成功した直後にRedisへのジョブ投入が失敗すると、前払い料金を作る後処理だけが失われた。同じ取引IDで送り直しても重複エラーになり、イベント行があるのに料金が発生しない。後払い集計はイベント表を直接読めるため、影響は前払いと異なる。

**確認した実装**　単件では `(organization_id, external_subscription_id, transaction_id)` の一意索引が、値の入った同一キーへの同時INSERTを裁く。敗者は `RecordNotUnique` を `value_already_exist` に変換する。修正後はジョブ投入をKafkaへの送出より先に行い、投入例外なら挿入した行を物理削除して例外を返す。論理削除では一意索引に行が残る。バッチも投入例外時に、そのバッチが保存したIDに限って削除する。 [一意索引のDDL L11584](https://github.com/getlago/lago-api/blob/1c9f290d1dd6323b9d2de010c3f5941f6dc13990/db/structure.sql#L11584) · [単件の例外と補償 L32–68](https://github.com/getlago/lago-api/blob/1c9f290d1dd6323b9d2de010c3f5941f6dc13990/app/services/events/create_service.rb#L32-L68) · [バッチの挿入と補償 L77–109](https://github.com/getlago/lago-api/blob/1c9f290d1dd6323b9d2de010c3f5941f6dc13990/app/services/events/create_batch_service.rb#L77-L109)

**設計判断と残る制約**　この補償で呼び出し側が同じキーを再利用できる。DBコミットとキューの間でプロセスが停止すると補償も走らず、後払いでも、削除後に送信元が再試行しなければ利用量を失う。DDL上は外部契約IDがNULLを許すため、この索引による保証は契約IDがある行について述べている。さらにバッチの戻り行は取引IDだけで対応付けるので、別契約で同じIDを混ぜたバッチの成功は未確認。 [イベント表の列定義 L3235–3251](https://github.com/getlago/lago-api/blob/1c9f290d1dd6323b9d2de010c3f5941f6dc13990/db/structure.sql#L3235-L3251) · [バッチ内の行の対応付け L77–98](https://github.com/getlago/lago-api/blob/1c9f290d1dd6323b9d2de010c3f5941f6dc13990/app/services/events/create_batch_service.rb#L77-L98)

**テストでの証明**　上流には、既存キーで行が増えない例と、Redis接続例外で行もKafka送出も残らない例が単件・バッチ用にある。独立した2接続の同時INSERTから確定請求額までを通す試験は、引用したspecでは未確認。追加するなら同じ組織・契約・取引IDを同時に送り、成功1件、重複1件、後処理1件、前払い料金1回分を照合する。契約だけを変えた単件送信では2件とも受理されることも対にする。 [単件の投入障害 L59–82](https://github.com/getlago/lago-api/blob/1c9f290d1dd6323b9d2de010c3f5941f6dc13990/spec/services/events/create_service_spec.rb#L59-L82) · [既存キー L100–120](https://github.com/getlago/lago-api/blob/1c9f290d1dd6323b9d2de010c3f5941f6dc13990/spec/services/events/create_service_spec.rb#L100-L120) · [バッチの投入障害 L92–109](https://github.com/getlago/lago-api/blob/1c9f290d1dd6323b9d2de010c3f5941f6dc13990/spec/services/events/create_batch_service_spec.rb#L92-L109)

**転用原則**　課金イベントの一意制約には組織と契約の範囲を持たせる。受付成功を返す条件と、保存後に後処理が欠けたイベントをどう回復するかも定義する。

## PE-0042　締め後に届いた過去の利用を、初着と再送に分けて計量する

**領域タグ**　従量計量・期間境界・ClickHouse・冪等性　｜　**重要度**　高　｜　**公開前必須度**　P0

**出典**　[PR #7177](https://github.com/getlago/lago-api/pull/7177) · [コミット 5a07c2f9ae1b243ab85d337583df68406477ec88](https://github.com/getlago/lago-api/commit/5a07c2f9ae1b243ab85d337583df68406477ec88) · [app/services/billable_metrics/aggregations/sum_service.rb L79–109](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/app/services/billable_metrics/aggregations/sum_service.rb#L79-L109)

**何が問題だったか**　継続する利用量の合計では、前回までのスナップショットに差分を足す。3月に取り込んだ利用イベントが4月に再送されると、ClickHouseの `FINAL` が最新の行を残しても、3月の保存値には最初の行が含まれている。最新行を差分にも足すと二重計上になる。同じ4月到着でも、3月に発生して初めて届いた利用なら加算が必要になる。

**確認した実装**　契約イベントの重複判定列は `code, organization_id, external_subscription_id, transaction_id, timestamp`。期間末より後の発生と、期間末以前の発生かつ集計の基準時刻（watermark）より後の処理を分ける。後者について、生の受信履歴に同じ取引ID・発生時刻の複数行があり、基準時刻までに1行以上取り込んでいたかを調べる。再送ならその料金についてスナップショットを使わず、全履歴から読み直す。集計済み件数と新しい値を組み合わせた差し引きでは、再送で値や料金フィルタが変わった場合を扱いにくい。 [契約イベントのキー L13](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/app/services/events/stores/clickhouse_store.rb#L13) · [組織・指標・契約の絞り込み L83–98](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/app/services/events/stores/clickhouse_store.rb#L83-L98) · [期間末の境界条件 L837–854](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/app/services/events/stores/clickhouse_store.rb#L837-L854) · [生の受信履歴との突合 L580–601](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/app/services/events/stores/clickhouse_store.rb#L580-L601)

**設計判断と残る制約**　スナップショットを使う通常時の読み取りは軽い。疑わしい差分では、その読み取り後にも再送を検査するため、再計算のコストがかかる。フィルタ変更で古い側に取り残された値も検出する。ここで上流が証明するのは継続利用の後続請求への反映で、確定済みの過去請求書を自動で改訂する動作は未確認。 [差分を読んだ後の検査 L142–156](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/app/services/billable_metrics/aggregations/sum_service.rb#L142-L156) · [フィルタ移動と初回の遅延処理 L333–368](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/spec/services/events/stores/clickhouse_store_spec.rb#L333-L368)

**テストでの証明**　上流シナリオには次の2通りがある。金額は請求書の対象料金明細の `amount_cents` で、当月利用の表示額も検査する。 [請求と現在利用の読み取り L58–90](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/spec/scenarios/fees/recurring_aggregation_snapshots_spec.rb#L58-L90)

| 入力 | 上流の期待値 |
| --- | --- |
| 3月5日の10単位を4月2日に同じキーで再送。4月に新規5単位、5月に新規4単位 | 3月は13単位・1,300セント、4月は18単位・1,800セント、5月は22単位・2,200セント。4月のイベント数は3件。 [再送時の明細 L283–304](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/spec/scenarios/fees/recurring_aggregation_snapshots_spec.rb#L283-L304) |
| 3月請求後の4月2日に、3月20日発生の新規7単位が初着。4月に新規5単位 | 3月の明細は16単位・1,600セント、4月は28単位・2,800セント。スナップショットの読み取りを有効にしても、全履歴を読んだ期待値と一致する。 [遅延初着の入力 L113–135](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/spec/scenarios/fees/recurring_aggregation_snapshots_spec.rb#L113-L135) · [全履歴との比較 L145–170](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/spec/scenarios/fees/recurring_aggregation_snapshots_spec.rb#L145-L170) · [料金とスナップショットの期待値 L204–222](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/spec/scenarios/fees/recurring_aggregation_snapshots_spec.rb#L204-L222) |

**転用原則**　発生時刻と、どの受信分までを集計したかを別々に記録する。期間をまたぐ新規利用と再送を別の試験にし、最適化した集計結果を全履歴と突き合わせる。

## PE-0043　発生時刻が等しい3イベントの利用者A・A・Bを、2人分として前払い課金する

**領域タグ**　従量計量・前払い・確定請求書　｜　**重要度**　高　｜　**公開前必須度**　P0

**出典**　[PR #6612](https://github.com/getlago/lago-api/pull/6612) · [コミット f2beb916844ad6608d018ff2af6b2d4dc0d1ff34](https://github.com/getlago/lago-api/commit/f2beb916844ad6608d018ff2af6b2d4dc0d1ff34) · [app/services/events/stores/postgres_store.rb L108–139](https://github.com/getlago/lago-api/blob/f2beb916844ad6608d018ff2af6b2d4dc0d1ff34/app/services/events/stores/postgres_store.rb#L108-L139)

**何が問題だったか**　異なる取引IDの3イベントに、同じ発生時刻でA・A・Bが記録された。料金は異なる利用者2人ごとに5ドル。以前は2回目のAから最初のAが見えず、料金が順に500・500・0セントとなった。ここで重複しているのは利用者で、3つのイベントにはそれぞれ正当な取引IDがある。 [料金設定と入力 L452–490](https://github.com/getlago/lago-api/blob/f2beb916844ad6608d018ff2af6b2d4dc0d1ff34/spec/scenarios/pay_in_advance_charges_spec.rb#L452-L490)

**確認した実装**　PostgreSQLは同じ利用者について `(timestamp, created_at, id)` が当該イベントより小さい行を過去とする。ClickHouseでは同時刻の `transaction_id` 順が既存の集計境界と一致する。自分より前の直近操作が追加なら、その利用者はすでに有効と判断する。この比較で各イベントの位置が決まる。 [PostgreSQLの比較条件 L108–139](https://github.com/getlago/lago-api/blob/f2beb916844ad6608d018ff2af6b2d4dc0d1ff34/app/services/events/stores/postgres_store.rb#L108-L139) · [ClickHouseの比較条件 L276–302](https://github.com/getlago/lago-api/blob/f2beb916844ad6608d018ff2af6b2d4dc0d1ff34/app/services/events/stores/clickhouse_store.rb#L276-L302)

**設計判断と残る制約**　旧ジョブに `created_at` が含まれなければPostgreSQLからその行の位置を引き直す。まだ保存していない見積もりには同時刻内の位置がないので、厳密に古い時刻だけを対象にする。同時刻に順番を付ける仕様と、複数ワーカーが同時に状態を書き換えるときの排他は別々に検証する必要がある。 [旧ジョブ・見積もりの扱い L119–134](https://github.com/getlago/lago-api/blob/f2beb916844ad6608d018ff2af6b2d4dc0d1ff34/app/services/events/stores/postgres_store.rb#L119-L134)

**テストでの証明**　上流は9月7日発生、10月6日受付の3件を両ストアで検査する。明細単位は `[1, 0, 1]`、キャッシュの現在値と最大値は `[(1,1), (1,1), (2,2)]`。最終的に相異なる3枚がすべて `finalized` で、各総額 `[500, 0, 0]` の合計は500セント。行を1件捨てる実装ではこの試験を満たせない。 [発生・受付時刻 L473–490](https://github.com/getlago/lago-api/blob/f2beb916844ad6608d018ff2af6b2d4dc0d1ff34/spec/scenarios/pay_in_advance_charges_spec.rb#L473-L490) · [確定金額の検査 L498–520](https://github.com/getlago/lago-api/blob/f2beb916844ad6608d018ff2af6b2d4dc0d1ff34/spec/scenarios/pay_in_advance_charges_spec.rb#L498-L520) · [両ストアへの適用 L538–544](https://github.com/getlago/lago-api/blob/f2beb916844ad6608d018ff2af6b2d4dc0d1ff34/spec/scenarios/pay_in_advance_charges_spec.rb#L538-L544)

**転用原則**　受信イベントのIDと、料金が数える対象のIDを分ける。同時刻を並べる規則を集計と料金判定で共有し、単位数・明細・確定請求額を同じ入力で検証する。

## PE-0044　利用閾値とウォレット失効が重なっても、直前の途中請求を一度だけ控除する

**領域タグ**　途中請求・請求確定・DBロック　｜　**重要度**　高　｜　**公開前必須度**　P0

**出典**　[PR #6798](https://github.com/getlago/lago-api/pull/6798) · [コミット ce7b81bb93c717109a3453fd3be514a661aef86b](https://github.com/getlago/lago-api/commit/ce7b81bb93c717109a3453fd3be514a661aef86b) · [app/services/invoices/progressive_billing/base_service.rb L14–33](https://github.com/getlago/lago-api/blob/ce7b81bb93c717109a3453fd3be514a661aef86b/app/services/invoices/progressive_billing/base_service.rb#L14-L33)

**何が問題だったか**　途中請求では、同じ契約・期間の直近の途中請求書を選び、すでに適用した額などを除いて控除する。利用閾値の到達とウォレット失効は異なるジョブ・冪等キーで発火する。並行する2件が同じ直前請求をともに未控除として読めば控除の連鎖が分岐し、最終請求が最新の1件しか控除できず、顧客に過大請求する。 [期間内の直近請求と控除済み額 L36–66](https://github.com/getlago/lago-api/blob/ce7b81bb93c717109a3453fd3be514a661aef86b/app/services/subscriptions/progressive_billed_amount.rb#L36-L66)

**確認した実装**　`Idempotency.transaction` の内側で契約IDごとの `Subscriptions::LockService` を取得する。ロック中に明細作成、トリガーごとの一意性登録、前回請求の控除、税・合計、クレジットノート・前払残高の適用、請求確定まで行う。請求すべきものがなければ外側でロールバックする。確定済みの請求だけがトランザクション終了後の通知・決済手配に進む。 [契約単位のロックキー L7–23](https://github.com/getlago/lago-api/blob/ce7b81bb93c717109a3453fd3be514a661aef86b/app/services/subscriptions/lock_service.rb#L7-L23) · [生成・控除・確定 L65–99](https://github.com/getlago/lago-api/blob/ce7b81bb93c717109a3453fd3be514a661aef86b/app/services/invoices/progressive_billing/base_service.rb#L65-L99) · [ロールバックと確定後の処理 L14–29](https://github.com/getlago/lago-api/blob/ce7b81bb93c717109a3453fd3be514a661aef86b/app/services/invoices/progressive_billing/base_service.rb#L14-L29)

**設計判断と残る制約**　契約ごとのPostgreSQLアドバイザリロックを外側のDBトランザクションのコミットまで保持する。先行処理の控除が見えるまで同じ契約だけが待つ。閾値ジョブはロック取得失敗を再試行し、同じ閾値を先に処理したことによる冪等性競合は終了扱いにする。確定直後のプロセス停止から通知・決済投入まで自動復旧する保証は、この変更では未確認。 [ロック取得と例外 L24–38](https://github.com/getlago/lago-api/blob/ce7b81bb93c717109a3453fd3be514a661aef86b/app/services/base_lock_service.rb#L24-L38) · [トランザクションの寿命 L49–56](https://github.com/getlago/lago-api/blob/ce7b81bb93c717109a3453fd3be514a661aef86b/app/services/base_lock_service.rb#L49-L56) · [再試行と重複処理の扱い L13–24](https://github.com/getlago/lago-api/blob/ce7b81bb93c717109a3453fd3be514a661aef86b/app/jobs/lifetime_usages/recalculate_and_check_job.rb#L13-L24)

**テストでの証明**　上流specはロックを先に保持し、別の請求生成が取得に失敗して請求書が0枚であることを検査する。別の例は同じ閾値の2回目の処理が失敗することを検査する。異なる2トリガーを実際に競合させ、再試行後の最終請求を含む総請求額まで通す試験は、引用したspecでは未確認。追加試験ではトリガーの先着順を入れ替え、どちらも直列実行時と同額になることを検証する。 [ロック競合と同じ閾値の二度目 L70–88](https://github.com/getlago/lago-api/blob/ce7b81bb93c717109a3453fd3be514a661aef86b/spec/services/invoices/progressive_billing/usage_threshold_service_spec.rb#L70-L88) · [ロック取得失敗 L27–39](https://github.com/getlago/lago-api/blob/ce7b81bb93c717109a3453fd3be514a661aef86b/spec/services/subscriptions/lock_service_spec.rb#L27-L39)

**転用原則**　同じ要求の二重実行を防ぐキーと、別々の正当な要求が共有残高を更新するためのロックを分ける。ロックの範囲は控除元の選択から金額のコミットまでとする。

## PE-0045　部分クレジットを積み上げても、返せる税額を元の請求額に一致させる

**領域タグ**　クレジットノート・税・部分返金・台帳　｜　**重要度**　高　｜　**公開前必須度**　P0

**出典**　[PR #6479](https://github.com/getlago/lago-api/pull/6479) · [コミット 43f91212c1b07969b179b87f05e8cb88a007c6ef](https://github.com/getlago/lago-api/commit/43f91212c1b07969b179b87f05e8cb88a007c6ef) · [app/models/invoice.rb L250–277](https://github.com/getlago/lago-api/blob/43f91212c1b07969b179b87f05e8cb88a007c6ef/app/models/invoice.rb#L250-L277)

**何が問題だったか**　税プロバイダーは請求単位で丸めた税を明細に配る。PRのAnrok観測例では4セントの明細4行に10.55%の税が付き、合計税2セントを1・1・0・0に配分した。Lago側で各明細の税率から再計算して丸めると4行とも0になり、請求済みの2セントとクレジット・返金の上限が合わなかった。これはPR記載の外部観測例である。

**確認した実装**　元請求に記帳した税を税管轄ごと、その中で明細ごとに配分する。既存行の合計が合えばその額を採用し、差があるときは端数の大きい順、同率なら元の順番で1セントずつ配る。プロバイダー税の部分クレジットは、元明細の記帳税額に、元明細のうち今回取り消す割合を掛ける。通常の請求書の返金可能額は支払済み残額とクレジット可能額の小さい方で、下限は0。 [記帳額の照合と配分 L616–638](https://github.com/getlago/lago-api/blob/43f91212c1b07969b179b87f05e8cb88a007c6ef/app/models/invoice.rb#L616-L638) · [端数配分の実装 L12–35](https://github.com/getlago/lago-api/blob/43f91212c1b07969b179b87f05e8cb88a007c6ef/app/services/integrations/aggregator/taxes/allocation.rb#L12-L35) · [元明細の持ち分 L75–99](https://github.com/getlago/lago-api/blob/43f91212c1b07969b179b87f05e8cb88a007c6ef/app/services/credit_notes/apply_taxes_service.rb#L75-L99) · [クレジットと返金の上限 L423–463](https://github.com/getlago/lago-api/blob/43f91212c1b07969b179b87f05e8cb88a007c6ef/app/models/invoice.rb#L423-L463)

**設計判断と残る制約**　外部サービスが部分クレジット単体を丸めた額とは1セントずれる場合がある。Lagoは全額を戻したとき元請求と税管轄別の累計が一致することを優先した。発行処理では明細・税・合計・該当する相殺をDBトランザクション内で保存し、確定したクレジットノートの返金ジョブはコミット後に手配する。同じ請求への複数の同時発行が返金上限を守るかは、逐次発行の試験からは未確認。 [発行トランザクション L29–47](https://github.com/getlago/lago-api/blob/43f91212c1b07969b179b87f05e8cb88a007c6ef/app/services/credit_notes/create_service.rb#L29-L47) · [明細の保存とコミット後の返金手配 L57–104](https://github.com/getlago/lago-api/blob/43f91212c1b07969b179b87f05e8cb88a007c6ef/app/services/credit_notes/create_service.rb#L57-L104)

**テストでの証明**　上流では本体200＋記帳税6＝206セントに、最初の部分クレジット52（税2）と残額154（税4）を順に発行し、台帳上の合計が206になる。別の旧形式の請求では残り8セントを返金し、返金可能額が0になることを検査する。今回、上流の配分関数をRubyで直接動かし、正負を含む合計額51通り×重み5組の255例すべてで配分後の合計が保存され、各配分と厳密値の差が1最小単位未満であることを確認した。 [元請求と上限 L9–39](https://github.com/getlago/lago-api/blob/43f91212c1b07969b179b87f05e8cb88a007c6ef/spec/services/credit_notes/create_service_provider_tax_rounding_spec.rb#L9-L39) · [最後の部分クレジット L79–99](https://github.com/getlago/lago-api/blob/43f91212c1b07969b179b87f05e8cb88a007c6ef/spec/services/credit_notes/create_service_provider_tax_rounding_spec.rb#L79-L99) · [旧形式の返金・管轄別配分 L52–77](https://github.com/getlago/lago-api/blob/43f91212c1b07969b179b87f05e8cb88a007c6ef/spec/services/credit_notes/create_service_legacy_provider_tax_spec.rb#L52-L77)

**転用原則**　返金や相殺の基準は元伝票に実際に記帳した額とする。部分処理を複数回に分けても、最終回までの明細・税・累計が元伝票と一致するよう検算する。

## PE-0046　50,000 HUFの返金を、送金指示・残額判定・返金台帳で一致させる

**領域タグ**　返金・通貨最小単位・決済の冪等性　｜　**重要度**　高　｜　**公開前必須度**　P0

**出典**　[PR #7319](https://github.com/getlago/lago-api/pull/7319) · [コミット 364e8426f702b6c4a1b0e001f72f337d03280a43](https://github.com/getlago/lago-api/commit/364e8426f702b6c4a1b0e001f72f337d03280a43) · [app/services/credit_notes/refunds/stripe_service.rb L28–58](https://github.com/getlago/lago-api/blob/364e8426f702b6c4a1b0e001f72f337d03280a43/app/services/credit_notes/refunds/stripe_service.rb#L28-L58)

**何が問題だったか**　HUF・ISK・UGXは、この実装ではLagoの1単位に対してStripeの金額表現が100単位になる。50,000 HUFをそのまま外部APIに渡すと実際の返金は500 HUF。読み戻した返金額や、決済側の残額を使う事前判定にも、同じ単位差があった。

**確認した実装**　返金指示の `amount` は送り出す直前に通貨別に変換する。応答はその応答の通貨で戻して `Refund.amount_cents` に保存する。売上確定額と既返金額も取引の通貨でそれぞれLago単位に戻し、差額と申請額を比較する。返金作成の冪等キーにはクレジットノートIDを使う。 [例外通貨の定義 L36](https://github.com/getlago/lago-api/blob/364e8426f702b6c4a1b0e001f72f337d03280a43/app/models/payment_providers/stripe_provider.rb#L36) · [往復の換算 L62–82](https://github.com/getlago/lago-api/blob/364e8426f702b6c4a1b0e001f72f337d03280a43/app/models/payment_providers/stripe_provider.rb#L62-L82) · [返金可能残額 L134–149](https://github.com/getlago/lago-api/blob/364e8426f702b6c4a1b0e001f72f337d03280a43/app/services/credit_notes/refunds/stripe_service.rb#L134-L149) · [返金指示・冪等キー L206–225](https://github.com/getlago/lago-api/blob/364e8426f702b6c4a1b0e001f72f337d03280a43/app/services/credit_notes/refunds/stripe_service.rb#L206-L225)

**設計判断と残る制約**　最初の送金が成功して応答を失うと、再実行時には返金可能残額が減っている。事前判定で作成できない場合は、同じ決済の返金一覧から同じクレジットノートに対応する結果を拾って記帳する。この照合は同じPayment Intentの先頭1ページ（上限100件）で、全ページを探す保証はない。残額の照会ができない場合はプロバイダーに最終判定を委ねる。既存返金の照合や冪等キーは、今回の単位換算修正が利用する既存の仕組みである。 [不明な送金結果からの復帰 L28–54](https://github.com/getlago/lago-api/blob/364e8426f702b6c4a1b0e001f72f337d03280a43/app/services/credit_notes/refunds/stripe_service.rb#L28-L54) · [事前判定 L113–121](https://github.com/getlago/lago-api/blob/364e8426f702b6c4a1b0e001f72f337d03280a43/app/services/credit_notes/refunds/stripe_service.rb#L113-L121) · [既存返金の検索範囲 L154–174](https://github.com/getlago/lago-api/blob/364e8426f702b6c4a1b0e001f72f337d03280a43/app/services/credit_notes/refunds/stripe_service.rb#L154-L174)

**テストでの証明**　上流のStripeスタブは50,000 HUFに対し送信値5,000,000、保存額50,000を検査する。すでに外部で同額が返金されていれば新規作成が0回、残り100 HUFであれば台帳の返金状態が失敗になる。今回、実装の換算メソッドでもHUF・ISK・UGX・EUR・USDの各0・1・50,000の15往復と、金額欠落時の戻り値を検算した。 [初回送金・既存結果の採用 L515–546](https://github.com/getlago/lago-api/blob/364e8426f702b6c4a1b0e001f72f337d03280a43/spec/services/credit_notes/refunds/stripe_service_spec.rb#L515-L546) · [残額不足の検査 L551–569](https://github.com/getlago/lago-api/blob/364e8426f702b6c4a1b0e001f72f337d03280a43/spec/services/credit_notes/refunds/stripe_service_spec.rb#L551-L569)

**転用原則**　通貨名・金額・その単位を一組として決済境界を越える。再試行時は同じ返金指示を識別できるIDで外部の結果と突合し、台帳にも元の単位で記録する。

## PE-0047　確定済み請求の1セント差を、ウォレットの入出金明細まで補正する

**領域タグ**　前払残高・台帳補正・DBロック・再実行　｜　**重要度**　高　｜　**公開前必須度**　P1（既存台帳の補正）

**出典**　[PR #7558](https://github.com/getlago/lago-api/pull/7558) · [コミット cfb16af39e8635cb1c1954ea54da268dfadb117e](https://github.com/getlago/lago-api/commit/cfb16af39e8635cb1c1954ea54da268dfadb117e) · [lib/tasks/migrations/prepaid_credit_rounding_correction.rake L97–124](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/lib/tasks/migrations/prepaid_credit_rounding_correction.rake#L97-L124)

**何が問題だったか**　過去の丸め差で、請求総額が0なのに「税込小計 − クレジットノート充当額 − 前払充当額」が1セントになる請求書が残った。請求書の数字だけを1セント直せば、どのウォレットのどの入金を消費したかが追跡できず、会計記録との突合もできない。対象は組織と発行日の半開区間で限定する。 [補正対象と過去の会計記録 L3–24](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/lib/tasks/migrations/prepaid_credit_rounding_correction.rake#L3-L24) · [候補抽出と既定のプレビュー経路 L77–94](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/lib/tasks/migrations/prepaid_credit_rounding_correction.rake#L77-L94)

**確認した実装**　請求書1枚ごとにDBトランザクションを張り、顧客の `prepaid_credit` ロックを取って請求書を再読込・再判定する。残高と追跡可能な入金残額があれば1セントだけ出金し、既定の優先順位で消し込む。足りなければ1セントの無償付与と同額の出金を作り、その付与に限って消し込む。入出金の紐付け、ウォレット残高・累計消費、請求書の前払内訳までが同じトランザクションに入る。 [ロック下での再判定 L134–150](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/lib/tasks/migrations/prepaid_credit_rounding_correction.rake#L134-L150) · [入出金と消込先 L153–184](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/lib/tasks/migrations/prepaid_credit_rounding_correction.rake#L153-L184) · [残高・請求の更新 L188–218](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/lib/tasks/migrations/prepaid_credit_rounding_correction.rake#L188-L218)

**設計判断と残る制約**　1セント差・同一通貨・消込を追える単一ウォレットなど、原因を特定できるものだけを補正する。既定はドライラン。会計再同期についてPRレビューで指摘があり、マージ版は実際に会計連携済みの請求に `synced_to_accounting` と表示し、外部帳票との調整を手作業に残した。補正を本番に適用した件数は未確認。 [外部帳票の扱い L15–24](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/lib/tasks/migrations/prepaid_credit_rounding_correction.rake#L15-L24) · [連携済みの表示 L56–70](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/lib/tasks/migrations/prepaid_credit_rounding_correction.rake#L56-L70) · [実際の連携記録の確認 L126–132](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/lib/tasks/migrations/prepaid_credit_rounding_correction.rake#L126-L132) · [ドライランの既定値 L245–250](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/lib/tasks/migrations/prepaid_credit_rounding_correction.rake#L245-L250)

**テストでの証明**　上流では残高1セントのウォレットに請求2枚を適用し、片方は既存残高、もう片方は付与を原資とすること、各請求の前払充当が21セント・残高が0になることを検査する。2回目の実行で取引が増えない例、途中の更新失敗でその請求だけがロールバックし、別の請求は完了する例もある。 [2枚が残高1セントを共有 L383–389](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/spec/lib/tasks/migrations/prepaid_credit_rounding_correction_rake_spec.rb#L383-L389) · [再実行 L791–801](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/spec/lib/tasks/migrations/prepaid_credit_rounding_correction_rake_spec.rb#L791-L801) · [請求単位のロールバック L905–920](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/spec/lib/tasks/migrations/prepaid_credit_rounding_correction_rake_spec.rb#L905-L920)

**転用原則**　過去の金額を直すときも、資金の出所・消込先・伝票合計を一緒に記帳する。候補を抽出した後に残高は動くので、ロック取得後に補正がまだ必要かを判定する。

## PE-0048　Webhookの再送では配送IDと本文を保ち、送信時刻ごとに署名する

**領域タグ**　送信Webhook・署名・Sidekiq・障害復旧　｜　**重要度**　高　｜　**公開前必須度**　P0（課金状態を配信する場合）

**出典**　[PR #7075](https://github.com/getlago/lago-api/pull/7075) · [コミット e5bc93e781d41c993eab4cf755bf1942cd9bc103](https://github.com/getlago/lago-api/commit/e5bc93e781d41c993eab4cf755bf1942cd9bc103) · [app/models/webhook.rb L101–117](https://github.com/getlago/lago-api/blob/e5bc93e781d41c993eab4cf755bf1942cd9bc103/app/models/webhook.rb#L101-L117)

**何が問題だったか**　Lago独自の署名形式を使う配送では、受信者が標準のWebhook検証ライブラリをそのまま利用できなかった。また、受信側で処理が完了しても応答が送信元に届かなければ再送が起きる。署名や試行時刻を重複判定に使うと、同じ請求通知を再び処理してしまう。

**確認した実装**　Standard Webhooksを選んだ送信先には、保存したWebhookのID、その回の送信時刻、実際に送るJSON本文を使い、送信先の鍵でHMAC-SHA256署名を作る。HTTP・通信例外時は試行数と状態を保存し、上限までは同じレコードをSidekiq経由で再投入する。HTTP配送は既定で合計3試行。上限に達したら `failed` になる。署名鍵が欠けている場合はHTTP送信の前に失敗を保存する。 [HTTP配送と再投入 L15–41](https://github.com/getlago/lago-api/blob/e5bc93e781d41c993eab4cf755bf1942cd9bc103/app/services/webhooks/send_http_service.rb#L15-L41) · [試行上限・失敗の記録 L64–99](https://github.com/getlago/lago-api/blob/e5bc93e781d41c993eab4cf755bf1942cd9bc103/app/services/webhooks/send_http_service.rb#L64-L99) · [Active Jobのアダプター L30](https://github.com/getlago/lago-api/blob/e5bc93e781d41c993eab4cf755bf1942cd9bc103/config/application.rb#L30)

**設計判断と残る制約**　同じレコードの手動再送でも同じ配送IDを使う。一方、購読先ごとにレコードを作るので、配送IDが識別する範囲は1送信先への1通知である。配信先をまたぐ同一業務イベントの判定や、別通知間の到着順は未保証。対象コミットには、全送信先のレコード作成とジョブ投入を一体化する作業が残っている。 [手動再送 L13–20](https://github.com/getlago/lago-api/blob/e5bc93e781d41c993eab4cf755bf1942cd9bc103/app/services/webhooks/retry_service.rb#L13-L20) · [購読先ごとの保存・投入 L17–30](https://github.com/getlago/lago-api/blob/e5bc93e781d41c993eab4cf755bf1942cd9bc103/app/services/webhooks/base_service.rb#L17-L30)

**テストでの証明**　上流のシナリオは `customer.created` の初回応答を500、10分後の応答を200に設定する。同じ本文・同じID・異なる時刻を照合し、受け取ったバイト列で各回の署名を独立に計算して最終状態 `succeeded` を検査する。別のspecは鍵欠落時に送信・再投入とも0回になることを確認する。請求先アプリで受領記録と入金処理を同時コミットする保証は受信側の追加試験になる。 [独立した署名検算 L17–28](https://github.com/getlago/lago-api/blob/e5bc93e781d41c993eab4cf755bf1942cd9bc103/spec/scenarios/webhooks/standard_webhooks_signature_spec.rb#L17-L28) · [最初の配送と再送 L50–82](https://github.com/getlago/lago-api/blob/e5bc93e781d41c993eab4cf755bf1942cd9bc103/spec/scenarios/webhooks/standard_webhooks_signature_spec.rb#L50-L82) · [鍵欠落時の停止 L116–131](https://github.com/getlago/lago-api/blob/e5bc93e781d41c993eab4cf755bf1942cd9bc103/spec/services/webhooks/send_http_service_spec.rb#L116-L131)

**転用原則**　署名は毎回の配送を検証し、保存した通知IDは同じ配送の再処理を防ぐ。受信側で金銭処理を行うなら、検証済みIDの受領記録と台帳への反映を同じコミットに含める。

## PE-0049　署名を検証した組織の請求だけを更新し、遅い失敗通知で入金済みを戻さない

**領域タグ**　受信Webhook・マルチテナント・入金状態　｜　**重要度**　高（AdvisoryもHigh）　｜　**公開前必須度**　P0

**出典**　[PR #6957](https://github.com/getlago/lago-api/pull/6957) · [コミット 70aadeb0f38b66fb673bde321b93f771ec6f5ea3](https://github.com/getlago/lago-api/commit/70aadeb0f38b66fb673bde321b93f771ec6f5ea3) · [GHSA-f7vj-v927-79g2](https://github.com/getlago/lago-api/security/advisories/GHSA-f7vj-v927-79g2) · [app/services/invoices/payments/stripe_service.rb L19–40](https://github.com/getlago/lago-api/blob/70aadeb0f38b66fb673bde321b93f771ec6f5ea3/app/services/invoices/payments/stripe_service.rb#L19-L40)

**何が問題だったか**　決済事業者の署名を確認した後、請求書・支払依頼の一部の参照に組織の条件が欠けていた。複数組織が同じDBを使う環境では、実際の資金移動を伴わず別組織の請求状態が入金済みになり、残高付与やサービスの利用開始にも波及し得た。公式公表が影響経路として挙げるのはStripe・Cashfree・Flutterwaveの一回払いで、修正版は1.56.0。 [公式Advisory](https://github.com/getlago/lago-api/security/advisories/GHSA-f7vj-v927-79g2)

**確認した実装**　Stripeの入口はプロバイダーの鍵で署名を確認する。イベント処理に渡した組織IDを、支払い、請求書、支払依頼の照会条件まで引き回す。照合できないレコードから入金行を作らない。公式公表による修正範囲は上記3社にAdyen・GoCardless・Moneyhashを加えた6社で、ここではStripeの経路をコードで追った。 [受信署名の検証 L14–32](https://github.com/getlago/lago-api/blob/70aadeb0f38b66fb673bde321b93f771ec6f5ea3/app/services/payment_providers/stripe/validate_incoming_webhook_service.rb#L14-L32) · [組織IDの受け渡し L24–54](https://github.com/getlago/lago-api/blob/70aadeb0f38b66fb673bde321b93f771ec6f5ea3/app/services/payment_providers/stripe/handle_event_service.rb#L24-L54) · [請求書の参照範囲 L19–40](https://github.com/getlago/lago-api/blob/70aadeb0f38b66fb673bde321b93f771ec6f5ea3/app/services/invoices/payments/stripe_service.rb#L19-L40) · [支払依頼の参照範囲 L35–58](https://github.com/getlago/lago-api/blob/70aadeb0f38b66fb673bde321b93f771ec6f5ea3/app/services/payment_requests/payments/stripe_service.rb#L35-L58)

**設計判断と残る制約**　署名の正当性、対象の所属、状態遷移の可否はそれぞれ検査する。同じ修正時点の既存コードには、支払依頼に含まれる入金済み請求書に、遅れて届いた非成功状態を上書きしない条件もある。これは請求書の支払状態に関する規則で、返金やチャージバックには固有の遷移が必要となる。6社すべての通知順の組み合わせは未確認。 [入金済み請求の状態遷移 L132–144](https://github.com/getlago/lago-api/blob/70aadeb0f38b66fb673bde321b93f771ec6f5ea3/app/services/payment_requests/payments/stripe_service.rb#L132-L144)

**テストでの証明**　上流は、組織が異なる請求書・支払依頼について支払い行が増えず、入金済みにもならないことをDBから読み直す。別の例では、他経路ですでに入金済みの2枚に失敗通知が後着しても両方が入金済みを保つ。ハンドラーが成功を返す経路でも、副作用の件数と保存後の状態が判定基準になる。 [請求書の所属 L573–591](https://github.com/getlago/lago-api/blob/70aadeb0f38b66fb673bde321b93f771ec6f5ea3/spec/services/invoices/payments/stripe_service_spec.rb#L573-L591) · [支払依頼の所属 L570–586](https://github.com/getlago/lago-api/blob/70aadeb0f38b66fb673bde321b93f771ec6f5ea3/spec/services/payment_requests/payments/stripe_service_spec.rb#L570-L586) · [逆順になった失敗通知 L471–488](https://github.com/getlago/lago-api/blob/70aadeb0f38b66fb673bde321b93f771ec6f5ea3/spec/services/payment_requests/payments/stripe_service_spec.rb#L471-L488)

**転用原則**　署名の検証時に決まった組織を、すべての課金照会・更新の条件に含める。遅れた通知を適用できるかは、業務対象の保存済み状態と遷移規則から決める。

## PE-0050　既存会員の本人確認を済ませてから課金組織への参加を確定する

**領域タグ**　招待・認証・マルチテナント課金境界　｜　**重要度**　高（AdvisoryもHigh）　｜　**公開前必須度**　P0

**出典**　[PR #6146](https://github.com/getlago/lago-api/pull/6146) · [コミット 5a9d5935b027d1db7171c7c015283d5870451305](https://github.com/getlago/lago-api/commit/5a9d5935b027d1db7171c7c015283d5870451305) · [GHSA-69w9-968j-538p](https://github.com/getlago/lago-api/security/advisories/GHSA-69w9-968j-538p) · [app/services/invites/accept_service.rb L50–63](https://github.com/getlago/lago-api/blob/5a9d5935b027d1db7171c7c015283d5870451305/app/services/invites/accept_service.rb#L50-L63)

**何が問題だったか**　既存会員のメールアドレスに対する招待で、本人確認を欠いたままユーザー単位のセッションが発行されていた。複数組織が同じDBを使う環境では、その会員が所属するほかの組織の請求データ、ウォレット、決済設定にも権限が及び得た。公式公表による修正版は1.56.0。Google・Oktaによる受諾は、IdPがメールと本人を結び付けるため公表対象外。 [公式Advisory](https://github.com/getlago/lago-api/security/advisories/GHSA-69w9-968j-538p)

**確認した実装**　招待先でログイン方式が許されていることを確認し、既存ユーザーのメール・パスワード経路では、保存済みパスワードでの認証に成功してから参加処理に進む。メンバーシップ作成と招待の受諾はトランザクション内で行い、その成功を受けてセッションを発行する。GraphQLの招待トークンの表示にも招待作成権限を要求し、管理者向け招待には管理者条件を重ねる。 [招待先の方式の判定 L7–21](https://github.com/getlago/lago-api/blob/5a9d5935b027d1db7171c7c015283d5870451305/app/services/invites/accept_service.rb#L7-L21) · [既存会員の認証 L13–24](https://github.com/getlago/lago-api/blob/5a9d5935b027d1db7171c7c015283d5870451305/app/services/invites/authenticate_user_service.rb#L13-L24) · [所属と招待状態の保存 L29–38](https://github.com/getlago/lago-api/blob/5a9d5935b027d1db7171c7c015283d5870451305/app/services/invites/join_service.rb#L29-L38) · [招待トークンの表示条件 L22–31](https://github.com/getlago/lago-api/blob/5a9d5935b027d1db7171c7c015283d5870451305/app/graphql/types/invites/object.rb#L22-L31)

**設計判断と残る制約**　有効な所属がある会員のログイン方式は、有効な所属組織で許可される方式の和集合で判定する。所属がすべて失効した会員には、既存のパスワードによる招待からの復帰経路を残す。組織ごとに異なるSSO方針を設けるSaaSでは、セッションをユーザー単位にするか組織単位にするかで、この判断の影響範囲が変わる。 [有効な所属の認証方式 L25–31](https://github.com/getlago/lago-api/blob/5a9d5935b027d1db7171c7c015283d5870451305/app/models/user.rb#L25-L31) · [SSOと所属失効時の期待値 L47–76](https://github.com/getlago/lago-api/blob/5a9d5935b027d1db7171c7c015283d5870451305/spec/services/invites/authenticate_user_service_spec.rb#L47-L76)

**テストでの証明**　上流のGraphQL試験は、本人確認に成功した既存会員にトークンを返し、不一致なら422となることを検査する。サービス試験では認証でパスワードの保存値を変更しないこと、リゾルバー試験では匿名の照会に招待トークンを返さないことを確認する。受諾後の各課金APIまでを通した組織分離の試験は、この修正で確認した範囲では未確認。 [既存会員の受諾 L73–107](https://github.com/getlago/lago-api/blob/5a9d5935b027d1db7171c7c015283d5870451305/spec/graphql/mutations/invites/accept_spec.rb#L73-L107) · [パスワード保存値の検査 L16–27](https://github.com/getlago/lago-api/blob/5a9d5935b027d1db7171c7c015283d5870451305/spec/services/invites/authenticate_user_service_spec.rb#L16-L27) · [招待トークンの公開範囲 L44–48](https://github.com/getlago/lago-api/blob/5a9d5935b027d1db7171c7c015283d5870451305/spec/graphql/resolvers/invite_resolver_spec.rb#L44-L48)

**転用原則**　招待する権限と、招待された既存アカウント本人の証明を独立に要求する。複数組織を開けるセッションは、メンバーシップ確定後に発行する。

## Wave 1で未収録だった点をどう埋めたか

1. **受付の重複から確定請求まで**　PE-0041〜0043で、同一取引の再送、締め後の初着、異なる取引で同じ利用者を数える場合を具体化した。イベント数・利用者数・請求書枚数・合計金額を別々に照合できる。
2. **金額を戻す台帳**　PE-0044〜0047で、途中請求の控除元、元明細の税、外部の返金単位、ウォレット入金の消込先をつないだ。部分クレジットの累計、応答喪失後の返金、1セント補正の再実行に検算値がある。
3. **Webhookが課金状態を動かす条件**　PE-0048〜0050で、再送の識別、署名に対応する組織、遅い失敗通知による巻き戻り、課金組織へ入る本人確認を扱った。Wave 1の比較元はBilling・Idempotency・Webhookの収録表にある。 [Wave 1の収録範囲](../bible/production_engineering_bible_v0.2.md)

## 課金・従量計量システムを破綻させない6つの設計原則

1. **冪等キーは業務上の範囲で一意にし、再試行を完了できるようにする。** イベントの受け付けでは組織・契約・取引を一組にし、後処理が投入できなかった行を回復可能にする。返金では同じクレジットノートを外部指示まで追跡する。 [db/structure.sql L11584](https://github.com/getlago/lago-api/blob/1c9f290d1dd6323b9d2de010c3f5941f6dc13990/db/structure.sql#L11584) · [app/services/events/create_service.rb L62–68](https://github.com/getlago/lago-api/blob/1c9f290d1dd6323b9d2de010c3f5941f6dc13990/app/services/events/create_service.rb#L62-L68) · [app/services/credit_notes/refunds/stripe_service.rb L206–225](https://github.com/getlago/lago-api/blob/364e8426f702b6c4a1b0e001f72f337d03280a43/app/services/credit_notes/refunds/stripe_service.rb#L206-L225)
2. **集計境界には、発生時刻・取り込み済みの範囲・同時刻内の順序を明示する。** 期間末直前の遅延初着と、すでに含めた利用の再送で期待値を分ける。同時刻の前払い利用では、自分より前の行を決める比較式を検査する。 [app/services/events/stores/clickhouse_store.rb L837–847](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/app/services/events/stores/clickhouse_store.rb#L837-L847) · [app/services/events/stores/clickhouse_store.rb L590–600](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/app/services/events/stores/clickhouse_store.rb#L590-L600) · [app/services/events/stores/postgres_store.rb L108–133](https://github.com/getlago/lago-api/blob/f2beb916844ad6608d018ff2af6b2d4dc0d1ff34/app/services/events/stores/postgres_store.rb#L108-L133)
3. **控除元を共有する処理は、その所有者のロック下で確定する。** 異なる発火理由でも同じ契約の前回請求を参照する。契約単位で控除を計算・保存し、前払残高の補正では顧客ロック取得後に再判定する。 [app/services/invoices/progressive_billing/base_service.rb L14–27](https://github.com/getlago/lago-api/blob/ce7b81bb93c717109a3453fd3be514a661aef86b/app/services/invoices/progressive_billing/base_service.rb#L14-L27) · [app/services/invoices/progressive_billing/base_service.rb L70–98](https://github.com/getlago/lago-api/blob/ce7b81bb93c717109a3453fd3be514a661aef86b/app/services/invoices/progressive_billing/base_service.rb#L70-L98) · [lib/tasks/migrations/prepaid_credit_rounding_correction.rake L134–144](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/lib/tasks/migrations/prepaid_credit_rounding_correction.rake#L134-L144)
4. **金額の正本と単位を定め、戻す金額に出所を持たせる。** 部分クレジットは元請求の記帳税、外部返金は通貨別の換算、ウォレット出金は充当元の入金明細と突合する。検算は利用者に返す合計だけでなく原資・税・伝票別にも行う。 [app/services/credit_notes/apply_taxes_service.rb L75–98](https://github.com/getlago/lago-api/blob/43f91212c1b07969b179b87f05e8cb88a007c6ef/app/services/credit_notes/apply_taxes_service.rb#L75-L98) · [app/models/payment_providers/stripe_provider.rb L62–82](https://github.com/getlago/lago-api/blob/364e8426f702b6c4a1b0e001f72f337d03280a43/app/models/payment_providers/stripe_provider.rb#L62-L82) · [lib/tasks/migrations/prepaid_credit_rounding_correction.rake L165–183](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/lib/tasks/migrations/prepaid_credit_rounding_correction.rake#L165-L183)
5. **Webhookの配送識別、署名、業務状態の遷移を個別に検査する。** 再送時は同じIDと本文を再署名する。受信側では遅れて届いた失敗で入金済み請求を巻き戻さない。自動再試行を使い切った配送にも結果を残す。 [app/models/webhook.rb L101–117](https://github.com/getlago/lago-api/blob/e5bc93e781d41c993eab4cf755bf1942cd9bc103/app/models/webhook.rb#L101-L117) · [app/services/webhooks/send_http_service.rb L75–88](https://github.com/getlago/lago-api/blob/e5bc93e781d41c993eab4cf755bf1942cd9bc103/app/services/webhooks/send_http_service.rb#L75-L88) · [app/services/payment_requests/payments/stripe_service.rb L132–144](https://github.com/getlago/lago-api/blob/70aadeb0f38b66fb673bde321b93f771ec6f5ea3/app/services/payment_requests/payments/stripe_service.rb#L132-L144)
6. **本人と組織の所属を確かめてから課金状態を変える。** プロバイダー署名の検証に使った組織は、支払対象を引く条件にも必要になる。人が操作する入口では、既存会員の認証と招待先への参加が成功して初めてセッションを発行する。 [app/services/invoices/payments/stripe_service.rb L19–40](https://github.com/getlago/lago-api/blob/70aadeb0f38b66fb673bde321b93f771ec6f5ea3/app/services/invoices/payments/stripe_service.rb#L19-L40) · [app/services/invites/authenticate_user_service.rb L13–24](https://github.com/getlago/lago-api/blob/5a9d5935b027d1db7171c7c015283d5870451305/app/services/invites/authenticate_user_service.rb#L13-L24) · [app/services/invites/accept_service.rb L50–63](https://github.com/getlago/lago-api/blob/5a9d5935b027d1db7171c7c015283d5870451305/app/services/invites/accept_service.rb#L50-L63)
