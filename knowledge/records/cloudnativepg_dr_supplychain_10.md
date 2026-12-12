# CloudNativePG の障害復旧、切り戻し、ソフトウェア供給網を学ぶ10事例

2026年12月10日調査。バックアップからどの取引まで戻るか、更新のどの段階まで旧版に戻せるか、どの配布物に修正が入ったかを、CloudNativePG の実装と配布物から追った。採録は **22 Disaster Recovery 4件、21 Rollback 3件、24 Supply Chain Security 3件**。各事例の主領域で1回ずつ数えた。

候補は指定の `wave2_cloudnative-pg_advisories.json`（4件）、`wave2_cloudnative-pg_prs.json`（200件、レビュー情報を含む）、`wave2_cloudnative-pg_commits.json`（120件）。切り戻し・ローリング更新・来歴証明の実装は、同じリポジトリのGit履歴からも選んだ。出典の行番号はリンク先のコミットに固定した。重要度は顧客データ・運用への影響についての本稿の評価。**P0** は該当機能を公開する前の必須条件、**P1** は該当する更新方式・配布形態を使い始めるまでに整える項目とした。

## PE-0061　昇格をまたいだ取引をベースバックアップから復元する

- **領域 / 重要度 / 公開前必須度**　22 Disaster Recovery ／ Critical ／ **P0**
- **出典**　[PR #10818](https://github.com/cloudnative-pg/cloudnative-pg/pull/10818) · [d149135431e40a814c68cd446392c6b8caf7d901](https://github.com/cloudnative-pg/cloudnative-pg/commit/d149135431e40a814c68cd446392c6b8caf7d901) · [internal/cmd/manager/walrestore/cmd.go L460–489](https://github.com/cloudnative-pg/cloudnative-pg/blob/d149135431e40a814c68cd446392c6b8caf7d901/internal/cmd/manager/walrestore/cmd.go#L460-L489)
- **何が問題だったか**　外部アーカイブから新しいクラスタを起こす時点では、昇格して履歴を報告したプライマリがなく、`TimelineID` は 0。従来の「クラスタより未来の履歴を拒否」という判定がすべての正の番号の `.history` に作用した。ベースバックアップ時のタイムラインで復元が止まり、その後のプライマリ切替で生まれた取引が欠けたまま起動し得た。
- **核心の実装**　`validateTimelineHistoryFile` に `clusterTimeline == 0` の早期復帰を追加。履歴が確定した稼働中のレプリカでは `fileTimeline > clusterTimeline` を引き続き拒む。PITR（時点指定復元）は、指定時点より前に完了したベースバックアップから、その時点まで連続するWAL（先行書き込みログ）を再生する。この修正は分岐をまたぐための履歴ファイルを正しく扱う。[PITRの復元原理 L287–306](https://github.com/cloudnative-pg/cloudnative-pg/blob/0301ec0b601e1f961de064409ff3808a344f562f/docs/src/recovery.md#L287-L306) · [時刻指定時のバックアップ選択 L336–355](https://github.com/cloudnative-pg/cloudnative-pg/blob/0301ec0b601e1f961de064409ff3808a344f562f/docs/src/recovery.md#L336-L355)
- **設計判断と範囲**　初回復元でまだ履歴を知らない状態と、稼働中レプリカが既知の履歴から外れる状態は、同じ大小比較では扱えない。追加した例外はタイムライン未確定時に限定され、復元できる上限は連続して保存されたWALの末端になる。
- **検証方法**　上流E2Eは、過去の復元先とそのボリュームが消えたのを待ってから、切替後に別テーブルへ書き込み、WALをアーカイブして新規復元する。元の表と切替後の表をそれぞれ2行と照合する。このケースは分岐を越える検証で、時刻で止める境界は次の事例で検証している。[復元先の初期化 L278–300](https://github.com/cloudnative-pg/cloudnative-pg/blob/d149135431e40a814c68cd446392c6b8caf7d901/tests/e2e/backup_restore_objectstore_test.go#L278-L300) · [切替後の書き込みと復元結果 L310–356](https://github.com/cloudnative-pg/cloudnative-pg/blob/d149135431e40a814c68cd446392c6b8caf7d901/tests/e2e/backup_restore_objectstore_test.go#L310-L356)
- **少人数SaaSへの原則**　バックアップ取得後に確定した注文IDを1件控える。DBの切替後にも注文を作り、両方が別の復元先から読めることを確かめる。

## PE-0062　PITRの停止時刻を前後のデータで検査する

- **領域 / 重要度 / 公開前必須度**　22 Disaster Recovery ／ High ／ **P0**
- **出典**　[PR #8981](https://github.com/cloudnative-pg/cloudnative-pg/pull/8981) · [40d26b00c4481335d242e87b3d8a0a8717d77956](https://github.com/cloudnative-pg/cloudnative-pg/commit/40d26b00c4481335d242e87b3d8a0a8717d77956) · [tests/e2e/volume_snapshot_test.go L290–315](https://github.com/cloudnative-pg/cloudnative-pg/blob/40d26b00c4481335d242e87b3d8a0a8717d77956/tests/e2e/volume_snapshot_test.go#L290-L315) · [tests/e2e/fixtures/volume_snapshot/cluster-pvc-snapshot-restore-rfc3339-pitr.yaml.template L17–35](https://github.com/cloudnative-pg/cloudnative-pg/blob/40d26b00c4481335d242e87b3d8a0a8717d77956/tests/e2e/fixtures/volume_snapshot/cluster-pvc-snapshot-restore-rfc3339-pitr.yaml.template#L17-L35)
- **何が問題だったか**　運用手順が渡すRFC 3339形式の `targetTime` で、正しい時刻に止まることが従来のテスト範囲から漏れていた。最新まで再生してしまう復元も、誤削除したデータを戻す用途では失敗になる。
- **核心の差分**　コールドスナップショット取得後に値1・2を入れ、PostgreSQL形式の時刻とRFC 3339形式の時刻を記録する。その後に値3・4を追加しWALをアーカイブする。以前からの形式に加え、`time.Now().Format(time.RFC3339)` を渡す別の復元先を作り、両方に同じ検査を適用した。時刻パーサーの修正はPR本文が参照する別変更で、このPRが追加したのはE2Eの検査である。[2種類の復元とアサーション L313–365](https://github.com/cloudnative-pg/cloudnative-pg/blob/40d26b00c4481335d242e87b3d8a0a8717d77956/tests/e2e/volume_snapshot_test.go#L313-L365)
- **設計判断と範囲**　スナップショットの完了、WALの保存、復元先のReady、SQLの結果を順に見ることで、どこで失敗したかを分けられる。上流の最終アサーションは行数2。各主キーの一致や、離れた時計の時刻ずれまでは保証しない。[元スナップショットの完了条件 L263–286](https://github.com/cloudnative-pg/cloudnative-pg/blob/40d26b00c4481335d242e87b3d8a0a8717d77956/tests/e2e/volume_snapshot_test.go#L263-L286)
- **検証方法**　自社の演習では復元したい時刻の前後に識別可能な取引を各1件コミットし、DB側の時刻を記録する。別DBで「前のIDは1件、後のIDは0件」をSQLで判定し、復元開始からアプリの読み取り成功までを測る。
- **少人数SaaSへの原則**　復元の合格条件に、残るべき取引と消えるべき取引を一つずつ書く。これで再生不足と再生し過ぎの両方を検出できる。

## PE-0063　フェンシングの成否を、成功応答を返した書き込みで測る

- **領域 / 重要度 / 公開前必須度**　22 Disaster Recovery ／ Critical ／ **P0**
- **出典**　[PR #12136](https://github.com/cloudnative-pg/cloudnative-pg/pull/12136) · [0e14dbbdb6edd8a6d5a7db54a9b9636486b970c0](https://github.com/cloudnative-pg/cloudnative-pg/commit/0e14dbbdb6edd8a6d5a7db54a9b9636486b970c0) · [tests/e2e/primary_fencing_test.go L52–81](https://github.com/cloudnative-pg/cloudnative-pg/blob/0e14dbbdb6edd8a6d5a7db54a9b9636486b970c0/tests/e2e/primary_fencing_test.go#L52-L81) · [internal/cmd/manager/instance/run/lease/stepdown.go L90–110](https://github.com/cloudnative-pg/cloudnative-pg/blob/0e14dbbdb6edd8a6d5a7db54a9b9636486b970c0/internal/cmd/manager/instance/run/lease/stepdown.go#L90-L110)
- **何が問題だったか**　制御プロセスが停止してもPostgreSQLは動き続けることがある。旧プライマリがまだ書き込みに成功応答を返せる状態で別のインスタンスも受け付けると、書き込み先が二つに分かれる。Podの役割表示だけでは利用者が成功と見た取引の行方を確かめられない。
- **確認した実装**　プライマリは最後に成功したLease更新からの経過時間とほかのインスタンスから見たプライマリの状態を判断に使う。追加されたE2Eでは3台、同期スタンバイ1台必須とし、各Podを直接宛先にした書き込みの成功応答（ACK）を記録する。制御プロセス停止、またはピア間通信を残したAPIサーバーとの分断を90秒続け、解除後も30秒観測する。[同期レプリケーション設定 L5–12](https://github.com/cloudnative-pg/cloudnative-pg/blob/0e14dbbdb6edd8a6d5a7db54a9b9636486b970c0/tests/e2e/fixtures/primary_fencing/cluster-primary-fencing.yaml.template#L5-L12)
- **設計判断と範囲**　安全性の判定は「成功応答を返す書き手が重ならない」「成功済みの行が最終プライマリに揃う」。上流PRの既定設定での観測では、どちらの障害でも旧プライマリが復帰または継続した。引継ぎ時刻の比較は実際に役割が移った場合だけ評価される。停止完了までの余裕はLeaseの期限とピアの応答時間にも依存する。[復帰・引継ぎ・ACK照合 L380–432](https://github.com/cloudnative-pg/cloudnative-pg/blob/0e14dbbdb6edd8a6d5a7db54a9b9636486b970c0/tests/e2e/primary_fencing_test.go#L380-L432)
- **検証方法**　隔離した検証環境で連番付きの書き込みを送り、Lease更新が実際に止まったことを確かめる。引継ぎが発生した場合は旧側の最終ACKが新側の最初のACKより早いことを確認し、どちらの復帰経路でも最終DBからACK済みIDを全件引く。[障害が効いたことの検査 L328–350](https://github.com/cloudnative-pg/cloudnative-pg/blob/0e14dbbdb6edd8a6d5a7db54a9b9636486b970c0/tests/e2e/primary_fencing_test.go#L328-L350)
- **少人数SaaSへの原則**　マネージドDBなら、サービスが提供する検証用の切替でアプリから取れた成功IDを照合する。二重書き込みの検査には、旧接続先を使い続けるワーカーも含める。

## PE-0064　計画切替では旧プライマリの最終WAL位置まで待つ

- **領域 / 重要度 / 公開前必須度**　22 Disaster Recovery ／ Critical ／ **P0**
- **出典**　[PR #11932](https://github.com/cloudnative-pg/cloudnative-pg/pull/11932) · [b379692e218f1527b4fced8231533e01fe580d26](https://github.com/cloudnative-pg/cloudnative-pg/commit/b379692e218f1527b4fced8231533e01fe580d26) · [internal/management/controller/promotion_gate.go L103–115](https://github.com/cloudnative-pg/cloudnative-pg/blob/b379692e218f1527b4fced8231533e01fe580d26/internal/management/controller/promotion_gate.go#L103-L115) · [最終位置との比較 L226–297](https://github.com/cloudnative-pg/cloudnative-pg/blob/b379692e218f1527b4fced8231533e01fe580d26/internal/management/controller/promotion_gate.go#L226-L297)
- **何が問題だったか**　レプリカが正常でも、旧プライマリで確定した最後の取引がまだ届いていない場合がある。ここで計画切替を完了すると、新プライマリにその取引が見えなくなる。WALの位置（LSN）は、どのタイムライン上の位置かと組にして読む必要がある。
- **核心の差分**　正常停止した旧プライマリがLeaseに残した最終LSN・タイムラインを昇格候補と照合する。候補が先の別タイムラインなら `promotionBlocked`、WALが足りなければ `promotionWait`、古いタイムラインでも待機。履歴が一致し最終位置に達すれば `promotionProceed`。保留は `PromotionHeldBack` イベントで観測できる。[保留イベントと未昇格の確認 L140–155](https://github.com/cloudnative-pg/cloudnative-pg/blob/b379692e218f1527b4fced8231533e01fe580d26/tests/e2e/promotion_held_back_test.go#L140-L155)
- **設計判断と範囲**　正常停止で確定した終点には待つ根拠がある。障害によるフェイルオーバーや、旧側の位置が欠落・解釈不能の場合には昇格を許す。一方、旧側の終点が確かで候補側の位置だけが不明なら待つ。これが計画切替と緊急復旧で選んだ可用性の違いである。[旧側の位置が不明な場合 L129–155](https://github.com/cloudnative-pg/cloudnative-pg/blob/b379692e218f1527b4fced8231533e01fe580d26/internal/management/controller/promotion_gate.go#L129-L155) · [フェイルオーバーの分岐 L185–191](https://github.com/cloudnative-pg/cloudnative-pg/blob/b379692e218f1527b4fced8231533e01fe580d26/internal/management/controller/promotion_gate.go#L185-L191)
- **検証方法**　上流E2Eは遅れた候補への切替を保留させ、取り消して旧側に戻ると元のデータが読めることを検査する。損失を許容して保留を解除したシナリオでは、候補に未着だったデータが実際に欠けることも検査する。[取消し・損失許容・障害時の3経路 L199–249](https://github.com/cloudnative-pg/cloudnative-pg/blob/b379692e218f1527b4fced8231533e01fe580d26/tests/e2e/promotion_held_back_test.go#L199-L249)
- **少人数SaaSへの原則**　計画切替では旧側の書き込みを閉じ、最終確定IDを新側で読めてから接続先を移す。緊急昇格では、失われ得る区間を記録して照合対象にする。

## PE-0065　失敗したメジャー更新を打ち切り、旧版で再起動する

- **領域 / 重要度 / 公開前必須度**　21 Rollback ／ Critical ／ **P0**
- **出典**　[PR #10104](https://github.com/cloudnative-pg/cloudnative-pg/pull/10104) · [5b7b799c6c4ceed6058bb24a069053066821b048](https://github.com/cloudnative-pg/cloudnative-pg/commit/5b7b799c6c4ceed6058bb24a069053066821b048) · [pkg/reconciler/majorupgrade/job.go L94–99](https://github.com/cloudnative-pg/cloudnative-pg/blob/5b7b799c6c4ceed6058bb24a069053066821b048/pkg/reconciler/majorupgrade/job.go#L94-L99) · [pkg/reconciler/majorupgrade/reconciler.go L325–385](https://github.com/cloudnative-pg/cloudnative-pg/blob/5b7b799c6c4ceed6058bb24a069053066821b048/pkg/reconciler/majorupgrade/reconciler.go#L325-L385)
- **何が問題だったか**　新しいイメージに必要な拡張が欠けている場合、同じ `pg_upgrade` を再試行しても前提条件は変わらない。設定を元のイメージに戻しても、残った更新Jobと更新先を指す状態情報が、旧版の再起動を妨げた。
- **核心の差分**　Jobを `BackoffLimit = 0` にした。成功済みJobは完了処理へ送る。未完了のJobで要求メジャー版が記録済みのデータ版以下に戻った場合は、Jobを子リソースごと削除し、楽観ロック付きで `Status.Image` を `PGDataImageInfo.Image` に戻して再調整する。実行中のJobもこの条件の対象になる。[完了処理を先に判定する分岐 L65–85](https://github.com/cloudnative-pg/cloudnative-pg/blob/5b7b799c6c4ceed6058bb24a069053066821b048/pkg/reconciler/majorupgrade/reconciler.go#L65-L85)
- **設計判断と範囲**　対象は旧データで再起動できる段階の中止。上流は `pg_upgrade --link` を使い、事前のフルバックアップを推奨する。PostgreSQLではリンク方式で新クラスタを起動すると旧クラスタの共有データファイルも変わる。この段階を越えた復帰は独立したバックアップから計画し、新版で受けた取引の扱いを決める。[更新の順序と事前バックアップ L98–120](https://github.com/cloudnative-pg/cloudnative-pg/blob/5b7b799c6c4ceed6058bb24a069053066821b048/docs/src/postgres_upgrades.md#L98-L120) · [PostgreSQLの旧クラスタへの復帰条件](https://www.postgresql.org/docs/18/pgupgrade.html#PGUPGRADE-STEP-REVERT)
- **検証方法**　上流E2Eは `pgvector` を必要とするDBを、同拡張を欠くイメージに更新して失敗させる。元のイメージに戻し、Jobの消滅、Ready、旧メジャー版、タイムラインIDの維持を検査する。業務上の合格条件には更新前の代表取引の読み取りも加える。[失敗条件 L350–357](https://github.com/cloudnative-pg/cloudnative-pg/blob/5b7b799c6c4ceed6058bb24a069053066821b048/tests/e2e/cluster_major_upgrade_test.go#L350-L357) · [旧版の再指定とJobの消滅 L439–479](https://github.com/cloudnative-pg/cloudnative-pg/blob/5b7b799c6c4ceed6058bb24a069053066821b048/tests/e2e/cluster_major_upgrade_test.go#L439-L479) · [復帰結果 L610–623](https://github.com/cloudnative-pg/cloudnative-pg/blob/5b7b799c6c4ceed6058bb24a069053066821b048/tests/e2e/cluster_major_upgrade_test.go#L610-L623)
- **少人数SaaSへの原則**　マイグレーションには再試行を打ち切る条件と旧版で再開できる最終地点を持たせる。DBの更新後に書き込みを再開する時点を、復旧手順の分岐にする。

## PE-0066　旧新版のハッシュ計算法が違ってもローリング更新を完走させる

- **領域 / 重要度 / 公開前必須度**　21 Rollback ／ High ／ **P1**
- **出典**　[PR #10342](https://github.com/cloudnative-pg/cloudnative-pg/pull/10342) · [324709cabaa73a4961f5a59116ef9d676148056a](https://github.com/cloudnative-pg/cloudnative-pg/commit/324709cabaa73a4961f5a59116ef9d676148056a) · [internal/controller/cluster_controller.go L1090–1107](https://github.com/cloudnative-pg/cloudnative-pg/blob/324709cabaa73a4961f5a59116ef9d676148056a/internal/controller/cluster_controller.go#L1090-L1107) · [internal/controller/cluster_upgrade.go L339–377](https://github.com/cloudnative-pg/cloudnative-pg/blob/324709cabaa73a4961f5a59116ef9d676148056a/internal/controller/cluster_upgrade.go#L339-L377)
- **何が問題だったか**　旧版はPostgreSQL設定ハッシュに `cnpg.*` を含め、新版は除外していた。有効な設定が同じでも旧新版の報告値が割れ、全Podのハッシュ一致を待つ処理が残りのPodの更新を止めた。更新しない限り一致しないので、自力で解消しない。
- **核心の差分**　全体が不一致の場合に `isConfigNonUniformityFromUpgrade` を使う。ブートストラップ用イメージと実行ファイルのハッシュを組にし、観測可能な版グループが複数あり、各グループ内が一致するときは更新を進める。同じ版の中に異なる設定ハッシュがあれば再調整を待つ。イメージを交換する更新と、実行ファイルだけを差し替える更新の双方を識別できる。
- **設計判断と範囲**　版と差異の並びから更新時の不一致を判定する設計で、設定内容そのものの意味を比較する処理ではない。Pod・イメージ・設定ハッシュを取得できない項目は判定から外れる。旧新版混在を許せる時間と、全台更新後に期待する動作を別に定める。[観測可能なPodとグループ内の比較 L344–377](https://github.com/cloudnative-pg/cloudnative-pg/blob/324709cabaa73a4961f5a59116ef9d676148056a/internal/controller/cluster_upgrade.go#L344-L377)
- **検証方法**　上流単体テストには、旧2台＋新1台で各版内は一致するケース、同じイメージで実行ファイルだけが違うケース、同一版で設定の伝播途中のケースがある。それぞれ「進む」「進む」「待つ」を照合する。SaaSでは旧ワーカーと新APIを同時に動かし、同じ取引の読み書き・再処理を確認する。[混在時の正例と負例 L851–886](https://github.com/cloudnative-pg/cloudnative-pg/blob/324709cabaa73a4961f5a59116ef9d676148056a/internal/controller/cluster_upgrade_test.go#L851-L886)
- **少人数SaaSへの原則**　設定やジョブ形式を変えるときは旧・新の読み手が同時に動く期間をテストする。切り戻し用の旧版も同じ互換性テストに含める。

## PE-0067　旧メジャー版のスナップショットをレプリカ増設元から除く

- **領域 / 重要度 / 公開前必須度**　21 Rollback ／ Critical ／ **P0**
- **出典**　[PR #8475](https://github.com/cloudnative-pg/cloudnative-pg/pull/8475) · [62c6bd028ac7aadcca922bb9eba401786a7afde9](https://github.com/cloudnative-pg/cloudnative-pg/commit/62c6bd028ac7aadcca922bb9eba401786a7afde9) · [pkg/reconciler/persistentvolumeclaim/storagesource.go L117–178](https://github.com/cloudnative-pg/cloudnative-pg/blob/62c6bd028ac7aadcca922bb9eba401786a7afde9/pkg/reconciler/persistentvolumeclaim/storagesource.go#L117-L178)
- **何が問題だったか**　DBのメジャー更新後にレプリカを作り直す際、直近の完了済みスナップショットが旧メジャー版の物理データを含むことがある。作成時刻とバックアップの完了状態だけで選ぶと、新版の復旧元に互換性のないデータを渡してしまう。
- **核心の差分**　要求されたPostgreSQLメジャー版を取得し、`PGDataImageInfo` があるクラスタでは `backup.Status.MajorVersion` が0か、要求版と異なれば候補を飛ばす。新しい順から、完了済みでクラスタ作成以前ではなく、メジャー版の条件も満たすバックアップを選ぶ。候補を除外してもバックアップ自体は残る。
- **設計判断と範囲**　要求版を解決できない場合は候補リストからの選択を終了する。一方、古い状態等でクラスタ側の `PGDataImageInfo` が欠けている場合、この版ではメジャー版フィルタを適用しない。バックアップ一覧からの自動選択に対するガードであり、起動元に指定されたスナップショットを扱う別経路もある。[WALの前提と別の復元元への分岐 L88–112](https://github.com/cloudnative-pg/cloudnative-pg/blob/62c6bd028ac7aadcca922bb9eba401786a7afde9/pkg/reconciler/persistentvolumeclaim/storagesource.go#L88-L112)
- **検証方法**　上流単体テストは、クラスタ側情報なしなら従来互換、情報ありでバックアップ版が欠落すれば除外、既知の版不一致でも除外する場合を検査する。運用では新版のフルバックアップを別DBに復元し、旧版用の復旧点と混在しても正しく選べることを確かめる。[欠落・不一致のテスト L373–445](https://github.com/cloudnative-pg/cloudnative-pg/blob/62c6bd028ac7aadcca922bb9eba401786a7afde9/pkg/reconciler/persistentvolumeclaim/storagesource_test.go#L373-L445) · [メジャー更新後の新しいベースバックアップ L128–141](https://github.com/cloudnative-pg/cloudnative-pg/blob/0301ec0b601e1f961de064409ff3808a344f562f/docs/src/postgres_upgrades.md#L128-L141)
- **少人数SaaSへの原則**　復旧点にDBメジャー版と取得元を記録する。メジャー更新の完了条件に「新版の復旧点から1回戻せた」を加える。

## PE-0068　ビルド用と実行用のベースイメージをダイジェストで固定する

- **領域 / 重要度 / 公開前必須度**　24 Supply Chain Security ／ High ／ **P0**
- **出典**　[PR #11998](https://github.com/cloudnative-pg/cloudnative-pg/pull/11998) · [c423040544b80f62642359d6cc61143576df57ee](https://github.com/cloudnative-pg/cloudnative-pg/commit/c423040544b80f62642359d6cc61143576df57ee) · [Dockerfile L1–13](https://github.com/cloudnative-pg/cloudnative-pg/blob/c423040544b80f62642359d6cc61143576df57ee/Dockerfile#L1-L13) · [docker-bake.hcl L62–71](https://github.com/cloudnative-pg/cloudnative-pg/blob/c423040544b80f62642359d6cc61143576df57ee/docker-bake.hcl#L62-L71) · [Bakeから実際のビルドに渡すBASE L90–96](https://github.com/cloudnative-pg/cloudnative-pg/blob/c423040544b80f62642359d6cc61143576df57ee/docker-bake.hcl#L90-L96)
- **何が問題だったか**　可変タグで引く入力が一つでもあれば、同じコミットから再ビルドしたときの中身が変わり得る。最終イメージのほか、ビルド段で作ってコピーするファイルも配布物に入る。このPRは既に固定されていた入力の更新履歴である。
- **核心の差分**　Distrolessの `nonroot` のSHA-256接頭辞は `aafe993 → 8ce6dd8`、`debug-nonroot` は `7df9fac → 3e7f48d`。実ファイルには64桁のダイジェストがある。前者はDockerfileの既定値とBakeの上書き値で揃え、後者はビルド段の `FROM` に固定した。Renovateはこの系列の更新を一つのグループにする。[Distrolessの更新設定 L320–328](https://github.com/cloudnative-pg/cloudnative-pg/blob/c423040544b80f62642359d6cc61143576df57ee/.github/renovate.json5#L320-L328)
- **設計判断と範囲**　固定により更新内容をレビューできる一方、固定した入力にも修正の取り込みが必要になる。Actionsにもコミット固定の方針と実例がある。再利用するSLSA生成ワークフローには、ダウンロードURLの解決にタグが必要という上流記載の例外がある。全依存がSHA固定済みと仮定すると、この差を見落とす。[固定ポリシー L3–8](https://github.com/cloudnative-pg/cloudnative-pg/blob/c423040544b80f62642359d6cc61143576df57ee/.github/renovate.json5#L3-L8) · [checkoutのコミット固定 L63–65](https://github.com/cloudnative-pg/cloudnative-pg/blob/c423040544b80f62642359d6cc61143576df57ee/.github/workflows/release-publish.yml#L63-L65) · [SLSA生成器のタグ固定と理由 L305–313](https://github.com/cloudnative-pg/cloudnative-pg/blob/c423040544b80f62642359d6cc61143576df57ee/.github/workflows/release-publish.yml#L305-L313)
- **検証方法**　検証用ビルドの解決済み入力を確認し、Dockerfile既定値、Bakeが上書きする値、ビルド段の固定値をレビュー済みPRと照合する。更新前のダイジェストを指定したとき旧入力を再取得できることも確認する。これは入力の同一性の検査で、ビルド全体の再現性には他の入力・設定の検証も要る。
- **少人数SaaSへの原則**　自分で指定するCIのActionとコンテナの入力を固定し、更新を小さなPRで受ける。切り戻し用には本番で動いた完成品のダイジェストを控える。

## PE-0069　Cosignでマルチアーキテクチャ索引と個別イメージを署名する

- **領域 / 重要度 / 公開前必須度**　24 Supply Chain Security ／ High ／ **P1**
- **出典**　[PR #11971](https://github.com/cloudnative-pg/cloudnative-pg/pull/11971) · [4a29ae8013c346cc8c0ed9a48fc93df8ea29ef21](https://github.com/cloudnative-pg/cloudnative-pg/commit/4a29ae8013c346cc8c0ed9a48fc93df8ea29ef21) · [.github/workflows/release-publish.yml L259–272](https://github.com/cloudnative-pg/cloudnative-pg/blob/4a29ae8013c346cc8c0ed9a48fc93df8ea29ef21/.github/workflows/release-publish.yml#L259-L272) · [ビルド対象のCPU L75–86](https://github.com/cloudnative-pg/cloudnative-pg/blob/4a29ae8013c346cc8c0ed9a48fc93df8ea29ef21/docker-bake.hcl#L75-L86)
- **何が問題だったか**　複数CPU向けイメージの入口であるOCI索引を署名すれば、索引に載る子マニフェストはダイジェストで保護される。一方、利用者がCPU別のマニフェストを直接固定し、そのダイジェストについて署名者を検証すると、個別の署名が見つからなかった。
- **核心の差分**　Bakeの結果から `image.name` と `containerimage.digest` を取り出して署名対象を組み立てる。公開工程の `cosign sign --yes` に `--recursive` を追加し、索引と子マニフェストを署名する。GitHub ActionsのOIDCを使い、署名工程を持つJobは `id-token: write` を要求する。[署名ジョブの権限 L113–120](https://github.com/cloudnative-pg/cloudnative-pg/blob/4a29ae8013c346cc8c0ed9a48fc93df8ea29ef21/.github/workflows/release-publish.yml#L113-L120) · [公式の署名者・発行者の検証方法 L124–139](https://github.com/cloudnative-pg/cloudnative-pg/blob/4a29ae8013c346cc8c0ed9a48fc93df8ea29ef21/docs/src/security.md#L124-L139)
- **設計判断と範囲**　索引から辿る利用者とCPU別に固定する利用者の両方が、自分の使うダイジェストで独立して検証できる。代償は署名・保管・検査の対象数。証明書に期待するリポジトリ、ワークフロー、リリースタグを指定することで、別の正規ワークフローで作られた署名との取り違えも検出できる。
- **検証方法と実測**　公開済みの **v1.31.0-rc2** から下表の3対象を取得し、GitHub CLIの `gh attestation verify --bundle-from-oci` で検証した。発行者を `https://token.actions.githubusercontent.com`、署名者を `release-publish.yml@refs/tags/v1.31.0-rc2` の完全なワークフローURL、述語を `https://sigstore.dev/cosign/sign/v1` に固定し、ソースのタグとコミットも指定。3件とも成功し、期待署名者のタグだけをrc1に変更すると索引の検証は失敗した。観測対象はこのリリース候補の標準イメージ。[検証対象タグの署名工程 L265–272](https://github.com/cloudnative-pg/cloudnative-pg/blob/b48093a3ebf62735663be9cbc9cde083d51641fe/.github/workflows/release-publish.yml#L265-L272) · [署名した公開実行](https://github.com/cloudnative-pg/cloudnative-pg/actions/runs/47394073860)
- **少人数SaaSへの原則**　本番ランタイムが実際に取得するダイジェストをデプロイの検査単位にする。署名の有無と併せて「どのCIがどのリリースで署名したか」を照合する。

| v1.31.0-rc2 の対象 | 署名検証に使ったSHA-256 |
|---|---|
| OCI索引 | `b1f3cf8a6572feecbeedb42551384dbc6774141168b30846910894be8fe8c93e` |
| linux/amd64 | `0c8596697cc93d9bd6089153b6c49c5cf2786a5d364bcc005a65afaa88186635` |
| linux/arm64 | `5d8cadac60bbc7a4074553fae520eef8c26bec29b7a26ee5578ab9ad0e7c8dc4` |

Cosignでamd64を照合する例。索引とarm64も対象ダイジェストを差し替えて検証できる。

```sh
cosign verify \
  --certificate-identity 'https://github.com/cloudnative-pg/cloudnative-pg/.github/workflows/release-publish.yml@refs/tags/v1.31.0-rc2' \
  --certificate-oidc-issuer 'https://token.actions.githubusercontent.com' \
  ghcr.io/cloudnative-pg/cloudnative-pg@sha256:0c8596697cc93d9bd6089153b6c49c5cf2786a5d364bcc005a65afaa88186635
```

## PE-0070　公式アドバイザリの修正版を、SBOMと署名済みのビルド来歴で配布物まで追う

- **領域 / 重要度 / 公開前必須度**　24 Supply Chain Security ／ Critical ／ **P0**
- **出典**　[PR #10048](https://github.com/cloudnative-pg/cloudnative-pg/pull/10048) · [d107281b17b536bb02ff2ba09f83ca5291e46147](https://github.com/cloudnative-pg/cloudnative-pg/commit/d107281b17b536bb02ff2ba09f83ca5291e46147) · [バイナリのハッシュの受け渡し L194–201](https://github.com/cloudnative-pg/cloudnative-pg/blob/d107281b17b536bb02ff2ba09f83ca5291e46147/.github/workflows/release-publish.yml#L194-L201) · [.github/workflows/release-publish.yml L289–322](https://github.com/cloudnative-pg/cloudnative-pg/blob/d107281b17b536bb02ff2ba09f83ca5291e46147/.github/workflows/release-publish.yml#L289-L322)
- **何が問題だったか**　修正したソース、公開したCLI、運用中のOperatorイメージはそれぞれ別の対象。アドバイザリの修正版が判明しても、どのビルドがどのバイト列を配布したかの対応がなければ、利用者は配備物に修正が入ったかを追跡できない。下表の4件はOperatorの実行時の問題で、本事例には公開後の修正配布を追う材料として採用した。
- **核心の差分・実設定**　PRはGoReleaserのチェックサムを汎用SLSA生成器に、イメージ名とダイジェストをコンテナ用生成器に渡す2工程を追加した。実際のv1.30.0では、SyftとGoReleaserがCLIのarchive・package用SBOMを生成し、Bakeはイメージ用に `type=sbom` と `type=provenance,mode=max` を指定している。SBOM（ソフトウェア部品表）は構成部品の一覧、来歴はビルドの主体・入力・成果物を結ぶ記録である。[SyftとGoReleaser L184–193](https://github.com/cloudnative-pg/cloudnative-pg/blob/4b5e244a7d031f67e025c83c1555e7726ecbbfa1/.github/workflows/release-publish.yml#L184-L193) · [.goreleaser.yml L127–134](https://github.com/cloudnative-pg/cloudnative-pg/blob/4b5e244a7d031f67e025c83c1555e7726ecbbfa1/.goreleaser.yml#L127-L134) · [docker-bake.hcl L98–105](https://github.com/cloudnative-pg/cloudnative-pg/blob/4b5e244a7d031f67e025c83c1555e7726ecbbfa1/docker-bake.hcl#L98-L105)
- **設計判断と範囲**　汎用SLSA生成器と公開ワークフローは署名主体が異なるため、証明書に期待する名前を別々に指定する。DB内の権限や運用設定の不備はSBOMのパッケージ名だけでは判定できない。各GHSAの対象コンポーネント・修正系列・必要な事後処置と、実際に配備したダイジェストの両方を見る。検証した範囲は下記の公開物で、SLSAレベルの独立監査や利用企業での対策完了は評価範囲外。
- **検証方法と実測**　公開リリース **v1.30.0** のタグが指すソースコミットと配布物を照合した。署名検証にはSigstoreの `@sigstore/verify` 3.1.1を用い、公開信頼ルート、透明性ログ、GitHub ActionsのOIDC発行者、期待するワークフローURLを検査した。上流の再検証手順には `cosign verify-blob` と `slsa-verifier verify-artifact` がある。[配布物の検証手順 L456–480](https://github.com/cloudnative-pg/cloudnative-pg/blob/4b5e244a7d031f67e025c83c1555e7726ecbbfa1/docs/src/installation_upgrade.md#L456-L480) · [タグのコミット 4b5e244a7d031f67e025c83c1555e7726ecbbfa1](https://github.com/cloudnative-pg/cloudnative-pg/commit/4b5e244a7d031f67e025c83c1555e7726ecbbfa1) · [v1.30.0の公開物](https://github.com/cloudnative-pg/cloudnative-pg/releases/tag/v1.30.0) · [リリース実行](https://github.com/cloudnative-pg/cloudnative-pg/actions/runs/28387587692)
- **少人数SaaSへの原則**　リリースごとに「ソースSHA・配布物のダイジェスト・SBOM・検証に使う署名者」をひも付ける。GHSAを受けたら、影響を受ける本番環境と更新後の実行版を同じ台帳で追う。

**公開物で照合できたこと**

| v1.30.0 の対象 | 照合結果 |
|---|---|
| リリース用YAML | `cnpg-1.30.0.yaml` のSHA-256は `f8bede43fe4ee0d478c2355b204a36876b2ae4faac60f2a9452280b293da3b88`。配布されたSigstore bundleで署名検証に成功し、改行を1バイト足すと検証に失敗。YAML中のイメージ指定は `:1.30.0` というタグなので、次行の索引ダイジェストを別途照合した。 |
| Operatorイメージ | GHCRの `1.30.0` が返した索引は `sha256:a2701eb97cdd2a34b1fdb2cb51987f544b706e40bec72ae7146cd8580efefebb`。その索引の署名者が当該タグの公開ワークフローであることを検証した。索引から辿ったamd64とarm64の各SBOMはいずれもSPDX 2.3で、各statementのsubjectは対応するCPUのマニフェストダイジェストと一致した。 |
| Linux x86-64 CLIとそのSBOM | `multiple.intoto.jsonl` の署名者はSLSA汎用生成器 `generator_generic_slsa3.yml@refs/tags/v2.1.0`。署名を検証した来歴はv1.30.0のソースコミットを材料に持ち、32個のsubjectを含む。実際に取得した `kubectl-cnpg_1.30.0_linux_x86_64.tar.gz` のSHA-256は `33784dc3b61edb0ddb1a68db6ef045bd32daace5db2ec1f0a02e0e8185eef7eb`、対応する `.tar.gz.sbom.json` は `1d8866c1cbace231d98383c8853f91b85eb455172bbb02f4d1a546cfa0f31436`。どちらも来歴のsubjectおよびGitHub公開資産の値と一致。CLIアーカイブのSBOMには106個のpackageエントリがある。 |

**指定の公式Security Advisory 4件と配布版の対応**　修正版欄は各報告が公開時に明示した版。3件はv1.30.0のリリースノートにも対策があり、メトリクス収集の対策は同タグの実装で確認できる。[3件の修正記録 L135–168](https://github.com/cloudnative-pg/cloudnative-pg/blob/4b5e244a7d031f67e025c83c1555e7726ecbbfa1/docs/src/release_notes/v1.30.md#L135-L168) · [メトリクス専用ロールの権限 L46–71](https://github.com/cloudnative-pg/cloudnative-pg/blob/4b5e244a7d031f67e025c83c1555e7726ecbbfa1/pkg/management/postgres/metrics_exporter_role.go#L46-L71) · [メトリクス用の接続 L878–882](https://github.com/cloudnative-pg/cloudnative-pg/blob/4b5e244a7d031f67e025c83c1555e7726ecbbfa1/pkg/management/postgres/instance.go#L878-L882)

| 問題と防御側で見る点 | 公開時の修正版 | 公式報告・公式の重要度 |
|---|---|---|
| Instance Managerの管理通信。Operatorのクライアント証明書の指紋を照合する。旧系列を運用する間は管理通信の到達範囲を確認する。 | 1.30.0 | Moderate · [GHSA-7qwx-x8ff-3px9](https://github.com/cloudnative-pg/cloudnative-pg/security/advisories/GHSA-7qwx-x8ff-3px9) |
| Operatorが発行するSQLの名前解決。接続時に `search_path` を固定する。 | 1.28.4 / 1.29.2 / 1.30.0 | Critical · [GHSA-x8c2-3p4r-v9r6](https://github.com/cloudnative-pg/cloudnative-pg/security/advisories/GHSA-x8c2-3p4r-v9r6) |
| ロールのパスワードが `pg_stat_statements` 等に残る問題。既定ではOperatorがSCRAMで処理してからSQLを発行する。過去に記録された資格情報の扱いは別途確認する。 | 1.28.4 / 1.29.2 / 1.30.0 | High · [GHSA-w3gf-xc94-wvmj](https://github.com/cloudnative-pg/cloudnative-pg/security/advisories/GHSA-w3gf-xc94-wvmj) |
| メトリクス収集の過大権限。監視用接続の認証主体を専用の非スーパーユーザーにし、既定の監視SQLのカタログ参照を明示する。 | 1.28.3 / 1.29.1 | Critical · [GHSA-423p-g724-fr39](https://github.com/cloudnative-pg/cloudnative-pg/security/advisories/GHSA-423p-g724-fr39) |

## 少人数SaaSの実戦ミニマム構成（6項目）

Kubernetesを管理しないチームでも、次の6項目は「誰が何をして、どの値が合えば完了か」まで決められる。頻度は導入時の目安。復旧目標は自社で許容できる取引損失と停止時間から決める。

| 項目 | 実装・運用 | 合格条件 |
|---|---|---|
| 1. 復元可能な期間を監視する | Supabase等のManaged Postgresで、契約中のPITR保持期間、最古・最新の復元可能時刻、バックアップ失敗の通知先を確認する。自主管理ならベースバックアップと連続するWALを独立した保存先に置く。 | 「何分の取引まで失えるか」をRPOとして記録する。定期的な確認用書き込みが、許容時間内の復元点から読めることを確かめる。[SupabaseのバックアップとPITR](https://supabase.com/docs/guides/platform/backups) |
| 2. 月1回、別DBへ時点復元する | 対象時刻の前後に確認用の取引を記録し、別プロジェクトまたは隔離DBへ復元する。検証用アプリだけを接続し、メール送信や決済の副作用を止めて読み取りと主要な集計を試す。 | 前のIDは存在し、後のIDは見つからず、代表的な集計値が一致する。復旧着手からアプリで結果が読めるまでの実測時間を、復旧時間の目標であるRTOと比較する。[Supabaseの別プロジェクトへの復元](https://supabase.com/docs/guides/platform/backups#restore-to-a-new-project) |
| 3. DB切替時の書き手を一つにする | Managed Postgresの切替機能を使う。計画切替ではAPIとバックグラウンドワーカーの書き込みを止め、旧側の最終取引IDを控える。新側でそのIDを確認し、旧側への書き込み経路が閉じた後に再開する。 | 古い接続から成功応答が返らず、新側で試験取引が1回だけ成立する。障害時の切替は、アプリの成功応答記録とDBの取引IDを照合して不足分を特定する。 |
| 4. アプリを戻せる期間とDBの復旧手順を分けて決める | DB変更は列追加、旧新版の共存、データ移行、旧列削除の順に進める。Vercelは正常だったDeploymentへの切替、Fly.ioは以前のイメージの再配置を検証する。DBメジャー更新前には独立した復旧点を取り、更新後にも新しい復旧点を作る。 | 旧アプリが移行後のDBで既存取引を読み書きできる。DB自体を戻す場合は、復元時点以降に受け付けた取引の差分と再適用方法が明確になっている。[VercelのInstant Rollback](https://vercel.com/docs/instant-rollback) · [Fly.ioのロールバック手順](https://docs.fly.io/blueprints/rollback-guide) |
| 5. ビルドの入力と、配備した完成品を固定する | lockfile、Actionのコミット、ベースイメージのダイジェストを版管理し、更新をPRで受ける。配備時にソースSHAと完成品ダイジェストを対応付ける。PaaSでは不変のDeployment IDとソースSHAも記録する。 | 現行・直前の2リリースを識別でき、直前に検証済みの同一成果物へ戻せる。検証用の再配置で本番相当の1リクエストが成功する。 |
| 6. 公開物を検証し、GHSAから本番まで追跡する | 管理するイメージやCLIごとにSBOMとビルド来歴を保存し、CIの署名者・発行者・対象ダイジェストを配備前に検証する。プラットフォーム管理の部分は、提供される来歴と自分の管理する成果物を台帳でひも付ける。 | 期待するリリースは合格し、別タグの署名者または変更されたバイト列は拒否される。GHSA受領時に、影響する環境・修正が入った版・更新後に実行中の識別子を一件の記録で示せる。 |

## 完了セルフチェック

- 10件の主出典について、GitHubの統合済みPR・マージSHAとGitコミットを照合した。コード・テスト・ワークフローなどの行リンク56箇所について、コミットとパスの組36組のファイル内容をGitのblobハッシュで照合し、指定範囲が実在することを確認した。アドバイザリのID・修正系列は4件とも公式報告と突き合わせた。
- 公開物では、v1.31.0-rc2の索引・CPU別2件の署名、v1.30.0の索引とYAMLの署名、CLI・SBOMを含む来歴の署名と両資産のダイジェストを検証した。署名者のタグ違いとYAMLの1バイト変更はいずれも検証で拒否された。
- DBの復元・フェンシング・更新について今回確認したのは上流の実装とテストのアサーション。クラスタ上でのE2E再実行、自社環境でのRPO・RTO計測は未実施。

## 採録結果

**22 Disaster Recovery 4件 ／ 21 Rollback 3件 ／ 24 Supply Chain Security 3件。計10件。**

| ID | 主領域 | 採録した事例 |
|---|---|---|
| PE-0061 | Disaster Recovery | タイムライン分岐をまたぐWAL再生 |
| PE-0062 | Disaster Recovery | 2種類の時刻形式でPITRの停止位置を検査 |
| PE-0063 | Disaster Recovery | フェンシング時の単一書き手とACK済み取引の保存 |
| PE-0064 | Disaster Recovery | 最終LSNとタイムラインによる計画切替の保留 |
| PE-0065 | Rollback | 失敗したメジャー更新の中止と旧版復帰 |
| PE-0066 | Rollback | 旧新版の設定ハッシュ混在時のローリング更新 |
| PE-0067 | Rollback | 物理スナップショットのメジャー版互換性ガード |
| PE-0068 | Supply Chain Security | ベースイメージとビルド依存の固定・更新 |
| PE-0069 | Supply Chain Security | OCI索引とCPU別イメージのCosign署名 |
| PE-0070 | Supply Chain Security | GHSAの修正版と配布物をSBOM・SLSA来歴で照合 |

### 少人数SaaSに最も効く教訓3点

1. **復元演習は取引IDで採点する。** 目標時刻の前に確定した取引があり、その後の取引が消えていることを別DBで検査し、使えるまでの時間も測る。
2. **更新前に「どこまで戻せるか」を決める。** 旧アプリと新スキーマの共存を試し、メジャー版をまたぐDB変更では書き込み再開前に退路を確認する。
3. **修正を配備した証拠を残す。** 本番のダイジェストから署名者、ソース、SBOM、修正対象のGHSAまで辿れるようにする。
