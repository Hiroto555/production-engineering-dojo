# 本番開発標準ガイド（3層）

設計時はLayer 1をエージェントの常時指示に置く。PRを作るときは変更が通る領域のLayer 2を開き、Layer 3の該当試験を必須チェックに結び付ける。外部の副作用を含む項目は、テスト用DB・時計・通信先を制御して合格条件を測る。規則は自製品向けの採用案で、PE番号から各OSSで実際に確認された範囲に戻れる。[草案](AGENTS_PRODUCTION_CORE_draft.md)・[Zulipの実レビューとCI](../bible/zulip_review_and_guardrails.md)・[40件の事例台帳](../bible/production_engineering_bible_v0.2.md)

## 目次

1. [Layer 1　常時ロードするコア規則（24項目）](#layer-1)
2. [Layer 2　領域別チェックリスト（6領域・各6項目）](#layer-2)　[認証・認可](#check-auth)／[ファイルアップロード](#check-upload)／[DB・マイグレーション](#check-db)／[非同期・外部I/O](#check-async)／[キャッシュ・ISR](#check-cache)／[課金・クォータ](#check-billing)
3. [Layer 3　CIで強制するゲート](#layer-3)　[Semgrep](#gate-semgrep)／[ESLint・TypeScript](#gate-ts)／[Code Scanning](#gate-scanning)／[必須回帰テスト](#gate-tests)

<a id="layer-1"></a>

## Layer 1　常時ロードするコア規則

1. **認証を確定する。** セッションの非同期処理を待ち、検証済みの利用者IDを得てから操作する。通常・招待・連携完了の各入口で、対象組織が現在要求する認証方式を適用する。 [PE-0001](../bible/production_engineering_bible_v0.2.md#pe-0001)・[PE-0012](../bible/production_engineering_bible_v0.2.md#pe-0012)・[PE-0036](../bible/production_engineering_bible_v0.2.md#pe-0036)
2. **対象の所属を解決する。** 認証主体・テナント・対象・操作を共通の認可関数に渡す。対象の所属をDBから取り、代理送信、通知、計測、検索にも同じ対象と実行主体を使う。 [PE-0015](../bible/production_engineering_bible_v0.2.md#pe-0015)・[PE-0017](../bible/production_engineering_bible_v0.2.md#pe-0017)・[PE-0031](../bible/production_engineering_bible_v0.2.md#pe-0031)・[PE-0035](../bible/production_engineering_bible_v0.2.md#pe-0035)・[PE-0040](../bible/production_engineering_bible_v0.2.md#pe-0040)
3. **権限の変更を失効まで完了させる。** 脱退・移管・再有効化の時点で、既発行のキー、閲覧セッション、出力できる本文と添付を再評価する。継続する資格情報の範囲と通知先を定める。 [PE-0013](../bible/production_engineering_bible_v0.2.md#pe-0013)・[PE-0016](../bible/production_engineering_bible_v0.2.md#pe-0016)・[PE-0035](../bible/production_engineering_bible_v0.2.md#pe-0035)
4. **外部IDと秘密を用途に結び付ける。** 外部IDは発行者と主体の組で扱い、衝突は連携を確定する前に止める。確認フラグは型と値を指定し、秘密を進捗応答・ログから除き、長期トークンは暗号化して保管する。 [PE-0002](../bible/production_engineering_bible_v0.2.md#pe-0002)・[PE-0011](../bible/production_engineering_bible_v0.2.md#pe-0011)・[PE-0036](../bible/production_engineering_bible_v0.2.md#pe-0036)・[外部ID衝突のレビュー](https://github.com/zulip/zulip/pull/38579#discussion_r4344176216)
5. **アップロードの全操作を保護する。** 作成と続行を個別に認可し、使うプロトコル拡張だけを有効にする。本体と内部制御データの保存場所・書込み権限を分け、サーバーが保存キーを決める。 [PE-0001](../bible/production_engineering_bible_v0.2.md#pe-0001)・[PE-0008](../bible/production_engineering_bible_v0.2.md#pe-0008)・[PE-0011](../bible/production_engineering_bible_v0.2.md#pe-0011)・[PE-0015](../bible/production_engineering_bible_v0.2.md#pe-0015)
6. **入力を副作用の前に検証する。** 型、項目間の整合、サイズを全入口で確定する。SQL値はバインドし、HTMLは出力文脈で符号化し、HTTPヘッダは展開後に改行を処理する。 [PE-0002](../bible/production_engineering_bible_v0.2.md#pe-0002)・[PE-0007](../bible/production_engineering_bible_v0.2.md#pe-0007)・[PE-0019](../bible/production_engineering_bible_v0.2.md#pe-0019)・[PE-0020](../bible/production_engineering_bible_v0.2.md#pe-0020)・[PE-0032](../bible/production_engineering_bible_v0.2.md#pe-0032)・[入力検証のレビュー](https://github.com/zulip/zulip/pull/40495#discussion_r4477693651)
7. **外向き通信の許可先を実接続に適用する。** 共通クライアントでプロトコル、解決先、各転送先、応答の型・サイズを制限する。取得・解析の失敗が通常の投稿や閲覧を止める場合は処理を分ける。 [PE-0014](../bible/production_engineering_bible_v0.2.md#pe-0014)・[PE-0030](../bible/production_engineering_bible_v0.2.md#pe-0030)・[PE-0032](../bible/production_engineering_bible_v0.2.md#pe-0032)
8. **共有データの一意性をDBで確定する。** 一意制約や期待状態付き更新の結果を使い、競合時は書込みを担う層で該当する違反を業務エラーへ変換する。確認画面から戻るまでに変わり得る条件も再評価する。 [PE-0006](../bible/production_engineering_bible_v0.2.md#pe-0006)・[PE-0009](../bible/production_engineering_bible_v0.2.md#pe-0009)・[PE-0026](../bible/production_engineering_bible_v0.2.md#pe-0026)
9. **再送の結果を定義する。** 冪等性キーをテナント・主体・操作に束縛し、同じキーと異なる内容の組は拒否する。受付中・完了・期限切れを区別し、完了した同一要求には保存した結果を返す。 [PE-0006](../bible/production_engineering_bible_v0.2.md#pe-0006)・[PE-0036](../bible/production_engineering_bible_v0.2.md#pe-0036)・[PE-0037](../bible/production_engineering_bible_v0.2.md#pe-0037)・[冪等性のレビュー](https://github.com/zulip/zulip/pull/40238#discussion_r4148766822)
10. **ロックと接続の占有時間を短くする。** ロックの強度・取得順を決め、更新を短いトランザクションに収める。必要な読取りを済ませ、外部I/O前に接続を返せる構造にする。 [PE-0004](../bible/production_engineering_bible_v0.2.md#pe-0004)・[PE-0021](../bible/production_engineering_bible_v0.2.md#pe-0021)
11. **取得と保存の量に根拠を持たせる。** データの偏りを含む実行計画で絞り込み・順序・上限を確認する。履歴整理や監査データ取得が集中する回の走査行数、メモリ、遅延も測る。 [PE-0022](../bible/production_engineering_bible_v0.2.md#pe-0022)・[PE-0023](../bible/production_engineering_bible_v0.2.md#pe-0023)・[PE-0037](../bible/production_engineering_bible_v0.2.md#pe-0037)
12. **旧データから移行を試す。** 新旧コードが併存できる順序で進め、履歴スキーマで正規化する。大表の索引はロックを評価し、長いバックフィルは分割コミットする。逆変換で失う情報を記録する。 [PE-0010](../bible/production_engineering_bible_v0.2.md#pe-0010)・[PE-0024](../bible/production_engineering_bible_v0.2.md#pe-0024)・[PE-0034](../bible/production_engineering_bible_v0.2.md#pe-0034)
13. **DBの確定と外部副作用を結び付ける。** 通知やジョブはコミット後に発行する。配送保証が要る操作は永続的な送信予定と操作IDを保存し、外部受付後の応答消失も照合・再開できるようにする。 [PE-0006](../bible/production_engineering_bible_v0.2.md#pe-0006)・[PE-0037](../bible/production_engineering_bible_v0.2.md#pe-0037)・[コミットと配送のレビュー](https://github.com/zulip/zulip/pull/38630#discussion_r3829572643)
14. **外部呼出しに待ち時間と再試行の予算を持つ。** 一試行の期限、総期限、試行上限、間隔を決める。恒久失敗は打ち切り、結果不明の再送には重複処理の契約を用いる。 [PE-0005](../bible/production_engineering_bible_v0.2.md#pe-0005)・[PE-0025](../bible/production_engineering_bible_v0.2.md#pe-0025)・[PE-0036](../bible/production_engineering_bible_v0.2.md#pe-0036)
15. **遅い依存と壊れた仕事を隔離する。** 連続障害中の呼出しを短絡し、長時間ジョブを即時性の要る仕事から分ける。処理不能な一件を退避して後続を進める。 [PE-0005](../bible/production_engineering_bible_v0.2.md#pe-0005)・[PE-0006](../bible/production_engineering_bible_v0.2.md#pe-0006)・[PE-0010](../bible/production_engineering_bible_v0.2.md#pe-0010)・[PE-0014](../bible/production_engineering_bible_v0.2.md#pe-0014)
16. **流量を数える単位を決める。** 入口・宛先・主体ごとに適切なキーと時間窓を選び、上限付近の正常利用と制限器障害時の応答を試す。金額や契約枠の確定には厳密な消費記録を使う。 [PE-0020](../bible/production_engineering_bible_v0.2.md#pe-0020)・[PE-0029](../bible/production_engineering_bible_v0.2.md#pe-0029)・[PE-0033](../bible/production_engineering_bible_v0.2.md#pe-0033)
17. **課金状態と利用可否を一つの契約にする。** 決済開始時にテナントと請求権限を確認する。停止、0、有限、無制限、未設定の意味をサーバーで解決し、API・画面・ジョブで共有する。 [PE-0001](../bible/production_engineering_bible_v0.2.md#pe-0001)・[PE-0018](../bible/production_engineering_bible_v0.2.md#pe-0018)・[PE-0038](../bible/production_engineering_bible_v0.2.md#pe-0038)
18. **決済の副作用を一度に限定する。** 署名済みイベントを顧客・契約・操作に照合し、重複と順序差を処理する。金額の方向、返金種別、関連書類は確定取引から導く。 [PE-0018](../bible/production_engineering_bible_v0.2.md#pe-0018)・[PE-0028](../bible/production_engineering_bible_v0.2.md#pe-0028)・[PE-0038](../bible/production_engineering_bible_v0.2.md#pe-0038)
19. **権限付きキャッシュの失効を設計する。** 作成・更新・削除・関連付替えで影響するキーを列挙する。失効期限を保証できない経路では、その場で現行権限を確認した内容を返す。 [PE-0003](../bible/production_engineering_bible_v0.2.md#pe-0003)・[PE-0035](../bible/production_engineering_bible_v0.2.md#pe-0035)
20. **権限集合の意味を派生機能でも保つ。** 未設定と空のACLを区別し、コピーで独立すべき権限は子行ごと複製する。検索・エクスポート・添付は許可集合の内側に限定する。 [PE-0016](../bible/production_engineering_bible_v0.2.md#pe-0016)・[PE-0034](../bible/production_engineering_bible_v0.2.md#pe-0034)・[PE-0039](../bible/production_engineering_bible_v0.2.md#pe-0039)・[PE-0040](../bible/production_engineering_bible_v0.2.md#pe-0040)
21. **公開応答と副作用の契約を揃える。** 拒否理由は利用者が対処できる安定した形式にする。登録有無など未認証で開示できない値は応答から除き、既存クライアントでも成功表示と実際の結果が一致するか確かめる。 [PE-0009](../bible/production_engineering_bible_v0.2.md#pe-0009)・[PE-0026](../bible/production_engineering_bible_v0.2.md#pe-0026)・[PE-0027](../bible/production_engineering_bible_v0.2.md#pe-0027)・[PE-0031](../bible/production_engineering_bible_v0.2.md#pe-0031)・[APIの成功フラグのレビュー](https://github.com/zulip/zulip/pull/38601#discussion_r3597532513)
22. **利用者影響を観測する。** キューの消化時間、依存先の失敗、制限器の例外、再試行を集計する。監査には実行主体と対象を残し、資格情報・個人データの記録は必要な範囲に絞る。 [PE-0010](../bible/production_engineering_bible_v0.2.md#pe-0010)・[PE-0011](../bible/production_engineering_bible_v0.2.md#pe-0011)・[PE-0017](../bible/production_engineering_bible_v0.2.md#pe-0017)・[PE-0031](../bible/production_engineering_bible_v0.2.md#pe-0031)・[PE-0033](../bible/production_engineering_bible_v0.2.md#pe-0033)・[PE-0036](../bible/production_engineering_bible_v0.2.md#pe-0036)
23. **回帰テストで不変条件を示す。** 変更前の失敗と変更後の成功を確かめる。正常な利用も通し、拒否時の書込み・外部呼出し数、同時実行や再送後の最終状態を検査する。 [PE-0007](../bible/production_engineering_bible_v0.2.md#pe-0007)・[PE-0009](../bible/production_engineering_bible_v0.2.md#pe-0009)・[PE-0025](../bible/production_engineering_bible_v0.2.md#pe-0025)・[PE-0026](../bible/production_engineering_bible_v0.2.md#pe-0026)・[PE-0027](../bible/production_engineering_bible_v0.2.md#pe-0027)・[PE-0029](../bible/production_engineering_bible_v0.2.md#pe-0029)・[PE-0030](../bible/production_engineering_bible_v0.2.md#pe-0030)・[回帰テストのレビュー](https://github.com/zulip/zulip/pull/39982#discussion_r3836709607)
24. **繰り返すレビュー指摘をCIで強制する。** 禁止構文ごとに違反例と許容例を持ち、型検査、静的解析、該当する回帰試験をマージ条件にする。確認コードなどの秘密生成には暗号学的乱数を使う。 [PE-0003](../bible/production_engineering_bible_v0.2.md#pe-0003)・[PE-0010](../bible/production_engineering_bible_v0.2.md#pe-0010)・[PE-0037](../bible/production_engineering_bible_v0.2.md#pe-0037)

<a id="layer-2"></a>

## Layer 2　領域別チェックリスト

各項目は、変更箇所と観測結果をPRから辿れる状態でチェックする。複数領域にまたがる変更では、例えばファイル作成と契約枠の双方を確認する。

<a id="check-auth"></a>

### 認証・認可

認証手段、招待、権限、代理操作、公開データの範囲を変える変更で使う。 [PE-0002](../bible/production_engineering_bible_v0.2.md#pe-0002)・[PE-0012](../bible/production_engineering_bible_v0.2.md#pe-0012)・[PE-0013](../bible/production_engineering_bible_v0.2.md#pe-0013)・[PE-0016](../bible/production_engineering_bible_v0.2.md#pe-0016)・[PE-0017](../bible/production_engineering_bible_v0.2.md#pe-0017)・[PE-0027](../bible/production_engineering_bible_v0.2.md#pe-0027)・[PE-0031](../bible/production_engineering_bible_v0.2.md#pe-0031)・[PE-0036](../bible/production_engineering_bible_v0.2.md#pe-0036)・[PE-0040](../bible/production_engineering_bible_v0.2.md#pe-0040)

- [ ] セッション解決失敗、期限切れ、IDなしを拒否する。外部IDは発行者・主体を照合し、確認フラグの明示的な否定・型不正・省略の期待結果を固定した。
- [ ] 通常登録・招待・OAuth完了で、対象テナントの現行ポリシーを再評価した。開始者と対象を束縛したstateは期限内に一度だけ消費できる。
- [ ] 本人、同じ組織の権限なし利用者、別組織の同一ロールで、一覧・単体・更新・削除の可否を照合した。拒否時はDB変更・通知とも0件になった。
- [ ] 代理操作では認証主体、表示上の主体、対象テナントと付与範囲を個別に確認した。Bot移管・再有効化後の旧キーの扱いと新所有者への通知を検証した。
- [ ] 脱退・除名後の同意付き出力とAI検索を試した。本文・添付・メタデータ・引用はその時点の許可集合に収まり、許可が空なら結果も空になった。
- [ ] 本人確認前の登録・ログインで、正常な形式の既登録／未登録入力について公開文言・遷移・Cookieの差を確認した。メール配送は期待する相手だけに生じた。

<a id="check-upload"></a>

### ファイルアップロード

保存キー、分割アップロード、外部文書取込、ファイル配信を変える変更で使う。 [PE-0001](../bible/production_engineering_bible_v0.2.md#pe-0001)・[PE-0008](../bible/production_engineering_bible_v0.2.md#pe-0008)・[PE-0011](../bible/production_engineering_bible_v0.2.md#pe-0011)・[PE-0015](../bible/production_engineering_bible_v0.2.md#pe-0015)・[PE-0030](../bible/production_engineering_bible_v0.2.md#pe-0030)・[PE-0032](../bible/production_engineering_bible_v0.2.md#pe-0032)

- [ ] 本番相当の起動設定で使用するプロトコル操作と拡張を列挙した。許可した作成・再開・完了は動き、未使用の拡張は無効になっている。
- [ ] 作成時はチームと契約を、状態照会・追記・取消時は保存済みオブジェクトの所有関係を確認した。既存ファイルを参照する設計では参照元すべてを認可した。
- [ ] 制御記録と利用者の本体に別の名前空間・書込み権限を割り当てた。進捗応答には、確認資格情報や他の作成試行の情報が入らない。
- [ ] サーバーで保存キーと許可種別を決定した。実バイト数と内容を検証し、申告MIMEの違いで上限が広がらないこと、上限超過の一時ファイルを回収できることを確かめた。
- [ ] 通常登録・版追加・Webhook取込に同じ入力契約を適用した。外部取得は許可宛先への接続に限定し、形式不明の応答や想定外のHTMLで保存が起きない。
- [ ] 残り1枠で並行開始しても受理数が契約枠に収まる。中断・取消・再送で予約枠を二重消費せず、成功時の所有者と最終オブジェクトが一致する。

<a id="check-db"></a>

### DB・マイグレーション

スキーマ、索引、検索順、共有状態や過去データを変更するときに使う。 [PE-0006](../bible/production_engineering_bible_v0.2.md#pe-0006)・[PE-0009](../bible/production_engineering_bible_v0.2.md#pe-0009)・[PE-0010](../bible/production_engineering_bible_v0.2.md#pe-0010)・[PE-0021](../bible/production_engineering_bible_v0.2.md#pe-0021)・[PE-0022](../bible/production_engineering_bible_v0.2.md#pe-0022)・[PE-0023](../bible/production_engineering_bible_v0.2.md#pe-0023)・[PE-0024](../bible/production_engineering_bible_v0.2.md#pe-0024)・[PE-0026](../bible/production_engineering_bible_v0.2.md#pe-0026)・[PE-0034](../bible/production_engineering_bible_v0.2.md#pe-0034)・[PE-0039](../bible/production_engineering_bible_v0.2.md#pe-0039)

- [ ] 一意制約や期待状態付きUPDATEで勝者を確定した。独立接続で同じキーに書き、保存1件と敗者の業務応答を検証した。予期しないDBエラーは識別できる。
- [ ] DBごとのロック取得時点、強度、順序、待機上限を確認した。SQLiteの読取りから書込みへの昇格を含め、サポートするDBごとに並行負荷を試した。
- [ ] 旧スキーマから空文字・NULL・旧ACLなどの実在する形を投入した。移行中の旧新コードの読書き、再実行の件数、逆変換で失う値と復旧手段を確認した。
- [ ] 索引の追加・削除に対象DBのオンライン操作を選び、バックフィルはバッチごとに確定する。中断後に再開でき、本番相当のデータ量でロック待ちが許容時間内に収まった。
- [ ] 関連する更新・複製は同じDBトランザクションに収めた。途中失敗で孤立行が残らず、コピーのACLを変更しても元リンクの可視性が保たれた。
- [ ] 代表的な偏りのあるデータで絞り込み・並び順・件数をまとめて評価した。履歴整理の節目も含め、走査行数・バッファ読み取り・応答時間を記録した。

<a id="check-async"></a>

### 非同期・外部I/O

キュー、外部通信、オブジェクトストレージ、非同期通知を変える変更で使う。 [PE-0004](../bible/production_engineering_bible_v0.2.md#pe-0004)・[PE-0005](../bible/production_engineering_bible_v0.2.md#pe-0005)・[PE-0006](../bible/production_engineering_bible_v0.2.md#pe-0006)・[PE-0010](../bible/production_engineering_bible_v0.2.md#pe-0010)・[PE-0014](../bible/production_engineering_bible_v0.2.md#pe-0014)・[PE-0025](../bible/production_engineering_bible_v0.2.md#pe-0025)・[PE-0036](../bible/production_engineering_bible_v0.2.md#pe-0036)・[PE-0037](../bible/production_engineering_bible_v0.2.md#pe-0037)

- [ ] DBの確定前には通知を送らない。配送保証が必要な処理は送信予定も同じトランザクションに記録し、コミット直後に停止しても再取得できる。
- [ ] 必要なフィールドを読み切りDB接続を返した後に外部通信を始める。外部応答を停止したスタブで、別ワーカーが同じプールから接続を取得できた。
- [ ] 一試行と処理全体の期限、最大試行回数、バックオフ、手動テストの上限を定めた。恒久エラーと一時エラーを別々に注入し、試行数を検証した。
- [ ] 外部受付成功後の応答消失と、S3保存後のDB失敗を個別に試した。操作IDで既存結果を照合でき、再開後に参照される成果物・世代・ハッシュが一致した。
- [ ] 依存先の連続障害時は追加呼出しを短絡する。障害中も独立機能が応答し、回復後は適切な間隔で依存先への試行が再開する。
- [ ] 遅いジョブと即時ジョブのキューを分け、壊れた先頭ジョブを退避した。通常の長時間処理と滞留悪化をキューの消化見込み時間で区別して発報できる。

<a id="check-cache"></a>

### キャッシュ・ISR

権限付き一覧、公開共有ページ、関連するキャッシュの生成・変更で使う。 [PE-0003](../bible/production_engineering_bible_v0.2.md#pe-0003)・[PE-0016](../bible/production_engineering_bible_v0.2.md#pe-0016)・[PE-0034](../bible/production_engineering_bible_v0.2.md#pe-0034)・[PE-0035](../bible/production_engineering_bible_v0.2.md#pe-0035)・[PE-0039](../bible/production_engineering_bible_v0.2.md#pe-0039)

- [ ] 共有してよい単位をテナント・リンク・可視性から決めた。異なる権限の二人が連続で同じ表示を開いても、非公開の名前・IDが混ざらない。
- [ ] 権限確定前のリンクを公開キャッシュへ載せる経路を見直した。権限が未設定、公開、制限付きで許可集合が空、の三つに別々の期待結果がある。
- [ ] グループの作成・更新・削除・付替えと脱退を洗い出し、旧・新の対象リンクを列挙した。関連削除で後から辿れなくなるキーは変更前に控えている。
- [ ] コミット後に全対象の再検証を要求する。設定欠落、非成功のHTTP応答、通信例外を失敗として記録し、未完了の処理を再試行・照合できる。
- [ ] 権限縮小時に古い一覧を返してよい時間を明示した。即時失効が必要な画面は、再検証の遅延中・失敗中にも現行権限で許された項目だけを返す。
- [ ] 二つのリンクを先に閲覧してから権限を縮めた。一覧、実ファイル、既存セッションを再度読み、期待する時刻までに名前・ID・本体すべての可視性が一致した。

<a id="check-billing"></a>

### 課金・クォータ

決済セッション、契約変更、件数上限、返金を扱う変更で使う。 [PE-0001](../bible/production_engineering_bible_v0.2.md#pe-0001)・[PE-0018](../bible/production_engineering_bible_v0.2.md#pe-0018)・[PE-0028](../bible/production_engineering_bible_v0.2.md#pe-0028)・[PE-0029](../bible/production_engineering_bible_v0.2.md#pe-0029)・[PE-0038](../bible/production_engineering_bible_v0.2.md#pe-0038)

- [ ] 決済セッション作成前にテナント・担当者・請求権限を照合し、操作と外部顧客IDを結び付けた。一般メンバーと別テナントの管理者による外部作成は0件になる。
- [ ] 停止中、0、有限値、明示的な無制限、旧データでの未設定を別々に試した。購入・更新の双方で、API・画面・ジョブが同じ利用権限を使う。
- [ ] 厳密な件数制限では枠を原子的に予約・確定する。残り1枠の並行操作と失敗時の解放を試し、同一操作の再送後も利用量が増えない。
- [ ] 受信時はプロバイダー指定の方式で署名を検証し、イベントID・顧客・契約を照合した。同じ正規イベントの二重配送でも台帳記録と利用権限の更新は各1回になる。
- [ ] 遅れて到着した古い契約通知でダウングレード・停止が巻き戻らない。順序が判定できない場合は外部の正本と照合し、障害回復後に差分を解消できる。
- [ ] 請求と返金を両方含む取引で、行単位の通貨・符号・取引種別・関連書類が一致する。部分返金を扱う製品では返金累計を元取引に照合した。

<a id="layer-3"></a>

## Layer 3　CIで強制するゲート

自製品に導入する際の合格条件を示す。各言語・機能に対応するチェックを保護ブランチの必須項目に登録する。解析・テスト用ジョブが失敗した場合と、対象の変更で必要な結果が生成されなかった場合はいずれもマージを止める。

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

TypeScriptの `compilerOptions.strict` を `true` にし、実行対象のAPI・ワーカーが型検査の対象に入るようにする。ESLintには型情報を渡し（`parserOptions.projectService: true`）、`@typescript-eslint/no-misused-promises` の `checksConditionals` を有効にし、`@typescript-eslint/no-floating-promises` とともにエラーにする。クライアント入力は境界でスキーマ検証し、型アサーションだけで通さない。[型情報を用いたLint](https://typescript-eslint.io/getting-started/typed-linting/)・[Promiseを条件に使う規則](https://typescript-eslint.io/rules/no-misused-promises/)・[PE-0001](../bible/production_engineering_bible_v0.2.md#pe-0001)・[PE-0031](../bible/production_engineering_bible_v0.2.md#pe-0031)・[PE-0032](../bible/production_engineering_bible_v0.2.md#pe-0032)

```sh
tsc --noEmit --project tsconfig.json
eslint . --max-warnings=0
```

**合格条件**　固定したプロジェクト依存の実行ファイルで両方が成功する。Promiseを条件判定に渡すテスト用の違反例は型付きLintが検出し、解決後の利用者IDを明示検証する許容例は通る。外部入力や旧JSONの値は実行時の回帰試験で扱う。

<a id="gate-scanning"></a>

### Code Scanning

PRでCodeQLを対象言語に対して実行し、保護ブランチのルールセットで `Require code scanning results` にCodeQLを登録する。導入例ではセキュリティアラートの停止閾値を `All` とする。PR差分に報告された対象アラート、解析実行エラー、必要な解析結果の欠落をマージ前に解消する。[GitHubのマージ保護設定](https://docs.github.com/en/code-security/code-scanning/managing-your-code-scanning-configuration/set-code-scanning-merge-protection)

**合格条件**　PRの対象コミットに解析結果があり、停止閾値に該当する点が解決済みである。Papermarkでは凍結確認コードの乱数にCodeQLが反応し、マージ版では暗号学的乱数を使う。共有リンク再検証ではログの書式文字列も指摘された。スキャナーが指摘した行と修正差分を照合する。業務認可と処理順序は次の試験で確認する。[確認コードの指摘](https://github.com/papermark/papermark/pull/2159#discussion_r3094947955)・[ログ書式の指摘](https://github.com/papermark/papermark/pull/2127#discussion_r3004707938)

<a id="gate-tests"></a>

### 必須回帰テスト

変更に該当する行を製品の通常入口から実行する。拒否応答のステータスだけで終えず、DB・キュー・外部呼出し・返却データのうち表に示した結果までアサートする。並行処理は独立接続、期限は制御可能な時計、外部サービスはスタブを使う。上流事例を自製品の受入条件へ拡張した一覧であり、上流で実行された試験は各PEの出典で確認できる。

| 対象の変更 | 用意する条件 | マージの合格条件 | 根拠 |
| --- | --- | --- | --- |
| 認証と連携の完了 | 解決前のセッション、型の異なる外部フラグ、SSO必須の招待、期限切れと並行完了。 | 正規の本人だけが進み、失効後は新規セッション・外部交換0件。単回の認可状態から連携は最大1件。 | [PE-0001](../bible/production_engineering_bible_v0.2.md#pe-0001)・[PE-0002](../bible/production_engineering_bible_v0.2.md#pe-0002)・[PE-0012](../bible/production_engineering_bible_v0.2.md#pe-0012)・[PE-0036](../bible/production_engineering_bible_v0.2.md#pe-0036) |
| 認可とテナント分離 | 同じ対象を本人・同組織の権限なし利用者・別組織から参照し、代理、一覧、単体、出力、AI検索を通す。 | 返却IDと副作用が表の期待値に一致。許可集合が空の検索は文書0件。出力対象外の添付も0件。 | [PE-0015](../bible/production_engineering_bible_v0.2.md#pe-0015)・[PE-0016](../bible/production_engineering_bible_v0.2.md#pe-0016)・[PE-0017](../bible/production_engineering_bible_v0.2.md#pe-0017)・[PE-0031](../bible/production_engineering_bible_v0.2.md#pe-0031)・[PE-0035](../bible/production_engineering_bible_v0.2.md#pe-0035)・[PE-0040](../bible/production_engineering_bible_v0.2.md#pe-0040) |
| 権限の失効・秘密・プライバシー | 所有者変更・再有効化前のキー、同意後の脱退、登録済み／未登録の合成アドレス、進捗レスポンスを用意。 | 旧キーの有効範囲・新所有者への通知が仕様どおり。公開応答から秘密が消え、正常形式のメールへの公開案内・遷移が揃う。 | [PE-0011](../bible/production_engineering_bible_v0.2.md#pe-0011)・[PE-0013](../bible/production_engineering_bible_v0.2.md#pe-0013)・[PE-0016](../bible/production_engineering_bible_v0.2.md#pe-0016)・[PE-0027](../bible/production_engineering_bible_v0.2.md#pe-0027)・[PE-0036](../bible/production_engineering_bible_v0.2.md#pe-0036) |
| アップロードと外部取得 | 作成・再開・取消・有効拡張を本番相当設定で通す。保存名前空間、申告と内容の違い、禁止宛先と不正な応答をスタブで試す。 | 許可対象の本体だけ保存。拒否時は対象の書換え0件、禁止宛先への接続0回。制御データと利用者データが分かれる。 | [PE-0001](../bible/production_engineering_bible_v0.2.md#pe-0001)・[PE-0008](../bible/production_engineering_bible_v0.2.md#pe-0008)・[PE-0011](../bible/production_engineering_bible_v0.2.md#pe-0011)・[PE-0015](../bible/production_engineering_bible_v0.2.md#pe-0015)・[PE-0030](../bible/production_engineering_bible_v0.2.md#pe-0030)・[PE-0032](../bible/production_engineering_bible_v0.2.md#pe-0032) |
| 出力文脈と処理量 | 合成名をヘッダ・ツールチップに描画し、小さいテスト上限の境界値で本文をプレビューする。 | ヘッダ構造とDOM構造を保持し、表示文字は期待値に一致。上限超過時のパーサー呼出し0回。 | [PE-0007](../bible/production_engineering_bible_v0.2.md#pe-0007)・[PE-0019](../bible/production_engineering_bible_v0.2.md#pe-0019)・[PE-0020](../bible/production_engineering_bible_v0.2.md#pe-0020) |
| DB競合と配送の取得 | 独立接続で同一名の作成、メール変更、ジョブの取得を競わせ、SQLiteで書込みトランザクションを重ねる。 | 一意キーは1行、ジョブの担当は1件。敗者は規定の応答、許容する待ちを超えたときの扱いが一定。 | [PE-0006](../bible/production_engineering_bible_v0.2.md#pe-0006)・[PE-0009](../bible/production_engineering_bible_v0.2.md#pe-0009)・[PE-0021](../bible/production_engineering_bible_v0.2.md#pe-0021)・[PE-0026](../bible/production_engineering_bible_v0.2.md#pe-0026) |
| 移行・索引と履歴整理 | 旧スキーマに空文字・NULL・旧新ACLを投入。途中停止と再開、履歴整理の前後、偏りのある検証用DBを用意。 | 再適用後に未処理行0件、権限の意図しない拡大0件。削除境界が正しく、代表クエリの走査量とロック待ちが製品の予算内。 | [PE-0010](../bible/production_engineering_bible_v0.2.md#pe-0010)・[PE-0022](../bible/production_engineering_bible_v0.2.md#pe-0022)・[PE-0023](../bible/production_engineering_bible_v0.2.md#pe-0023)・[PE-0024](../bible/production_engineering_bible_v0.2.md#pe-0024)・[PE-0034](../bible/production_engineering_bible_v0.2.md#pe-0034) |
| DB接続・外部障害・キュー | 小さいプール、遅い通知、S3連続失敗、壊れたジョブと短い仕事を同時に用意。 | 通信待ちでも別のDB処理が進み、遮断中のS3追加読出し0回。短い仕事が期限内に終わり、復帰後は再開。 | [PE-0004](../bible/production_engineering_bible_v0.2.md#pe-0004)・[PE-0005](../bible/production_engineering_bible_v0.2.md#pe-0005)・[PE-0006](../bible/production_engineering_bible_v0.2.md#pe-0006)・[PE-0010](../bible/production_engineering_bible_v0.2.md#pe-0010)・[PE-0014](../bible/production_engineering_bible_v0.2.md#pe-0014) |
| 試行と流量制限 | 時刻を固定し、手動と自動の送信、一時／恒久エラー、同じ宛先の二つの発信元、制限器停止を組み合わせる。 | 試行回数・期限・拒否応答が入口ごとの設定どおり。別宛先に影響せず、制限器の障害を記録する。 | [PE-0025](../bible/production_engineering_bible_v0.2.md#pe-0025)・[PE-0029](../bible/production_engineering_bible_v0.2.md#pe-0029)・[PE-0033](../bible/production_engineering_bible_v0.2.md#pe-0033)・[PE-0036](../bible/production_engineering_bible_v0.2.md#pe-0036) |
| 外部副作用の部分成功 | ジョブ受付後の監視失敗と、S3成功後のDB失敗を別々に注入し、同じ操作IDで再開する。 | DBと外部成果物の世代・ハッシュが合い、孤立物を回収できる。再送で二つ目の有効成果物を公開しない。 | [PE-0006](../bible/production_engineering_bible_v0.2.md#pe-0006)・[PE-0037](../bible/production_engineering_bible_v0.2.md#pe-0037) |
| キャッシュ・ACLの変更と複製 | 2リンクを先に閲覧し、グループを更新・削除・付替え。コピー側のACLを編集し、再検証の失敗と遅延も注入。 | 既存セッションと新規閲覧で、非公開の名前・ID・本体を失効期限内に排除。元リンクの独立した権限は保たれる。 | [PE-0003](../bible/production_engineering_bible_v0.2.md#pe-0003)・[PE-0034](../bible/production_engineering_bible_v0.2.md#pe-0034)・[PE-0035](../bible/production_engineering_bible_v0.2.md#pe-0035)・[PE-0039](../bible/production_engineering_bible_v0.2.md#pe-0039) |
| 課金権限と厳密な枠 | 請求担当者／一般メンバー、有限・0・無制限・欠損の契約、残り1枠からの同時申請。 | 権限なしの決済セッション発行0件。競合時も消費は1枠まで、APIとジョブが同じ利用権限を返す。 | [PE-0001](../bible/production_engineering_bible_v0.2.md#pe-0001)・[PE-0018](../bible/production_engineering_bible_v0.2.md#pe-0018)・[PE-0038](../bible/production_engineering_bible_v0.2.md#pe-0038) |
| 課金イベントと返金 | 署名済みの購入・更新を重複・順不同で配送し、請求行・返金行の両方を履歴に用意する。 | 最終契約と利用権限が一致し、対象の金銭効果は一度だけ。返金の符号・種別・関連書類が行ごとに一致する。 | [PE-0018](../bible/production_engineering_bible_v0.2.md#pe-0018)・[PE-0028](../bible/production_engineering_bible_v0.2.md#pe-0028)・[PE-0038](../bible/production_engineering_bible_v0.2.md#pe-0038) |
