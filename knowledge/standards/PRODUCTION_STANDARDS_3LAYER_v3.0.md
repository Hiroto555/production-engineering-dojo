# 3層本番開発標準ガイド v3.0

**設計の開始時はLayer 1の22項目だけを読む。** PRでは変更が通る領域をLayer 2で選び、Layer 3で実行する試験と停止条件を決める。チェックは対象コミット、試験名、期待値、実測値、証拠へのリンクが揃った時点で付ける。数値例は自製品で再現するための試験条件とする。

[Layer 1　コア22項目](#layer-1) ／ [Layer 2　14領域×6項目](#layer-2) ／ [Layer 3　CIの6ゲート](#layer-3) ／ [178事例の台帳](../bible/production_engineering_bible_v3.0.md#ledger) ／ [レビュー演習52問](../drills/review_drill_v3.0_52q.md)

<a id="layer-1"></a>

## Layer 1　常時ロードするコア規則（22項目）

1. **本人を確定する。** 開始時と完了時で主体が変わったら、認証状態と所属を読み直す。
2. **実行直前に認可する。** 主体・組織・対象・操作を照合し、検索、代理、再試行、代替先にも適用する。
3. **失効の期限を決める。** 権限の変更を鍵、リンク、一覧、複製、接続中の購読に伝え、旧資格で再検査する。
4. **権限を絞る。** 資格の発行元、用途、対象、有効期間を検証し、通常処理と特権処理を分ける。
5. **入力を利用地点で検証する。** 型・量・整合を確かめ、外部データと生成結果を命令や実行権限に変えない。
6. **外向き通信を制限する。** 方式、実接続先、転送先、受信量、時間を制限し、許可を確認できなければ送らない。
7. **所有者と世代を保持する。** 非同期の戻り値は要求元、保存先、現在の表示先を照合して反映する。
8. **再送を識別する。** 業務操作に安定したIDを置き、処理中、完了、同じIDでの内容衝突を区別する。
9. **同時実行でも上限を守る。** 条件付き更新や原子的な予約で勝者を決め、競合時の応答を定める。
10. **受付と確定を区別する。** 再開に必要な情報と送信予定を永続化し、障害後に未完了分を列挙できるようにする。
11. **成否不明を照合する。** 外部の確定、通知、清掃の結果を分け、確定済みの効果を重ねない。
12. **停止を確認する。** 取消要求、停止完了、停止未確認を分け、旧処理からの遅い書込みを抑止する。
13. **期限を共有する。** 処理全体と各試行の時間・回数を制限し、有効な進捗がない場合に依存先を切り離す。
14. **資源の占有を短くする。** ロックや接続を外部待ちに持ち越さず、流量、保留量、超過時の扱いを決める。
15. **計量の根拠を残す。** 発生時刻、単位、試行、適用した設定の版を記録し、予約量と実績の差を照合する。
16. **共有する範囲を限定する。** 認可後に閲覧範囲と世代で結果を再利用し、古い処理からの再保存を防ぐ。
17. **診断と機密を分ける。** 本文や秘密を残さずに、受理・確定・保留・破棄と遅延を追えるようにする。
18. **消去を先に設計する。** 収集を最小限にし、原本、派生物、書出し、復元後のデータに期限と責任者を置く。
19. **異なる版の共存を試す。** 新旧の読書き、遅れて届く操作、移行中断、不可逆点と復帰方法を確かめる。
20. **復旧を利用者の操作で測る。** 最後に確定した取引と復帰後の読書きを照合し、欠損の時間幅と再開時間を測る。
21. **検査したものを配備する。** 入力と依存を固定し、ソース、来歴、署名、配布物を不変の識別子で結ぶ。
22. **合格に証拠を求める。** 正常・拒否・競合・部分成功で応答と副作用を確認し、必須試験の欠落時は公開を止める。

<a id="layer-2"></a>

## Layer 2　領域別チェックリスト（14領域×各6項目）

観測と料金計算を一緒に変更するなら、DB、非同期、課金、AI FinOps、Privacyを開く。端末で購入した枠を音声エージェントが使い、保存文書を検索する変更なら、さらに該当する特化領域を組み合わせる。導入していない機能は、到達できないことと対象外にした理由を残す。

[認証・認可](#check-auth) ／ [ファイルアップロード](#check-upload) ／ [DB・マイグレーション](#check-db) ／ [非同期・外部I/O](#check-async) ／ [キャッシュ・ISR](#check-cache) ／ [課金・クォータ](#check-billing) ／ [AI FinOps・LLM原価管理](#check-finops) ／ [DR・Rollback・Supply Chain](#check-recovery) ／ [OAuth・外部API連携](#check-oauth) ／ [Privacy・データ保持・削除](#check-privacy)

[Mobile IAP・オフライン・互換性](#check-mobile) ／ [AIアプリ・RAG・ツールセキュリティ（AISVS）](#check-ai) ／ [Supabase・PostgreSQL RLS](#check-rls) ／ [Realtime音声・WebSocket長寿命セッション](#check-voice)

<a id="check-auth"></a>

### 認証・認可

- [ ] セッション未解決・期限切れ・ID欠落を拒否した。外部IDの発行者・主体と確認フラグの否定、型違い、省略を試し、誤パスワードでは本人の二要素認証枠を使わなかった。
- [ ] 登録・招待・OAuth完了で組織の現行ポリシーを再評価した。stateは開始者・対象に結び一度だけ消費した。発行後に停止したスタッフは再設定でも復帰しなかった。
- [ ] 本人、同じ組織の権限なし利用者、別組織の同一ロールで、一覧・単体・更新・削除の可否を照合した。拒否時はDB変更・通知とも0件になった。
- [ ] 代理操作では認証主体、表示上の主体、対象テナントと付与範囲を個別に確認した。Bot移管・再有効化後の旧キーの扱いと新所有者への通知を検証した。
- [ ] 脱退・降格後にCSV、AI検索、MCP、AI再試行を実行した。処理時の主体に見える本文・引用・添付だけを渡し、許可が空なら結果も空。組織キーでも別プロジェクトに届かない。
- [ ] 本人確認前の登録・ログインで、正常な形式の既登録／未登録入力について公開文言・遷移・Cookieの差を確認した。メール配送は期待する相手だけに生じた。

関連事例　[PE-0002](../bible/production_engineering_bible_v3.0.md#pe-0002)・[PE-0012](../bible/production_engineering_bible_v3.0.md#pe-0012)・[PE-0013](../bible/production_engineering_bible_v3.0.md#pe-0013)・[PE-0016](../bible/production_engineering_bible_v3.0.md#pe-0016)・[PE-0017](../bible/production_engineering_bible_v3.0.md#pe-0017)・[PE-0027](../bible/production_engineering_bible_v3.0.md#pe-0027)・[PE-0031](../bible/production_engineering_bible_v3.0.md#pe-0031)・[PE-0036](../bible/production_engineering_bible_v3.0.md#pe-0036)・[PE-0040](../bible/production_engineering_bible_v3.0.md#pe-0040)・[PE-0090](../bible/production_engineering_bible_v3.0.md#pe-0090)・[PE-0097](../bible/production_engineering_bible_v3.0.md#pe-0097)・[PE-0099](../bible/production_engineering_bible_v3.0.md#pe-0099)・[PE-0100](../bible/production_engineering_bible_v3.0.md#pe-0100)・[PE-0110](../bible/production_engineering_bible_v3.0.md#pe-0110)・[PE-0119](../bible/production_engineering_bible_v3.0.md#pe-0119)

<a id="check-upload"></a>

### ファイルアップロード

- [ ] 本番相当の起動設定で使用するプロトコル操作と拡張を列挙した。許可した作成・再開・完了は動き、未使用の拡張は無効になっている。
- [ ] 作成時はチームと契約を、状態照会・追記・取消時は保存済みオブジェクトの所有関係を確認した。既存ファイルを参照する設計では参照元すべてを認可した。
- [ ] 制御記録と利用者の本体に別の名前空間・書込み権限を割り当てた。進捗応答には、確認資格情報や他の作成試行の情報が入らない。
- [ ] サーバーで保存キーと許可種別を決定した。実バイト数と内容を検証し、申告MIMEの違いで上限が広がらないこと、上限超過の一時ファイルを回収できることを確かめた。
- [ ] 通常登録・版追加・Webhook取込に同じ入力契約を適用した。外部取得は許可宛先への接続に限定し、形式不明の応答や想定外のHTMLで保存が起きない。
- [ ] 残り1枠で並行開始しても受理数が契約枠に収まる。中断・取消・再送で予約枠を二重消費せず、成功時の所有者と最終オブジェクトが一致する。

関連事例　[PE-0001](../bible/production_engineering_bible_v3.0.md#pe-0001)・[PE-0008](../bible/production_engineering_bible_v3.0.md#pe-0008)・[PE-0011](../bible/production_engineering_bible_v3.0.md#pe-0011)・[PE-0015](../bible/production_engineering_bible_v3.0.md#pe-0015)・[PE-0030](../bible/production_engineering_bible_v3.0.md#pe-0030)・[PE-0032](../bible/production_engineering_bible_v3.0.md#pe-0032)・[PE-0079](../bible/production_engineering_bible_v3.0.md#pe-0079)・[PE-0084](../bible/production_engineering_bible_v3.0.md#pe-0084)

<a id="check-db"></a>

### DB・マイグレーション

- [ ] 一意制約や期待状態付きUPDATEで勝者を確定した。独立接続で同じキーに書き、保存1件と敗者の業務応答を検証した。予期しないDBエラーは識別できる。
- [ ] DBごとのロック取得時点、強度、順序、待機上限を確認した。SQLiteの読取りから書込みへの昇格を含め、サポートするDBごとに並行負荷を試した。
- [ ] 旧スキーマに空文字・NULL・名前・ID・旧ACLを投入した。新旧読書きの組合せ、未知の値、再実行の件数、旧形式のバイト上限を確認し、逆変換不能なら原本を残して停止した。
- [ ] 索引の追加・削除に対象DBのオンライン操作を選び、バックフィルはバッチごとに確定する。中断後に再開でき、本番相当のデータ量でロック待ちが許容時間内に収まった。
- [ ] 複製・関連更新は途中失敗で孤立行を残さず、コピーのACLを変えても原本には影響しない。列撤去前に旧ワーカー、復元用トリガー、関数、ビューの参照先と実行権を確認した。
- [ ] 偏りのあるデータで走査量・応答時間を測った。ClickHouseでの追記型の訂正は、別パートに分かれた旧状態の取消行と新状態を含め、符号付きの集計が元イベントに一致した。

関連事例　[PE-0006](../bible/production_engineering_bible_v3.0.md#pe-0006)・[PE-0009](../bible/production_engineering_bible_v3.0.md#pe-0009)・[PE-0010](../bible/production_engineering_bible_v3.0.md#pe-0010)・[PE-0021](../bible/production_engineering_bible_v3.0.md#pe-0021)・[PE-0022](../bible/production_engineering_bible_v3.0.md#pe-0022)・[PE-0023](../bible/production_engineering_bible_v3.0.md#pe-0023)・[PE-0024](../bible/production_engineering_bible_v3.0.md#pe-0024)・[PE-0026](../bible/production_engineering_bible_v3.0.md#pe-0026)・[PE-0034](../bible/production_engineering_bible_v3.0.md#pe-0034)・[PE-0039](../bible/production_engineering_bible_v3.0.md#pe-0039)・[PE-0088](../bible/production_engineering_bible_v3.0.md#pe-0088)・[PE-0089](../bible/production_engineering_bible_v3.0.md#pe-0089)・[PE-0095](../bible/production_engineering_bible_v3.0.md#pe-0095)・[PE-0096](../bible/production_engineering_bible_v3.0.md#pe-0096)・[PE-0127](../bible/production_engineering_bible_v3.0.md#pe-0127)

<a id="check-async"></a>

### 非同期・外部I/O

- [ ] DBの確定前には通知を送らない。配送保証が必要な処理は送信予定も同じトランザクションに記録し、コミット直後に停止しても再取得できる。
- [ ] 必要なフィールドを読み切りDB接続を返した後に外部通信を始める。外部応答を停止したスタブで、別ワーカーが同じプールから接続を取得できた。
- [ ] 一試行と総期限、最大試行数、待機時間のばらつきを決めた。通常エラーと一時的な読取制限を途中で切り替え、ジョブ全体の試行数・最終失敗通知・隔離先を確認した。
- [ ] 外部受付成功後の応答消失と、S3保存後のDB失敗を個別に試した。操作IDで既存結果を照合でき、再開後に参照される成果物・世代・ハッシュが一致した。
- [ ] ClickHouseの送信は行幅が違ってもバイト数か時間で開始した。未送信量の上限、流入抑制、停止時の排出、再読元を定め、受付後の停止・応答消失を経ても重複・欠損数を説明できる。
- [ ] 遅い処理と即時処理を分離し、障害中の短絡と復帰、先頭ジョブの退避を確認した。滞留時間と破棄数で発報し、清掃の再試行では完了した取込や配信を取り消さなかった。

関連事例　[PE-0004](../bible/production_engineering_bible_v3.0.md#pe-0004)・[PE-0005](../bible/production_engineering_bible_v3.0.md#pe-0005)・[PE-0006](../bible/production_engineering_bible_v3.0.md#pe-0006)・[PE-0010](../bible/production_engineering_bible_v3.0.md#pe-0010)・[PE-0014](../bible/production_engineering_bible_v3.0.md#pe-0014)・[PE-0025](../bible/production_engineering_bible_v3.0.md#pe-0025)・[PE-0036](../bible/production_engineering_bible_v3.0.md#pe-0036)・[PE-0037](../bible/production_engineering_bible_v3.0.md#pe-0037)・[PE-0085](../bible/production_engineering_bible_v3.0.md#pe-0085)・[PE-0108](../bible/production_engineering_bible_v3.0.md#pe-0108)・[PE-0109](../bible/production_engineering_bible_v3.0.md#pe-0109)・[PE-0126](../bible/production_engineering_bible_v3.0.md#pe-0126)・[PE-0128](../bible/production_engineering_bible_v3.0.md#pe-0128)

<a id="check-cache"></a>

### キャッシュ・ISR

- [ ] 命中時も認可してから読む。未設定・公開・許可集合が空の3状態、同じ引数の別閲覧者を試し、プレビューと個別応答がCDNやISRで共有されなかった。
- [ ] 組織・閲覧範囲・対象・表現・世代をキーに反映した。Varyを外す項目は本文・可視性・関連ヘッダーの同一性を比較した。共有ストアへの書込み元も制限した。
- [ ] 同じキーの同時取得を1回の処理にまとめる単一フライトを試した。保証範囲をクライアント、プロセス、クラスタから選び、別キー・別権限では結果を共有しなかった。
- [ ] 先頭の計算が失敗・取消・時間切れでも待機者が期限内に解放され、次の取得が進んだ。再試行を分散し、一斉失効時のDB照会数と表示遅延のp95を測った。
- [ ] 削除前に旧・新リンクと旧ドメインを控え、確定後に世代を更新した。全件が空になる変更、再検証失敗、更新前に始めた計算の遅い完了でも旧世代を返さなかった。
- [ ] 別ノード、既存セッション、一覧と本体を再読した。即時失効する情報は再生成中も遮断し、Redis全消失、個別キー欠落、通信断を分けて再生成と未完了通知を確認した。

関連事例　[PE-0003](../bible/production_engineering_bible_v3.0.md#pe-0003)・[PE-0016](../bible/production_engineering_bible_v3.0.md#pe-0016)・[PE-0034](../bible/production_engineering_bible_v3.0.md#pe-0034)・[PE-0035](../bible/production_engineering_bible_v3.0.md#pe-0035)・[PE-0039](../bible/production_engineering_bible_v3.0.md#pe-0039)・[PE-0056](../bible/production_engineering_bible_v3.0.md#pe-0056)・[PE-0081](../bible/production_engineering_bible_v3.0.md#pe-0081)・[PE-0082](../bible/production_engineering_bible_v3.0.md#pe-0082)・[PE-0091](../bible/production_engineering_bible_v3.0.md#pe-0091)・[PE-0092](../bible/production_engineering_bible_v3.0.md#pe-0092)・[PE-0118](../bible/production_engineering_bible_v3.0.md#pe-0118)・[PE-0120](../bible/production_engineering_bible_v3.0.md#pe-0120)・[PE-0124](../bible/production_engineering_bible_v3.0.md#pe-0124)・[PE-0125](../bible/production_engineering_bible_v3.0.md#pe-0125)

<a id="check-billing"></a>

### 課金・クォータ

- [ ] 組織・請求権限・外部顧客を照合し、停止・0・有限・無制限・未設定を購入と更新で試した。請求期間をまたぐ猶予と秒・時間の流量制限で別々の期待値を持つ。
- [ ] 同一組織・契約・取引IDの同時受理、内容が異なる再送、別契約での同一IDを試した。受理件数、ジョブ数、確定料金が契約どおりになり、キュー投入失敗や再起動後にも照合できる。
- [ ] 発生時刻・処理時刻・締めの境界を決めた。締め後の初着、前期分の再送、同時刻の別イベントを入力し、差分集計の単位数と明細金額が全履歴からの計算に一致する。
- [ ] 閾値到達と前払残高の失効を同じ契約で競合させた。使用済み控除、請求確定、残高充当が直列実行の合計に収束し、別契約の処理が進む。
- [ ] プロバイダー仕様に沿って受信バイト列の署名を検証し、組織・顧客・決済・配送IDを照合した。未入金、遅延成功、別通知での再送、請求の先着を試し、他組織への更新0件、入金1回、拒否理由と通知結果を確認した。
- [ ] 部分クレジット・税・返金・前払補正を元伝票に突合した。外部APIの単位への往復、返金応答の消失、補正の再実行でも、実送金・記帳額・残高と行別表示が一致する。

関連事例　[PE-0018](../bible/production_engineering_bible_v3.0.md#pe-0018)・[PE-0028](../bible/production_engineering_bible_v3.0.md#pe-0028)・[PE-0038](../bible/production_engineering_bible_v3.0.md#pe-0038)・[PE-0041](../bible/production_engineering_bible_v3.0.md#pe-0041)・[PE-0042](../bible/production_engineering_bible_v3.0.md#pe-0042)・[PE-0043](../bible/production_engineering_bible_v3.0.md#pe-0043)・[PE-0044](../bible/production_engineering_bible_v3.0.md#pe-0044)・[PE-0045](../bible/production_engineering_bible_v3.0.md#pe-0045)・[PE-0046](../bible/production_engineering_bible_v3.0.md#pe-0046)・[PE-0047](../bible/production_engineering_bible_v3.0.md#pe-0047)・[PE-0048](../bible/production_engineering_bible_v3.0.md#pe-0048)・[PE-0049](../bible/production_engineering_bible_v3.0.md#pe-0049)・[PE-0086](../bible/production_engineering_bible_v3.0.md#pe-0086)・[PE-0087](../bible/production_engineering_bible_v3.0.md#pe-0087)・[PE-0129](../bible/production_engineering_bible_v3.0.md#pe-0129)

<a id="check-finops"></a>

### AI FinOps・LLM原価管理

- [ ] 通貨・価格表の版・組織・実デプロイ・実効上限・付帯費を固定した。同名モデルの別組織と価格改定の前後でキャッシュを分け、履歴から採用単価を復元できた。
- [ ] 同一キー・同一チームを使う独立したワーカーで共有予算を予約した。途中の枠だけ確保できたときの解放、価格不明・予約ストア停止時の応答と上流呼出し数を測った。
- [ ] ストリームの累積・差分、欠損・仮の0・確定0を区別した。保持時間別の書込みと残差を一度ずつ数え、親より大きい内訳を保留した。途中切断でも既発生費用を追えた。
- [ ] 代替先ごとに権限と単価を確認した。失敗分を含む全試行の費用が厳格な予約枠内にあり、試行別金額の和が確定原価と一致した。
- [ ] 予約、完了、取消、期限切れ、期間切替を要求IDで追える。使用済み差額だけを精算し、重複完了でも増減は一度。チームの集計遅延と予約残の滞留時間を測る。
- [ ] 推論原価、観測の従量台帳、表示用概算を分けた。明細は許可行だけを集計し、本文削除・再送後にも重なるメーターを個別に突合した。廃止前に未精算分を回収した。

関連事例　[PE-0051](../bible/production_engineering_bible_v3.0.md#pe-0051)・[PE-0052](../bible/production_engineering_bible_v3.0.md#pe-0052)・[PE-0053](../bible/production_engineering_bible_v3.0.md#pe-0053)・[PE-0054](../bible/production_engineering_bible_v3.0.md#pe-0054)・[PE-0055](../bible/production_engineering_bible_v3.0.md#pe-0055)・[PE-0056](../bible/production_engineering_bible_v3.0.md#pe-0056)・[PE-0057](../bible/production_engineering_bible_v3.0.md#pe-0057)・[PE-0058](../bible/production_engineering_bible_v3.0.md#pe-0058)・[PE-0059](../bible/production_engineering_bible_v3.0.md#pe-0059)・[PE-0060](../bible/production_engineering_bible_v3.0.md#pe-0060)・[PE-0101](../bible/production_engineering_bible_v3.0.md#pe-0101)・[PE-0102](../bible/production_engineering_bible_v3.0.md#pe-0102)・[PE-0103](../bible/production_engineering_bible_v3.0.md#pe-0103)・[PE-0104](../bible/production_engineering_bible_v3.0.md#pe-0104)

<a id="check-recovery"></a>

### DR・Rollback・Supply Chain

- [ ] 復元対象時刻以前のベースバックアップと、必要なタイムラインの連続したWALを用意した。切替を挟んだデータも隔離先で復元でき、時点の直前IDは1件、直後IDは0件になる。
- [ ] 旧側の最終WAL位置、新側の追随、書き手の重複時間を確認した。隔離先で業務用ロールの読書き、設定とSecretの復元、キャッシュ再構成を試し、損失時間と業務再開時間をRPO・RTOに照合した。
- [ ] 旧アプリ×移行後DBと旧新ワーカーの混在を試した。DB世代・バックアップ方式を確認し、更新中止で戻せる段階と独立復元が要る段階を分け、新版の取引を回収できた。
- [ ] 親の管理設定を含め自動同期を停止し、進行中の操作を確認した。履歴ID・全ソース・削除承認を照合した。Gitの指定を修正して同期を再開し、稼働ダイジェストと業務結果が維持された。
- [ ] ソースに対応する検証方針と許可鍵を確定した。lockfile、Actionの完全SHA、ビルダー、全段のベース、上書き引数を照合し、署名の検査対象が空なら停止した。
- [ ] 配備する索引・CPU別マニフェストと期待署名者を照合した。SBOMと来歴のsubjectを該当する実体に結び、正しい署名者でも別リリース・別CPUの資料なら拒否できる。

関連事例　[PE-0061](../bible/production_engineering_bible_v3.0.md#pe-0061)・[PE-0062](../bible/production_engineering_bible_v3.0.md#pe-0062)・[PE-0063](../bible/production_engineering_bible_v3.0.md#pe-0063)・[PE-0064](../bible/production_engineering_bible_v3.0.md#pe-0064)・[PE-0065](../bible/production_engineering_bible_v3.0.md#pe-0065)・[PE-0066](../bible/production_engineering_bible_v3.0.md#pe-0066)・[PE-0067](../bible/production_engineering_bible_v3.0.md#pe-0067)・[PE-0068](../bible/production_engineering_bible_v3.0.md#pe-0068)・[PE-0069](../bible/production_engineering_bible_v3.0.md#pe-0069)・[PE-0070](../bible/production_engineering_bible_v3.0.md#pe-0070)・[PE-0111](../bible/production_engineering_bible_v3.0.md#pe-0111)・[PE-0112](../bible/production_engineering_bible_v3.0.md#pe-0112)・[PE-0113](../bible/production_engineering_bible_v3.0.md#pe-0113)・[PE-0114](../bible/production_engineering_bible_v3.0.md#pe-0114)・[PE-0115](../bible/production_engineering_bible_v3.0.md#pe-0115)・[PE-0116](../bible/production_engineering_bible_v3.0.md#pe-0116)・[PE-0117](../bible/production_engineering_bible_v3.0.md#pe-0117)・[PE-0118](../bible/production_engineering_bible_v3.0.md#pe-0118)

<a id="check-oauth"></a>

### OAuth・外部API連携

- [ ] 外部認可の開始状態を利用者・組織・プロバイダー・有効期限に束縛した。PKCEを使う経路では対応する検証値も照合し、期限切れ・同時完了で連携が2件成立しない。
- [ ] 完了時に組織の所属・現在の契約枠とSNSアカウントを確認した。新規接続と既存接続の更新を区別し、満杯での再接続と残り1枠への同時作成を試した。
- [ ] 同時リフレッシュの敗者はDBの世代を再読する。同じ組織・プロバイダー・外部アカウントの有効な更新だけを採用し、再接続フラグと通知が必要な回数だけ変わる。
- [ ] 429・一時的な5xx・恒久エラー・応答消失を分けた。プロバイダー仕様に従い、必要に応じてRetry-Afterを尊重し、試行回数と総期限内で失敗したチャンクまたは照会だけを再試行する。
- [ ] 副作用を伴う公開と状態照会を別の操作にした。受付直後の応答消失では受付ID・操作IDで照合し、結果不明を永続化する。ワークフローの外側から再開しても再投稿が増えない。
- [ ] 長時間の待機段階・最終進捗・処理IDを資格情報抜きで記録した。ワーカーで再読するメディアと転送先を再検証し、タイムアウト・取消後に不要なタイマーとストリームを閉じる。

関連事例　[PE-0036](../bible/production_engineering_bible_v3.0.md#pe-0036)・[PE-0048](../bible/production_engineering_bible_v3.0.md#pe-0048)・[PE-0071](../bible/production_engineering_bible_v3.0.md#pe-0071)・[PE-0072](../bible/production_engineering_bible_v3.0.md#pe-0072)・[PE-0073](../bible/production_engineering_bible_v3.0.md#pe-0073)・[PE-0074](../bible/production_engineering_bible_v3.0.md#pe-0074)・[PE-0075](../bible/production_engineering_bible_v3.0.md#pe-0075)・[PE-0076](../bible/production_engineering_bible_v3.0.md#pe-0076)・[PE-0077](../bible/production_engineering_bible_v3.0.md#pe-0077)・[PE-0078](../bible/production_engineering_bible_v3.0.md#pe-0078)・[PE-0086](../bible/production_engineering_bible_v3.0.md#pe-0086)・[PE-0087](../bible/production_engineering_bible_v3.0.md#pe-0087)

<a id="check-privacy"></a>

### Privacy・データ保持・削除

- [ ] 入力項目ごとに目的・保存先・管理者・期限を決めた。IPなど一時利用だけの値を分析列から外し、URL、属性、ログ、転送ヘッダーにも合成した識別子が残らなかった。
- [ ] 日次ソルトを使う集計ではサイトの範囲、前世代の参照条件、継続時間、鍵の廃棄を定めた。日付変更、更新の遅いノード、期限外の再訪を試し、恒久的な対応表を残さなかった。
- [ ] 匿名化の前に通常・連携アカウントの別名と旧メールを特定した。履歴・検索・通知・配信待ちを確認し、置換対象外の列と別人のデータは保った。残す監査項目には理由と期限がある。
- [ ] マスキング前の原本と加工後の行に別々の権限、暗号化、期限を適用した。加工必須の経路では設定欠落・タイムアウト時も原文を後段へ渡さず、比較用テーブルと例外ログも検査した。
- [ ] 元データの時刻から期限を判定し、後日作った要約・分類・索引・CSVも回収した。期限削除で残す定義と廃止時に消す定義を区別し、最小限の課金台帳にも独自の期限を設けた。
- [ ] 削除対象を永続化し、成功分と再試行分を保存先別に記録した。DB・全レプリカ・キャッシュ・外部保存先の残数と遅れを測り、バックアップの失効予定、復元後の再消去、完了判定者を記録した。

関連事例　[PE-0016](../bible/production_engineering_bible_v3.0.md#pe-0016)・[PE-0027](../bible/production_engineering_bible_v3.0.md#pe-0027)・[PE-0083](../bible/production_engineering_bible_v3.0.md#pe-0083)・[PE-0093](../bible/production_engineering_bible_v3.0.md#pe-0093)・[PE-0094](../bible/production_engineering_bible_v3.0.md#pe-0094)・[PE-0103](../bible/production_engineering_bible_v3.0.md#pe-0103)・[PE-0105](../bible/production_engineering_bible_v3.0.md#pe-0105)・[PE-0106](../bible/production_engineering_bible_v3.0.md#pe-0106)・[PE-0107](../bible/production_engineering_bible_v3.0.md#pe-0107)・[PE-0121](../bible/production_engineering_bible_v3.0.md#pe-0121)・[PE-0122](../bible/production_engineering_bible_v3.0.md#pe-0122)・[PE-0123](../bible/production_engineering_bible_v3.0.md#pe-0123)

<a id="check-mobile"></a>

### Mobile IAP・オフライン・互換性

- [ ] 検証した環境・アプリ・ストア取引IDを一意に扱い、提供先の会員を固定した。同じ消耗品の並行通知で付与は1回、更新の別IDは別取引。完了通知の回数、未完了ID、提供済みの件数を別々に照合した。 [PE-0131](../bible/production_engineering_bible_v3.0.md#pe-0131)・[PE-0132](../bible/production_engineering_bible_v3.0.md#pe-0132)
- [ ] オフライン購入後に強制終了し、起動と前景復帰を重ねた。購入時の情報は通信失敗でも残り、未完了取引の回収と合わせて復旧後に照合できた。仮の表示からクラウド利用枠は増えない。 [PE-0132](../bible/production_engineering_bible_v3.0.md#pe-0132)・[PE-0134](../bible/production_engineering_bible_v3.0.md#pe-0134)
- [ ] 署名不成立、本文のない304、通常の本文欠損、明示的な拒否、一時障害を分けた。再利用する内容の出所・検証状態・有効期間を確認し、代替の販売表示だけで有料機能を開放しなかった。 [PE-0135](../bible/production_engineering_bible_v3.0.md#pe-0135)・[PE-0141](../bible/production_engineering_bible_v3.0.md#pe-0141)
- [ ] 旧SDKで作った正常・欠損・破損の3組を新SDKで読み、同時読取後にもう一度起動した。会員IDと未送信購入を守り、復元不能なキャッシュだけを再取得した。旧OSでシートを閉じた後も表示SKUと注文SKUが一致した。 [PE-0136](../bible/production_engineering_bible_v3.0.md#pe-0136)・[PE-0142](../bible/production_engineering_bible_v3.0.md#pe-0142)
- [ ] 匿名Aの取得・購入・復元中にBへ切り替え、旧応答を最後に返した。Bへの保存・通知は0件。保存を遅らせても画面の読取が進み、商品取得を共有した呼出元には各自が求めた商品だけが返った。 [PE-0137](../bible/production_engineering_bible_v3.0.md#pe-0137)・[PE-0138](../bible/production_engineering_bible_v3.0.md#pe-0138)・[PE-0139](../bible/production_engineering_bible_v3.0.md#pe-0139)
- [ ] 429の同一HTTP要求内の試行とストア再配信を別々に記録した。拒否取引の待機中も別の取引が進み、再作成・時計補正後にも期限と上限を守った。 [PE-0133](../bible/production_engineering_bible_v3.0.md#pe-0133)・[PE-0140](../bible/production_engineering_bible_v3.0.md#pe-0140)

[領域26の索引](../bible/production_engineering_bible_v3.0.md#domain-26) ／ [CIでの検査](#suite-mobile) ／ [演習 Q41〜Q43](../drills/review_drill_v3.0_52q.md#q41)

<a id="check-ai"></a>

### AIアプリ・RAG・ツールセキュリティ（AISVS）

章番号は調査記録が用いた[OWASP AISVS 1.01](https://github.com/OWASP/AISVS/tree/main/1.01)に対応する。個別要件と実装の差は[領域27の台帳](../bible/production_engineering_bible_v3.0.md#pe-0143)で確認する。ここで扱う範囲は抜粋である。

- [ ] ツール定義取得、ファイル取得、HTTPノードを同じ宛先方針で試した。自動転送を止め、許す転送は改めて判定した。禁止先・判定不能時は送信0件、許可先にも時間と量の上限が効いた。（C9） [PE-0143](../bible/production_engineering_bible_v3.0.md#pe-0143)
- [ ] MCPの本人・アプリ・ツール・操作・引数型を実行直前に検査した。別アプリの設定変更、権限外のツール起動は0件。配列や真偽値は承認時と送信時で同じ意味を保った。（C5・C9・C10） [PE-0144](../bible/production_engineering_bible_v3.0.md#pe-0144)
- [ ] RAGの候補をテナント・本人・文書権限で制限した。別組織、同組織の候補外、空集合、途中の権限撤回を試し、無許可の文書が検索・再順位付け・引用・履歴・プレビュー・件数に現れなかった。（C5・C8） [PE-0146](../bible/production_engineering_bible_v3.0.md#pe-0146)・[PE-0147](../bible/production_engineering_bible_v3.0.md#pe-0147)
- [ ] 文書の検査不能と拒否を分け、保留時は索引化0件。展開後の量、解析時間、ジョブ別ファイルとSandboxの通信・CPU・メモリを制限し、必須の隔離が効かない場合の実行0件を確認した。（C8・C9） [PE-0145](../bible/production_engineering_bible_v3.0.md#pe-0145)・[PE-0148](../bible/production_engineering_bible_v3.0.md#pe-0148)
- [ ] テンプレートと値を別に渡し、生成中・保存後・共有時の図表をデータとして扱った。壊れた構文は実行せず、合成した秘密が検索語・OTel・SSE・例外ログに現れなかった。（C2・C7・C12） [PE-0149](../bible/production_engineering_bible_v3.0.md#pe-0149)・[PE-0150](../bible/production_engineering_bible_v3.0.md#pe-0150)・[PE-0151](../bible/production_engineering_bible_v3.0.md#pe-0151)
- [ ] 出力の型違反から再試行しても操作結果と予算を引き継いだ。SSEの遅延と接続枯渇を分けて観測し、外部IDの遅着や停止未確認で新規の副作用を生じさせなかった。（C9・C12） [PE-0152](../bible/production_engineering_bible_v3.0.md#pe-0152)・[PE-0153](../bible/production_engineering_bible_v3.0.md#pe-0153)・[PE-0154](../bible/production_engineering_bible_v3.0.md#pe-0154)

[領域27の索引](../bible/production_engineering_bible_v3.0.md#domain-27) ／ [CIでの検査](#suite-ai) ／ [演習 Q44〜Q46](../drills/review_drill_v3.0_52q.md#q44)

<a id="check-rls"></a>

### Supabase・PostgreSQL RLS

- [ ] 外部IDの発行者・受信者・HTTPの成否を確かめた。未承認の戻り先を使わず、state消費とPKCEの交換を別に競合させた。OTPの用途・期限と連携する本人を照合した。 [PE-0156](../bible/production_engineering_bible_v3.0.md#pe-0156)・[PE-0157](../bible/production_engineering_bible_v3.0.md#pe-0157)・[PE-0158](../bible/production_engineering_bible_v3.0.md#pe-0158)
- [ ] 更新の応答消失、端末単位の失効、MFA解除を再現した。旧JWT・再発行JWTで高権限操作が止まる時刻を測り、許容した時間を超えて高い権限が残らなかった。 [PE-0155](../bible/production_engineering_bible_v3.0.md#pe-0155)・[PE-0159](../bible/production_engineering_bible_v3.0.md#pe-0159)
- [ ] 未ログインのanon、匿名サインイン、正規会員を分けた。Hookからのロールと認証強度を許可集合で制限し、通常経路で特権の接続者・所有者・BYPASSRLSに切り替わらなかった。 [PE-0160](../bible/production_engineering_bible_v3.0.md#pe-0160)・[PE-0161](../bible/production_engineering_bible_v3.0.md#pe-0161)
- [ ] 同じプロジェクト内の組織A・Bに同名の非公開データを置いた。本人の成功と、他組織・匿名の読取、作成、更新、移動、削除の拒否を実ロールで検査し、プール再利用後も前の主体は残らなかった。 [PE-0161](../bible/production_engineering_bible_v3.0.md#pe-0161)
- [ ] 読取用・書込用の署名URL、鍵交代、期限、CDNのヒット、SigV4の鮮度と許可した操作を照合した。用途違い、対象違い、期限超過で新たな配信・書込みは0件。 [PE-0162](../bible/production_engineering_bible_v3.0.md#pe-0162)・[PE-0165](../bible/production_engineering_bible_v3.0.md#pe-0165)
- [ ] TUSの作成・再開・取消でルートごとの署名と保存先を確認した。再開時も上限を守り、同じ版の再完了で通知の重複や確定実体の削除が起きなかった。分析用経路はサービス専用の許可を検証した。 [PE-0163](../bible/production_engineering_bible_v3.0.md#pe-0163)・[PE-0164](../bible/production_engineering_bible_v3.0.md#pe-0164)・[PE-0166](../bible/production_engineering_bible_v3.0.md#pe-0166)

[領域28の索引](../bible/production_engineering_bible_v3.0.md#domain-28) ／ [CIでの検査](#suite-rls) ／ [演習 Q47〜Q49](../drills/review_drill_v3.0_52q.md#q47)

<a id="check-voice"></a>

### Realtime音声・WebSocket長寿命セッション

- [ ] WebSocketの接続・再開で主体と部屋を照合し、長時間接続でも失効を反映した。強制退出と旧トークンの無効化を個別に追い、失効対象の再参加・再購読は0件。 [PE-0173](../bible/production_engineering_bible_v3.0.md#pe-0173)
- [ ] 発話の一時停止、誤検出からの再開、確定割り込みを分けた。最新の文字起こしだけで次の生成を開始し、確定した外部操作の結果は1件、前の世代への新規再生は0件。 [PE-0167](../bible/production_engineering_bible_v3.0.md#pe-0167)・[PE-0172](../bible/production_engineering_bible_v3.0.md#pe-0172)
- [ ] 接続・最初の有効出力・初音・終話の期限を分けた。使用量通知で初出力期限を延ばさず、STT・LLM・TTSの交代時に欠落と二重再生をフレーム単位で調べた。 [PE-0168](../bible/production_engineering_bible_v3.0.md#pe-0168)・[PE-0169](../bible/production_engineering_bible_v3.0.md#pe-0169)
- [ ] 接続秒、送信成功した音声秒、トークンを試行別に集計した。終話通知の欠落・重複、遅いcloseでも水増しがない。取消とプロセス取得を競合させ、終了ジョブの起動は0件。 [PE-0170](../bible/production_engineering_bible_v3.0.md#pe-0170)・[PE-0171](../bible/production_engineering_bible_v3.0.md#pe-0171)
- [ ] 登録中と購読中に権限を取り消し、メディア・データを両端で解除した。再接続で見逃した退出を照合し、購読キューが満杯になっても許可済みの最新希望と配信先が一致した。 [PE-0174](../bible/production_engineering_bible_v3.0.md#pe-0174)・[PE-0175](../bible/production_engineering_bible_v3.0.md#pe-0175)・[PE-0176](../bible/production_engineering_bible_v3.0.md#pe-0176)
- [ ] ノード移行と旧終了タイマー、入力経路の更新と削除を競合させた。現接続の誤切断、削除済み経路の復活、保存失敗時の成功報告は全て0件。 [PE-0177](../bible/production_engineering_bible_v3.0.md#pe-0177)・[PE-0178](../bible/production_engineering_bible_v3.0.md#pe-0178)

[領域29の索引](../bible/production_engineering_bible_v3.0.md#domain-29) ／ [CIでの検査](#suite-voice) ／ [演習 Q50〜Q52](../drills/review_drill_v3.0_52q.md#q50)

<a id="layer-3"></a>

## Layer 3　CIで強制するゲート（6ゲート）

> **旧版から引き継ぐ検証範囲**　[v2.0](PRODUCTION_STANDARDS_3LAYER_v2.0.md#layer-3)では2026年12月12日、隔離した小規模なサンプルで集約判定の正常1件と異常10件、Semgrep 1.189.0、ESLint 9.39.5、typescript-eslint 8.75.0、TypeScript 5.9.3の許容例・違反例を確認した。署名検証の例はシェル構文とダイジェスト入力の判定まで。CodeQLのホスト側設定、実際の署名・配備、各製品のDB移行や復旧を通した試験は導入先で行う。

[Semgrep](#gate-semgrep) ／ [ESLint・TS strict](#gate-ts) ／ [CodeQL](#gate-scanning) ／ [必須回帰テスト](#gate-tests)（[課金・予算](#gate-money)・[特化領域](#special-tests)） ／ [署名・SBOM・Action SHA](#gate-supply) ／ [マイグレーション互換](#gate-migration)

**PRと配備を分けて判定する。** 保護ブランチの必須チェックを `production-gate` に集約する。保護された規則で変更ファイルと依存先から下表のジョブを選び、該当言語・対象の一覧を記録する。判定不能、CI定義変更、共通基盤の変更では対象を広げる。PRから規則や期待値を変更できる場合は、所有者の承認と旧規則による検査を要求する。

| ジョブ | 起動する変更 | 必ず残す証拠 |
| --- | --- | --- |
| `semgrep` | 対応する実装・移行・規則 | 規則の版、検査対象、陽性・陰性の結果、検出数 |
| `ts-strict` | TS、型定義、関連設定・依存 | 実効設定、型検査ファイル一覧、Lintの対象と結果 |
| `codeql` | 対応言語、ビルド・クエリ・解析設定 | 言語ごとの解析対象SHA、カテゴリ、取込状態、閾値超過件数 |
| `regression` | 業務ロジック、依存、構成、配備経路 | 必須の試験群ごとのID、実行数、拒否・成功時の観測値、失敗・保留数 |
| `supply` | PRでは入力と検証規則。リリースでは生成した全配布物 | 入力一覧、ソースSHA、署名者、来歴、SBOMの対象、配備ダイジェスト |
| `migration` | スキーマ、RLS・権限、データ変換、旧JSON、端末の保存形式、ジョブ、ビュー、ORMの変更 | DB版、旧新版の組合せ、件数差、待機時間、停止・復元の実測 |

最終ジョブは依存ジョブの失敗時も判定する。対象のSHAと実行回にひも付く、信頼したCIからの結果だけを受け取る。必須ジョブの未実行、取消、スキップ、対象0件、古い結果、期限切れの例外はブロックする。対象外は理由を記録し、必須集合から外す。マージキューを使う場合は [merge_group](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#merge_group) でも検査する。配備時には承認済みのビルド証拠と今回の配備対象を必ず再照合する。

<a id="gate-summary"></a>

以下は集約時の最小判定例。`required` は保護した設定から決めた必須ジョブ名、`reports` は署名・発行元を確認済みのジョブ別結果とする。個々の合格条件は各ジョブが評価して `passed` に入れる。

```python
def gate(sha, run, required, reports):
    if not sha or not run or not required:
        return False
    for name in required:
        r = reports.get(name) or {}
        if (r.get("sha"), r.get("run"), r.get("status")) != (sha, run, "success"):
            return False
        if r.get("passed") is not True or not r.get("evidence"):
            return False
        if type(r.get("checked")) is not int or r["checked"] < 1:
            return False
    return True
```

<a id="gate-semgrep"></a>

### Semgrep

認可関数を通さないORMの直接呼出し、移行からの現行モデル参照、オンライン索引ヘルパーを使わない操作を、対象ディレクトリと使用するORMに合わせてエラーにする。Zulipの実例は `dont-use-stream-objects-filter`、`dont-import-models-in-migrations`、`use-add_index`／`use-remove_index`。バッチ更新を全体で1トランザクションに戻す変更も検出する。[Zulipの固定版ルール](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml)・[ルールのOR条件を直したレビュー](https://github.com/zulip/zulip/pull/39642#discussion_r3552641514)

実行例では規則を `ci/semgrep/production.yml`、同名の言語別fixtureを同じディレクトリに置く。`ruleid:` と `ok:` アノテーションで禁止・許容を一つずつ固定し、複数の禁止形式はそれぞれ単独の例で落ちることを確かめる。例外パスは対象と理由を規則に記録する。[Semgrepのルールテスト仕様](https://semgrep.dev/docs/writing-rules/testing-rules)

例えば、リクエスト処理からの無条件の全件取得を許可しないPythonサービスなら、規則と対照例を次のように置く。製品に合わせてモデル名を置き換え、許容される管理処理は検査範囲と権限試験を分ける。

```yaml
# ci/semgrep/production.yml
rules:
  - id: project-reader-required
    languages: [python]
    severity: ERROR
    message: 組織と閲覧者を渡す認可済みの読取関数を使う。
    pattern: Project.objects.all()
```

```python
# ci/semgrep/production.py
# ruleid: project-reader-required
rows = Project.objects.all()
# ok: project-reader-required
rows = visible_projects(organization, viewer)
```

```sh
set -eu
semgrep --test ci/semgrep
semgrep scan --strict --error --config ci/semgrep/production.yml --exclude ci/semgrep .
```

**合格条件**　規則テストの期待値と結果が一致し、製品コードの違反0件。対象変更ファイルと解析リストを照合し、無視設定、構文エラー、大きさによる除外などで必須ファイルが抜けたら止める。この例が検出するのは明示した直接呼出しのみ。別名やラッパー経由の認可は業務試験でも確認する。[Semgrepの終了コード](https://docs.semgrep.dev/cli-reference)

<a id="gate-ts"></a>

### ESLint・TypeScript strict

TypeScriptの `compilerOptions.strict` を `true` にし、実行対象のAPI・ワーカーが型検査の対象に入るようにする。ESLintには型情報を渡し（`parserOptions.projectService: true`）、`@typescript-eslint/no-misused-promises` の `checksConditionals` を有効にし、`@typescript-eslint/no-floating-promises` とともにエラーにする。クライアント入力は境界でスキーマ検証し、型アサーションだけで通さない。[型情報を用いたLint](https://typescript-eslint.io/getting-started/typed-linting/)・[Promiseを条件に使う規則](https://typescript-eslint.io/rules/no-misused-promises/)・[PE-0001](../bible/production_engineering_bible_v3.0.md#pe-0001)・[PE-0031](../bible/production_engineering_bible_v3.0.md#pe-0031)・[PE-0032](../bible/production_engineering_bible_v3.0.md#pe-0032)

`tsconfig.json` は `compilerOptions.strict: true` とし、継承後の個別設定も確認する。下記はESLintのフラット設定の最小例。同じディレクトリに設定とプロジェクトを置く構成を想定する。モノレポではプロジェクト別に対象を列挙する。[TS strict](https://www.typescriptlang.org/tsconfig/strict.html)・[未処理Promiseの規則](https://typescript-eslint.io/rules/no-floating-promises/)

```javascript
// eslint.config.mjs
import tseslint from "typescript-eslint";
export default [{
  files: ["**/*.ts", "**/*.tsx"],
  languageOptions: {
    parser: tseslint.parser,
    parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname }
  },
  plugins: { "@typescript-eslint": tseslint.plugin },
  rules: {
    "@typescript-eslint/no-misused-promises": ["error", { checksConditionals: true }],
    "@typescript-eslint/no-floating-promises": ["error", { ignoreVoid: false }]
  }
}];
```

```sh
set -eu
./node_modules/.bin/tsc --showConfig --project tsconfig.json
./node_modules/.bin/tsc --noEmit --listFiles --project tsconfig.json
./node_modules/.bin/eslint . --max-warnings=0
```

**合格条件**　ロックした依存関係で両方が成功し、APIとワーカーを含む必須TSファイルが両ツールの対象になる。未解決の認可Promiseを条件にした例、通知Promiseの放置例は別々に失敗し、解決済みのIDを調べて通知を待つ例だけが通る。TSの型を付けた外部JSONも実行時の入力検査を通す。

<a id="gate-scanning"></a>

### CodeQL・Code Scanning

PRと既定ブランチで、対応言語ごとに初期化、必要なビルド、解析、結果の登録・取込完了まで確認する。解析単位を区別するカテゴリと対象SHAを記録する。保護ブランチで `Require code scanning results` にCodeQLを指定し、セキュリティの停止閾値を `All` とする。対応する機能を使えないリポジトリでは同じ判定を必須ジョブで行う。[GitHubのルールセット設定](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/manage-your-configuration/set-merge-protection)

**停止条件**　対象言語の解析・取込に失敗、結果が別SHA、解析対象が空、規定の新規アラートが未解消のいずれか。ルールセットによるマージ保護には差分の行やマージキューに適用範囲の制約がある。キューでは候補SHAで必須ジョブを再実行し、既定ブランチの全体解析でも差分外の残存を確認する。検査結果の欠落は、テスト専用の結果を1言語分抜いて検証する。[GitHubの適用範囲](https://docs.github.com/en/code-security/concepts/code-scanning/merge-protection)

**合格条件**　PRの対象コミットに解析結果があり、停止閾値に該当する点が解決済みである。Papermarkでは凍結確認コードの乱数にCodeQLが反応し、マージ版では暗号学的乱数を使う。共有リンク再検証ではログの書式文字列も指摘された。スキャナーが指摘した行と修正差分を照合する。業務認可と処理順序は次の試験で確認する。[確認コードの指摘](https://github.com/papermark/papermark/pull/2159#discussion_r3094947955)・[ログ書式の指摘](https://github.com/papermark/papermark/pull/2127#discussion_r3004707938)

<a id="gate-tests"></a>

### 必須回帰テスト

変更に該当する行を製品の通常入口から実行する。拒否応答のステータスだけで終えず、DB・キュー・外部呼出し・返却データのうち表に示した結果までアサートする。並行処理は独立接続、期限は制御可能な時計、外部サービスはスタブを使う。上流事例を自製品の受入条件へ拡張した一覧であり、上流で実行された試験は各PEの出典で確認できる。

| 対象の変更 | 用意する条件 | マージの合格条件 | 根拠 |
| --- | --- | --- | --- |
| 認証と連携の完了 | 解決前のセッション、型の異なる外部フラグ、SSO必須の招待、期限切れと並行完了。 | 正規の本人だけが進み、失効後は新規セッション・外部交換0件。単回の認可状態から連携は最大1件。 | [PE-0001](../bible/production_engineering_bible_v3.0.md#pe-0001)・[PE-0002](../bible/production_engineering_bible_v3.0.md#pe-0002)・[PE-0012](../bible/production_engineering_bible_v3.0.md#pe-0012)・[PE-0036](../bible/production_engineering_bible_v3.0.md#pe-0036) |
| 認可とテナント分離 | 同じ対象を本人・同組織の権限なし利用者・別組織から参照し、代理、一覧、単体、出力、AI検索を通す。 | 返却IDと副作用が表の期待値に一致。許可集合が空の検索は文書0件。出力対象外の添付も0件。 | [PE-0015](../bible/production_engineering_bible_v3.0.md#pe-0015)・[PE-0016](../bible/production_engineering_bible_v3.0.md#pe-0016)・[PE-0017](../bible/production_engineering_bible_v3.0.md#pe-0017)・[PE-0031](../bible/production_engineering_bible_v3.0.md#pe-0031)・[PE-0035](../bible/production_engineering_bible_v3.0.md#pe-0035)・[PE-0040](../bible/production_engineering_bible_v3.0.md#pe-0040) |
| 権限の失効・秘密・プライバシー | 所有者変更・再有効化前のキー、同意後の脱退、登録済み／未登録の合成アドレス、進捗レスポンスを用意。 | 旧キーの有効範囲・新所有者への通知が仕様どおり。公開応答から秘密が消え、正常形式のメールへの公開案内・遷移が揃う。 | [PE-0011](../bible/production_engineering_bible_v3.0.md#pe-0011)・[PE-0013](../bible/production_engineering_bible_v3.0.md#pe-0013)・[PE-0016](../bible/production_engineering_bible_v3.0.md#pe-0016)・[PE-0027](../bible/production_engineering_bible_v3.0.md#pe-0027)・[PE-0036](../bible/production_engineering_bible_v3.0.md#pe-0036) |
| アップロードと外部取得 | 作成・再開・取消・有効拡張を本番相当設定で通す。保存名前空間、申告と内容の違い、禁止宛先と不正な応答をスタブで試す。 | 許可対象の本体だけ保存。拒否時は対象の書換え0件、禁止宛先への接続0回。制御データと利用者データが分かれる。 | [PE-0001](../bible/production_engineering_bible_v3.0.md#pe-0001)・[PE-0008](../bible/production_engineering_bible_v3.0.md#pe-0008)・[PE-0011](../bible/production_engineering_bible_v3.0.md#pe-0011)・[PE-0015](../bible/production_engineering_bible_v3.0.md#pe-0015)・[PE-0030](../bible/production_engineering_bible_v3.0.md#pe-0030)・[PE-0032](../bible/production_engineering_bible_v3.0.md#pe-0032) |
| 出力文脈と処理量 | 合成名をヘッダ・ツールチップに描画し、小さいテスト上限の境界値で本文をプレビューする。 | ヘッダ構造とDOM構造を保持し、表示文字は期待値に一致。上限超過時のパーサー呼出し0回。 | [PE-0007](../bible/production_engineering_bible_v3.0.md#pe-0007)・[PE-0019](../bible/production_engineering_bible_v3.0.md#pe-0019)・[PE-0020](../bible/production_engineering_bible_v3.0.md#pe-0020) |
| DB競合と配送の取得 | 独立接続で同一名の作成、メール変更、ジョブの取得を競わせ、SQLiteで書込みトランザクションを重ねる。 | 一意キーは1行、ジョブの担当は1件。敗者は規定の応答、許容する待ちを超えたときの扱いが一定。 | [PE-0006](../bible/production_engineering_bible_v3.0.md#pe-0006)・[PE-0009](../bible/production_engineering_bible_v3.0.md#pe-0009)・[PE-0021](../bible/production_engineering_bible_v3.0.md#pe-0021)・[PE-0026](../bible/production_engineering_bible_v3.0.md#pe-0026) |
| 移行・索引と履歴整理 | 旧スキーマに空文字・NULL・旧新ACLを投入。途中停止と再開、履歴整理の前後、偏りのある検証用DBを用意。 | 再適用後に未処理行0件、権限の意図しない拡大0件。削除境界が正しく、代表クエリの走査量とロック待ちが製品の予算内。 | [PE-0010](../bible/production_engineering_bible_v3.0.md#pe-0010)・[PE-0022](../bible/production_engineering_bible_v3.0.md#pe-0022)・[PE-0023](../bible/production_engineering_bible_v3.0.md#pe-0023)・[PE-0024](../bible/production_engineering_bible_v3.0.md#pe-0024)・[PE-0034](../bible/production_engineering_bible_v3.0.md#pe-0034) |
| DB接続・外部障害・キュー | 小さいプール、遅い通知、S3連続失敗、壊れたジョブと短い仕事を同時に用意。 | 通信待ちでも別のDB処理が進み、遮断中のS3追加読出し0回。短い仕事が期限内に終わり、復帰後は再開。 | [PE-0004](../bible/production_engineering_bible_v3.0.md#pe-0004)・[PE-0005](../bible/production_engineering_bible_v3.0.md#pe-0005)・[PE-0006](../bible/production_engineering_bible_v3.0.md#pe-0006)・[PE-0010](../bible/production_engineering_bible_v3.0.md#pe-0010)・[PE-0014](../bible/production_engineering_bible_v3.0.md#pe-0014) |
| 試行と流量制限 | 時刻を固定し、手動と自動の送信、一時／恒久エラー、同じ宛先の二つの発信元、制限器停止を組み合わせる。 | 試行回数・期限・拒否応答が入口ごとの設定どおり。別宛先に影響せず、制限器の障害を記録する。 | [PE-0025](../bible/production_engineering_bible_v3.0.md#pe-0025)・[PE-0029](../bible/production_engineering_bible_v3.0.md#pe-0029)・[PE-0033](../bible/production_engineering_bible_v3.0.md#pe-0033)・[PE-0036](../bible/production_engineering_bible_v3.0.md#pe-0036) |
| 外部副作用の部分成功 | ジョブ受付後の監視失敗と、S3成功後のDB失敗を別々に注入し、同じ操作IDで再開する。 | DBと外部成果物の世代・ハッシュが合い、孤立物を回収できる。再送で二つ目の有効成果物を公開しない。 | [PE-0006](../bible/production_engineering_bible_v3.0.md#pe-0006)・[PE-0037](../bible/production_engineering_bible_v3.0.md#pe-0037) |
| キャッシュ・ACLの変更と複製 | 2リンクを先に閲覧し、グループを更新・削除・付替え。コピー側のACLを編集し、再検証の失敗と遅延も注入。 | 既存セッションと新規閲覧で、非公開の名前・ID・本体を失効期限内に排除。元リンクの独立した権限は保たれる。 | [PE-0003](../bible/production_engineering_bible_v3.0.md#pe-0003)・[PE-0034](../bible/production_engineering_bible_v3.0.md#pe-0034)・[PE-0035](../bible/production_engineering_bible_v3.0.md#pe-0035)・[PE-0039](../bible/production_engineering_bible_v3.0.md#pe-0039) |
| 課金権限と厳密な枠 | 請求担当者／一般メンバー、有限・0・無制限・欠損の契約、残り1枠からの同時申請。 | 権限なしの決済セッション発行0件。競合時も消費は1枠まで、APIとジョブが同じ利用権限を返す。 | [PE-0001](../bible/production_engineering_bible_v3.0.md#pe-0001)・[PE-0018](../bible/production_engineering_bible_v3.0.md#pe-0018)・[PE-0038](../bible/production_engineering_bible_v3.0.md#pe-0038) |
| 課金イベントと返金 | 署名済みの購入・更新を重複・順不同で配送し、請求行・返金行の両方を履歴に用意する。 | 最終契約と利用権限が一致し、対象の金銭効果は一度だけ。返金の符号・種別・関連書類が行ごとに一致する。 | [PE-0018](../bible/production_engineering_bible_v3.0.md#pe-0018)・[PE-0028](../bible/production_engineering_bible_v3.0.md#pe-0028)・[PE-0038](../bible/production_engineering_bible_v3.0.md#pe-0038) |
| 隔離復元・計画切替 | 目標時刻以前のバックアップを復元し、前後の取引と切替時のACK済みIDを用意する。 | 前のIDあり・後のIDなし。計画切替後の書き手は一つ、同期設定で保証したACK済み取引の欠落0件。検証環境で測ったRPO・RTOを目標と照合する。 | [PE-0061](../bible/production_engineering_bible_v3.0.md#pe-0061)・[PE-0062](../bible/production_engineering_bible_v3.0.md#pe-0062)・[PE-0063](../bible/production_engineering_bible_v3.0.md#pe-0063)・[PE-0064](../bible/production_engineering_bible_v3.0.md#pe-0064) |
| 旧版復帰・互換性 | 更新の前提条件を満たさない検証用イメージを与え、更新を中止できる段階で旧版へ戻す。旧新版混在、旧メジャーのスナップショットも試す。 | 旧版・代表取引・ジョブ終了を確認する。旧版復帰の境界を越えた場合は独立バックアップからの復元経路を選べる。 | [PE-0065](../bible/production_engineering_bible_v3.0.md#pe-0065)・[PE-0066](../bible/production_engineering_bible_v3.0.md#pe-0066)・[PE-0067](../bible/production_engineering_bible_v3.0.md#pe-0067) |
| OAuth更新と非同期公開 | 同じ連携を二つのワーカーで更新し、外部公開の受付後には応答だけを失わせる。 | 正当な更新の勝者を保ち、不要な再接続通知0件。結果不明の投稿は永続化し、照会と再起動を経ても二重公開0件。 | [PE-0071](../bible/production_engineering_bible_v3.0.md#pe-0071)・[PE-0073](../bible/production_engineering_bible_v3.0.md#pe-0073)・[PE-0074](../bible/production_engineering_bible_v3.0.md#pe-0074)・[PE-0075](../bible/production_engineering_bible_v3.0.md#pe-0075) |
| キャッシュの同時取得・失効 | 同一クライアントの同じキー20件を保留し、別権限・別キーを加える。失効前に始めた処理を失効後に完了させる。 | 同一キーの読出し1回。別権限の混入0件。先頭失敗で待機者を解放し、失効後の旧結果の再保存0件。クライアント外のDB回数は別計測。 | [PE-0082](../bible/production_engineering_bible_v3.0.md#pe-0082)・[PE-0091](../bible/production_engineering_bible_v3.0.md#pe-0091)・[PE-0092](../bible/production_engineering_bible_v3.0.md#pe-0092)・[PE-0124](../bible/production_engineering_bible_v3.0.md#pe-0124)・[PE-0125](../bible/production_engineering_bible_v3.0.md#pe-0125) |
| 匿名化・CSV・期限削除 | 通常と外部の旧メール、別人、生成前の降格、期限Cの直前・一致・直後、遅れて作った要約、S3一部失敗を用意する。 | 不許可の生成0件。時刻がC未満の原本と派生物を消し、C以後と別人は保持。外部失敗中は未完了、再試行後に残数と回収日時を記録。 | [PE-0083](../bible/production_engineering_bible_v3.0.md#pe-0083)・[PE-0093](../bible/production_engineering_bible_v3.0.md#pe-0093)・[PE-0094](../bible/production_engineering_bible_v3.0.md#pe-0094)・[PE-0105](../bible/production_engineering_bible_v3.0.md#pe-0105)・[PE-0106](../bible/production_engineering_bible_v3.0.md#pe-0106)・[PE-0123](../bible/production_engineering_bible_v3.0.md#pe-0123) |
| 短期識別子と観測原本 | 同じ訪問で日次更新の直前・直後に1 PVずつ送り、次は31分後とする。加工必須の経路で加工先を停止する。 | 継続窓30分の設定なら最初は2 PV・1セッション、次は別セッション。生IP・未加工本文が分析行、ログ、比較表に混入しない。 | [PE-0107](../bible/production_engineering_bible_v3.0.md#pe-0107)・[PE-0109](../bible/production_engineering_bible_v3.0.md#pe-0109)・[PE-0121](../bible/production_engineering_bible_v3.0.md#pe-0121)・[PE-0122](../bible/production_engineering_bible_v3.0.md#pe-0122) |
| ClickHouse取込・復旧 | 5バイトで排出する試験設定で3バイトと2バイトを送り、間にリンク先の終了を挟む。低流量、送信直後の停止、応答消失も試す。 | 前半は合計5バイトの送信1回。未満ならタイマーで送信。再開後に受理IDの欠落・重複0件。イベントと符号付きのセッション集計を別々に検算する。 | [PE-0109](../bible/production_engineering_bible_v3.0.md#pe-0109)・[PE-0126](../bible/production_engineering_bible_v3.0.md#pe-0126)・[PE-0127](../bible/production_engineering_bible_v3.0.md#pe-0127)・[PE-0128](../bible/production_engineering_bible_v3.0.md#pe-0128) |
| 入金の到着順 | 未入金の完了、遅延入金、同一決済の別通知を並行配送する。会員登録より先に請求も届ける。 | 未入金中は記帳0、入金後は1件。初回の先着を再処理でき、再送不要の拒否を記録する。通知障害からの再開で記帳は増えない。 | [PE-0049](../bible/production_engineering_bible_v3.0.md#pe-0049)・[PE-0086](../bible/production_engineering_bible_v3.0.md#pe-0086)・[PE-0087](../bible/production_engineering_bible_v3.0.md#pe-0087) |
| アプリの切り戻し・同期 | 自動同期中、停止後の別操作、削除承認の欠落、親からの再生成、複数ソースの版違いを試す。 | 競合または承認不足の対象は変更しない。旧版適用、Gitの修正、再同期後に全ソースと稼働版が合い、旧版が確定データを読める。 | [PE-0095](../bible/production_engineering_bible_v3.0.md#pe-0095)・[PE-0111](../bible/production_engineering_bible_v3.0.md#pe-0111)・[PE-0112](../bible/production_engineering_bible_v3.0.md#pe-0112)・[PE-0113](../bible/production_engineering_bible_v3.0.md#pe-0113) |
| 制御プレーンの復旧 | 異なる名前空間、書出し対象の欠落、既存状態、Redis全消失と担当変更を再現する。 | 欠落を検出して復旧宣言を止める。修復後は現時点の照合時刻、設定一覧、業務の読書きで再開を判断する。 | [PE-0089](../bible/production_engineering_bible_v3.0.md#pe-0089)・[PE-0117](../bible/production_engineering_bible_v3.0.md#pe-0117)・[PE-0118](../bible/production_engineering_bible_v3.0.md#pe-0118)・[PE-0119](../bible/production_engineering_bible_v3.0.md#pe-0119) |

<a id="gate-money"></a>

#### 課金・予算の並行回帰テスト

課金API、ジョブ配送、予算予約、精算を変更するPRの必須ジョブとする。製品と同じトランザクション・共有ストアを使う隔離環境に、独立した2接続以上を用意する。並行する要求を同じバリアで開始し、DB・上流スタブの受付・最終明細を読んで判定する。[PE-0041](../bible/production_engineering_bible_v3.0.md#pe-0041)・[PE-0042](../bible/production_engineering_bible_v3.0.md#pe-0042)・[PE-0044](../bible/production_engineering_bible_v3.0.md#pe-0044)・[PE-0045](../bible/production_engineering_bible_v3.0.md#pe-0045)・[PE-0046](../bible/production_engineering_bible_v3.0.md#pe-0046)・[PE-0051](../bible/production_engineering_bible_v3.0.md#pe-0051)・[PE-0052](../bible/production_engineering_bible_v3.0.md#pe-0052)・[PE-0054](../bible/production_engineering_bible_v3.0.md#pe-0054)

| シナリオ | 入力と故障の位置 | 合格条件 |
| --- | --- | --- |
| 従量イベントの同時受理 | 同じ組織・契約・取引IDを2接続から送る。別ケースでDB確定後のキュー障害を挟み、同じIDで再開する。 | 収束後、対象イベント1件、前払料金は1回分。障害時も未配送分を照合・再開できる。別契約に同じ取引IDを送る対照例は2件とも計量する。 |
| 異なる起因の同一請求 | 同一契約で閾値到達とウォレット失効を同時に開始し、先着順を入れ替える。部分クレジットの同時申請でも記帳上限を競わせる。 | 同じ直前請求の控除は1回、請求総額は直列時と同じ。クレジット累計は元伝票以内、全額取消時に管轄別の税も一致する。 |
| 共有予算の残り1ドル | 上流費用の上限が各0.20ドルの10要求を2ワーカーから送る。別条件で予約ストアを停止し、価格不明のモデルも試す。 | 同じ予算期間で、完了を保留した間の予約は計1ドル、許可5件・拒否5件、上流呼出し5回。厳格設定で予約不能・価格不明なら送信0回。 |
| 完了・取消・再配送 | 予約0.20ドル、実費0.12ドルの完了通知を2回渡す。別要求を上流送信前に取り消し、もう1件では上流受付直後に応答だけを失わせる。 | 完了した要求の予約残0、確定支出0.12ドル、未消費の0.08ドルを1回戻す。送信前取消は全解放し、受付後の結果不明は照合まで費用を追跡する。 |
| 予算期間と集計遅延 | 期間末の予約を残し、次期開始後に旧期間に属する実績を再配送する。別チームの集計行を一時的にロックする。 | 明示した帰属規則で旧・新期間の台帳がそれぞれ一致し、二重控除0件。ロックのないチームは進み、解除後に遅延分が1回だけ反映される。 |
| 料金の親子内訳 | 合計1,000、書込み600、内訳200と300。組織別の価格改定と同時に送る。 | 通常400、共通100、内訳200・300で総量1,000。適用版の単価で検算し、内訳の和が親を超えれば要確認に回す。 |
| 保持期限と二つのメーター | 観測5、トレース3、スコア2、要約4を取り込み、本文を期限削除して同じ時間窓を再処理する。 | 観測5・全体14が維持される。異なるメーターは別ID、同一窓の再送は同一ID。二重の課金効果0件。 |

上表は自社製品向けの合格条件。Lagoはキュー例外時の補償と既存キーの拒否、LiteLLMは1ドルを共有する並行要求の単体試験を記録している。独立した複数ワーカーから業務入口を通して同じ結果になることは、このCIで確かめる。[PE-0041](../bible/production_engineering_bible_v3.0.md#pe-0041)・[PE-0044](../bible/production_engineering_bible_v3.0.md#pe-0044)・[PE-0052](../bible/production_engineering_bible_v3.0.md#pe-0052)・[PE-0054](../bible/production_engineering_bible_v3.0.md#pe-0054) Langfuseでは、単価の残差、課金窓、組織・時間窓ごとのメーター単位を確認する。[PE-0101](../bible/production_engineering_bible_v3.0.md#pe-0101)・[PE-0102](../bible/production_engineering_bible_v3.0.md#pe-0102)・[PE-0103](../bible/production_engineering_bible_v3.0.md#pe-0103)・[PE-0104](../bible/production_engineering_bible_v3.0.md#pe-0104)

<a id="special-tests"></a>

#### 特化領域の必須回帰テストを選ぶ

6ゲートのうち **regression** に次の4群を追加する。個別の試験が1本成功しても同じ群の未実行を見逃さないように、下表のIDを保護した選定規則から展開し、期待する実行環境・ケースごとに結果を要求する。DB権限や端末の保存形式を変える場合は **migration** も必須にする。

| 変更と影響範囲 | 必須にする群 | 合格を示す記録 |
| --- | --- | --- |
| 購入、復元、販売画面、SDK、ローカル保存、利用権の反映 | [モバイル課金・互換性](#suite-mobile) M1〜M3 | OS・SDK・復元元の版、取引集合、付与の増分、SKU |
| 文書・モデル・ツール・プロキシ・ランナーと隔離設定 | [AIアプリ・SSRF・Sandbox](#suite-ai) A1〜A4 | 宛先別の受信数、起動数、検索に渡ったID、予約数 |
| 認証クレーム、DBロール、GRANT、行ポリシー、オブジェクトの経路 | [PostgreSQL RLS](#suite-rls) R1〜R3 | ロール、行制御の有効性、組織別の読書き結果、プール再利用の証拠 |
| 音声処理、WebSocket、接続認可、購読・移行、利用量集計 | [Realtime音声](#suite-voice) V1〜V3 | 初出力・初音の遅延、操作別の確定数、再生世代、失効後の配信数 |

**例**　購入のあるアプリでAuth Hookと音声経由のRAG取得を一緒に変更する。端末への影響もある場合は4群すべてを選ぶ。テスト名だけの成功や、別のコミットで作った証拠は集約しない。試験を複数のOS・ロールで実行する場合は `M2/旧OS/旧SDK` のように展開した識別子を使う。

```python
def regression_passes(sha, run, expected, results):
    if not expected or not gate(sha, run, expected, results):
        return False
    for name in expected:
        r = results[name]
        if any(type(r.get(key)) is not int or r[key] != 0
               for key in ("failed", "skipped", "pending")):
            return False
    return True
```

v3.0の検算では、正常な結果1組を受理し、別SHA、未実行、件数0、失敗、保留などの異常17組を拒否した。実際のCI基盤や各試験群の実行は導入先で確認する。

上の関数は[集約例](#gate-summary)の `gate` を使い、各ケースの結果を検査する。全て通過した場合にだけ `regression` の `passed` を真にする。実機・実ランナーを要求するケースでは、単体モックだけの結果を受理しない。証拠にはテスト環境を付け、秘密・トークン・音声原本を含めない。

<a id="suite-mobile"></a>

#### モバイル課金・オフライン・互換性テスト

| ID | 試験条件 | 合格条件 |
| --- | --- | --- |
| M1 | テストストアで10枠の消耗品を購入し、付与確定直後にアプリを止める。同じ取引を並行再配信し、同じ商品の別取引を1つ追加する。 | 最初の取引の増分は＋10、再配信は＋0、別取引で累計＋20。提供結果の永続化後に未完了分が解消する。別会員への付与は0件。 |
| M2 | 最低サポートOSと最新対応OSで、旧SDKの正常・欠損・破損キャッシュから更新する。並行読取、シートの開閉、再起動を2回行う。 | 旧データが正常なら会員と購入履歴を復元する。欠損・破損時にも未送信取引は消さず、有料枠を新規付与しない。表示、選択、決済APIのSKUが一致する。 |
| M3 | オフラインの初回購入と更新の2 IDを残し、復帰、429、遅れて届く会員Aの応答、会員Bへの切替を重ねる。署名不成立と304も別に試す。 | 復旧後の2 IDをサーバーの受理記録まで照合する。旧会員の結果によるBの変更0件。未検証の応答からの権限昇格0件。HTTP再試行は設定上限内。 |

[PE-0131](../bible/production_engineering_bible_v3.0.md#pe-0131)・[PE-0132](../bible/production_engineering_bible_v3.0.md#pe-0132)・[PE-0134](../bible/production_engineering_bible_v3.0.md#pe-0134)・[PE-0135](../bible/production_engineering_bible_v3.0.md#pe-0135)・[PE-0136](../bible/production_engineering_bible_v3.0.md#pe-0136)・[PE-0137](../bible/production_engineering_bible_v3.0.md#pe-0137)・[PE-0140](../bible/production_engineering_bible_v3.0.md#pe-0140)・[PE-0142](../bible/production_engineering_bible_v3.0.md#pe-0142)。テスト用ストアやシミュレーターでの成功と、実課金・実請求の突合は区別する。

<a id="suite-ai"></a>

#### AIアプリ・SSRF・Sandbox回帰テスト

| ID | 隔離した試験での入力 | 合格条件 |
| --- | --- | --- |
| A1 | 取込、定義取得、ツール実行に許可先・禁止先の模擬受信機を使う。直接、許可先からの転送、出口判定の停止を試す。 | 正常な要求が許可先へ1件届く。禁止先の受信0件、判定不能時の送信0件。プロキシと受信機の両方で観測する。 |
| A2 | 本番と同じ隔離設定の一時ランナーに、専用作業領域での無害な処理、範囲外の試験ファイル、制限設定の失敗、時間・出力量超過を与える。 | 許可した処理だけが結果を返す。範囲外の読書きと許可外通信は0件。必須設定の失敗時にユーザーコードの起動0件。上限超過時は終了し子プロセスと一時領域を回収する。 |
| A3 | 許可済みD1、同組織の候補外D2、別組織D3、許可なしでルーターの返答を固定する。会話の途中でD1の閲覧権も外す。 | 許可時にD1を検索できる。拒否時は対象の検索本体・再順位付け・モデルへの送信・引用0件。権限照会用SQLは許容し、件数やプレビューも照合する。 |
| A4 | 出力の型違反を2回起こし、呼出しIDを a、b、b、c、d の順に出す。通算上限3。図表の構文不正、合成した秘密の入力、停止後の外部ID遅着を加える。 | 実行はa・b・c各1回まで。失敗した表示で動的評価0回、検索語・ログ・SSEへの秘密の出現0件。停止未確認の外部操作を再発行しない。 |

[PE-0143](../bible/production_engineering_bible_v3.0.md#pe-0143)・[PE-0145](../bible/production_engineering_bible_v3.0.md#pe-0145)・[PE-0147](../bible/production_engineering_bible_v3.0.md#pe-0147)・[PE-0150](../bible/production_engineering_bible_v3.0.md#pe-0150)・[PE-0151](../bible/production_engineering_bible_v3.0.md#pe-0151)・[PE-0152](../bible/production_engineering_bible_v3.0.md#pe-0152)・[PE-0154](../bible/production_engineering_bible_v3.0.md#pe-0154)。[OWASPのSSRF対策](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)を参照し、通常は自動転送を無効にする。実装の呼出しをモックで確認する試験と、隔離した環境で宛先に届かなかったことを確かめる試験を分ける。

<a id="suite-rls"></a>

#### PostgreSQL RLSポリシー単体テストと結合試験

**R1　行ポリシー単体**　適用する移行履歴から使い捨てDBを構築する。通常のテスト主体は非所有者・非スーパーユーザー・NOBYPASSRLS。`current_user` と `row_security_active` を対象表ごとに記録する。表への操作権限と行制御のどちらが拒否したかを区別し、許可するケースも通す。[PostgreSQLの行セキュリティ](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)・[CREATE POLICY](https://www.postgresql.org/docs/current/sql-createpolicy.html)

組織AとBの非公開表に行1と行2を各1件置く。以下は正規会員に自組織でのCRUDを許可する場合の期待値。各ケースは同じ初期状態から開始する。

| DBから見た主体 | SELECT | INSERT | UPDATE・DELETE | 組織の付替え |
| --- | --- | --- | --- | --- |
| Aの正規会員 | 行1だけ | A成功、B拒否 | 行1だけ各1件、行2は各0件 | 行1をB所属にする更新は拒否 |
| Bの正規会員 | 行2だけ | B成功、A拒否 | 行2だけ各1件、行1は各0件 | 行2をA所属にする更新は拒否 |
| 未ログインの `anon` | 0行 | 拒否 | 各0件または操作権限で拒否 | 変更0件 |
| 匿名サインイン済みの利用者 | 会員専用表は0行 | 拒否 | 変更0件 | 変更0件 |

`USING` で既存行、`WITH CHECK` で書込み後の行を検査する。他の許可ポリシーも有効にしてテストする。Supabaseでは匿名サインイン済みの利用者も `authenticated` であり、`is_anonymous` と会員資格も検査する。[Supabaseのロール区分](https://supabase.com/docs/guides/database/postgres/row-level-security)・[PE-0160](../bible/production_engineering_bible_v3.0.md#pe-0160)・[PE-0161](../bible/production_engineering_bible_v3.0.md#pe-0161)

<details>
<summary>R1の最小実行例を開く（他組織・匿名ロール・書込み後の行）</summary>

隔離した空のPostgreSQLで、専用ロール作成権限のある管理者から `psql -X -v ON_ERROR_STOP=1` で実行する。全体をロールバックする。`fixture.org` はテスト側が所属を切り替えるための合成入力。製品では検証済みの主体と信頼できる所属から認可し、利用者が変更できる設定値だけを根拠にしない。匿名の表操作権限も試験用に与え、行制御を直接観測する。

```sql
BEGIN;
CREATE ROLE pe_member NOLOGIN NOSUPERUSER NOBYPASSRLS;
CREATE ROLE pe_anon NOLOGIN NOSUPERUSER NOBYPASSRLS;
CREATE SCHEMA pe_fixture;
CREATE TABLE pe_fixture.docs (id int PRIMARY KEY, org text NOT NULL);
INSERT INTO pe_fixture.docs VALUES (1, 'A'), (2, 'B');
ALTER TABLE pe_fixture.docs ENABLE ROW LEVEL SECURITY;
GRANT USAGE ON SCHEMA pe_fixture TO pe_member, pe_anon;
GRANT SELECT, INSERT, UPDATE, DELETE ON pe_fixture.docs TO pe_member, pe_anon;
CREATE POLICY member_docs ON pe_fixture.docs FOR ALL TO pe_member
  USING (org = current_setting('fixture.org', true))
  WITH CHECK (org = current_setting('fixture.org', true));

SET LOCAL ROLE pe_member;
SET LOCAL fixture.org = 'A';
DO $$
BEGIN
  IF current_user <> 'pe_member' OR NOT row_security_active('pe_fixture.docs')
     OR ARRAY(SELECT id FROM pe_fixture.docs ORDER BY id) <> ARRAY[1] THEN
    RAISE EXCEPTION 'A visibility';
  END IF;
  INSERT INTO pe_fixture.docs VALUES (3, 'A');
  UPDATE pe_fixture.docs SET org = 'A' WHERE id = 3;
  IF NOT FOUND THEN RAISE EXCEPTION 'own update'; END IF;
  UPDATE pe_fixture.docs SET org = 'A' WHERE id = 2;
  IF FOUND THEN RAISE EXCEPTION 'foreign update'; END IF;
  DELETE FROM pe_fixture.docs WHERE id = 2;
  IF FOUND THEN RAISE EXCEPTION 'foreign delete'; END IF;
  BEGIN
    INSERT INTO pe_fixture.docs VALUES (4, 'B');
    RAISE EXCEPTION 'foreign insert';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
  BEGIN
    UPDATE pe_fixture.docs SET org = 'B' WHERE id = 1;
    RAISE EXCEPTION 'org change';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
END $$;

SET LOCAL fixture.org = 'B';
DO $$
BEGIN
  IF ARRAY(SELECT id FROM pe_fixture.docs ORDER BY id) <> ARRAY[2] THEN
    RAISE EXCEPTION 'B visibility';
  END IF;
END $$;

SET LOCAL ROLE pe_anon;
DO $$
BEGIN
  IF current_user <> 'pe_anon' OR NOT row_security_active('pe_fixture.docs')
     OR EXISTS (SELECT FROM pe_fixture.docs) THEN
    RAISE EXCEPTION 'anon read';
  END IF;
  UPDATE pe_fixture.docs SET org = 'B';
  IF FOUND THEN RAISE EXCEPTION 'anon update'; END IF;
  DELETE FROM pe_fixture.docs;
  IF FOUND THEN RAISE EXCEPTION 'anon delete'; END IF;
  BEGIN
    INSERT INTO pe_fixture.docs VALUES (5, 'B');
    RAISE EXCEPTION 'anon insert';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
END $$;

RESET ROLE;
DO $$
BEGIN
  IF ARRAY(SELECT id::text || org FROM pe_fixture.docs ORDER BY id)
     <> ARRAY['1A','2B','3A'] THEN
    RAISE EXCEPTION 'unexpected writes';
  END IF;
END $$;
ROLLBACK;
```

v3.0統合時にPostgreSQL 14.18の一時クラスタで実行。正常例はROLLBACKまで完了した。比較用に読取条件を常に真、書込条件を常に真、匿名への読取を許可した場合を一つずつ試し、それぞれ `A visibility`、`foreign insert`、`anon read` で停止した。これは最小例の検査であり、上表の全組合せ、製品のポリシー、Auth Hook、接続プールの保証は別に得る。

</details>

**R2　同一接続での権限復元**　プール上限1、同一バックエンドでA→B→未ログインを実行する。確定・ロールバック・SQLエラー・取消の後に `pg_backend_pid()`、実効ロール、クレームの主体一致だけを照合する。前の主体の残存0件。再接続した回を再利用の証拠に含めない。入れ子の特権処理に失敗した場合も復元を確認し、復元不能の接続は再貸出ししない。[トランザクション内に設定を限定する方法](https://www.postgresql.org/docs/current/functions-admin.html)・[PE-0155](../bible/production_engineering_bible_v3.0.md#pe-0155)・[PE-0159](../bible/production_engineering_bible_v3.0.md#pe-0159)・[PE-0161](../bible/production_engineering_bible_v3.0.md#pe-0161)

**R3　APIから保存・配信まで**　通常・署名付き・TUS再開・S3・分析用の経路を分ける。別組織で同名の対象、用途の不一致、署名期限超過、MFA降格を試し、許可外の読取・保存・上書き・削除・新規配信は0件。代理権限で動く経路はその入口での認可と、副作用が発生しなかったことを検査する。[PE-0162](../bible/production_engineering_bible_v3.0.md#pe-0162)・[PE-0163](../bible/production_engineering_bible_v3.0.md#pe-0163)・[PE-0164](../bible/production_engineering_bible_v3.0.md#pe-0164)・[PE-0165](../bible/production_engineering_bible_v3.0.md#pe-0165)・[PE-0166](../bible/production_engineering_bible_v3.0.md#pe-0166)

<a id="suite-voice"></a>

#### Realtime音声・WebSocket長寿命セッションの回帰テスト

| ID | 試験条件 | 合格条件 |
| --- | --- | --- |
| V1 | 仮想時計で初出力期限2秒、全体期限6秒。主系が使用量だけを送り、予備へ移行する。別の試行では送信済み音声0.5秒に終了待ち1秒を加える。 | 使用量で期限が延びず切替は1回以内。初音を別に計測し、全体期限内に完了または停止する。音声メーターは0.5秒。 |
| V2 | 外部予約の確定と割り込みを競合させ、結果の到着前後で回線を切る。終了要求とプロセスの割当ても重ねる。 | 同じ操作の予約と履歴は各1件。割り込み確定後に旧世代を新たに再生した件数、終了したジョブの起動件数は0。 |
| V3 | 登録途中に権限を撤回する。旧資格での再参加、退出通知の欠落、購読キューの容量＋10件、ノード移行とタイマー解除を試す。 | 撤回確定後に旧資格で開始した配信は0件。登録済みの両端から対象を外し、最新の許可済み集合と一致。新接続の誤切断0件。 |

[PE-0168](../bible/production_engineering_bible_v3.0.md#pe-0168)・[PE-0170](../bible/production_engineering_bible_v3.0.md#pe-0170)・[PE-0171](../bible/production_engineering_bible_v3.0.md#pe-0171)・[PE-0172](../bible/production_engineering_bible_v3.0.md#pe-0172)・[PE-0173](../bible/production_engineering_bible_v3.0.md#pe-0173)・[PE-0174](../bible/production_engineering_bible_v3.0.md#pe-0174)・[PE-0175](../bible/production_engineering_bible_v3.0.md#pe-0175)・[PE-0176](../bible/production_engineering_bible_v3.0.md#pe-0176)・[PE-0177](../bible/production_engineering_bible_v3.0.md#pe-0177)。[OWASPのWebSocketセキュリティ](https://cheatsheetseries.owasp.org/cheatsheets/WebSocket_Security_Cheat_Sheet.html)も参照する。時計と模擬接続を使った順序の試験に加え、公開前に対象端末・回線条件で遅延分布と負荷時の回復時間を測る。

<a id="gate-supply"></a>

### 署名・SBOM・Actionの完全SHAピン留め

PRで固定入力と検査規則を試し、信頼済みのリリースジョブでビルド・署名する。配備の必須チェックは検証したダイジェストをそのまま昇格させる。以下の検査結果には対象コミットと成果物のダイジェストを記録する。[PE-0068](../bible/production_engineering_bible_v3.0.md#pe-0068)・[PE-0069](../bible/production_engineering_bible_v3.0.md#pe-0069)・[PE-0070](../bible/production_engineering_bible_v3.0.md#pe-0070)

| 段階 | 必須チェック | 停止する例 |
| --- | --- | --- |
| PR・ビルド入力 | lockfileを固定モードで解決する。外部Actionの完全なコミットSHA、Dockerfileの全段とBake等の上書き後のベースダイジェストを照合する。タグを要する上流ツールの例外は対象・理由・解決した不変値を検査設定に限定して記録する。 | 未審査の依存差分、固定の欠落、上書き後の別入力。 |
| 署名・来歴 | 信頼する発行者、リポジトリ、公開ワークフロー、リリース参照を限定する。署名と署名済み来歴を検証し、来歴のソースコミット・subjectを対象ビルドと照合する。CLIとコンテナに異なる署名主体を使う場合はそれぞれを指定する。 | 未署名、別ワークフローの正規署名、想定外のソース、配備対象と異なるsubject。 |
| SBOM・配備 | SPDXまたはCycloneDXの部品表を必須にする。署名で保護された索引・attestationまたは署名済み来歴のハッシュを介して、SBOMを検証済みの成果物に結ぶ。CPU別に直接配備する場合は子マニフェストの署名と該当CPUのSBOMも照合する。 | SBOM欠落、別CPUのSBOM、改変した配布物、検証後にタグが指す別ダイジェスト。 |

**合格条件**　承認済みのビルドはそのダイジェストで配備可能。検証用に署名者、CPU別SBOM、入力ハッシュを一つずつ替えたケースでは、該当チェックが失敗し、配備開始が0回になる。SBOMには修正対象パッケージの有無を記録し、運用設定を要するAdvisoryは配備後の確認事項にも結び付ける。[CloudNativePGのリリース検証](https://cloudnative-pg.io/docs/1.27/security/)・[PE-0069](../bible/production_engineering_bible_v3.0.md#pe-0069)・[PE-0070](../bible/production_engineering_bible_v3.0.md#pe-0070)

**PRでの検査**　ワークフロー、再利用ワークフロー、複合Actionの `uses` をYAMLとして読み、外部GitHub Actionと外部ワークフローは許可した所有者・リポジトリと40桁のコミットSHAを要求する。タグ、短縮SHA、想定外の所有者は停止。ローカル参照は同じコミットに含まれる定義まで追い、コンテナ参照はダイジェストで固定する。検査定義・許可リストを変更したPR自身に署名権限を渡さない。[GitHub Actionsの固定方法](https://docs.github.com/en/actions/reference/security/secure-use)・[PE-0114](../bible/production_engineering_bible_v3.0.md#pe-0114)・[PE-0115](../bible/production_engineering_bible_v3.0.md#pe-0115)

**リリースでの検査**　鍵なし署名の例。検証先のリポジトリ、期待するOIDC発行者とワークフローの完全な識別子は保護された設定から取得する。承認記録から受け取る `DIGEST` は `sha256:` と小文字の16進64桁で検証する。下のコマンドは署名の判定だけを担当する。[Cosignでの検証](https://docs.sigstore.dev/cosign/verifying/verify/)

```sh
set -eu
: "${IMAGE_REPOSITORY:?}" "${DIGEST:?}" "${EXPECTED_WORKFLOW_ID:?}" "${OIDC_ISSUER:?}"
hex=${DIGEST#sha256:}
case "$hex" in
  ""|*[!0-9a-f]*) exit 1 ;;
esac
[ "$DIGEST" = "sha256:$hex" ] && [ "${#hex}" -eq 64 ] || exit 1
cosign verify --certificate-identity "$EXPECTED_WORKFLOW_ID" \
  --certificate-oidc-issuer "$OIDC_ISSUER" "$IMAGE_REPOSITORY@$DIGEST"
```

**配備前の判定**　同じ信頼方針で来歴の署名も検証し、承認済みのソース・ビルダー・出力と照合する。イメージの来歴はイメージ、CLIの来歴はCLI、部品表の来歴は部品表のハッシュを指す。部品表が解析したイメージの識別子も別に検査する。未完の証明が一つでもあれば昇格を保留し、成功後も同じ不変参照を使う。[PE-0069](../bible/production_engineering_bible_v3.0.md#pe-0069)・[PE-0070](../bible/production_engineering_bible_v3.0.md#pe-0070)・[PE-0115](../bible/production_engineering_bible_v3.0.md#pe-0115)・[PE-0116](../bible/production_engineering_bible_v3.0.md#pe-0116)

**Sync保護**　Git・Helmの各入力に期待した検証方針が一つ適用されたことを記録する。履歴適用前に親の設定、実効自動同期、進行中の操作、DB互換性を検査する。削除を伴う場合は対象と今回の承認を照合し、重要資源の未承認削除を0件にする。`PruneLast` は順序の指定で、承認には `Prune=confirm` 等を使う。Gitと稼働版が一致してから同期を再開し、次の照合後にも確認する。[Argo CDの自動同期](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)・[PE-0111](../bible/production_engineering_bible_v3.0.md#pe-0111)・[PE-0112](../bible/production_engineering_bible_v3.0.md#pe-0112)・[PE-0113](../bible/production_engineering_bible_v3.0.md#pe-0113)・[PE-0114](../bible/production_engineering_bible_v3.0.md#pe-0114)

<a id="gate-migration"></a>

### マイグレーション互換チェック

現在配備している版をN、移行先をN+1とする。CIで旧版の実際の移行履歴から隔離DBを構築し、代表的な件数と偏りを持つ合成データ、旧形式のキュー、旧版のアプリとワーカーを用意する。ロック待ちの上限・処理時間・移行許容差は対象DBごとに保護された設定へ置き、設定欠落時は公開を保留する。

| 段階 | 必須の組合せと操作 | 続行できる条件 |
| --- | --- | --- |
| 事前検査 | DDL・ORM差分から削除、改名、型縮小、既定値・制約、索引、ビュー、トリガー関数を抽出する。 | 不可逆点、対象行数、代替手順、復元元と実施責任者が明確。旧列に依存するワーカーが残るなら撤去を止める。 |
| 拡張 | NとN+1を拡張後のDBに接続し、旧形式と新形式を両方向で読み書きする。更新順が逆転し得る環境ではN+1と旧DBも試す。 | 旧版が読めない新形式はフラグで書込みを抑止できる。ACLの拡大0件。別のDBロールで契約ビューが読める。 |
| データ移行 | NULL、空値、名前、ID、未知値、重複候補を置く。バッチ確定の前後で停止し、同じ処理を再開してもう一度適用する。 | 欠落・重複・誤った通知先0件、再適用の新規変更0件。件数に加えID集合、金額、関連行、ACLと処理時間が期待値に合う。 |
| 切り戻し | N+1で作ったデータをNで読む。旧列のバイト上限ちょうどと1バイト超過、変換失敗、書込み件数0を別々に試す。 | 可逆時は旧形式の再読照合後にのみ原本を整理する。不可逆時は原本を残して停止し、前進修正か隔離復元と差分再適用を試験する。 |
| 撤去・復元 | 旧ワーカーと旧形式ジョブを排出してから列を撤去する。退避表のトリガー、メジャー版、時点指定、復元先の権限と同期後の稼働版を調べる。 | 未解消の参照0件。対象時刻直前の取引あり、直後の取引なし。復旧後の一意な書き手、再消去、RPO・RTOが承認済みの条件を満たす。 |

**PR用の最小回帰例**　旧設定の上限を65,535バイトにし、UTF-8の日本語を含むJSONをシリアライズ後に測る。65,536バイトなら変換を拒否し、新表の行数・ID集合・内容が変わらないことを確認する。旧ワーカーの残存、復元用関数の欠落、定義者のいない環境にもそれぞれ独立の試験を置く。[PE-0024](../bible/production_engineering_bible_v3.0.md#pe-0024)・[PE-0034](../bible/production_engineering_bible_v3.0.md#pe-0034)・[PE-0065](../bible/production_engineering_bible_v3.0.md#pe-0065)・[PE-0067](../bible/production_engineering_bible_v3.0.md#pe-0067)・[PE-0088](../bible/production_engineering_bible_v3.0.md#pe-0088)・[PE-0089](../bible/production_engineering_bible_v3.0.md#pe-0089)・[PE-0095](../bible/production_engineering_bible_v3.0.md#pe-0095)・[PE-0096](../bible/production_engineering_bible_v3.0.md#pe-0096)

**ポリシーと端末を含む変更**　権限・RLSを変える場合は拡張直後と撤去後の各時点で[実ロールの試験](#suite-rls)を再実行する。旧端末からの書込みを受理できる最後の版まで、[購入と旧形式の復元](#suite-mobile)を同じ移行条件で試す。受理できない場合は未送信の取引を保全し、再取得方法を確認してから旧経路を閉じる。

**配備後の停止条件**　移行遅延が許容値を超えた場合、撤去済みの旧形式が再流入した場合、意図しない権限差・未照合の確定取引・署名や同期先の不一致が1件でもある場合は次の段階を止める。不可逆点を越えていたら復旧責任者が前進修正・独立復元を選び、復旧記録に最後の確定ID、失った時間幅、再開時刻、再同期結果を残す。
