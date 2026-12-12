# Production Engineering Bible v0.2

2026年12月10日｜Wave 1｜Zulip・Healthchecks・Papermark

**40件を統合し、25領域のうち21領域に実例を対応付けた。** 認可だけで15件ある。一方、リリースの切り戻し、災害復旧、FinOps、供給網の保護は直接の採録が0件だった。課金も、操作権限・上限・表示から、金額を決める台帳へ進む余地がある。

設計レビューでは下表の領域から事例台帳へ進める。実装に適用する規則と自習用の問題は別冊にまとめた。[3層の本番標準](../standards/PRODUCTION_STANDARDS_3LAYER.md)・[レビュー演習20問](../drills/review_drill_v0.2_20q.md)

## 25領域の知識インデックスとカバレッジ

領域名と順序は企画書の「抽出すべきProduction Engineeringの知識」に合わせた。TUS・SSRF・出力エンコードのような個別技術は、対応する認可・入力境界などから引ける。[企画書の会話全文](../../../事業開発戦略提案_会話全文.md)

件数は各行のPE番号の異なり数。実装、修正差分、上流の試験または具体的なレビュー指摘で、その行の判断を説明できる事例を採録した。追加テストの提案だけの領域は数えない。1件が複数領域に現れるため、総事例数は台帳のIDで数える。**複数OSSに根拠あり19領域、単一OSSのみ2領域、未収録4領域**。単一OSSの2領域は冪等性とキャッシュである。これは教材の広さを示す集計で、設計の達成率は測っていない。

Z は Zulip、H は Healthchecks、P は Papermark を示す。

| 領域 | 件数 | OSS | 事例台帳 | レビューで確かめること・残る課題 |
| --- | ---: | --- | --- | --- |
| 01 Authentication（認証） | 7 | Z・H・P | [PE-0001](#pe-0001)・[PE-0002](#pe-0002)・[PE-0012](#pe-0012)・[PE-0013](#pe-0013)・[PE-0027](#pe-0027)・[PE-0036](#pe-0036)・[PE-0040](#pe-0040) | ログイン・招待・連携完了ごとに、本人性の根拠と失効時点を決める。 |
| 02 Authorization（認可） | 15 | Z・P | [PE-0001](#pe-0001)・[PE-0003](#pe-0003)・[PE-0008](#pe-0008)・[PE-0013](#pe-0013)・[PE-0015](#pe-0015)・[PE-0016](#pe-0016)・[PE-0017](#pe-0017)・[PE-0018](#pe-0018)・[PE-0031](#pe-0031)・[PE-0034](#pe-0034)・[PE-0035](#pe-0035)・[PE-0036](#pe-0036)・[PE-0037](#pe-0037)・[PE-0039](#pe-0039)・[PE-0040](#pe-0040) | 一覧、単体、代理、出力、検索が、主体・対象・操作について同じ許可集合を使うか。 |
| 03 Multi-tenancy（テナント分離） | 7 | Z・P | [PE-0001](#pe-0001)・[PE-0011](#pe-0011)・[PE-0015](#pe-0015)・[PE-0031](#pe-0031)・[PE-0035](#pe-0035)・[PE-0036](#pe-0036)・[PE-0040](#pe-0040) | 対象の所属をDBから解決し、書込み・通知・検索にも同じテナントを渡す。 |
| 04 Input Validation（入力検証） | 7 | Z・H・P | [PE-0002](#pe-0002)・[PE-0007](#pe-0007)・[PE-0014](#pe-0014)・[PE-0019](#pe-0019)・[PE-0020](#pe-0020)・[PE-0030](#pe-0030)・[PE-0032](#pe-0032) | 型・長さ・接続先を検査する。入力がHTMLやヘッダになる箇所では出力時の符号化も追う。 |
| 05 Database（DB設計） | 9 | Z・H・P | [PE-0004](#pe-0004)・[PE-0006](#pe-0006)・[PE-0009](#pe-0009)・[PE-0021](#pe-0021)・[PE-0022](#pe-0022)・[PE-0023](#pe-0023)・[PE-0024](#pe-0024)・[PE-0026](#pe-0026)・[PE-0039](#pe-0039) | 制約、接続の占有、履歴削除、検索順、複数行の更新単位を見直す。 |
| 06 Migration（移行） | 3 | Z・H・P | [PE-0010](#pe-0010)・[PE-0024](#pe-0024)・[PE-0034](#pe-0034) | 旧値の正規化、新旧ACLの併読、索引とバックフィルのコミット単位を設計する。 |
| 07 Concurrency（並行処理） | 7 | Z・H・P | [PE-0001](#pe-0001)・[PE-0003](#pe-0003)・[PE-0006](#pe-0006)・[PE-0009](#pe-0009)・[PE-0021](#pe-0021)・[PE-0026](#pe-0026)・[PE-0036](#pe-0036) | 確認と確定の間に別の処理が入っても、勝者・失敗応答・最終状態は一意か。 |
| 08 Idempotency（冪等性） | 2 | H | [PE-0006](#pe-0006)・[PE-0024](#pe-0024) | 同じ通知の実行権、再適用できるデータ変換を収録。課金イベントの再送から台帳までの保証は未採録。 |
| 09 Rate Limiting（流量制限） | 2 | H・P | [PE-0029](#pe-0029)・[PE-0033](#pe-0033) | 宛先・主体・機能のどれを数えるか。共有IP、時間窓、制限基盤の障害で誰が影響を受けるか。 |
| 10 Secrets Management（秘密管理） | 4 | Z・P | [PE-0011](#pe-0011)・[PE-0013](#pe-0013)・[PE-0036](#pe-0036)・[PE-0037](#pe-0037) | 状態応答の項目、キー移管、トークン保管、確認コードの乱数源を点検する。 |
| 11 Error Handling（エラー処理） | 7 | Z・H・P | [PE-0005](#pe-0005)・[PE-0006](#pe-0006)・[PE-0009](#pe-0009)・[PE-0025](#pe-0025)・[PE-0026](#pe-0026)・[PE-0033](#pe-0033)・[PE-0037](#pe-0037) | 恒久失敗、一時不能、業務上の競合、外部での成否不明を呼出元が区別できるか。 |
| 12 Retry（再試行） | 3 | H・P | [PE-0006](#pe-0006)・[PE-0025](#pe-0025)・[PE-0036](#pe-0036) | 壊れたジョブの退避、手動と自動の試行上限、429時の待機と打切りを決める。 |
| 13 Timeout（タイムアウト） | 3 | H・P | [PE-0005](#pe-0005)・[PE-0025](#pe-0025)・[PE-0036](#pe-0036) | 個別呼出しの期限、配送全体の待ち時間、同じワーカーを占有する時間を確認する。 |
| 14 Queue（キュー） | 4 | Z・H・P | [PE-0006](#pe-0006)・[PE-0010](#pe-0010)・[PE-0014](#pe-0014)・[PE-0037](#pe-0037) | 仕事の取得、処理時間別の分離、キュー投入が済んだ場合の再開を設計する。 |
| 15 Caching（キャッシュ） | 1 | P | [PE-0003](#pe-0003) | 権限変更が影響するリンクを列挙し、ISRの再生成中や失敗時の可視性を検証する。 |
| 16 Billing（課金） | 4 | Z・H・P | [PE-0001](#pe-0001)・[PE-0018](#pe-0018)・[PE-0028](#pe-0028)・[PE-0038](#pe-0038) | 課金操作の権限、利用上限と返金表示は採録済み。従量集計・部分返金の金銭台帳は次の対象。 |
| 17 Webhook（Webhook） | 5 | H・P | [PE-0004](#pe-0004)・[PE-0007](#pe-0007)・[PE-0025](#pe-0025)・[PE-0032](#pe-0032)・[PE-0038](#pe-0038) | 送信の接続・ヘッダ・期限、受信時のファイル検査・契約更新を収録。重複・順不同時の請求確定は未検証。 |
| 18 Observability（可観測性） | 3 | Z・P | [PE-0010](#pe-0010)・[PE-0031](#pe-0031)・[PE-0033](#pe-0033) | キューの消化時間で警告し、閲覧計測の所属と、制限器障害時のログを正しく記録する。 |
| 19 Testing（テスト） | 12 | Z・H | [PE-0005](#pe-0005)・[PE-0007](#pe-0007)・[PE-0009](#pe-0009)・[PE-0010](#pe-0010)・[PE-0022](#pe-0022)・[PE-0024](#pe-0024)・[PE-0025](#pe-0025)・[PE-0026](#pe-0026)・[PE-0027](#pe-0027)・[PE-0028](#pe-0028)・[PE-0029](#pe-0029)・[PE-0030](#pe-0030) | 上流テストで実際に固定した値・例外・副作用を読む。モックの呼出回数と実負荷下の測定を区別する。 |
| 20 CI/CD（継続的検査・配備） | 3 | Z・P | [PE-0003](#pe-0003)・[PE-0010](#pe-0010)・[PE-0037](#pe-0037) | マイグレーションの禁止形式、ログや確認コードに対する自動指摘を収録。マージ阻止には必須ゲートの設定も要る。 |
| 21 Rollback（リリースの切り戻し） | 0 | — | — | 旧版への再配備とデータ互換性を通しで確認した事例を収集する。 |
| 22 Disaster Recovery（災害復旧） | 0 | — | — | 独立環境で復元し、失ったデータの時間幅と再開までの所要時間をRPO・RTOの目標と照合する。 |
| 23 FinOps（原価・予算管理） | 0 | — | — | テナント別API原価、並行利用時の予算判定、請求との照合を収集する。 |
| 24 Supply Chain Security（供給網の保護） | 0 | — | — | 依存変更の審査、署名済み成果物の検証、SBOMと配布物の対応を追う。 |
| 25 Privacy（個人情報保護） | 2 | Z・H | [PE-0016](#pe-0016)・[PE-0027](#pe-0027) | エクスポートに入れる本文・添付の範囲、本人確認前の応答から分かる情報を限定する。 |

切り戻しの隣接例には逆変換のないデータ移行と、凍結操作の補償がある。どちらも旧版を再配備した結果までは扱っていない。Healthchecksの補足にあるバックアップ運用の記述も、復元を実証したPEには数えなかった。同様に、流量制限の回数からAPIの金額予算を、CodeQLの指摘から配布物の来歴を推定することはできない。[PE-0024](#pe-0024)・[PE-0029](#pe-0029)・[PE-0033](#pe-0033)・[PE-0037](#pe-0037)。[Healthchecksの運用補足](../records/healthchecks_deep_10.md)

単一OSSから採録した2領域には、PE未採番のZulipレビューが比較材料になる。冪等性では記録のテナント境界と先行要求の完了時点が、キャッシュでは利用者に返すメッセージIDの認可責任が論点になった。[冪等性のレビュー](https://github.com/zulip/zulip/pull/40238#discussion_r4148766822)・[キャッシュと認可のレビュー](https://github.com/zulip/zulip/pull/40895#discussion_r4822025257)

## なぜ同じ問題が繰り返されるか

Zulipのアドバイザリ55件では、主因を一件一分類にすると「認可・アクセス制御」16件、「権限変更後の残存」9件で、合わせて25/55件だった。この分母は公表されたアドバイザリ。下の表は3製品の設計を横断するための分類で、同じ事例が複数の行に現れる。[55件の分類と採録10件](../records/zulip_advisories_55_analysis.md)

| 繰り返す問題 | 構造的な原因 | レビューの判断 | 代表事例 |
| --- | --- | --- | --- |
| 認可が入口ごとにずれる | 招待は加入資格、決済セッションは将来の操作権、検索は文書を渡す権限を扱う。最初にログインした主体だけが共通で、それぞれが異なる対象IDを取り得る。 | 主体・テナント・対象・操作を一組にして確定し、通知、出力、検索にもその結果を渡す。 | [PE-0012](#pe-0012)・[PE-0017](#pe-0017)・[PE-0018](#pe-0018)・[PE-0031](#pe-0031)・[PE-0040](#pe-0040) |
| TUSでアプリと保存基盤の境界が食い違う | 再開や取消は別リクエストになり、ミドルウェアには画面が使わない操作もある。保存済み本体と制御記録まで同じ権限で扱うと、入口の検査では保護し切れない。 | サーバーの有効操作を列挙し、参照元と保存先を個別に認可する。進捗応答から確認資格情報を除く。 | [PE-0001](#pe-0001)・[PE-0008](#pe-0008)・[PE-0011](#pe-0011)・[PE-0015](#pe-0015) |
| 権限を失っても派生データが残る | DBの権限行、公開済みの一覧、購読履歴、編集可能なACLのコピーには、別々の寿命がある。権限を絞るトランザクションが成功しても、古い集合を読む経路がある。 | 変更前からのセッション、生成済み一覧、脱退後の出力、複製元をそれぞれ読んで結果を比較する。 | [PE-0003](#pe-0003)・[PE-0013](#pe-0013)・[PE-0016](#pe-0016)・[PE-0035](#pe-0035)・[PE-0039](#pe-0039) |
| 並行処理で確認と確定が離れる | 空きの確認、メールの申請、OAuth開始はいずれも予約を作らない。確認直後に別の要求が書ける。SQLiteでは書込みロックを取る時点も結果を左右する。 | 一意制約・条件付き更新・単回消費の原子的な操作を選び、敗者の応答と副作用数を決める。 | [PE-0006](#pe-0006)・[PE-0009](#pe-0009)・[PE-0021](#pe-0021)・[PE-0026](#pe-0026)・[PE-0036](#pe-0036) |
| 外部サービスの待ち時間が共有資源を使い切る | DB接続やWebワーカーは有限で、遅い依存先ほど同時占有数が増える。キューや再試行方針を共有すると、正常な機能まで順番を待つ。 | 接続の占有時間、1送信の最大待ち時間、キューの消化時間を測り、依存先の失敗を局所化する。 | [PE-0004](#pe-0004)・[PE-0005](#pe-0005)・[PE-0010](#pe-0010)・[PE-0014](#pe-0014)・[PE-0025](#pe-0025)・[PE-0029](#pe-0029) |
| 複数システムが同じ完了を表せない | DBの確定、ジョブ受付、外部保存、決済通知、画面更新の順序は一意にならない。返金の表示や無制限値も、境界ごとに違う表現を持つ。 | 操作IDで結果を照合する。帳票・APIの表示値は、確定した取引種別や契約から導く。 | [PE-0006](#pe-0006)・[PE-0018](#pe-0018)・[PE-0028](#pe-0028)・[PE-0037](#pe-0037)・[PE-0038](#pe-0038) |
| 入力を別の文脈で信頼し直す | 真偽値、ヘッダ、URL、HTMLは、それぞれ受け取った後で別の解釈器に渡る。通常画面の検証を再利用しても、最終的な送信先・出力文脈・処理量を保証できない。 | 型の確定、出力先での符号化、通信時の宛先ポリシー、解析前の長さ上限を該当箇所に置く。 | [PE-0002](#pe-0002)・[PE-0007](#pe-0007)・[PE-0014](#pe-0014)・[PE-0019](#pe-0019)・[PE-0020](#pe-0020)・[PE-0030](#pe-0030)・[PE-0032](#pe-0032) |

## 横断普遍原則（11項目）

1. **許可に使う値の型と出所を決める。** 認証の非同期結果を解決し、外部IDや真偽値を契約どおりに解釈する。秘密を公開用の状態応答から除く。 根拠は [PE-0001](#pe-0001)・[PE-0002](#pe-0002)・[PE-0011](#pe-0011)・[PE-0036](#pe-0036)。
2. **実際に読む・書く地点で認可する。** 対象の所属は信頼できる関連から取得し、代理者、請求担当者、検索対象まで権限の範囲に含める。 根拠は [PE-0015](#pe-0015)・[PE-0017](#pe-0017)・[PE-0018](#pe-0018)・[PE-0031](#pe-0031)・[PE-0040](#pe-0040)。
3. **移管・脱退・複製まで権限の仕様に入れる。** キー、派生キャッシュ、添付、複製元のACLごとに、誰がいつまで見えるかを状態遷移で決める。 根拠は [PE-0003](#pe-0003)・[PE-0013](#pe-0013)・[PE-0016](#pe-0016)・[PE-0035](#pe-0035)・[PE-0039](#pe-0039)。
4. **制約と原子的な操作で勝者を決める。** 競合を通常の業務結果に変え、別種類のDBエラーは識別できるまま伝える。 根拠は [PE-0006](#pe-0006)・[PE-0009](#pe-0009)・[PE-0021](#pe-0021)・[PE-0026](#pe-0026)。
5. **データ移行を旧データから読み直す。** 既存表現を列挙し、混在期間と空集合の意味、ロック時間、再開点、逆変換可能な範囲を決める。 根拠は [PE-0010](#pe-0010)・[PE-0024](#pe-0024)・[PE-0034](#pe-0034)。
6. **待ち時間と仕事量を別々に制限する。** 外部通信の前にDBを解放し、試行回数・期限・同時数・キューを決め、主機能を継続させる。 根拠は [PE-0004](#pe-0004)・[PE-0005](#pe-0005)・[PE-0010](#pe-0010)・[PE-0020](#pe-0020)・[PE-0025](#pe-0025)・[PE-0033](#pe-0033)。
7. **外部副作用の受付と完了を記録する。** 操作の再送、応答消失、外部成功直後の停止を想定し、送達保証が要る処理には照合・再開できる記録を持つ。 根拠は [PE-0006](#pe-0006)・[PE-0025](#pe-0025)・[PE-0036](#pe-0036)・[PE-0037](#pe-0037)。
8. **保存場所・通信先・表示先に適した検証を置く。** アップロードの制御データを隔離し、実接続先と応答を検査し、利用者の文字列を出力文脈に合わせて処理する。 根拠は [PE-0007](#pe-0007)・[PE-0008](#pe-0008)・[PE-0014](#pe-0014)・[PE-0019](#pe-0019)・[PE-0030](#pe-0030)・[PE-0032](#pe-0032)。
9. **量を数える単位を契約に合わせる。** 保持行数、宛先の流量、契約上限、返金額の符号を定義する。厳密な金額・数量には原子的な確定が要る。 根拠は [PE-0001](#pe-0001)・[PE-0022](#pe-0022)・[PE-0028](#pe-0028)・[PE-0029](#pe-0029)・[PE-0038](#pe-0038)。
10. **利用者に返すものと運用者が観測するものを決める。** 公開応答を揃えて個人情報を保護し、計測の所属、エラー種別、キュー滞留から影響を識別できるようにする。 根拠は [PE-0005](#pe-0005)・[PE-0010](#pe-0010)・[PE-0027](#pe-0027)・[PE-0031](#pe-0031)・[PE-0033](#pe-0033)。
11. **繰り返す指摘を、失敗を検出できるテストとCIへ移す。** 規則は違反例と許容例で試す。業務上の性質は実際の呼出経路を通し、境界値・競合・部分成功で最終結果を検査する。 根拠は [PE-0007](#pe-0007)・[PE-0009](#pe-0009)・[PE-0010](#pe-0010)・[PE-0025](#pe-0025)・[PE-0027](#pe-0027)・[PE-0037](#pe-0037)。

## 40件の出典台帳

Zulip 14件、Healthchecks 14件、Papermark 12件。Gold 10件と各OSSの追加10件ずつをPE番号で一度だけ数えた。一つのPEに二つの一次出典がある場合も1件としている。元の記録にある検証案は製品に適用する際の試験条件であり、上流での実行結果は、各資料が確認した範囲で読む。[Gold 10件](../records/PE-0001_to_PE-0010_wave1_gold.md)・[Zulip 10件](../records/zulip_advisories_55_analysis.md)・[Healthchecks 10件](../records/healthchecks_deep_10.md)・[Papermark 10件](../records/papermark_deep_10.md)

| PE番号 | OSS | 何を学べるか | 一次出典 |
| --- | --- | --- | --- |
| <a id="pe-0001"></a>PE-0001 | Papermark | アップロードの受け付けでセッション解決を待ち、作成時に所属・契約・容量、続行時に対象の所属を調べる。残り件数の事前照会には並行作成時の競合が残ると指摘された。 | [PR #2096](https://github.com/papermark/papermark/pull/2096)・[上限のレビュー](https://github.com/papermark/papermark/pull/2096#discussion_r2870660897) |
| <a id="pe-0002"></a>PE-0002 | Zulip | OIDCのメール確認フラグを型と値で判定する。管理者が設定したIdPでのクレーム省略と、明示的な否定を区別する。 | [GHSA-gfjf-c5f3-846x](https://github.com/zulip/zulip/security/advisories/GHSA-gfjf-c5f3-846x) |
| <a id="pe-0003"></a>PE-0003 | Papermark | 権限グループを変更する処理から関連リンクのISR再検証を呼ぶ。再検証の要求を出したあとも、古い公開一覧の配信期間が問題になる。 | [PR #2127](https://github.com/papermark/papermark/pull/2127) |
| <a id="pe-0004"></a>PE-0004 | Healthchecks | 通知設定・ヘッダ・本文を組み立ててから外向きHTTPの直前でDB接続を解放できるようにした。効果は接続設定にも依存する。 | [a463daa77](https://github.com/healthchecks/healthchecks/commit/a463daa77584fd29e2667f1d3781ca9313616910) |
| <a id="pe-0005"></a>PE-0005 | Healthchecks | S3本文取得の失敗を共有バケットに記録し、障害中の追加読出しを短絡する。本文取得APIは一時不能を503で返す。 | [b5d4f2aa7](https://github.com/healthchecks/healthchecks/commit/b5d4f2aa74a50afefe3807354d07e97978a96eea) |
| <a id="pe-0006"></a>PE-0006 | Healthchecks | 条件付きUPDATEの更新行数で通知の担当を決める。別の処理では状態計算に失敗したチェックの次回判定を1時間遅らせる。送信前のプロセス停止による欠落は残る。 | [通知の取得](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/api/management/commands/sendalerts.py#L105-L122)・[判定失敗の退避](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/api/management/commands/sendalerts.py#L139-L152) |
| <a id="pe-0007"></a>PE-0007 | Healthchecks | テンプレート展開後のHTTPヘッダ値に含まれる改行を空白に変換し、実際に送るヘッダを回帰テストの観測点にした。 | [ff4fba48c](https://github.com/healthchecks/healthchecks/commit/ff4fba48c035d799de9bc843084eddb418bbb37f) |
| <a id="pe-0008"></a>PE-0008 | Zulip | アップロード本体と内部制御ファイルの分離、完了済みファイルの取消認可という二つの事故を扱う。保存と操作の境界を個別に検査する。 | [GHSA-f7qf-999g-f6h9](https://github.com/zulip/zulip/security/advisories/GHSA-f7qf-999g-f6h9)・[GHSA-m6r3-3498-4vwm](https://github.com/zulip/zulip/security/advisories/GHSA-m6r3-3498-4vwm) |
| <a id="pe-0009"></a>PE-0009 | Zulip | サブドメイン作成が競合したとき、書込みを担う関数がDBエラーを業務例外へ変換し、登録画面で再入力を求める。 | [PR #40398](https://github.com/zulip/zulip/pull/40398) |
| <a id="pe-0010"></a>PE-0010 | Zulip | 長時間ジョブのキューを分け、消化時間で警告する。別PRでオンライン索引操作とバッチ移行のトランザクション境界をSemgrepで検査した。 | [PR #39985](https://github.com/zulip/zulip/pull/39985)・[PR #39642](https://github.com/zulip/zulip/pull/39642) |
| <a id="pe-0011"></a>PE-0011 | Zulip | 組織作成用の確認資格情報が取り込み用アップロードの状態情報に現れた。進捗の閲覧と組織の所有権を確定する操作の範囲を分ける。 | [GHSA-2fx7-3vcm-hg62](https://github.com/zulip/zulip/security/advisories/GHSA-2fx7-3vcm-hg62) |
| <a id="pe-0012"></a>PE-0012 | Zulip | 招待から登録するときにも組織が要求するSSOを適用する。参加してよいことと本人確認の成立は個別の条件になる。 | [GHSA-xgvh-hg6v-gwjm](https://github.com/zulip/zulip/security/advisories/GHSA-xgvh-hg6v-gwjm) |
| <a id="pe-0013"></a>PE-0013 | Zulip | Bot移管を管理者に限定して新所有者に旧キーの扱いを通知する。無効化後の再有効化で所有者が変わる経路ではキーを再発行する。 | [GHSA-fphq-r53h-f8qj](https://github.com/zulip/zulip/security/advisories/GHSA-fphq-r53h-f8qj) |
| <a id="pe-0014"></a>PE-0014 | Zulip | 外部リンクの取得を共通の非同期プレビュー処理に移し、投稿の描画経路から従来の外部HTML解析を取り除いた。 | [GHSA-c9j8-628c-f7rm](https://github.com/zulip/zulip/security/advisories/GHSA-c9j8-628c-f7rm) |
| <a id="pe-0015"></a>PE-0015 | Zulip | 製品で使わないアップロード連結拡張を無効化した。既存ファイルを材料とする操作には参照元それぞれの権限が要る。 | [GHSA-6c7c-7xjc-qm48](https://github.com/zulip/zulip/security/advisories/GHSA-6c7c-7xjc-qm48)・[f5f19979d](https://github.com/zulip/zulip/commit/f5f19979da14a14f5dcabad4593237f18f83c307) |
| <a id="pe-0016"></a>PE-0016 | Zulip | 同意付きエクスポートの対象から過去の購読を除いた。本文と添付の出力範囲は、現在有効な購読と履歴公開方針で決まる。 | [GHSA-m9rx-7c4r-chrc](https://github.com/zulip/zulip/security/advisories/GHSA-m9rx-7c4r-chrc) |
| <a id="pe-0017"></a>PE-0017 | Zulip | 代理送信者の指定を明示した権限に限定した。表示上の送信者を扱う処理でも、認可に使う実行主体を保持する。 | [GHSA-42mq-rxcr-wj72](https://github.com/zulip/zulip/security/advisories/GHSA-42mq-rxcr-wj72) |
| <a id="pe-0018"></a>PE-0018 | Zulip | 支払方法を変更する決済セッションの発行時に請求権限を確認する。決済事業者から後で届く通知だけでは、起案者の権限は分からない。 | [GHSA-vhhx-84f7-rc8j](https://github.com/zulip/zulip/security/advisories/GHSA-vhhx-84f7-rc8j) |
| <a id="pe-0019"></a>PE-0019 | Zulip | トピック名をツールチップに渡す表示境界を修正した。利用者の文字列を装飾用HTMLと組み合わせる箇所で出力文脈を明示する。 | [GHSA-4r83-8f94-hrph](https://github.com/zulip/zulip/security/advisories/GHSA-4r83-8f94-hrph) |
| <a id="pe-0020"></a>PE-0020 | Zulip | 投稿と編集にあった本文長の上限をMarkdown描画にも適用した。保存しないプレビューも同じ解析資源を使う。 | [GHSA-m257-w4r5-5rmf](https://github.com/zulip/zulip/security/advisories/GHSA-m257-w4r5-5rmf) |
| <a id="pe-0021"></a>PE-0021 | Healthchecks | SQLiteの書込みを伴うトランザクションをIMMEDIATEで開始し、競合時の待機を設定した。単一ライターという制限は続く。 | [fd0c428e2](https://github.com/healthchecks/healthchecks/commit/fd0c428e29a906245fb3a31bfaf6c877167a5a50) |
| <a id="pe-0022"></a>PE-0022 | Healthchecks | チェックごとに100回のPing受信を節目として古い履歴を整理する。節目の遅延と、整理までに保持上限を一時的に超える件数を評価する。 | [e1f51093f](https://github.com/healthchecks/healthchecks/commit/e1f51093f1cc913fc71d5507038de7787dafafae) |
| <a id="pe-0023"></a>PE-0023 | Healthchecks | 最古のPingを作成時刻で求め、PostgreSQLが対象チェックを先に絞れるプランを選びやすくした。効果はデータ分布にも依存する。 | [b0f8c730f](https://github.com/healthchecks/healthchecks/commit/b0f8c730f5bc297aaf85aa350826f132b26cd90e) |
| <a id="pe-0024"></a>PE-0024 | Healthchecks | 成功を表す既存の空文字を履歴モデルでNULLへ変換し、表示経路で想定値を確認する。逆移行は元の表現を復元しない。 | [39aeaa278](https://github.com/healthchecks/healthchecks/commit/39aeaa27863d0cd656b875962d1e117e630930b9) |
| <a id="pe-0025"></a>PE-0025 | Healthchecks | Webhookの一試行を30秒に変更した。通常配送の一時失敗は最大3試行、手動テストは1試行。送達結果が不明な場合は重複の余地がある。 | [28af3720f](https://github.com/healthchecks/healthchecks/commit/28af3720f4010ddadbb74dc99bbfa1f036cea25b) |
| <a id="pe-0026"></a>PE-0026 | Healthchecks | メール変更の確定直前に使用状況を再照会した。著者も再照会と保存の間に残る競合を記している。 | [438c94efb](https://github.com/healthchecks/healthchecks/commit/438c94efb7287b7d90674e0c0680a53e212b0cc6) |
| <a id="pe-0027"></a>PE-0027 | Healthchecks | 登録・ログインの公開案内、遷移、Cookieの扱いを揃えて登録有無を保護した。メール配送の要否は内部で判断する。 | [359edbd27](https://github.com/healthchecks/healthchecks/commit/359edbd2709e27b60687061a32e19322bc971c1f)・[GHSA-frxj-v529-jv6w](https://github.com/healthchecks/healthchecks/security/advisories/GHSA-frxj-v529-jv6w) |
| <a id="pe-0028"></a>PE-0028 | Healthchecks | 返金を表すcredit行に負号と取引種別を表示し、請求書リンクの表示対象を分けた。修正範囲は履歴の表示。 | [080e44f7b](https://github.com/healthchecks/healthchecks/commit/080e44f7ba2d3c5016060fdd19f4c559d671e2fc) |
| <a id="pe-0029"></a>PE-0029 | Healthchecks | ntfyの宛先URLとトピックを単位に共有トークンバケットで流量を制限する。同時更新の誤差を許す設計。 | [d58a7a6cf](https://github.com/healthchecks/healthchecks/commit/d58a7a6cf7a21c2064335a4a8e23998835bab024) |
| <a id="pe-0030"></a>PE-0030 | Healthchecks | 外向き通信の共通クライアントで許可するプロトコルと接続時のIP方針を検査する。別の通信クライアントにも適用範囲を確かめる。 | [64bb43f74](https://github.com/healthchecks/healthchecks/commit/64bb43f74f91290d36fa0fab19192a20b072a19b) |
| <a id="pe-0031"></a>PE-0031 | Papermark | リンクがDB上で所属するルームを認可、閲覧セッション、通知・計測で共有した。欠けた関連を早期に扱うようレビューで指摘された。 | [PR #2032](https://github.com/papermark/papermark/pull/2032) |
| <a id="pe-0032"></a>PE-0032 | Papermark | アップロード情報を実行時に検証し、外部ファイル取込に宛先と応答形式の検査を加えた。実接続先まで守れるかは別の検証点になる。 | [PR #1829](https://github.com/papermark/papermark/pull/1829) |
| <a id="pe-0033"></a>PE-0033 | Papermark | 認証と課金で回数・時間窓を調整した。制限基盤が例外を返すとログを残して処理を許す。設定値とコメントの差もレビュー対象になった。 | [PR #1900](https://github.com/papermark/papermark/pull/1900) |
| <a id="pe-0034"></a>PE-0034 | Papermark | 旧グループと文書単位の新ACLを併読する。許可行が空の制限付きリンク、新旧併存、単体と一括取得で権限の意味を揃える。 | [PR #1699](https://github.com/papermark/papermark/pull/1699) |
| <a id="pe-0035"></a>PE-0035 | Papermark | 訪問者グループをリンクへ割り当てる際にチームを照合し、更新応答を最新の関連から作る。メールでの入室条件と文書ACLは異なる。 | [PR #2073](https://github.com/papermark/papermark/pull/2073) |
| <a id="pe-0036"></a>PE-0036 | Papermark | Slack OAuth完了時にチーム所属を再確認し、期限付きstateを削除、トークンを暗号化して保存した。状態の取得と削除は別操作。 | [PR #1865](https://github.com/papermark/papermark/pull/1865) |
| <a id="pe-0037"></a>PE-0037 | Papermark | ルーム凍結とリンク更新はDB内で確定する。ジョブ受付、監視トークン発行、S3保存、結果登録の間では部分成功があり得る。 | [PR #2159](https://github.com/papermark/papermark/pull/2159) |
| <a id="pe-0038"></a>PE-0038 | Papermark | 購入完了・契約更新の双方からUnlimitedプランの上限を反映し、APIで無制限値を扱う。制限情報欠損時の既定値にレビュー指摘が残る。 | [PR #2138](https://github.com/papermark/papermark/pull/2138) |
| <a id="pe-0039"></a>PE-0039 | Papermark | リンク、編集可能なグループとACLを一つのトランザクションで複製する。元とコピーの権限は独立するが、固定接尾辞のスラッグは衝突し得る。 | [PR #1886](https://github.com/papermark/papermark/pull/1886) |
| <a id="pe-0040"></a>PE-0040 | Papermark | 会話の認可と文書検索の認可を結び付けた。指定文書と許可文書が同時に存在するときの集合の扱いがレビュー論点になった。 | [PR #1953](https://github.com/papermark/papermark/pull/1953) |

## Wave 2で調べる3候補

| 優先順・OSS | 補う領域 | 最初に集める証拠と採録条件 |
| --- | --- | --- |
| 1　Lago（getlago/lago-api） | Billing／Idempotency／Webhook。Wave 1から欠けているのは、利用量が請求金額に変わる過程。 | 公式仕様には利用イベントの重複排除がある。同一契約・同一利用イベントを二度受理したとき、計量値と確定請求額が一度分になるかを扱うPR・差分・テストを1組採る。キーの範囲と遅延到着時の請求期間も記録する。[リポジトリ](https://github.com/getlago/lago-api)・[イベント取込と重複排除](https://getlago.com/platform/usage-metering/ingestion) |
| 2　LiteLLM（BerriAI/litellm） | FinOps／Observability。回数制限から、金額で測る利用原価・予算判定へ進める。 | キー・チーム別の支出計測と予算の公式仕様を起点に、上限付近の同時要求やモデル切替を扱う変更を読む。受付時の予算と完了後の利用額を同じ単位で突き合わせ、超過の扱いを確認する。[リポジトリ](https://github.com/BerriAI/litellm)・[支出計測](https://docs.litellm.ai/docs/proxy/cost_tracking)・[予算](https://docs.litellm.ai/docs/proxy/budgets) |
| 3　CloudNativePG（cloudnative-pg/cloudnative-pg） | Disaster Recovery／Supply Chain Security。Rollbackにはリリース単位の追加調査が必要。 | ベースバックアップとWALから新クラスタを任意時点に復元する試験を追い、最後に残った取引と復旧時間を記録する。配布側では同一イメージのダイジェスト、署名、SBOMの対応を追う。旧版への切り戻しはアプリの互換性まで示す変更・試験が見つかった時に採録する。[リポジトリ](https://github.com/cloudnative-pg/cloudnative-pg)・[1.27 復元仕様](https://cloudnative-pg.io/docs/1.27/recovery/)・[1.27 署名とSBOM](https://cloudnative-pg.io/docs/1.27/security/) |

## 次のAPI実験

既存の固定パイロットは300件（既知陽性30、上位120、境界100、無作為監査50）。まず無作為監査50件を、モデルのスコアを見ずに「転用可能な本番設計判断と一次出典があるか」で人手判定する。既知陽性30件でのRecallと、ラベルが揃った監査層内のPrecisionを別々に出せる。陽性予測が0件ならPrecisionは算出不能と記録する。[パイロット集計](../../data/pilot/pilot_summary.json)・[ドライラン報告](../../data/pilot/dryrun_eval_report.md)

実APIを評価する段階で、Stage 2・3の入力、閾値、データ版を固定し、同じIDごとの判定・実費・不一致理由を残す。入力情報量も異なる二段構成なので、モデル自体を比べる場合は同一入力でも対にする。既存の集計器は既知陽性Recall・スコア差・費用を扱う。監査層のPrecisionは人手ラベルとの突合で別途算出する。今回の統合でJev／OpenAIに送った評価リクエストは0件。[評価集計器](../../src/eval_pilot_metrics.py)
