# 3層本番開発標準ガイド v1.0

設計時はLayer 1を常時指示として使う。PRでは変更が通る領域のLayer 2を開き、Layer 3の該当ゲートを必須チェックに指定する。下記は自製品で使う受入基準である。各OSSで確認した実装・試験はリンク先の事例から追える。[80件の事例台帳](../bible/production_engineering_bible_v1.0.md#ledger)・[レビュー演習30問](../drills/review_drill_v1.0_30q.md)

[Layer 1　コア24項目](#layer-1) ／ [Layer 2　9領域のチェックリスト](#layer-2) ／ [Layer 3　CIの6ゲート](#layer-3)

<a id="layer-1"></a>

## Layer 1　常時ロードするコア規則（24項目）

1. **本人を確定してから操作する。** 解決済みの利用者IDと組織が求める認証方式を、招待・外部連携の完了時にも確認する。[PE-0001](../bible/production_engineering_bible_v1.0.md#pe-0001)・[PE-0002](../bible/production_engineering_bible_v1.0.md#pe-0002)・[PE-0012](../bible/production_engineering_bible_v1.0.md#pe-0012)・[PE-0050](../bible/production_engineering_bible_v1.0.md#pe-0050)
2. **実際の対象を認可する。** 主体・組織・対象・操作を揃え、代理送信、検索、集計、代替モデルにも同じ範囲を適用する。[PE-0017](../bible/production_engineering_bible_v1.0.md#pe-0017)・[PE-0031](../bible/production_engineering_bible_v1.0.md#pe-0031)・[PE-0040](../bible/production_engineering_bible_v1.0.md#pe-0040)・[PE-0058](../bible/production_engineering_bible_v1.0.md#pe-0058)・[PE-0059](../bible/production_engineering_bible_v1.0.md#pe-0059)
3. **失効と複製を設計する。** 移管・脱退時に鍵・セッション・キャッシュの有効期限を揃える。独立すべきACLは子行まで複製する。[PE-0003](../bible/production_engineering_bible_v1.0.md#pe-0003)・[PE-0013](../bible/production_engineering_bible_v1.0.md#pe-0013)・[PE-0016](../bible/production_engineering_bible_v1.0.md#pe-0016)・[PE-0035](../bible/production_engineering_bible_v1.0.md#pe-0035)・[PE-0039](../bible/production_engineering_bible_v1.0.md#pe-0039)
4. **資格情報を用途に結び付ける。** 外部IDは発行者と対にし、長期トークンを保護する。セッション・設定・ログにそれぞれ渡せる値を限定する。[PE-0002](../bible/production_engineering_bible_v1.0.md#pe-0002)・[PE-0011](../bible/production_engineering_bible_v1.0.md#pe-0011)・[PE-0036](../bible/production_engineering_bible_v1.0.md#pe-0036)・[PE-0060](../bible/production_engineering_bible_v1.0.md#pe-0060)・[PE-0077](../bible/production_engineering_bible_v1.0.md#pe-0077)
5. **ファイルは各操作で守る。** 作成、再開、取消、ワーカーによる読取で所属を評価し、本体と制御データの保存範囲を分ける。[PE-0001](../bible/production_engineering_bible_v1.0.md#pe-0001)・[PE-0008](../bible/production_engineering_bible_v1.0.md#pe-0008)・[PE-0015](../bible/production_engineering_bible_v1.0.md#pe-0015)・[PE-0079](../bible/production_engineering_bible_v1.0.md#pe-0079)
6. **入力と出力の境界を検証する。** 入口で型・量・整合を確定し、SQLは値をバインドし、HTML・ヘッダは最終出力の文脈に合わせて処理する。[PE-0002](../bible/production_engineering_bible_v1.0.md#pe-0002)・[PE-0007](../bible/production_engineering_bible_v1.0.md#pe-0007)・[PE-0019](../bible/production_engineering_bible_v1.0.md#pe-0019)・[PE-0020](../bible/production_engineering_bible_v1.0.md#pe-0020)・[PE-0080](../bible/production_engineering_bible_v1.0.md#pe-0080)
7. **外向き通信は接続ごとに許可する。** プロトコル・実接続先・転送先・受信量を制限し、取得失敗を通常の閲覧・投稿から隔離する。[PE-0014](../bible/production_engineering_bible_v1.0.md#pe-0014)・[PE-0030](../bible/production_engineering_bible_v1.0.md#pe-0030)・[PE-0032](../bible/production_engineering_bible_v1.0.md#pe-0032)・[PE-0078](../bible/production_engineering_bible_v1.0.md#pe-0078)
8. **一意性と上限は確定時に守る。** 一意制約・条件付き更新・契約単位の予約で勝者を決め、敗者に返す業務上の結果を定める。[PE-0006](../bible/production_engineering_bible_v1.0.md#pe-0006)・[PE-0009](../bible/production_engineering_bible_v1.0.md#pe-0009)・[PE-0026](../bible/production_engineering_bible_v1.0.md#pe-0026)・[PE-0044](../bible/production_engineering_bible_v1.0.md#pe-0044)・[PE-0073](../bible/production_engineering_bible_v1.0.md#pe-0073)
9. **再送の範囲を明示する。** 組織・契約・操作と安定したキーを記録する。同じキーの再送、内容の不一致、受付中、完了済みに対する扱いを決める。[PE-0036](../bible/production_engineering_bible_v1.0.md#pe-0036)・[PE-0041](../bible/production_engineering_bible_v1.0.md#pe-0041)・[PE-0042](../bible/production_engineering_bible_v1.0.md#pe-0042)・[PE-0048](../bible/production_engineering_bible_v1.0.md#pe-0048)
10. **DB資源の占有を制限する。** 外部I/O前に接続を返し、ロックは共有値を確定する範囲に絞る。偏ったデータで索引、取得量、履歴整理を測る。[PE-0004](../bible/production_engineering_bible_v1.0.md#pe-0004)・[PE-0021](../bible/production_engineering_bible_v1.0.md#pe-0021)・[PE-0022](../bible/production_engineering_bible_v1.0.md#pe-0022)・[PE-0023](../bible/production_engineering_bible_v1.0.md#pe-0023)・[PE-0044](../bible/production_engineering_bible_v1.0.md#pe-0044)
11. **旧データと旧コードから移行する。** 新旧が共存する期間、分割コミット、再開点、失われる情報を定める。金銭の補正は資金の出所まで記録する。[PE-0010](../bible/production_engineering_bible_v1.0.md#pe-0010)・[PE-0024](../bible/production_engineering_bible_v1.0.md#pe-0024)・[PE-0034](../bible/production_engineering_bible_v1.0.md#pe-0034)・[PE-0047](../bible/production_engineering_bible_v1.0.md#pe-0047)
12. **外部副作用を復元可能にする。** 配送保証が要る仕事はDB確定と送信予定を結ぶ。外部の受付・完了・成否不明を保存し、操作IDで照合する。[PE-0006](../bible/production_engineering_bible_v1.0.md#pe-0006)・[PE-0037](../bible/production_engineering_bible_v1.0.md#pe-0037)・[PE-0041](../bible/production_engineering_bible_v1.0.md#pe-0041)・[PE-0074](../bible/production_engineering_bible_v1.0.md#pe-0074)
13. **待機と再試行を制御する。** 1試行と総期限、失敗種別、打切り、再開単位を決め、遅い依存や壊れたジョブを隔離する。[PE-0005](../bible/production_engineering_bible_v1.0.md#pe-0005)・[PE-0010](../bible/production_engineering_bible_v1.0.md#pe-0010)・[PE-0025](../bible/production_engineering_bible_v1.0.md#pe-0025)・[PE-0057](../bible/production_engineering_bible_v1.0.md#pe-0057)・[PE-0072](../bible/production_engineering_bible_v1.0.md#pe-0072)
14. **回数とトークンの枠を揃える。** 主体・宛先・期間をキーにし、共有カウンタの拒否・失効・遅着時の振る舞いを定める。[PE-0029](../bible/production_engineering_bible_v1.0.md#pe-0029)・[PE-0033](../bible/production_engineering_bible_v1.0.md#pe-0033)・[PE-0056](../bible/production_engineering_bible_v1.0.md#pe-0056)
15. **請求権限と契約上の利用権を確定する。** 0・有限・無制限・未設定・停止の意味をサーバーで決め、決済開始、API、画面、ジョブに渡す。[PE-0018](../bible/production_engineering_bible_v1.0.md#pe-0018)・[PE-0038](../bible/production_engineering_bible_v1.0.md#pe-0038)・[PE-0073](../bible/production_engineering_bible_v1.0.md#pe-0073)
16. **従量計量の時間と単位を分ける。** 発生・受信・締めを記録し、同時刻・遅延初着・再送のそれぞれで計量単位と確定額を検算する。[PE-0041](../bible/production_engineering_bible_v1.0.md#pe-0041)・[PE-0042](../bible/production_engineering_bible_v1.0.md#pe-0042)・[PE-0043](../bible/production_engineering_bible_v1.0.md#pe-0043)
17. **金銭効果を元伝票に照合する。** 通貨・単位・税・取引種別を保持し、部分返金と前払充当の累計を記帳済み残高に合わせる。[PE-0028](../bible/production_engineering_bible_v1.0.md#pe-0028)・[PE-0045](../bible/production_engineering_bible_v1.0.md#pe-0045)・[PE-0046](../bible/production_engineering_bible_v1.0.md#pe-0046)・[PE-0047](../bible/production_engineering_bible_v1.0.md#pe-0047)
18. **Webhookの署名と状態遷移を検査する。** 署名元の組織に対象を限定し、重複・順不同の通知でも受領と台帳の更新が一度分に収束するようにする。[PE-0038](../bible/production_engineering_bible_v1.0.md#pe-0038)・[PE-0048](../bible/production_engineering_bible_v1.0.md#pe-0048)・[PE-0049](../bible/production_engineering_bible_v1.0.md#pe-0049)
19. **金額予算は送信前に予約する。** 実効出力上限と単価で見積もり、共有枠の確保後に送信する。厳格な上限では単価不明・予約不能時の受付を止める。[PE-0051](../bible/production_engineering_bible_v1.0.md#pe-0051)・[PE-0052](../bible/production_engineering_bible_v1.0.md#pe-0052)
20. **AIの実原価を要求単位で精算する。** ストリーム入力・出力、失敗試行、代替先単価、付帯費を確定し、明細と各集計軸に同じ金額を渡す。[PE-0051](../bible/production_engineering_bible_v1.0.md#pe-0051)・[PE-0053](../bible/production_engineering_bible_v1.0.md#pe-0053)・[PE-0054](../bible/production_engineering_bible_v1.0.md#pe-0054)・[PE-0055](../bible/production_engineering_bible_v1.0.md#pe-0055)
21. **復元は隔離環境の取引で判定する。** ベースバックアップとWALを別環境で復元し、目標時刻の前後・成功応答済みの取引・業務再開までの時間を照合する。[PE-0061](../bible/production_engineering_bible_v1.0.md#pe-0061)・[PE-0062](../bible/production_engineering_bible_v1.0.md#pe-0062)・[PE-0063](../bible/production_engineering_bible_v1.0.md#pe-0063)・[PE-0064](../bible/production_engineering_bible_v1.0.md#pe-0064)
22. **切り戻せる最終段階を明記する。** 旧アプリとDBの互換性、DB更新中止の条件、独立バックアップが必要な段階、新版で受けた取引の扱いを決める。[PE-0065](../bible/production_engineering_bible_v1.0.md#pe-0065)・[PE-0066](../bible/production_engineering_bible_v1.0.md#pe-0066)・[PE-0067](../bible/production_engineering_bible_v1.0.md#pe-0067)
23. **ビルド入力と配備物を固定する。** 依存とベースを固定し、署名者、来歴、SBOMの対象、配備するCPUのダイジェストを対応付ける。[PE-0068](../bible/production_engineering_bible_v1.0.md#pe-0068)・[PE-0069](../bible/production_engineering_bible_v1.0.md#pe-0069)・[PE-0070](../bible/production_engineering_bible_v1.0.md#pe-0070)
24. **利用者影響を必須CIの観測点にする。** 正常・拒否・競合・部分成功について、応答、DB、外部呼出し、待機段階を検査する。診断と公開応答に秘密や不要な個人情報を残さない。[PE-0010](../bible/production_engineering_bible_v1.0.md#pe-0010)・[PE-0027](../bible/production_engineering_bible_v1.0.md#pe-0027)・[PE-0043](../bible/production_engineering_bible_v1.0.md#pe-0043)・[PE-0052](../bible/production_engineering_bible_v1.0.md#pe-0052)・[PE-0060](../bible/production_engineering_bible_v1.0.md#pe-0060)・[PE-0076](../bible/production_engineering_bible_v1.0.md#pe-0076)

<a id="layer-2"></a>

## Layer 2　領域別オンデマンドチェックリスト

各領域は6項目。変更が複数の境界を通るときは両方を開く。たとえば従量課金のAI APIは、契約者に請求する額とモデル供給元に払う原価のそれぞれに照合先を持つ。

[認証・認可](#check-auth) ／ [ファイルアップロード](#check-upload) ／ [DB・マイグレーション](#check-db) ／ [非同期・外部I/O](#check-async) ／ [キャッシュ・ISR](#check-cache) ／ [課金・クォータ](#check-billing) ／ [AI FinOps・LLM原価管理](#check-finops) ／ [DR・Rollback・Supply Chain](#check-recovery) ／ [OAuth・外部API連携](#check-oauth)

<a id="check-auth"></a>

### 認証・認可

認証手段、招待、権限、代理操作、公開データの範囲を変える変更で使う。 [PE-0002](../bible/production_engineering_bible_v1.0.md#pe-0002)・[PE-0012](../bible/production_engineering_bible_v1.0.md#pe-0012)・[PE-0013](../bible/production_engineering_bible_v1.0.md#pe-0013)・[PE-0016](../bible/production_engineering_bible_v1.0.md#pe-0016)・[PE-0017](../bible/production_engineering_bible_v1.0.md#pe-0017)・[PE-0027](../bible/production_engineering_bible_v1.0.md#pe-0027)・[PE-0031](../bible/production_engineering_bible_v1.0.md#pe-0031)・[PE-0036](../bible/production_engineering_bible_v1.0.md#pe-0036)・[PE-0040](../bible/production_engineering_bible_v1.0.md#pe-0040)

- [ ] セッション解決失敗、期限切れ、IDなしを拒否する。外部IDは発行者・主体を照合し、確認フラグの明示的な否定・型不正・省略の期待結果を固定した。
- [ ] 通常登録・招待・OAuth完了で、対象テナントの現行ポリシーを再評価した。開始者と対象を束縛したstateは期限内に一度だけ消費できる。
- [ ] 本人、同じ組織の権限なし利用者、別組織の同一ロールで、一覧・単体・更新・削除の可否を照合した。拒否時はDB変更・通知とも0件になった。
- [ ] 代理操作では認証主体、表示上の主体、対象テナントと付与範囲を個別に確認した。Bot移管・再有効化後の旧キーの扱いと新所有者への通知を検証した。
- [ ] 脱退・除名後の同意付き出力とAI検索を試した。本文・添付・メタデータ・引用はその時点の許可集合に収まり、許可が空なら結果も空になった。
- [ ] 本人確認前の登録・ログインで、正常な形式の既登録／未登録入力について公開文言・遷移・Cookieの差を確認した。メール配送は期待する相手だけに生じた。

<a id="check-upload"></a>

### ファイルアップロード

保存キー、分割アップロード、外部文書取込、ファイル配信を変える変更で使う。 [PE-0001](../bible/production_engineering_bible_v1.0.md#pe-0001)・[PE-0008](../bible/production_engineering_bible_v1.0.md#pe-0008)・[PE-0011](../bible/production_engineering_bible_v1.0.md#pe-0011)・[PE-0015](../bible/production_engineering_bible_v1.0.md#pe-0015)・[PE-0030](../bible/production_engineering_bible_v1.0.md#pe-0030)・[PE-0032](../bible/production_engineering_bible_v1.0.md#pe-0032)

- [ ] 本番相当の起動設定で使用するプロトコル操作と拡張を列挙した。許可した作成・再開・完了は動き、未使用の拡張は無効になっている。
- [ ] 作成時はチームと契約を、状態照会・追記・取消時は保存済みオブジェクトの所有関係を確認した。既存ファイルを参照する設計では参照元すべてを認可した。
- [ ] 制御記録と利用者の本体に別の名前空間・書込み権限を割り当てた。進捗応答には、確認資格情報や他の作成試行の情報が入らない。
- [ ] サーバーで保存キーと許可種別を決定した。実バイト数と内容を検証し、申告MIMEの違いで上限が広がらないこと、上限超過の一時ファイルを回収できることを確かめた。
- [ ] 通常登録・版追加・Webhook取込に同じ入力契約を適用した。外部取得は許可宛先への接続に限定し、形式不明の応答や想定外のHTMLで保存が起きない。
- [ ] 残り1枠で並行開始しても受理数が契約枠に収まる。中断・取消・再送で予約枠を二重消費せず、成功時の所有者と最終オブジェクトが一致する。

<a id="check-db"></a>

### DB・マイグレーション

スキーマ、索引、検索順、共有状態や過去データを変更するときに使う。 [PE-0006](../bible/production_engineering_bible_v1.0.md#pe-0006)・[PE-0009](../bible/production_engineering_bible_v1.0.md#pe-0009)・[PE-0010](../bible/production_engineering_bible_v1.0.md#pe-0010)・[PE-0021](../bible/production_engineering_bible_v1.0.md#pe-0021)・[PE-0022](../bible/production_engineering_bible_v1.0.md#pe-0022)・[PE-0023](../bible/production_engineering_bible_v1.0.md#pe-0023)・[PE-0024](../bible/production_engineering_bible_v1.0.md#pe-0024)・[PE-0026](../bible/production_engineering_bible_v1.0.md#pe-0026)・[PE-0034](../bible/production_engineering_bible_v1.0.md#pe-0034)・[PE-0039](../bible/production_engineering_bible_v1.0.md#pe-0039)

- [ ] 一意制約や期待状態付きUPDATEで勝者を確定した。独立接続で同じキーに書き、保存1件と敗者の業務応答を検証した。予期しないDBエラーは識別できる。
- [ ] DBごとのロック取得時点、強度、順序、待機上限を確認した。SQLiteの読取りから書込みへの昇格を含め、サポートするDBごとに並行負荷を試した。
- [ ] 旧スキーマから空文字・NULL・旧ACLなどの実在する形を投入した。移行中の旧新コードの読書き、再実行の件数、逆変換で失う値と復旧手段を確認した。
- [ ] 索引の追加・削除に対象DBのオンライン操作を選び、バックフィルはバッチごとに確定する。中断後に再開でき、本番相当のデータ量でロック待ちが許容時間内に収まった。
- [ ] 関連する更新・複製は同じDBトランザクションに収めた。途中失敗で孤立行が残らず、コピーのACLを変更しても元リンクの可視性が保たれた。
- [ ] 代表的な偏りのあるデータで絞り込み・並び順・件数をまとめて評価した。履歴整理の節目も含め、走査行数・バッファ読み取り・応答時間を記録した。

<a id="check-async"></a>

### 非同期・外部I/O

キュー、外部通信、オブジェクトストレージ、非同期通知を変える変更で使う。 [PE-0004](../bible/production_engineering_bible_v1.0.md#pe-0004)・[PE-0005](../bible/production_engineering_bible_v1.0.md#pe-0005)・[PE-0006](../bible/production_engineering_bible_v1.0.md#pe-0006)・[PE-0010](../bible/production_engineering_bible_v1.0.md#pe-0010)・[PE-0014](../bible/production_engineering_bible_v1.0.md#pe-0014)・[PE-0025](../bible/production_engineering_bible_v1.0.md#pe-0025)・[PE-0036](../bible/production_engineering_bible_v1.0.md#pe-0036)・[PE-0037](../bible/production_engineering_bible_v1.0.md#pe-0037)

- [ ] DBの確定前には通知を送らない。配送保証が必要な処理は送信予定も同じトランザクションに記録し、コミット直後に停止しても再取得できる。
- [ ] 必要なフィールドを読み切りDB接続を返した後に外部通信を始める。外部応答を停止したスタブで、別ワーカーが同じプールから接続を取得できた。
- [ ] 一試行と処理全体の期限、最大試行回数、バックオフ、手動テストの上限を定めた。恒久エラーと一時エラーを別々に注入し、試行数を検証した。
- [ ] 外部受付成功後の応答消失と、S3保存後のDB失敗を個別に試した。操作IDで既存結果を照合でき、再開後に参照される成果物・世代・ハッシュが一致した。
- [ ] 依存先の連続障害時は追加呼出しを短絡する。障害中も独立機能が応答し、回復後は適切な間隔で依存先への試行が再開する。
- [ ] 遅いジョブと即時ジョブのキューを分け、壊れた先頭ジョブを退避した。通常の長時間処理と滞留悪化をキューの消化見込み時間で区別して発報できる。

<a id="check-cache"></a>

### キャッシュ・ISR

権限付き一覧、公開共有ページ、関連するキャッシュの生成・変更で使う。 [PE-0003](../bible/production_engineering_bible_v1.0.md#pe-0003)・[PE-0016](../bible/production_engineering_bible_v1.0.md#pe-0016)・[PE-0034](../bible/production_engineering_bible_v1.0.md#pe-0034)・[PE-0035](../bible/production_engineering_bible_v1.0.md#pe-0035)・[PE-0039](../bible/production_engineering_bible_v1.0.md#pe-0039)

- [ ] 共有してよい単位をテナント・リンク・可視性から決めた。異なる権限の二人が連続で同じ表示を開いても、非公開の名前・IDが混ざらない。
- [ ] 権限確定前のリンクを公開キャッシュへ載せる経路を見直した。権限が未設定、公開、制限付きで許可集合が空、の三つに別々の期待結果がある。
- [ ] グループの作成・更新・削除・付替えと脱退を洗い出し、旧・新の対象リンクを列挙した。関連削除で後から辿れなくなるキーは変更前に控えている。
- [ ] コミット後に全対象の再検証を要求する。設定欠落、非成功のHTTP応答、通信例外を失敗として記録し、未完了の処理を再試行・照合できる。
- [ ] 権限縮小時に古い一覧を返してよい時間を明示した。即時失効が必要な画面は、再検証の遅延中・失敗中にも現行権限で許された項目だけを返す。
- [ ] 二つのリンクを先に閲覧してから権限を縮めた。一覧、実ファイル、既存セッションを再度読み、期待する時刻までに名前・ID・本体すべての可視性が一致した。

<a id="check-billing"></a>

### 課金・クォータ

契約上の利用権、従量イベント、確定請求、前払残高、返金を扱う変更で使う。[PE-0018](../bible/production_engineering_bible_v1.0.md#pe-0018)・[PE-0028](../bible/production_engineering_bible_v1.0.md#pe-0028)・[PE-0038](../bible/production_engineering_bible_v1.0.md#pe-0038)・[PE-0041](../bible/production_engineering_bible_v1.0.md#pe-0041)・[PE-0042](../bible/production_engineering_bible_v1.0.md#pe-0042)・[PE-0043](../bible/production_engineering_bible_v1.0.md#pe-0043)・[PE-0044](../bible/production_engineering_bible_v1.0.md#pe-0044)・[PE-0045](../bible/production_engineering_bible_v1.0.md#pe-0045)・[PE-0046](../bible/production_engineering_bible_v1.0.md#pe-0046)・[PE-0047](../bible/production_engineering_bible_v1.0.md#pe-0047)・[PE-0048](../bible/production_engineering_bible_v1.0.md#pe-0048)・[PE-0049](../bible/production_engineering_bible_v1.0.md#pe-0049)

- [ ] 決済開始時に組織・請求権限・外部顧客を照合した。停止・0・有限・無制限・未設定の契約を購入・更新の両方に通し、APIとジョブの利用可否が一致する。
- [ ] 同一組織・契約・取引IDの同時受理、内容が異なる再送、別契約での同一IDを試した。受理件数、ジョブ数、確定料金が契約どおりになり、キュー投入失敗や再起動後にも照合できる。
- [ ] 発生時刻・処理時刻・締めの境界を決めた。締め後の初着、前期分の再送、同時刻の別イベントを入力し、差分集計の単位数と明細金額が全履歴からの計算に一致する。
- [ ] 閾値到達と前払残高の失効を同じ契約で競合させた。使用済み控除、請求確定、残高充当が直列実行の合計に収束し、別契約の処理が進む。
- [ ] 受信したバイト列をプロバイダーの仕様で署名検証し、組織・顧客・外部取引・配送IDを照合した。重複と順不同を通しても、他組織への書き込み0件、受領・入金・利用権の最終状態が一致する。
- [ ] 部分クレジット・税・返金・前払補正を元伝票に突合した。外部APIの単位への往復、返金応答の消失、補正の再実行でも、実送金・記帳額・残高と行別表示が一致する。

<a id="check-finops"></a>

### AI FinOps・LLM原価管理

推論の受付、ストリーム、モデル切替、原価明細や集計を変えるときに使う。[PE-0051](../bible/production_engineering_bible_v1.0.md#pe-0051)・[PE-0052](../bible/production_engineering_bible_v1.0.md#pe-0052)・[PE-0053](../bible/production_engineering_bible_v1.0.md#pe-0053)・[PE-0054](../bible/production_engineering_bible_v1.0.md#pe-0054)・[PE-0055](../bible/production_engineering_bible_v1.0.md#pe-0055)・[PE-0056](../bible/production_engineering_bible_v1.0.md#pe-0056)・[PE-0057](../bible/production_engineering_bible_v1.0.md#pe-0057)・[PE-0058](../bible/production_engineering_bible_v1.0.md#pe-0058)・[PE-0059](../bible/production_engineering_bible_v1.0.md#pe-0059)・[PE-0060](../bible/production_engineering_bible_v1.0.md#pe-0060)

- [ ] 通貨、価格表の版、実際のデプロイ、実効出力上限、キャッシュ・検索等の付帯費を見積もりに含めた。厳格な上限を約束する経路は、起こり得る全試行の原価を予約可能な範囲に制限する。
- [ ] 同一キー・同一チームを使う独立したワーカーで共有予算を予約した。途中の枠だけ確保できたときの解放、価格不明・予約ストア停止時の応答と上流呼出し数を測った。
- [ ] 開始・差分・末尾のusageごとに、累積値、欠損、仮の0、確定0を定義した。途中切断でも既発生費用を照合し、使用量、保存原価、利用者表示、トークン枠に説明可能な結果が残る。
- [ ] 代替先を選ぶごとに呼出者の利用権と単価を検査した。失敗試行に費用があるケースで、試行別の金額の和が要求全体の原価に一致する。
- [ ] 予約、完了、取消、期限切れ、期間切替を要求IDで追える。使用済み差額だけを精算し、重複完了でも増減は一度。チームの集計遅延と予約残の滞留時間を測る。
- [ ] 1件の確定費をキー・利用者・チームへ帰属させた。軸別小計と明細を突合し、許可された行だけをレポートに含める。保存後のJSONには認証用ヘッダーが残らない。

<a id="check-recovery"></a>

### DR・Rollback・Supply Chain

DBの世代・バックアップ方式・ビルド入力・配備経路を変えるときに使う。[PE-0061](../bible/production_engineering_bible_v1.0.md#pe-0061)・[PE-0062](../bible/production_engineering_bible_v1.0.md#pe-0062)・[PE-0063](../bible/production_engineering_bible_v1.0.md#pe-0063)・[PE-0064](../bible/production_engineering_bible_v1.0.md#pe-0064)・[PE-0065](../bible/production_engineering_bible_v1.0.md#pe-0065)・[PE-0066](../bible/production_engineering_bible_v1.0.md#pe-0066)・[PE-0067](../bible/production_engineering_bible_v1.0.md#pe-0067)・[PE-0068](../bible/production_engineering_bible_v1.0.md#pe-0068)・[PE-0069](../bible/production_engineering_bible_v1.0.md#pe-0069)・[PE-0070](../bible/production_engineering_bible_v1.0.md#pe-0070)

- [ ] 復元対象時刻以前のベースバックアップと、必要なタイムラインの連続したWALを用意した。切替を挟んだデータも隔離先で復元でき、時点の直前IDは1件、直後IDは0件になる。
- [ ] 計画切替で旧側の最終WAL位置と候補側の追随を確認した。障害時には成功応答済み取引の欠落と書き手が重なる時間を測り、業務再開までの実測時間をRTO、失った時間幅をRPOと照合する。
- [ ] 旧アプリ×移行後DBの読み書きと旧新版混在時の再処理を検査した。DB更新は中止できる段階と独立復元が必要な段階を分け、新版の取引を回収・再適用する手順を確認した。
- [ ] 旧・新メジャーの物理バックアップを識別し、世代不一致・版情報欠落の候補を試した。新版への移行後にも新しいバックアップから単独で復元できる。
- [ ] lockfile、外部Action、ビルド段・実行段のベースと上書き引数を固定した。更新PRで解決済みの入力を比較し、ツールが不変参照に対応しない入力は実体と来歴を個別に照合した。
- [ ] 配備する索引・CPU別マニフェストと期待署名者を照合した。SBOMと来歴のsubjectを該当する実体に結び、正しい署名者でも別リリース・別CPUの資料なら拒否できる。

<a id="check-oauth"></a>

### OAuth・外部API連携

認可コードの交換、資格情報更新、外部への送信、予約ジョブを変えるときに使う。[PE-0036](../bible/production_engineering_bible_v1.0.md#pe-0036)・[PE-0048](../bible/production_engineering_bible_v1.0.md#pe-0048)・[PE-0071](../bible/production_engineering_bible_v1.0.md#pe-0071)・[PE-0072](../bible/production_engineering_bible_v1.0.md#pe-0072)・[PE-0073](../bible/production_engineering_bible_v1.0.md#pe-0073)・[PE-0074](../bible/production_engineering_bible_v1.0.md#pe-0074)・[PE-0075](../bible/production_engineering_bible_v1.0.md#pe-0075)・[PE-0076](../bible/production_engineering_bible_v1.0.md#pe-0076)・[PE-0077](../bible/production_engineering_bible_v1.0.md#pe-0077)・[PE-0078](../bible/production_engineering_bible_v1.0.md#pe-0078)

- [ ] 外部認可の開始状態を利用者・組織・プロバイダー・有効期限に束縛した。PKCEを使う経路では対応する検証値も照合し、期限切れ・同時完了で連携が2件成立しない。
- [ ] 完了時に組織の所属・現在の契約枠とSNSアカウントを確認した。新規接続と既存接続の更新を区別し、満杯での再接続と残り1枠への同時作成を試した。
- [ ] 同時リフレッシュの敗者はDBの世代を再読する。同じ組織・プロバイダー・外部アカウントの有効な更新だけを採用し、再接続フラグと通知が必要な回数だけ変わる。
- [ ] 429・一時的な5xx・恒久エラー・応答消失を分けた。プロバイダー仕様に従い、必要に応じてRetry-Afterを尊重し、試行回数と総期限内で失敗したチャンクまたは照会だけを再試行する。
- [ ] 副作用を伴う公開と状態照会を別の操作にした。受付直後の応答消失では受付ID・操作IDで照合し、結果不明を永続化する。ワークフローの外側から再開しても再投稿が増えない。
- [ ] 長時間の待機段階・最終進捗・処理IDを資格情報抜きで記録した。ワーカーで再読するメディアと転送先を再検証し、タイムアウト・取消後に不要なタイマーとストリームを閉じる。

<a id="layer-3"></a>

## Layer 3　CIで強制するゲート

自製品に導入する際の合格条件を示す。各言語・機能に対応するチェックを保護ブランチの必須項目に登録する。解析・テスト用ジョブが失敗した場合と、対象の変更で必要な結果が生成されなかった場合はいずれもマージを止める。

[Semgrep](#gate-semgrep) ／ [ESLint・TypeScript](#gate-ts) ／ [CodeQL](#gate-scanning) ／ [必須回帰テスト](#gate-tests) ／ [署名・SBOM・ピン留め](#gate-supply) ／ [課金・予算の並行試験](#gate-money)

<a id="gate-semgrep"></a>

### Semgrep

認可関数を通さないORMの直接呼出し、移行からの現行モデル参照、オンライン索引ヘルパーを使わない操作を、対象ディレクトリと使用するORMに合わせてエラーにする。Zulipの実例は `dont-use-stream-objects-filter`、`dont-import-models-in-migrations`、`use-add_index`／`use-remove_index`。バッチ更新を全体で1トランザクションに戻す変更も検出する。[Zulipの固定版ルール](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml)・[ルールのOR条件を直したレビュー](https://github.com/zulip/zulip/pull/39642#discussion_r3552641514)

実行例では規則を `ci/semgrep/production.yml`、同名の言語別fixtureを同じディレクトリに置く。`ruleid:` と `ok:` アノテーションで禁止・許容を一つずつ固定し、複数の禁止形式はそれぞれ単独の例で落ちることを確かめる。例外パスは対象と理由を規則に記録する。[Semgrepのルールテスト仕様](https://docs.semgrep.dev/writing-rules/testing-rules)

```sh
semgrep --test ci/semgrep
semgrep scan --error --config ci/semgrep/production.yml --exclude ci/semgrep .
```

**合格条件**　規則のfixtureがすべて期待どおりで、製品コードに該当する違反が0件。索引のロック時間やテナントごとの最終可視性は、下のDB・認可試験でも測る。

<a id="gate-ts"></a>

### ESLint・TypeScript strict

TypeScriptの `compilerOptions.strict` を `true` にし、実行対象のAPI・ワーカーが型検査の対象に入るようにする。ESLintには型情報を渡し（`parserOptions.projectService: true`）、`@typescript-eslint/no-misused-promises` の `checksConditionals` を有効にし、`@typescript-eslint/no-floating-promises` とともにエラーにする。クライアント入力は境界でスキーマ検証し、型アサーションだけで通さない。[型情報を用いたLint](https://typescript-eslint.io/getting-started/typed-linting/)・[Promiseを条件に使う規則](https://typescript-eslint.io/rules/no-misused-promises/)・[PE-0001](../bible/production_engineering_bible_v1.0.md#pe-0001)・[PE-0031](../bible/production_engineering_bible_v1.0.md#pe-0031)・[PE-0032](../bible/production_engineering_bible_v1.0.md#pe-0032)

```sh
tsc --noEmit --project tsconfig.json
eslint . --max-warnings=0
```

**合格条件**　固定したプロジェクト依存の実行ファイルで両方が成功する。Promiseを条件判定に渡すテスト用の違反例は型付きLintが検出し、解決後の利用者IDを明示検証する許容例は通る。外部入力や旧JSONの値は実行時の回帰試験で扱う。

<a id="gate-scanning"></a>

### CodeQL・Code Scanning

PRでCodeQLを対象言語に対して実行し、保護ブランチのルールセットで `Require code scanning results` にCodeQLを登録する。導入例ではセキュリティアラートの停止閾値を `All` とする。PR差分に報告された対象アラート、解析実行エラー、必要な解析結果の欠落をマージ前に解消する。[GitHubのマージ保護設定](https://docs.github.com/en/code-security/code-scanning/managing-your-code-scanning-configuration/set-code-scanning-merge-protection)

**合格条件**　PRの対象コミットに解析結果があり、停止閾値に該当する点が解決済みである。Papermarkでは凍結確認コードの乱数にCodeQLが反応し、マージ版では暗号学的乱数を使う。共有リンク再検証ではログの書式文字列も指摘された。スキャナーが指摘した行と修正差分を照合する。業務認可と処理順序は次の試験で確認する。[確認コードの指摘](https://github.com/papermark/papermark/pull/2159#discussion_r3094947955)・[ログ書式の指摘](https://github.com/papermark/papermark/pull/2127#discussion_r3004707938)

<a id="gate-tests"></a>

### 必須回帰テスト

変更に該当する行を製品の通常入口から実行する。拒否応答のステータスだけで終えず、DB・キュー・外部呼出し・返却データのうち表に示した結果までアサートする。並行処理は独立接続、期限は制御可能な時計、外部サービスはスタブを使う。上流事例を自製品の受入条件へ拡張した一覧であり、上流で実行された試験は各PEの出典で確認できる。

| 対象の変更 | 用意する条件 | マージの合格条件 | 根拠 |
| --- | --- | --- | --- |
| 認証と連携の完了 | 解決前のセッション、型の異なる外部フラグ、SSO必須の招待、期限切れと並行完了。 | 正規の本人だけが進み、失効後は新規セッション・外部交換0件。単回の認可状態から連携は最大1件。 | [PE-0001](../bible/production_engineering_bible_v1.0.md#pe-0001)・[PE-0002](../bible/production_engineering_bible_v1.0.md#pe-0002)・[PE-0012](../bible/production_engineering_bible_v1.0.md#pe-0012)・[PE-0036](../bible/production_engineering_bible_v1.0.md#pe-0036) |
| 認可とテナント分離 | 同じ対象を本人・同組織の権限なし利用者・別組織から参照し、代理、一覧、単体、出力、AI検索を通す。 | 返却IDと副作用が表の期待値に一致。許可集合が空の検索は文書0件。出力対象外の添付も0件。 | [PE-0015](../bible/production_engineering_bible_v1.0.md#pe-0015)・[PE-0016](../bible/production_engineering_bible_v1.0.md#pe-0016)・[PE-0017](../bible/production_engineering_bible_v1.0.md#pe-0017)・[PE-0031](../bible/production_engineering_bible_v1.0.md#pe-0031)・[PE-0035](../bible/production_engineering_bible_v1.0.md#pe-0035)・[PE-0040](../bible/production_engineering_bible_v1.0.md#pe-0040) |
| 権限の失効・秘密・プライバシー | 所有者変更・再有効化前のキー、同意後の脱退、登録済み／未登録の合成アドレス、進捗レスポンスを用意。 | 旧キーの有効範囲・新所有者への通知が仕様どおり。公開応答から秘密が消え、正常形式のメールへの公開案内・遷移が揃う。 | [PE-0011](../bible/production_engineering_bible_v1.0.md#pe-0011)・[PE-0013](../bible/production_engineering_bible_v1.0.md#pe-0013)・[PE-0016](../bible/production_engineering_bible_v1.0.md#pe-0016)・[PE-0027](../bible/production_engineering_bible_v1.0.md#pe-0027)・[PE-0036](../bible/production_engineering_bible_v1.0.md#pe-0036) |
| アップロードと外部取得 | 作成・再開・取消・有効拡張を本番相当設定で通す。保存名前空間、申告と内容の違い、禁止宛先と不正な応答をスタブで試す。 | 許可対象の本体だけ保存。拒否時は対象の書換え0件、禁止宛先への接続0回。制御データと利用者データが分かれる。 | [PE-0001](../bible/production_engineering_bible_v1.0.md#pe-0001)・[PE-0008](../bible/production_engineering_bible_v1.0.md#pe-0008)・[PE-0011](../bible/production_engineering_bible_v1.0.md#pe-0011)・[PE-0015](../bible/production_engineering_bible_v1.0.md#pe-0015)・[PE-0030](../bible/production_engineering_bible_v1.0.md#pe-0030)・[PE-0032](../bible/production_engineering_bible_v1.0.md#pe-0032) |
| 出力文脈と処理量 | 合成名をヘッダ・ツールチップに描画し、小さいテスト上限の境界値で本文をプレビューする。 | ヘッダ構造とDOM構造を保持し、表示文字は期待値に一致。上限超過時のパーサー呼出し0回。 | [PE-0007](../bible/production_engineering_bible_v1.0.md#pe-0007)・[PE-0019](../bible/production_engineering_bible_v1.0.md#pe-0019)・[PE-0020](../bible/production_engineering_bible_v1.0.md#pe-0020) |
| DB競合と配送の取得 | 独立接続で同一名の作成、メール変更、ジョブの取得を競わせ、SQLiteで書込みトランザクションを重ねる。 | 一意キーは1行、ジョブの担当は1件。敗者は規定の応答、許容する待ちを超えたときの扱いが一定。 | [PE-0006](../bible/production_engineering_bible_v1.0.md#pe-0006)・[PE-0009](../bible/production_engineering_bible_v1.0.md#pe-0009)・[PE-0021](../bible/production_engineering_bible_v1.0.md#pe-0021)・[PE-0026](../bible/production_engineering_bible_v1.0.md#pe-0026) |
| 移行・索引と履歴整理 | 旧スキーマに空文字・NULL・旧新ACLを投入。途中停止と再開、履歴整理の前後、偏りのある検証用DBを用意。 | 再適用後に未処理行0件、権限の意図しない拡大0件。削除境界が正しく、代表クエリの走査量とロック待ちが製品の予算内。 | [PE-0010](../bible/production_engineering_bible_v1.0.md#pe-0010)・[PE-0022](../bible/production_engineering_bible_v1.0.md#pe-0022)・[PE-0023](../bible/production_engineering_bible_v1.0.md#pe-0023)・[PE-0024](../bible/production_engineering_bible_v1.0.md#pe-0024)・[PE-0034](../bible/production_engineering_bible_v1.0.md#pe-0034) |
| DB接続・外部障害・キュー | 小さいプール、遅い通知、S3連続失敗、壊れたジョブと短い仕事を同時に用意。 | 通信待ちでも別のDB処理が進み、遮断中のS3追加読出し0回。短い仕事が期限内に終わり、復帰後は再開。 | [PE-0004](../bible/production_engineering_bible_v1.0.md#pe-0004)・[PE-0005](../bible/production_engineering_bible_v1.0.md#pe-0005)・[PE-0006](../bible/production_engineering_bible_v1.0.md#pe-0006)・[PE-0010](../bible/production_engineering_bible_v1.0.md#pe-0010)・[PE-0014](../bible/production_engineering_bible_v1.0.md#pe-0014) |
| 試行と流量制限 | 時刻を固定し、手動と自動の送信、一時／恒久エラー、同じ宛先の二つの発信元、制限器停止を組み合わせる。 | 試行回数・期限・拒否応答が入口ごとの設定どおり。別宛先に影響せず、制限器の障害を記録する。 | [PE-0025](../bible/production_engineering_bible_v1.0.md#pe-0025)・[PE-0029](../bible/production_engineering_bible_v1.0.md#pe-0029)・[PE-0033](../bible/production_engineering_bible_v1.0.md#pe-0033)・[PE-0036](../bible/production_engineering_bible_v1.0.md#pe-0036) |
| 外部副作用の部分成功 | ジョブ受付後の監視失敗と、S3成功後のDB失敗を別々に注入し、同じ操作IDで再開する。 | DBと外部成果物の世代・ハッシュが合い、孤立物を回収できる。再送で二つ目の有効成果物を公開しない。 | [PE-0006](../bible/production_engineering_bible_v1.0.md#pe-0006)・[PE-0037](../bible/production_engineering_bible_v1.0.md#pe-0037) |
| キャッシュ・ACLの変更と複製 | 2リンクを先に閲覧し、グループを更新・削除・付替え。コピー側のACLを編集し、再検証の失敗と遅延も注入。 | 既存セッションと新規閲覧で、非公開の名前・ID・本体を失効期限内に排除。元リンクの独立した権限は保たれる。 | [PE-0003](../bible/production_engineering_bible_v1.0.md#pe-0003)・[PE-0034](../bible/production_engineering_bible_v1.0.md#pe-0034)・[PE-0035](../bible/production_engineering_bible_v1.0.md#pe-0035)・[PE-0039](../bible/production_engineering_bible_v1.0.md#pe-0039) |
| 課金権限と厳密な枠 | 請求担当者／一般メンバー、有限・0・無制限・欠損の契約、残り1枠からの同時申請。 | 権限なしの決済セッション発行0件。競合時も消費は1枠まで、APIとジョブが同じ利用権限を返す。 | [PE-0001](../bible/production_engineering_bible_v1.0.md#pe-0001)・[PE-0018](../bible/production_engineering_bible_v1.0.md#pe-0018)・[PE-0038](../bible/production_engineering_bible_v1.0.md#pe-0038) |
| 課金イベントと返金 | 署名済みの購入・更新を重複・順不同で配送し、請求行・返金行の両方を履歴に用意する。 | 最終契約と利用権限が一致し、対象の金銭効果は一度だけ。返金の符号・種別・関連書類が行ごとに一致する。 | [PE-0018](../bible/production_engineering_bible_v1.0.md#pe-0018)・[PE-0028](../bible/production_engineering_bible_v1.0.md#pe-0028)・[PE-0038](../bible/production_engineering_bible_v1.0.md#pe-0038) |
| 隔離復元・計画切替 | 目標時刻以前のバックアップを復元し、前後の取引と切替時のACK済みIDを用意する。 | 前のIDあり・後のIDなし。計画切替後の書き手は一つ、同期設定で保証したACK済み取引の欠落0件。検証環境で測ったRPO・RTOを目標と照合する。 | [PE-0061](../bible/production_engineering_bible_v1.0.md#pe-0061)・[PE-0062](../bible/production_engineering_bible_v1.0.md#pe-0062)・[PE-0063](../bible/production_engineering_bible_v1.0.md#pe-0063)・[PE-0064](../bible/production_engineering_bible_v1.0.md#pe-0064) |
| 旧版復帰・互換性 | 更新の前提条件を満たさない検証用イメージを与え、更新を中止できる段階で旧版へ戻す。旧新版混在、旧メジャーのスナップショットも試す。 | 旧版・代表取引・ジョブ終了を確認する。旧版復帰の境界を越えた場合は独立バックアップからの復元経路を選べる。 | [PE-0065](../bible/production_engineering_bible_v1.0.md#pe-0065)・[PE-0066](../bible/production_engineering_bible_v1.0.md#pe-0066)・[PE-0067](../bible/production_engineering_bible_v1.0.md#pe-0067) |
| OAuth更新と非同期公開 | 同じ連携を二つのワーカーで更新し、外部公開の受付後には応答だけを失わせる。 | 正当な更新の勝者を保ち、不要な再接続通知0件。結果不明の投稿は永続化し、照会と再起動を経ても二重公開0件。 | [PE-0071](../bible/production_engineering_bible_v1.0.md#pe-0071)・[PE-0073](../bible/production_engineering_bible_v1.0.md#pe-0073)・[PE-0074](../bible/production_engineering_bible_v1.0.md#pe-0074)・[PE-0075](../bible/production_engineering_bible_v1.0.md#pe-0075) |

<a id="gate-supply"></a>

### コンテナ・ビルドの署名、SBOM、依存ピン留め

PRで固定入力と検査規則を試し、信頼済みのリリースジョブでビルド・署名する。配備の必須チェックは検証したダイジェストをそのまま昇格させる。以下の検査結果には対象コミットと成果物のダイジェストを記録する。[PE-0068](../bible/production_engineering_bible_v1.0.md#pe-0068)・[PE-0069](../bible/production_engineering_bible_v1.0.md#pe-0069)・[PE-0070](../bible/production_engineering_bible_v1.0.md#pe-0070)

| 段階 | 必須チェック | 停止する例 |
| --- | --- | --- |
| PR・ビルド入力 | lockfileを固定モードで解決する。外部Actionの完全なコミットSHA、Dockerfileの全段とBake等の上書き後のベースダイジェストを照合する。タグを要する上流ツールの例外は対象・理由・解決した不変値を検査設定に限定して記録する。 | 未審査の依存差分、固定の欠落、上書き後の別入力。 |
| 署名・来歴 | 信頼する発行者、リポジトリ、公開ワークフロー、リリース参照を限定する。署名と署名済み来歴を検証し、来歴のソースコミット・subjectを対象ビルドと照合する。CLIとコンテナに異なる署名主体を使う場合はそれぞれを指定する。 | 未署名、別ワークフローの正規署名、想定外のソース、配備対象と異なるsubject。 |
| SBOM・配備 | SPDXまたはCycloneDXの部品表を必須にする。署名で保護された索引・attestationまたは署名済み来歴のハッシュを介して、SBOMを検証済みの成果物に結ぶ。CPU別に直接配備する場合は子マニフェストの署名と該当CPUのSBOMも照合する。 | SBOM欠落、別CPUのSBOM、改変した配布物、検証後にタグが指す別ダイジェスト。 |

**合格条件**　承認済みのビルドはそのダイジェストで配備可能。検証用に署名者、CPU別SBOM、入力ハッシュを一つずつ替えたケースでは、該当チェックが失敗し、配備開始が0回になる。SBOMには修正対象パッケージの有無を記録し、運用設定を要するAdvisoryは配備後の確認事項にも結び付ける。[CloudNativePGのリリース検証](https://cloudnative-pg.io/docs/1.27/security/)・[PE-0069](../bible/production_engineering_bible_v1.0.md#pe-0069)・[PE-0070](../bible/production_engineering_bible_v1.0.md#pe-0070)

<a id="gate-money"></a>

### 課金・予算の並行回帰テスト

課金API、ジョブ配送、予算予約、精算を変更するPRの必須ジョブとする。製品と同じトランザクション・共有ストアを使う隔離環境に、独立した2接続以上を用意する。並行する要求を同じバリアで開始し、DB・上流スタブの受付・最終明細を読んで判定する。[PE-0041](../bible/production_engineering_bible_v1.0.md#pe-0041)・[PE-0042](../bible/production_engineering_bible_v1.0.md#pe-0042)・[PE-0044](../bible/production_engineering_bible_v1.0.md#pe-0044)・[PE-0045](../bible/production_engineering_bible_v1.0.md#pe-0045)・[PE-0046](../bible/production_engineering_bible_v1.0.md#pe-0046)・[PE-0051](../bible/production_engineering_bible_v1.0.md#pe-0051)・[PE-0052](../bible/production_engineering_bible_v1.0.md#pe-0052)・[PE-0054](../bible/production_engineering_bible_v1.0.md#pe-0054)

| シナリオ | 入力と故障の位置 | 合格条件 |
| --- | --- | --- |
| 従量イベントの同時受理 | 同じ組織・契約・取引IDを2接続から送る。別ケースでDB確定後のキュー障害を挟み、同じIDで再開する。 | 収束後、対象イベント1件、前払料金は1回分。障害時も未配送分を照合・再開できる。別契約に同じ取引IDを送る対照例は2件とも計量する。 |
| 異なる起因の同一請求 | 同一契約で閾値到達とウォレット失効を同時に開始し、先着順を入れ替える。部分クレジットの同時申請でも記帳上限を競わせる。 | 同じ直前請求の控除は1回、請求総額は直列時と同じ。クレジット累計は元伝票以内、全額取消時に管轄別の税も一致する。 |
| 共有予算の残り1ドル | 上流費用の上限が各0.20ドルの10要求を2ワーカーから送る。別条件で予約ストアを停止し、価格不明のモデルも試す。 | 同じ予算期間で、完了を保留した間の予約は計1ドル、許可5件・拒否5件、上流呼出し5回。厳格設定で予約不能・価格不明なら送信0回。 |
| 完了・取消・再配送 | 予約0.20ドル、実費0.12ドルの完了通知を2回渡す。別要求を上流送信前に取り消し、もう1件では上流受付直後に応答だけを失わせる。 | 完了した要求の予約残0、確定支出0.12ドル、未消費の0.08ドルを1回戻す。送信前取消は全解放し、受付後の結果不明は照合まで費用を追跡する。 |
| 予算期間と集計遅延 | 期間末の予約を残し、次期開始後に旧期間に属する実績を再配送する。別チームの集計行を一時的にロックする。 | 明示した帰属規則で旧・新期間の台帳がそれぞれ一致し、二重控除0件。ロックのないチームは進み、解除後に遅延分が1回だけ反映される。 |

上表は自社製品向けの合格条件。Lagoはキュー例外時の補償と既存キーの拒否、LiteLLMは1ドルを共有する並行要求の単体試験を記録している。独立した複数ワーカーから業務入口を通して同じ結果になることは、このCIで確かめる。[PE-0041](../bible/production_engineering_bible_v1.0.md#pe-0041)・[PE-0044](../bible/production_engineering_bible_v1.0.md#pe-0044)・[PE-0052](../bible/production_engineering_bible_v1.0.md#pe-0052)・[PE-0054](../bible/production_engineering_bible_v1.0.md#pe-0054)
