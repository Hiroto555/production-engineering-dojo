# Production Engineering Bible v2.0

2026年12月12日　｜　設計・レビュー・公開判定　｜　Wave 1〜3

**12 OSS・130事例。全25領域に、異なるOSSの根拠が少なくとも二つある。** 複数OSSで裏付けられた領域は **19 → 21 → 25**。公式Security Advisoryは、保存資料のGHSA IDで **125 ＋ 524 ＝ 649件**。

たとえば「旧版へ戻せた」という報告をどう検証するか。Argo CDは履歴にあるソースを現在の同期設定で適用する。Ghostでは新しい保存ビューが旧列に収まらず、Discourseでは旧ワーカーが必要とする列が既にない場合がある。CloudNativePGではDBの世代が復元先を制約する。**再同期後も狙った版が動き、その版が直近の確定取引を読めるところまで**を一つの試験にする。[PE-0111](#pe-0111)・[PE-0112](#pe-0112)・[PE-0088](#pe-0088)・[PE-0096](#pe-0096)・[PE-0065](#pe-0065)・[PE-0067](#pe-0067)

[25領域の比較](#coverage) ／ [変更ごとの事例索引](#index) ／ [Advisory 649件](#failures) ／ [横断原則](#principles) ／ [130事例の出典台帳](#ledger) ／ [3層本番開発標準](../standards/PRODUCTION_STANDARDS_3LAYER_v2.0.md) ／ [レビュー演習40問](../drills/review_drill_v2.0_40q.md)

<a id="coverage"></a>

## 25領域のカバレッジ

[v0.2](production_engineering_bible_v0.2.md) と [v1.0](production_engineering_bible_v1.0.md) の領域ごとに、リンク先のPE番号を台帳のOSSへ結び直した。一次根拠は、記録で確認した実装・変更差分・具体的なレビュー・上流試験または限定検証。自製品向けの試験案だけでは加算しない。Wave 3でも同じ基準で主題と直接検証できる副題を採った。

| 版 | OSS | 事例 | 根拠あり | 未収録 | 単一OSS | 複数OSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| v0.2 | 3 | 40 | 21 | 4 | 2 | 19 |
| v1.0 | 7 | 80 | 25 | 0 | 4 | 21 |
| v2.0 | 12 | 130 | 25 | 0 | 0 | 25 |

各版の欄は **事例数 / 異なるOSS数**。領域内で同じPE番号は1回、同じOSSに複数の事例があってもOSS数には1回だけ加える。領域をまたぐ事例があるため、行の合計は延べ件数になる。v0.2の単一OSSは08・15、v1.0の単一OSSは21〜24。領域名から全事例のリンクへ進める。

| 領域 | v0.2 | v1.0 | Wave 3 追加事例 | v2.0 | v2.0の対象OSS |
| --- | ---: | ---: | ---: | ---: | --- |
| [01 Authentication（認証）](#domain-01) | 7 / 3 | 10 / 5 | +3 | **13 / 8** | Zulip・Healthchecks・Papermark・Lago・Postiz・Ghost・Discourse・Argo CD |
| [02 Authorization（認可）](#domain-02) | 15 / 2 | 21 / 5 | +11 | **32 / 10** | Zulip・Papermark・Lago・LiteLLM・Postiz・Ghost・Discourse・Langfuse・Argo CD・Plausible |
| [03 Multi-tenancy（テナント分離）](#domain-03) | 7 / 2 | 14 / 5 | +3 | **17 / 7** | Zulip・Papermark・Lago・LiteLLM・Postiz・Langfuse・Argo CD |
| [04 Input Validation（入力検証）](#domain-04) | 7 / 3 | 10 / 4 | +4 | **14 / 7** | Zulip・Healthchecks・Papermark・Postiz・Discourse・Langfuse・Plausible |
| [05 Database（DB設計）](#domain-05) | 9 / 3 | 15 / 5 | +13 | **28 / 9** | Zulip・Healthchecks・Papermark・Lago・LiteLLM・Ghost・Discourse・Langfuse・Plausible |
| [06 Migration（移行）](#domain-06) | 3 / 3 | 6 / 5 | +5 | **11 / 8** | Zulip・Healthchecks・Papermark・Lago・CloudNativePG・Ghost・Discourse・Langfuse |
| [07 Concurrency（並行処理）](#domain-07) | 7 / 3 | 16 / 6 | +6 | **22 / 8** | Zulip・Healthchecks・Papermark・Lago・LiteLLM・Postiz・Ghost・Plausible |
| [08 Idempotency（冪等性）](#domain-08) | 2 / 1 | 11 / 4 | +5 | **16 / 6** | Healthchecks・Lago・LiteLLM・Postiz・Ghost・Langfuse |
| [09 Rate Limiting（流量制限）](#domain-09) | 2 / 2 | 5 / 4 | +2 | **7 / 6** | Healthchecks・Papermark・LiteLLM・Postiz・Discourse・Plausible |
| [10 Secrets Management（秘密管理）](#domain-10) | 4 / 2 | 9 / 5 | +3 | **12 / 7** | Zulip・Papermark・Lago・LiteLLM・Postiz・Langfuse・Argo CD |
| [11 Error Handling（エラー処理）](#domain-11) | 7 / 3 | 12 / 6 | +7 | **19 / 10** | Zulip・Healthchecks・Papermark・Lago・LiteLLM・Postiz・Ghost・Langfuse・Argo CD・Plausible |
| [12 Retry（再試行）](#domain-12) | 3 / 2 | 11 / 5 | +7 | **18 / 9** | Healthchecks・Papermark・Lago・LiteLLM・Postiz・Ghost・Discourse・Langfuse・Plausible |
| [13 Timeout（タイムアウト）](#domain-13) | 3 / 2 | 4 / 3 | +2 | **6 / 5** | Healthchecks・Papermark・Postiz・Langfuse・Plausible |
| [14 Queue（キュー）](#domain-14) | 4 / 3 | 11 / 6 | +11 | **22 / 10** | Zulip・Healthchecks・Papermark・Lago・LiteLLM・Postiz・Ghost・Discourse・Langfuse・Plausible |
| [15 Caching（キャッシュ）](#domain-15) | 1 / 1 | 2 / 2 | +10 | **12 / 7** | Papermark・LiteLLM・Ghost・Discourse・Langfuse・Argo CD・Plausible |
| [16 Billing（課金）](#domain-16) | 4 / 3 | 16 / 6 | +6 | **22 / 9** | Zulip・Healthchecks・Papermark・Lago・LiteLLM・Postiz・Ghost・Langfuse・Plausible |
| [17 Webhook（Webhook）](#domain-17) | 5 / 2 | 7 / 3 | +2 | **9 / 4** | Healthchecks・Papermark・Lago・Ghost |
| [18 Observability（可観測性）](#domain-18) | 3 / 2 | 5 / 4 | +7 | **12 / 7** | Zulip・Papermark・LiteLLM・Postiz・Ghost・Langfuse・Plausible |
| [19 Testing（テスト）](#domain-19) | 12 / 2 | 16 / 4 | +4 | **20 / 6** | Zulip・Healthchecks・Lago・CloudNativePG・Discourse・Langfuse |
| [20 CI/CD（継続的検査・配備）](#domain-20) | 3 / 2 | 6 / 3 | +7 | **13 / 5** | Zulip・Papermark・CloudNativePG・Argo CD・Plausible |
| [21 Rollback（リリースの切り戻し）](#domain-21) | 0 / 0 | 3 / 1 | +6 | **9 / 4** | CloudNativePG・Ghost・Discourse・Argo CD |
| [22 Disaster Recovery（災害復旧）](#domain-22) | 0 / 0 | 4 / 1 | +3 | **7 / 3** | CloudNativePG・Ghost・Argo CD |
| [23 FinOps（原価・予算管理）](#domain-23) | 0 / 0 | 7 / 1 | +5 | **12 / 3** | LiteLLM・Langfuse・Plausible |
| [24 Supply Chain Security（供給網の保護）](#domain-24) | 0 / 0 | 3 / 1 | +3 | **6 / 2** | CloudNativePG・Argo CD |
| [25 Privacy（個人情報保護）](#domain-25) | 2 / 2 | 2 / 2 | +15 | **17 / 6** | Zulip・Healthchecks・Ghost・Discourse・Langfuse・Plausible |

### 4領域で増えた根拠と、まだ測るべきこと

| 領域 | 別のOSSを読むと判断が変わる点 | 自製品での確認 |
| --- | --- | --- |
| 21 切り戻し | CloudNativePGのDB更新中止に、Ghostの旧形式の容量、Discourseの不可逆移行、Argo CDの履歴と同期制御が加わる。[PE-0065](#pe-0065)・[PE-0088](#pe-0088)・[PE-0095](#pe-0095)・[PE-0096](#pe-0096)・[PE-0111](#pe-0111)・[PE-0112](#pe-0112)・[PE-0113](#pe-0113) | 旧版が読めない最初の書込みと、同期再開で新版へ進む条件を特定する。切り戻し不能な段階の取引は隔離復元または前進修正で回収する。 |
| 22 災害復旧 | CloudNativePGは取引とWAL、Ghostは復元先でのビュー実行権、Argo CDは制御プレーンの再構成とキャッシュ再生成を扱う。[PE-0061](#pe-0061)・[PE-0062](#pe-0062)・[PE-0063](#pe-0063)・[PE-0064](#pe-0064)・[PE-0089](#pe-0089)・[PE-0117](#pe-0117)・[PE-0118](#pe-0118) | 業務用ロールで読書きし、障害前に成功応答した取引の欠落と再開までの時間を測る。Redisの検査間隔や復元済みのHealthy表示をRTOの代用にしない。 |
| 23 原価管理 | LiteLLMの上流予算に、Langfuseの料金内訳・組織別価格・外部メーターが加わる。Plausibleの1件は読取資源の節約を扱う副題。金額・計量に絞っても2 OSSの根拠が残る。[PE-0052](#pe-0052)・[PE-0055](#pe-0055)・[PE-0101](#pe-0101)・[PE-0102](#pe-0102)・[PE-0103](#pe-0103)・[PE-0104](#pe-0104)・[PE-0124](#pe-0124) | モデル供給元の実請求、観測サービスの従量単位、分析DBの読取量に別の照合先を置く。標本率から節約額は断定できない。 |
| 24 供給網 | CloudNativePGのCPU別署名に、Argo CDのソース方針、出力署名、CLIとSBOMの独立した来歴が加わる。[PE-0068](#pe-0068)・[PE-0069](#pe-0069)・[PE-0070](#pe-0070)・[PE-0114](#pe-0114)・[PE-0115](#pe-0115)・[PE-0116](#pe-0116) | 署名を検証した成果物、SBOM作成時に解析した実体、実際に配備する実体のダイジェストを突き合わせる。 |

### 同じ言葉でも完了条件が変わる場面

| 報告 | 追加で聞くこと | 判定に使う証拠 |
| --- | --- | --- |
| キャッシュを失効した | 認可後に読んだか。削除前から進行中の計算が旧版を書き戻せるか。 | 匿名の世代と閲覧者別キーを確認する。Plausibleの同一クライアント内の単一フライトと、Discourseの待機時間の分散は別々に測る。[PE-0003](#pe-0003)・[PE-0082](#pe-0082)・[PE-0091](#pe-0091)・[PE-0092](#pe-0092)・[PE-0124](#pe-0124)・[PE-0125](#pe-0125) |
| 個人データを削除した | 履歴を隠したか、保存行を消したか、再構成できる原本も回収したか。 | 日次ソルトは照合期間を狭める。過去の宛先、監査履歴、S3、要約、ZIPとバックアップは保存先別に期限と残数を照合する。[PE-0083](#pe-0083)・[PE-0093](#pe-0093)・[PE-0094](#pe-0094)・[PE-0105](#pe-0105)・[PE-0106](#pe-0106)・[PE-0107](#pe-0107)・[PE-0121](#pe-0121)・[PE-0123](#pe-0123) |
| 大量のイベントを受け付けた | メモリに載ったか、DBへ送ったか、再起動後に両方の表から読めるか。 | バッチの確定位置、破棄行、失敗した作業の種類、符号付きのセッション合計を突き合わせる。[PE-0085](#pe-0085)・[PE-0108](#pe-0108)・[PE-0109](#pe-0109)・[PE-0126](#pe-0126)・[PE-0127](#pe-0127)・[PE-0128](#pe-0128) |
| 支払を処理した | どの時点で入金を確認し、何を一度だけ記帳したか。 | 配送IDと決済の識別子を分け、同一決済の別通知を照合する。メール送信の成否と入金額を別に追う。[PE-0041](#pe-0041)・[PE-0046](#pe-0046)・[PE-0049](#pe-0049)・[PE-0086](#pe-0086)・[PE-0087](#pe-0087) |

<a id="index"></a>

## 変更ごとの事例索引

各行の左側にレビューで答える問いを置いた。右側には採録した全PEを版ごとに示す。前版までの延べ226件と追加分の延べ150件を合わせ、領域とPEの組は376組。

| 領域と問い | v1.0まで | Wave 3で追加 |
| --- | --- | --- |
| <a id="domain-01"></a>**01 Authentication（認証）**<br>ログイン・招待・再設定の途中で停止された主体をいつ読み直すか。二要素の枠を消費するのはどの時点か。 | [PE-0001](#pe-0001)・[PE-0002](#pe-0002)・[PE-0012](#pe-0012)・[PE-0013](#pe-0013)<br>[PE-0027](#pe-0027)・[PE-0036](#pe-0036)・[PE-0040](#pe-0040)・[PE-0050](#pe-0050)<br>[PE-0073](#pe-0073)・[PE-0077](#pe-0077) | [PE-0090](#pe-0090)・[PE-0097](#pe-0097)・[PE-0120](#pe-0120) |
| <a id="domain-02"></a>**02 Authorization（認可）**<br>ワーカー、MCP、キャッシュ命中、代理・再試行でも、現在の実行者が最終対象にその操作を行えるか。 | [PE-0001](#pe-0001)・[PE-0003](#pe-0003)・[PE-0008](#pe-0008)・[PE-0013](#pe-0013)<br>[PE-0015](#pe-0015)・[PE-0016](#pe-0016)・[PE-0017](#pe-0017)・[PE-0018](#pe-0018)<br>[PE-0031](#pe-0031)・[PE-0034](#pe-0034)・[PE-0035](#pe-0035)・[PE-0036](#pe-0036)<br>[PE-0037](#pe-0037)・[PE-0039](#pe-0039)・[PE-0040](#pe-0040)・[PE-0049](#pe-0049)<br>[PE-0050](#pe-0050)・[PE-0058](#pe-0058)・[PE-0059](#pe-0059)・[PE-0073](#pe-0073)<br>[PE-0077](#pe-0077) | [PE-0082](#pe-0082)・[PE-0090](#pe-0090)・[PE-0091](#pe-0091)・[PE-0092](#pe-0092)<br>[PE-0094](#pe-0094)・[PE-0099](#pe-0099)・[PE-0100](#pe-0100)・[PE-0110](#pe-0110)<br>[PE-0112](#pe-0112)・[PE-0119](#pe-0119)・[PE-0130](#pe-0130) |
| <a id="domain-03"></a>**03 Multi-tenancy（テナント分離）**<br>同名のアプリ、同じ外部IDやモデルが複数の組織にあるとき、検索・価格選択・集計をどこで分離するか。 | [PE-0001](#pe-0001)・[PE-0011](#pe-0011)・[PE-0015](#pe-0015)・[PE-0031](#pe-0031)<br>[PE-0035](#pe-0035)・[PE-0036](#pe-0036)・[PE-0040](#pe-0040)・[PE-0049](#pe-0049)<br>[PE-0050](#pe-0050)・[PE-0057](#pe-0057)・[PE-0058](#pe-0058)・[PE-0059](#pe-0059)<br>[PE-0073](#pe-0073)・[PE-0077](#pe-0077) | [PE-0102](#pe-0102)・[PE-0110](#pe-0110)・[PE-0119](#pe-0119) |
| <a id="domain-04"></a>**04 Input Validation（入力検証）**<br>型と量、検索文法、署名済み値、HTMLの解釈を利用地点で確かめたか。内訳が合計を超えた場合はどう扱うか。 | [PE-0002](#pe-0002)・[PE-0007](#pe-0007)・[PE-0014](#pe-0014)・[PE-0019](#pe-0019)<br>[PE-0020](#pe-0020)・[PE-0030](#pe-0030)・[PE-0032](#pe-0032)・[PE-0078](#pe-0078)<br>[PE-0079](#pe-0079)・[PE-0080](#pe-0080) | [PE-0098](#pe-0098)・[PE-0101](#pe-0101)・[PE-0122](#pe-0122)・[PE-0130](#pe-0130) |
| <a id="domain-05"></a>**05 Database（DB設計）**<br>一意制約・トランザクション・読取順・集計を確認したか。追記型の表で業務上の確定値をどう復元するか。 | [PE-0004](#pe-0004)・[PE-0006](#pe-0006)・[PE-0009](#pe-0009)・[PE-0021](#pe-0021)<br>[PE-0022](#pe-0022)・[PE-0023](#pe-0023)・[PE-0024](#pe-0024)・[PE-0026](#pe-0026)<br>[PE-0039](#pe-0039)・[PE-0041](#pe-0041)・[PE-0042](#pe-0042)・[PE-0043](#pe-0043)<br>[PE-0044](#pe-0044)・[PE-0047](#pe-0047)・[PE-0054](#pe-0054) | [PE-0085](#pe-0085)・[PE-0086](#pe-0086)・[PE-0088](#pe-0088)・[PE-0089](#pe-0089)<br>[PE-0095](#pe-0095)・[PE-0096](#pe-0096)・[PE-0103](#pe-0103)・[PE-0105](#pe-0105)<br>[PE-0123](#pe-0123)・[PE-0124](#pe-0124)・[PE-0126](#pe-0126)・[PE-0127](#pe-0127)<br>[PE-0128](#pe-0128) |
| <a id="domain-06"></a>**06 Migration（移行）**<br>旧ジョブ・退避表・旧設定の読取りはいつまで必要か。分割処理の中断後、どの位置から再開するか。 | [PE-0010](#pe-0010)・[PE-0024](#pe-0024)・[PE-0034](#pe-0034)・[PE-0047](#pe-0047)<br>[PE-0065](#pe-0065)・[PE-0067](#pe-0067) | [PE-0088](#pe-0088)・[PE-0089](#pe-0089)・[PE-0095](#pe-0095)・[PE-0096](#pe-0096)<br>[PE-0109](#pe-0109) |
| <a id="domain-07"></a>**07 Concurrency（並行処理）**<br>残り1枠や同時PVで勝者を決めるのはどの操作か。プロセス内の直列化が効く範囲はどこまでか。 | [PE-0001](#pe-0001)・[PE-0003](#pe-0003)・[PE-0006](#pe-0006)・[PE-0009](#pe-0009)<br>[PE-0021](#pe-0021)・[PE-0026](#pe-0026)・[PE-0036](#pe-0036)・[PE-0041](#pe-0041)<br>[PE-0044](#pe-0044)・[PE-0047](#pe-0047)・[PE-0051](#pe-0051)・[PE-0052](#pe-0052)<br>[PE-0056](#pe-0056)・[PE-0071](#pe-0071)・[PE-0073](#pe-0073)・[PE-0075](#pe-0075) | [PE-0086](#pe-0086)・[PE-0090](#pe-0090)・[PE-0121](#pe-0121)・[PE-0124](#pe-0124)<br>[PE-0127](#pe-0127)・[PE-0129](#pe-0129) |
| <a id="domain-08"></a>**08 Idempotency（冪等性）**<br>再送と同じ業務効果をもつ別通知をどう区別するか。部分成功からの再開で何を一度に収束させるか。 | [PE-0006](#pe-0006)・[PE-0024](#pe-0024)・[PE-0041](#pe-0041)・[PE-0042](#pe-0042)<br>[PE-0044](#pe-0044)・[PE-0046](#pe-0046)・[PE-0047](#pe-0047)・[PE-0048](#pe-0048)<br>[PE-0054](#pe-0054)・[PE-0074](#pe-0074)・[PE-0075](#pe-0075) | [PE-0085](#pe-0085)・[PE-0086](#pe-0086)・[PE-0103](#pe-0103)・[PE-0104](#pe-0104)<br>[PE-0106](#pe-0106) |
| <a id="domain-09"></a>**09 Rate Limiting（流量制限）**<br>主体・宛先・窓のどれを数えるか。先に一つの枠を消費し、後の枠で拒否した場合に残る値は何か。 | [PE-0029](#pe-0029)・[PE-0033](#pe-0033)・[PE-0053](#pe-0053)・[PE-0056](#pe-0056)<br>[PE-0072](#pe-0072) | [PE-0097](#pe-0097)・[PE-0129](#pe-0129) |
| <a id="domain-10"></a>**10 Secrets Management（秘密管理）**<br>設定、トークン、観測原本、復元用の書出しに含む秘密を、誰がどの目的で読めるか。 | [PE-0011](#pe-0011)・[PE-0013](#pe-0013)・[PE-0036](#pe-0036)・[PE-0037](#pe-0037)<br>[PE-0048](#pe-0048)・[PE-0060](#pe-0060)・[PE-0071](#pe-0071)・[PE-0076](#pe-0076)<br>[PE-0077](#pe-0077) | [PE-0107](#pe-0107)・[PE-0117](#pe-0117)・[PE-0120](#pe-0120) |
| <a id="domain-11"></a>**11 Error Handling（エラー処理）**<br>拒否、成否不明、一部完了、清掃だけの失敗を区別できるか。成功済みの何を保護するか。 | [PE-0005](#pe-0005)・[PE-0006](#pe-0006)・[PE-0009](#pe-0009)・[PE-0025](#pe-0025)<br>[PE-0026](#pe-0026)・[PE-0033](#pe-0033)・[PE-0037](#pe-0037)・[PE-0048](#pe-0048)<br>[PE-0057](#pe-0057)・[PE-0071](#pe-0071)・[PE-0072](#pe-0072)・[PE-0074](#pe-0074) | [PE-0084](#pe-0084)・[PE-0087](#pe-0087)・[PE-0107](#pe-0107)・[PE-0108](#pe-0108)<br>[PE-0118](#pe-0118)・[PE-0126](#pe-0126)・[PE-0128](#pe-0128) |
| <a id="domain-12"></a>**12 Retry（再試行）**<br>再送単位と最大試行数を何で決めるか。失敗種別の変化や再実行者の権限変更を扱えるか。 | [PE-0006](#pe-0006)・[PE-0025](#pe-0025)・[PE-0036](#pe-0036)・[PE-0046](#pe-0046)<br>[PE-0048](#pe-0048)・[PE-0055](#pe-0055)・[PE-0057](#pe-0057)・[PE-0059](#pe-0059)<br>[PE-0071](#pe-0071)・[PE-0072](#pe-0072)・[PE-0074](#pe-0074) | [PE-0085](#pe-0085)・[PE-0087](#pe-0087)・[PE-0092](#pe-0092)・[PE-0100](#pe-0100)<br>[PE-0108](#pe-0108)・[PE-0125](#pe-0125)・[PE-0128](#pe-0128) |
| <a id="domain-13"></a>**13 Timeout（タイムアウト）**<br>1試行と処理全体の期限は何か。呼出元が諦めた後に更新が確定する経路をどう照合するか。 | [PE-0005](#pe-0005)・[PE-0025](#pe-0025)・[PE-0036](#pe-0036)・[PE-0074](#pe-0074) | [PE-0107](#pe-0107)・[PE-0127](#pe-0127) |
| <a id="domain-14"></a>**14 Queue（キュー）**<br>投入、取得、結果の永続化のどこで止まったか。滞留、破棄、再開と完了を個別に観測できるか。 | [PE-0006](#pe-0006)・[PE-0010](#pe-0010)・[PE-0014](#pe-0014)・[PE-0037](#pe-0037)<br>[PE-0041](#pe-0041)・[PE-0048](#pe-0048)・[PE-0054](#pe-0054)・[PE-0074](#pe-0074)<br>[PE-0075](#pe-0075)・[PE-0076](#pe-0076)・[PE-0079](#pe-0079) | [PE-0083](#pe-0083)・[PE-0085](#pe-0085)・[PE-0093](#pe-0093)・[PE-0094](#pe-0094)<br>[PE-0100](#pe-0100)・[PE-0106](#pe-0106)・[PE-0108](#pe-0108)・[PE-0109](#pe-0109)<br>[PE-0123](#pe-0123)・[PE-0126](#pe-0126)・[PE-0128](#pe-0128) |
| <a id="domain-15"></a>**15 Caching（キャッシュ）**<br>誰が書き、どの閲覧者が再利用できるか。単一フライトの範囲、失効と再生成の競合、全消失後の復帰を試したか。 | [PE-0003](#pe-0003)・[PE-0056](#pe-0056) | [PE-0081](#pe-0081)・[PE-0082](#pe-0082)・[PE-0091](#pe-0091)・[PE-0092](#pe-0092)<br>[PE-0102](#pe-0102)・[PE-0118](#pe-0118)・[PE-0120](#pe-0120)・[PE-0124](#pe-0124)<br>[PE-0125](#pe-0125)・[PE-0127](#pe-0127) |
| <a id="domain-16"></a>**16 Billing（課金）**<br>受理数・計量単位・利用権・入金額は何を数えた値か。税・前払・部分返金を元伝票まで戻せるか。 | [PE-0001](#pe-0001)・[PE-0018](#pe-0018)・[PE-0028](#pe-0028)・[PE-0038](#pe-0038)<br>[PE-0041](#pe-0041)・[PE-0042](#pe-0042)・[PE-0043](#pe-0043)・[PE-0044](#pe-0044)<br>[PE-0045](#pe-0045)・[PE-0046](#pe-0046)・[PE-0047](#pe-0047)・[PE-0049](#pe-0049)<br>[PE-0051](#pe-0051)・[PE-0053](#pe-0053)・[PE-0055](#pe-0055)・[PE-0073](#pe-0073) | [PE-0086](#pe-0086)・[PE-0087](#pe-0087)・[PE-0101](#pe-0101)・[PE-0103](#pe-0103)<br>[PE-0104](#pe-0104)・[PE-0129](#pe-0129) |
| <a id="domain-17"></a>**17 Webhook（Webhook）**<br>署名元と対象が属する組織は同じか。重複・逆順・遅延時に応答と業務状態を区別できるか。 | [PE-0004](#pe-0004)・[PE-0007](#pe-0007)・[PE-0025](#pe-0025)・[PE-0032](#pe-0032)<br>[PE-0038](#pe-0038)・[PE-0048](#pe-0048)・[PE-0049](#pe-0049) | [PE-0086](#pe-0086)・[PE-0087](#pe-0087) |
| <a id="domain-18"></a>**18 Observability（可観測性）**<br>どの工程で何件遅れ、何件捨てたか。秘密や本文を記録せず、処理の未反映を見つけられるか。 | [PE-0010](#pe-0010)・[PE-0031](#pe-0031)・[PE-0033](#pe-0033)・[PE-0060](#pe-0060)<br>[PE-0076](#pe-0076) | [PE-0087](#pe-0087)・[PE-0104](#pe-0104)・[PE-0105](#pe-0105)・[PE-0107](#pe-0107)<br>[PE-0108](#pe-0108)・[PE-0109](#pe-0109)・[PE-0125](#pe-0125) |
| <a id="domain-19"></a>**19 Testing（テスト）**<br>入力から最終金額・復元取引までの期待値は独立に算出したか。比較処理自身の副作用を分離したか。 | [PE-0005](#pe-0005)・[PE-0007](#pe-0007)・[PE-0009](#pe-0009)・[PE-0010](#pe-0010)<br>[PE-0022](#pe-0022)・[PE-0024](#pe-0024)・[PE-0025](#pe-0025)・[PE-0026](#pe-0026)<br>[PE-0027](#pe-0027)・[PE-0028](#pe-0028)・[PE-0029](#pe-0029)・[PE-0030](#pe-0030)<br>[PE-0043](#pe-0043)・[PE-0045](#pe-0045)・[PE-0062](#pe-0062)・[PE-0063](#pe-0063) | [PE-0098](#pe-0098)・[PE-0101](#pe-0101)・[PE-0103](#pe-0103)・[PE-0109](#pe-0109) |
| <a id="domain-20"></a>**20 CI/CD（継続的検査・配備）**<br>対象コミットの検査から公開物、実際の配備まで同じ証拠を追えるか。必要な検査が欠ければ停止するか。 | [PE-0003](#pe-0003)・[PE-0010](#pe-0010)・[PE-0037](#pe-0037)・[PE-0068](#pe-0068)<br>[PE-0069](#pe-0069)・[PE-0070](#pe-0070) | [PE-0111](#pe-0111)・[PE-0112](#pe-0112)・[PE-0113](#pe-0113)・[PE-0114](#pe-0114)<br>[PE-0115](#pe-0115)・[PE-0116](#pe-0116)・[PE-0130](#pe-0130) |
| <a id="domain-21"></a>**21 Rollback（リリースの切り戻し）**<br>現在の設定で履歴を適用したとき、旧アプリは新しいデータを読めるか。再同期後の版は何か。 | [PE-0065](#pe-0065)・[PE-0066](#pe-0066)・[PE-0067](#pe-0067) | [PE-0088](#pe-0088)・[PE-0095](#pe-0095)・[PE-0096](#pe-0096)・[PE-0111](#pe-0111)<br>[PE-0112](#pe-0112)・[PE-0113](#pe-0113) |
| <a id="domain-22"></a>**22 Disaster Recovery（災害復旧）**<br>復元先で業務ロールが読み書きできるか。時点指定の前後、書き手の数、再計算した状態を照合したか。 | [PE-0061](#pe-0061)・[PE-0062](#pe-0062)・[PE-0063](#pe-0063)・[PE-0064](#pe-0064) | [PE-0089](#pe-0089)・[PE-0117](#pe-0117)・[PE-0118](#pe-0118) |
| <a id="domain-23"></a>**23 FinOps（原価・予算管理）**<br>誰の何の原価か。見積・予約・試行別単価・観測サービスの計量・分析負荷をどう突き合わせるか。 | [PE-0051](#pe-0051)・[PE-0052](#pe-0052)・[PE-0053](#pe-0053)・[PE-0054](#pe-0054)<br>[PE-0055](#pe-0055)・[PE-0058](#pe-0058)・[PE-0060](#pe-0060) | [PE-0101](#pe-0101)・[PE-0102](#pe-0102)・[PE-0103](#pe-0103)・[PE-0104](#pe-0104)<br>[PE-0124](#pe-0124) |
| <a id="domain-24"></a>**24 Supply Chain Security（供給網の保護）**<br>許可したソース、署名者、来歴の対象、部品表の解析対象、配備するCPUの実体はつながるか。 | [PE-0068](#pe-0068)・[PE-0069](#pe-0069)・[PE-0070](#pe-0070) | [PE-0114](#pe-0114)・[PE-0115](#pe-0115)・[PE-0116](#pe-0116) |
| <a id="domain-25"></a>**25 Privacy（個人情報保護）**<br>匿名化・非表示・期限削除・組織廃止で残すものは何か。旧鍵・連携先・派生表・ファイルまで確かめたか。 | [PE-0016](#pe-0016)・[PE-0027](#pe-0027) | [PE-0081](#pe-0081)・[PE-0083](#pe-0083)・[PE-0084](#pe-0084)・[PE-0093](#pe-0093)<br>[PE-0094](#pe-0094)・[PE-0100](#pe-0100)・[PE-0103](#pe-0103)・[PE-0105](#pe-0105)<br>[PE-0106](#pe-0106)・[PE-0107](#pe-0107)・[PE-0109](#pe-0109)・[PE-0110](#pe-0110)<br>[PE-0121](#pe-0121)・[PE-0122](#pe-0122)・[PE-0123](#pe-0123) |

<a id="failures"></a>

## 公式Security Advisoryを「守る境界」で読む

**最多は認証・認可・失効の241件（37.1%）**。CriticalとHighに絞ると、この境界が68件、入力の解釈・実行の隔離が64件で、合わせて132/198件を占める。権限と入力解釈のレビューは、Webの入口からワーカー、配備、出力先まで続ける。件数の多いDiscourseだけで346件を占めるため、製品間の安全性や発生率の比較には使えない。

単位は公式公表の `ghsa_id`。一つの公表に複数の問題があっても、主として保護する境界を一つ選ぶ。PEは教材単位で、複数公表・PRを合わせたり、公表を伴わない試験を採録したりする。公表とPEの数は加算しない。

### 12 OSS × 7境界

v1.0の7 OSSを再集計し、旧版の境界別・製品別の全セルと照合した。表の左端は調査記録、右端は集計元。B1〜B7は下表の境界番号である。

| OSS | B1 権限 | B2 秘密 | B3 接続 | B4 ファイル | B5 解釈 | B6 出力 | B7 共有・負荷 | 計 | 集計元 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [Zulip](../records/zulip_advisories_55_analysis.md) | 35 | 1 | 4 | 6 | 5 | 2 | 2 | 55 | [JSON](../../data/candidates/zulip_advisories.json) |
| [Healthchecks](../records/healthchecks_deep_10.md) | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | [保存DB](../../data/lab.sqlite)・[公式公表](https://github.com/healthchecks/healthchecks/security/advisories/GHSA-frxj-v529-jv6w) |
| [Papermark](../records/papermark_deep_10.md) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | [v1.0の記録](production_engineering_bible_v1.0.md#failures) |
| [Lago](../records/lago_billing_10.md) | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | [JSON](../../data/candidates/wave2_lago_advisories.json) |
| [LiteLLM](../records/litellm_finops_10.md) | 10 | 6 | 3 | 3 | 7 | 0 | 2 | 31 | [JSON](../../data/candidates/wave2_litellm_advisories.json) |
| [CloudNativePG](../records/cloudnativepg_dr_supplychain_10.md) | 2 | 1 | 0 | 0 | 1 | 0 | 0 | 4 | [JSON](../../data/candidates/wave2_cloudnative-pg_advisories.json) |
| [Postiz](../records/postiz_queue_oauth_10.md) | 9 | 5 | 8 | 3 | 6 | 0 | 1 | 32 | [JSON](../../data/candidates/wave2_postiz_advisories.json) |
| **v1.0 計** | **58** | **13** | **15** | **12** | **19** | **3** | **5** | **125** |  |
| [Ghost](../records/ghost_mature_saas_10.md) | 31 | 3 | 12 | 12 | 30 | 3 | 5 | 96 | [JSON](../../data/candidates/wave3_ghost_advisories.json) |
| [Discourse](../records/discourse_security_cache_10.md) | 123 | 2 | 21 | 8 | 77 | 56 | 59 | 346 | [JSON](../../data/candidates/wave3_discourse_advisories.json) |
| [Langfuse](../records/langfuse_finops_observability_10.md) | 3 | 1 | 0 | 0 | 0 | 0 | 0 | 4 | [JSON](../../data/candidates/wave3_langfuse_advisories.json) |
| [Argo CD](../records/argocd_rollback_supplychain_10.md) | 25 | 11 | 1 | 9 | 13 | 2 | 15 | 76 | [JSON](../../data/candidates/wave3_argo-cd_advisories.json) |
| [Plausible](../records/plausible_privacy_clickhouse_10.md) | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 2 | [JSON](../../data/candidates/wave3_plausible_advisories.json) |
| **Wave 3 計** | **183** | **17** | **34** | **29** | **121** | **61** | **79** | **524** |  |
| **異なるGHSA ID** | **241** | **30** | **49** | **41** | **140** | **64** | **84** | **649** |  |

### 境界別の深刻度と、レビューで観測する値

| 守る境界 | Critical | High | Medium | Low | 計 | 観測する値 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| B1 権限・認証・失効 | 14 | 54 | 145 | 28 | 241 | 権限変更後に読めた対象ID、許可外の更新・通知件数 |
| B2 秘密・資格情報・引換証明 | 5 | 6 | 16 | 3 | 30 | 資格情報を含む応答・ログ・書出し件数、引換後の再利用可否 |
| B3 外部接続先・遷移先 | 0 | 10 | 31 | 8 | 49 | 各転送後の実接続先と埋め込み・遷移の許可範囲 |
| B4 ファイル・保存領域 | 7 | 12 | 20 | 2 | 41 | 参照、展開、保存、復元で実際に扱った領域 |
| B5 入力の解釈・実行の隔離 | 12 | 52 | 56 | 20 | 140 | 入力が構文や命令として再解釈される箇所と拒否時の副作用 |
| B6 公開応答・出力項目 | 0 | 4 | 45 | 15 | 64 | 表示可能な本文に同梱された項目、登録情報を推測できる差 |
| B7 共有状態・資源の消費 | 1 | 21 | 51 | 11 | 84 | 別主体との混在、重複消費、最大処理時間・メモリ・待ち行列 |
| **合計** | **39** | **159** | **364** | **87** | **649** |  |

### 分類の根拠と母集団

- **旧版**　Zulip 55件とWave 2の69件に、[Healthchecksの1件](https://github.com/healthchecks/healthchecks/security/advisories/GHSA-frxj-v529-jv6w)を加えた。Healthchecksは単独JSONがなく、SQLiteの `security_advisories.raw_json` と当該IDを照合した。Papermarkはv1.0の公表集計への寄与が0件で、事例は12件ある。
- **Wave 3**　5本の指定JSONを全行使用。Ghost・Discourse・Argo CDは分類台帳のIDと突き合わせ、Langfuseの4件とPlausibleの2件も個別に対応を確認した。保存データ全体の公表日は2021年3月2日〜2026年12月10日（UTC）。2026年12月12日に統合した固定標本で、最新の未修正件数を表さない。
- **判断の基準**　認証、対象認可、権限の残存はB1、秘密値そのものの露出はB2、SSRF・遷移・埋込み先はB3、保存領域の逸脱はB4、XSS・SQL・コマンド等の解釈はB5、応答の余分な属性や推測はB6、共有状態の混在・枯渇はB7とした。深刻度は保存された値を使い、境界は本書の分類とした。
- **判断が分かれる例**　Ghostの非公開統計の権限検査漏れはB1、DiscourseのSMTP秘密の履歴出力はB2、匿名キャッシュの表現混同はB7。Argo CDの公表ではWebhookから決まる送信先をB3、Redisの共有値の問題をB7、公開設定の過剰出力をB6に置いた。Plausibleでは開発画面の公開をB1、カーソル解釈をB5に分けた。各製品の「その他」も1件ずつ振り分けた。

<details>
<summary>649件の分類を再現するPythonコードを開く</summary>

`oss-production-lab` を作業ディレクトリにして実行する。分類文字列は元の配列の並び順で、1文字が1件に対応する。数字はB1〜B7を示す。全IDをこの順序で改行区切りにしたSHA-256を検査するため、同じ行数でのIDの入替えも検出できる。旧版分も含めて保存JSONは10本648件、SQLiteのHealthchecksが1件。順序が変わったデータにはこの対応表をそのまま使わない。

```python
from pathlib import Path
import hashlib, json, sqlite3
from collections import Counter

root = Path("data")
mapping = {
    "zulip_advisories.json": (
        "1133444411111351117111114115511611161111511413111151217"
    ),
    "healthchecks": (
        "6"
    ),
    "papermark": (
        ""
    ),
    "wave2_lago_advisories.json": (
        "11"
    ),
    "wave2_litellm_advisories.json": (
        "2112423734431151251725155551211"
    ),
    "wave2_cloudnative-pg_advisories.json": (
        "1521"
    ),
    "wave2_postiz_advisories.json": (
        "75551125114121224111553433332333"
    ),
    "wave3_ghost_advisories.json": (
        "715151637511711177555433541555544111111611545411211111355411"
        "543543253553336455155511353145541525"
    ),
    "wave3_discourse_advisories.json": (
        "111116611771111755555545341744411611111566166111211164661555"
        "565556155553111615355335355517311151164111121131661161133151"
        "561166315111115111635111556161111656111511111611711116136611"
        "517111175551551575137177555171675115751176777756357737165375"
        "776117151717777557771755561775573353657777666611775671756561"
        "7665116773147775161567667166671775715565615655"
    ),
    "wave3_langfuse_advisories.json": (
        "2111"
    ),
    "wave3_argo-cd_advisories.json": (
        "554572517152541232127717771777171612171115522727111114141745"
        "5151414442521651"
    ),
    "wave3_plausible_advisories.json": (
        "51"
    ),
}
expected = "6796cdc8d85e47bb757078edb1b3b4793a44bedbd49ec5456e7c8171fedbe1aa"
db = sqlite3.connect("file:data/lab.sqlite?mode=ro", uri=True)
seen, per_boundary, matrix = [], Counter(), Counter()
for file, codes in mapping.items():
    if file == "healthchecks":
        sql = "SELECT raw_json FROM security_advisories WHERE repo_id = ?"
        data = [json.loads(row[0]) for row in db.execute(sql, (file,))]
    elif file == "papermark":
        data = []
    else:
        data = json.loads((root / "candidates" / file).read_text())
    assert len(data) == len(codes)
    for rec, code in zip(data, codes):
        assert code in "1234567"
        seen.append(rec["ghsa_id"])
        matrix[code, rec["severity"].lower()] += 1
    per_boundary.update(codes)
    print(file, [codes.count(k) for k in "1234567"], len(data))
db.close()
assert hashlib.sha256("\n".join(seen).encode()).hexdigest() == expected
wave3 = sum(len(v) for k, v in mapping.items() if k.startswith("wave3_"))
assert wave3 == 524 and len(seen) - wave3 == 125
assert len(seen) == len(set(seen)) == 649
assert [per_boundary[k] for k in "1234567"] == [241, 30, 49, 41, 140, 64, 84]
for k in "1234567":
    print(k, [matrix[k, s] for s in ("critical", "high", "medium", "low")])
print("重複なしのGHSA ID", len(set(seen)))
```

</details>

<a id="principles"></a>

## 12 OSSを横断する普遍原則（14項目）

1. **操作の直前に認可する。** 本人確認後に選び直す組織、請求書、文書、代替モデルも対象にする。再試行者と元の実行者が違えば、両者の役割を明示する。[PE-0001](#pe-0001)・[PE-0040](#pe-0040)・[PE-0049](#pe-0049)・[PE-0059](#pe-0059)・[PE-0100](#pe-0100)・[PE-0110](#pe-0110)・[PE-0119](#pe-0119)
2. **権限の寿命を派生データに伝える。** 移管・停止・非公開化の前に使えた鍵や一覧を同じセッションで読み直す。変更前の対象を失う前に失効範囲を確定する。[PE-0003](#pe-0003)・[PE-0013](#pe-0013)・[PE-0081](#pe-0081)・[PE-0090](#pe-0090)・[PE-0091](#pe-0091)・[PE-0125](#pe-0125)
3. **使う場所で解釈を制限する。** 入力の型と処理量に加え、転送後の接続先、保存領域、UI、ページ送りの発行元を確かめる。[PE-0002](#pe-0002)・[PE-0007](#pe-0007)・[PE-0019](#pe-0019)・[PE-0032](#pe-0032)・[PE-0078](#pe-0078)・[PE-0079](#pe-0079)・[PE-0098](#pe-0098)・[PE-0130](#pe-0130)
4. **再送と競合に別の答えを用意する。** 同一操作には安定したIDを与える。異なる二つの操作が最後の枠を争うときはDB制約や原子的な予約で勝者を決める。[PE-0006](#pe-0006)・[PE-0009](#pe-0009)・[PE-0044](#pe-0044)・[PE-0052](#pe-0052)・[PE-0073](#pe-0073)・[PE-0086](#pe-0086)
5. **外部の成否が不明な状態を残す。** DB確定、投入、外部受付、完了、清掃に別の記録を持つ。応答を失ったら元の操作を照合し、失敗した作業だけを再開する。[PE-0037](#pe-0037)・[PE-0041](#pe-0041)・[PE-0048](#pe-0048)・[PE-0074](#pe-0074)・[PE-0087](#pe-0087)・[PE-0128](#pe-0128)
6. **遅い処理の影響を測って区切る。** 接続を返し、期限と試行数を失敗種別ごとに決める。滞留中にも小さな仕事が進むことを測る。[PE-0004](#pe-0004)・[PE-0005](#pe-0005)・[PE-0010](#pe-0010)・[PE-0025](#pe-0025)・[PE-0072](#pe-0072)・[PE-0108](#pe-0108)
7. **同時取得をまとめる範囲を定める。** 同じ計算を共有できる閲覧範囲と世代でキーを作る。期限切れ時の計算回数、待機の上限、旧世代の再書込みを試す。[PE-0003](#pe-0003)・[PE-0082](#pe-0082)・[PE-0092](#pe-0092)・[PE-0124](#pe-0124)
8. **金額を元伝票から再計算する。** 受理数、ユニーク計量、請求枚数、支払済額を分ける。時刻・税・返金・充当を最小通貨単位で突き合わせる。[PE-0028](#pe-0028)・[PE-0042](#pe-0042)・[PE-0043](#pe-0043)・[PE-0045](#pe-0045)・[PE-0046](#pe-0046)・[PE-0047](#pe-0047)・[PE-0086](#pe-0086)
9. **予算予約と実費精算を一続きで追う。** 送信前の共有枠と試行別の費用を要求IDで結ぶ。価格表の版を固定し、親子の内訳や重なるメーターは合算しない。[PE-0051](#pe-0051)・[PE-0052](#pe-0052)・[PE-0053](#pe-0053)・[PE-0055](#pe-0055)・[PE-0101](#pe-0101)・[PE-0102](#pe-0102)・[PE-0104](#pe-0104)
10. **収集前に削除単位を決める。** 使い終えた識別子を減らし、原本、派生物、課金台帳、出力に個別の期限を置く。匿名化の前に別名をたどり、復元後にも再消去できるようにする。[PE-0016](#pe-0016)・[PE-0083](#pe-0083)・[PE-0093](#pe-0093)・[PE-0103](#pe-0103)・[PE-0105](#pe-0105)・[PE-0106](#pe-0106)・[PE-0121](#pe-0121)・[PE-0123](#pe-0123)
11. **観測と取込にも欠損の検査を置く。** 本文や秘密を残さず、受理・永続化・保留・破棄の数を照合する。比較処理が本番の課金、通知、統計を増やさないことを確かめる。[PE-0054](#pe-0054)・[PE-0060](#pe-0060)・[PE-0076](#pe-0076)・[PE-0107](#pe-0107)・[PE-0109](#pe-0109)・[PE-0126](#pe-0126)・[PE-0127](#pe-0127)
12. **移行の各段階で戻し方を決める。** 旧読取、新書込み、移行、旧形式撤去を分ける。履歴適用とデータ復元の順序を決め、自動同期の再開後にも狙った版を確認する。[PE-0024](#pe-0024)・[PE-0034](#pe-0034)・[PE-0065](#pe-0065)・[PE-0088](#pe-0088)・[PE-0095](#pe-0095)・[PE-0096](#pe-0096)・[PE-0111](#pe-0111)・[PE-0112](#pe-0112)
13. **復旧を業務の読書きで判定する。** 隔離した復元先で指定時点前後の取引を照合する。権限、唯一の書き手、制御面の再計算を確認し、損失時間と業務再開時間を測る。[PE-0061](#pe-0061)・[PE-0062](#pe-0062)・[PE-0063](#pe-0063)・[PE-0064](#pe-0064)・[PE-0089](#pe-0089)・[PE-0117](#pe-0117)・[PE-0118](#pe-0118)
14. **配備物と合格した証拠を結び付ける。** 検査対象のコミット、固定した入力、署名者、来歴、SBOM、配備先のダイジェストを追う。別の対象を与える負の対照を必須CIに置く。[PE-0010](#pe-0010)・[PE-0068](#pe-0068)・[PE-0069](#pe-0069)・[PE-0070](#pe-0070)・[PE-0114](#pe-0114)・[PE-0115](#pe-0115)・[PE-0116](#pe-0116)

<a id="ledger"></a>

## 130事例の出典台帳

各行のリンクは上流のPR、コミット、固定したコード・試験または公式公表。番号は一つの判断を追う単位で、同じ行の出典がすべて同じ版や修正を指すとは限らない。上流試験は定義を確認した範囲を含む。限定実測は各調査記録に記載の環境・スタブ・抽出処理に限る。本統合では資料、参照、集計と文書構造を検査した。各製品の本番環境での復旧時間、実請求書、外部配信や全複製先の消去完了は未検証。

[PE-0001〜0010](#pe-0001) ／ [PE-0011〜0020](#pe-0011) ／ [PE-0021〜0030](#pe-0021) ／ [PE-0031〜0040](#pe-0031) ／ [PE-0041〜0050](#pe-0041) ／ [PE-0051〜0060](#pe-0051) ／ [PE-0061〜0070](#pe-0061) ／ [PE-0071〜0080](#pe-0071) ／ [PE-0081〜0090](#pe-0081) ／ [PE-0091〜0100](#pe-0091) ／ [PE-0101〜0110](#pe-0101) ／ [PE-0111〜0120](#pe-0111) ／ [PE-0121〜0130](#pe-0121)

### Wave 1 共通事例　0001〜0010

[調査記録と検証範囲](../records/PE-0001_to_PE-0010_wave1_gold.md) ／ [領域比較へ戻る](#coverage)

| PE番号 | OSS | 要点と検証範囲 | 一次出典 |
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

### Zulip　0011〜0020

[調査記録と検証範囲](../records/zulip_advisories_55_analysis.md) ／ [領域比較へ戻る](#coverage)

| PE番号 | OSS | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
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

### Healthchecks　0021〜0030

[調査記録と検証範囲](../records/healthchecks_deep_10.md) ／ [領域比較へ戻る](#coverage)

| PE番号 | OSS | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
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

### Papermark　0031〜0040

[調査記録と検証範囲](../records/papermark_deep_10.md) ／ [領域比較へ戻る](#coverage)

| PE番号 | OSS | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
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

### Lago　0041〜0050

[調査記録と検証範囲](../records/lago_billing_10.md) ／ [領域比較へ戻る](#coverage)

| PE番号 | OSS | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
| <a id="pe-0041"></a>PE-0041 | Lago | 契約IDのある同一組織・契約・取引を一意索引で識別する。前払ジョブの投入例外では挿入行を削除して同じキーで再送可能にした。プロセス停止をまたぐ配送は別途照合が要る。 | [PR #6319](https://github.com/getlago/lago-api/pull/6319)・[ジョブ投入障害の試験](https://github.com/getlago/lago-api/blob/1c9f290d1dd6323b9d2de010c3f5941f6dc13990/spec/services/events/create_service_spec.rb#L59-L82) |
| <a id="pe-0042"></a>PE-0042 | Lago | 締め後の遅延初着と、前期のスナップショットに含まれる再送を受信履歴で判別する。再送で集計をやり直したシナリオでは、4月の対象明細が18単位・1,800セントになる。 | [PR #7177](https://github.com/getlago/lago-api/pull/7177)・[再送後の請求明細](https://github.com/getlago/lago-api/blob/5a07c2f9ae1b243ab85d337583df68406477ec88/spec/scenarios/fees/recurring_aggregation_snapshots_spec.rb#L283-L304) |
| <a id="pe-0043"></a>PE-0043 | Lago | 同じ発生時刻のA・A・Bを別イベントとして受理し、計量は2人分とする。上流シナリオの明細単位は1・0・1、確定した請求書は3枚、総額は500セント。 | [PR #6612](https://github.com/getlago/lago-api/pull/6612)・[確定請求の検査](https://github.com/getlago/lago-api/blob/f2beb916844ad6608d018ff2af6b2d4dc0d1ff34/spec/scenarios/pay_in_advance_charges_spec.rb#L498-L520) |
| <a id="pe-0044"></a>PE-0044 | Lago | 利用閾値とウォレット失効には別々の冪等キーがある。同じ直前請求を二度控除しないよう契約単位のロックを金額のコミットまで保持する。 | [PR #6798](https://github.com/getlago/lago-api/pull/6798)・[競合の試験](https://github.com/getlago/lago-api/blob/ce7b81bb93c717109a3453fd3be514a661aef86b/spec/services/invoices/progressive_billing/usage_threshold_service_spec.rb#L70-L88) |
| <a id="pe-0045"></a>PE-0045 | Lago | 部分クレジットの税を元請求の記帳額から配分する。206セントの例では52と154、その内税2と4が元の総額と税額に戻る。 | [PR #6479](https://github.com/getlago/lago-api/pull/6479)・[最終クレジットの試験](https://github.com/getlago/lago-api/blob/43f91212c1b07969b179b87f05e8cb88a007c6ef/spec/services/credit_notes/create_service_provider_tax_rounding_spec.rb#L79-L99) |
| <a id="pe-0046"></a>PE-0046 | Lago | 50,000 HUFの返金をStripeスタブに5,000,000のAPI単位で渡し、台帳に50,000を記録する。応答消失後の外部返金の照合には検索範囲の上限がある。 | [PR #7319](https://github.com/getlago/lago-api/pull/7319)・[送金と記帳の試験](https://github.com/getlago/lago-api/blob/364e8426f702b6c4a1b0e001f72f337d03280a43/spec/services/credit_notes/refunds/stripe_service_spec.rb#L515-L546) |
| <a id="pe-0047"></a>PE-0047 | Lago | 確定請求の1セント差を請求単位で補正し、前払いの原資と消込明細を揃える。上流試験では再実行で取引が増えず、個別の失敗はその請求の中で戻る。 | [PR #7558](https://github.com/getlago/lago-api/pull/7558)・[再実行の試験](https://github.com/getlago/lago-api/blob/cfb16af39e8635cb1c1954ea54da268dfadb117e/spec/lib/tasks/migrations/prepaid_credit_rounding_correction_rake_spec.rb#L791-L801) |
| <a id="pe-0048"></a>PE-0048 | Lago | 同じ送信先への再送は配送IDと本文を保持し、送信時刻で署名を作り直す。500から200へ回復する試験で両回の署名を検算する。 | [PR #7075](https://github.com/getlago/lago-api/pull/7075)・[配送と再送の試験](https://github.com/getlago/lago-api/blob/e5bc93e781d41c993eab4cf755bf1942cd9bc103/spec/scenarios/webhooks/standard_webhooks_signature_spec.rb#L50-L82) |
| <a id="pe-0049"></a>PE-0049 | Lago | 署名を検証した組織に請求書・支払依頼を絞る。支払依頼の既存処理は、他経路ですでに入金済みの請求を後着の失敗通知から守る。 | [PR #6957](https://github.com/getlago/lago-api/pull/6957)・[GHSA-f7vj-v927-79g2](https://github.com/getlago/lago-api/security/advisories/GHSA-f7vj-v927-79g2)・[後着通知の試験](https://github.com/getlago/lago-api/blob/70aadeb0f38b66fb673bde321b93f771ec6f5ea3/spec/services/payment_requests/payments/stripe_service_spec.rb#L471-L488) |
| <a id="pe-0050"></a>PE-0050 | Lago | 招待された既存会員の本人確認を所属確定より先に行う。上流試験は既存パスワードが維持され、匿名の照会に招待トークンが出ないことも検査する。 | [PR #6146](https://github.com/getlago/lago-api/pull/6146)・[GHSA-69w9-968j-538p](https://github.com/getlago/lago-api/security/advisories/GHSA-69w9-968j-538p)・[既存会員の受諾試験](https://github.com/getlago/lago-api/blob/5a9d5935b027d1db7171c7c015283d5870451305/spec/graphql/mutations/invites/accept_spec.rb#L73-L107) |

### LiteLLM　0051〜0060

[調査記録と検証範囲](../records/litellm_finops_10.md) ／ [領域比較へ戻る](#coverage)

| PE番号 | OSS | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
| <a id="pe-0051"></a>PE-0051 | LiteLLM | 要求ごとに推論原価を一度確定し、キー・利用者・チームの各集計へ同額を渡す。無料検索枠を複数の完了処理が二度配分しないようにする。 | [PR #48993](https://github.com/BerriAI/litellm/pull/48993)・[並行確定の試験](https://github.com/BerriAI/litellm/blob/a0a8ca97d9462f6e14c591b19ab770919b6564b9/tests/unit/proxy/spend_tracking/test_cost_finalization.py#L89-L108) |
| <a id="pe-0052"></a>PE-0052 | LiteLLM | 経路が実際に採用する出力上限で見積もり、送信前に共有予算を予約して実費との差を精算する。厳格設定、価格の有無、予約ストアの可用性が保証範囲を決める。 | [PR #51752](https://github.com/BerriAI/litellm/pull/51752)・[予約の試験](https://github.com/BerriAI/litellm/blob/748b06dcf3fa2f8c9c5ffac95e6337bcddd8d0c3/tests/unit/proxy/spend_tracking/test_budget_reservation.py#L1464-L1509) |
| <a id="pe-0053"></a>PE-0053 | LiteLLM | 開始時に確定した入力・キャッシュ量を末尾の欠損や仮の0から守り、末尾の出力0は確定値として採用する。保存原価と利用者表示には別々の検査が要る。 | [PR #57279](https://github.com/BerriAI/litellm/pull/57279)・[ストリーム原価の試験](https://github.com/BerriAI/litellm/blob/bc23c46729f34615fce9218dc35833d65716172c/litellm/rust/crates/inference-messages/src/pricing.rs#L1522-L1554) |
| <a id="pe-0054"></a>PE-0054 | LiteLLM | 有効な期間を持つ予算に初回リセット日時を保存する。別の変更では、支出バッチの競合したチームを保留し、他チームの明細を先に反映する。 | [PR #57593](https://github.com/BerriAI/litellm/pull/57593)・[PR #55601](https://github.com/BerriAI/litellm/pull/55601)・[チーム別の配送試験](https://github.com/BerriAI/litellm/blob/cf1ebf8577c0ca640693485c681d34bd73125aa9/tests/integration/database/test_spendlogs_delivery.py#L301-L322) |
| <a id="pe-0055"></a>PE-0055 | LiteLLM | 代替モデルが応答したとき、その試行のデプロイID・基底モデルを価格計算に渡す。試験が確かめたのは価格決定の入力で、実請求との突合は別途必要。 | [PR #57490](https://github.com/BerriAI/litellm/pull/57490)・[価格決定の試験](https://github.com/BerriAI/litellm/blob/8fcfcae91429ba6caf40b6d82fe3bf0c55003b72/tests/unit/rust_bridge/host/routes/test_messages.py#L4305-L4345) |
| <a id="pe-0056"></a>PE-0056 | LiteLLM | Redisで要求数とトークン数を同時判定し、窓をまたぐ遅着分を維持する。単体Redisによる記録では360と720の合計1,080が次の受付に反映された。 | [PR #54401](https://github.com/BerriAI/litellm/pull/54401)・[遅着分の試験](https://github.com/BerriAI/litellm/blob/9513084d92d07223c3f31e867fdfbe4700a70c18/litellm/rust/crates/redis-store/tests/rate_limits.rs#L635-L687) |
| <a id="pe-0057"></a>PE-0057 | LiteLLM | 利用者固有の資格情報の失敗と、共有デプロイの障害を分けてクールダウンする。上流試験は、別利用者への伝播と共有障害時の休止を対にしている。 | [PR #53431](https://github.com/BerriAI/litellm/pull/53431)・[共有障害の対照試験](https://github.com/BerriAI/litellm/blob/23ca45756a8185dccf198bd954e57c57115a410a/tests/integration/routing/test_caller_credential_failure_cooldown.py#L478-L507) |
| <a id="pe-0058"></a>PE-0058 | LiteLLM | タグ別の支出集計に、閲覧者・チームが参照できる明細の条件を適用する。同じタグ名を使う別組織の金額が混ざらないようにする。 | [PR #46194](https://github.com/BerriAI/litellm/pull/46194)・[GHSA-fjxr-j47c-4x2x](https://github.com/BerriAI/litellm/security/advisories/GHSA-fjxr-j47c-4x2x)・[集計対象の絞り込み](https://github.com/BerriAI/litellm/blob/84e8204d7faad99726b17c32ec9df4f877239eb2/litellm/proxy/spend_tracking/spend_management_endpoints.py#L4404-L4439) |
| <a id="pe-0059"></a>PE-0059 | LiteLLM | 保存設定から選んだ代替モデルにも呼出者の利用範囲を適用する。権限照会に失敗した候補は送信対象から外す。 | [PR #46127](https://github.com/BerriAI/litellm/pull/46127)・[GHSA-wpm4-hgr2-xjwr](https://github.com/BerriAI/litellm/security/advisories/GHSA-wpm4-hgr2-xjwr)・[照会失敗時の試験](https://github.com/BerriAI/litellm/blob/0976c0889a66bbdd51c77edc1876315c8e754493/tests/unit/proxy/auth/test_fallback_model_access.py#L58-L67) |
| <a id="pe-0060"></a>PE-0060 | LiteLLM | 支出明細用に要求のコピーを作り、入口と永続化直前で転送用の認証ヘッダーを除く。すでに保存された明細と資格情報には事後処置が要る。 | [PR #27143](https://github.com/BerriAI/litellm/pull/27143)・[GHSA-xpf6-jpp2-mm7r](https://github.com/BerriAI/litellm/security/advisories/GHSA-xpf6-jpp2-mm7r)・[保存前の処理](https://github.com/BerriAI/litellm/blob/5923c3209b2ef78235bb7b3977199e01b4607c01/litellm/proxy/spend_tracking/spend_tracking_utils.py#L794-L806) |

### CloudNativePG　0061〜0070

[調査記録と検証範囲](../records/cloudnativepg_dr_supplychain_10.md) ／ [領域比較へ戻る](#coverage)

| PE番号 | OSS | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
| <a id="pe-0061"></a>PE-0061 | CloudNativePG | 復元開始時にまだタイムラインが決まっていない状態を扱い、昇格後の履歴も再生する。上流E2Eは切替前後に書いた別々の表を新クラスタで照合する。 | [PR #10818](https://github.com/cloudnative-pg/cloudnative-pg/pull/10818)・[復元結果の試験](https://github.com/cloudnative-pg/cloudnative-pg/blob/d149135431e40a814c68cd446392c6b8caf7d901/tests/e2e/backup_restore_objectstore_test.go#L310-L356) |
| <a id="pe-0062"></a>PE-0062 | CloudNativePG | 時刻形式を変えた二つの時点復元で、目標時刻後の行が含まれないかを行数で調べる。業務上の復元判定には対象前後の取引IDも使える。 | [PR #8981](https://github.com/cloudnative-pg/cloudnative-pg/pull/8981)・[時点復元の試験](https://github.com/cloudnative-pg/cloudnative-pg/blob/40d26b00c4481335d242e87b3d8a0a8717d77956/tests/e2e/volume_snapshot_test.go#L313-L365) |
| <a id="pe-0063"></a>PE-0063 | CloudNativePG | 旧プライマリを隔離する試験で成功応答済みの行を最終DBと照合する。書き手の交代が発生した場合には新旧のACK時刻も比較する。 | [PR #12136](https://github.com/cloudnative-pg/cloudnative-pg/pull/12136)・[成功応答との照合](https://github.com/cloudnative-pg/cloudnative-pg/blob/0e14dbbdb6edd8a6d5a7db54a9b9636486b970c0/tests/e2e/primary_fencing_test.go#L380-L432) |
| <a id="pe-0064"></a>PE-0064 | CloudNativePG | 計画切替では候補が旧プライマリの確定した最終WAL位置に届くまで待つ。上流E2Eは取消後のデータと、損失を許容した切替で欠けるデータを確認する。 | [PR #11932](https://github.com/cloudnative-pg/cloudnative-pg/pull/11932)・[計画切替の試験](https://github.com/cloudnative-pg/cloudnative-pg/blob/b379692e218f1527b4fced8231533e01fe580d26/tests/e2e/promotion_held_back_test.go#L199-L249) |
| <a id="pe-0065"></a>PE-0065 | CloudNativePG | 失敗したDBメジャー更新を中止できる段階で旧イメージへ戻し、更新Job・状態を整理する。リンク方式で新版起動後は独立バックアップからの回復を計画する。 | [PR #10104](https://github.com/cloudnative-pg/cloudnative-pg/pull/10104)・[旧版復帰の試験](https://github.com/cloudnative-pg/cloudnative-pg/blob/5b7b799c6c4ceed6058bb24a069053066821b048/tests/e2e/cluster_major_upgrade_test.go#L610-L623) |
| <a id="pe-0066"></a>PE-0066 | CloudNativePG | 旧新版で設定ハッシュの求め方が変わる更新では、版ごとの一致を確認してローリング更新を進める。同一版内で設定が伝播中なら待つ。 | [PR #10342](https://github.com/cloudnative-pg/cloudnative-pg/pull/10342)・[混在時の試験](https://github.com/cloudnative-pg/cloudnative-pg/blob/324709cabaa73a4961f5a59116ef9d676148056a/internal/controller/cluster_upgrade_test.go#L851-L886) |
| <a id="pe-0067"></a>PE-0067 | CloudNativePG | メジャー版を特定できるとき、レプリカ増設用の自動選択から旧版・版情報不明のバックアップを外す。クラスタ側の版情報が欠ける場合は旧動作が残る。 | [PR #8475](https://github.com/cloudnative-pg/cloudnative-pg/pull/8475)・[版照合の試験](https://github.com/cloudnative-pg/cloudnative-pg/blob/62c6bd028ac7aadcca922bb9eba401786a7afde9/pkg/reconciler/persistentvolumeclaim/storagesource_test.go#L373-L445) |
| <a id="pe-0068"></a>PE-0068 | CloudNativePG | ビルド段・実行段のベースイメージをダイジェストで固定し、Bakeからの上書きも揃える。固定した入力を更新する経路とツール固有の例外も確認する。 | [PR #11998](https://github.com/cloudnative-pg/cloudnative-pg/pull/11998)・[ビルド入力](https://github.com/cloudnative-pg/cloudnative-pg/blob/c423040544b80f62642359d6cc61143576df57ee/docker-bake.hcl#L90-L96) |
| <a id="pe-0069"></a>PE-0069 | CloudNativePG | OCI索引に加えてCPU別イメージにも署名する。記録ではv1.31.0-rc2の索引・amd64・arm64を個別に検証し、署名者の期待タグを変えた照合は失敗した。 | [PR #11971](https://github.com/cloudnative-pg/cloudnative-pg/pull/11971)・[対象リリースの署名工程](https://github.com/cloudnative-pg/cloudnative-pg/blob/b48093a3ebf62735663be9cbc9cde083d51641fe/.github/workflows/release-publish.yml#L265-L272) |
| <a id="pe-0070"></a>PE-0070 | CloudNativePG | v1.30.0の配布物について、CPU別SBOMの対象とマニフェスト、CLIとそのSBOMのハッシュと署名済み来歴を照合した。実行環境の対策状況は個別に確認する。 | [PR #10048](https://github.com/cloudnative-pg/cloudnative-pg/pull/10048)・[検証対象の公開リリース](https://github.com/cloudnative-pg/cloudnative-pg/releases/tag/v1.30.0) |

### Postiz　0071〜0080

[調査記録と検証範囲](../records/postiz_queue_oauth_10.md) ／ [領域比較へ戻る](#coverage)

| PE番号 | OSS | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
| <a id="pe-0071"></a>PE-0071 | Postiz | OAuth更新の失敗後に同じ組織・連携の行を読み直し、別処理が更新済みの有効な資格情報を採用する。確認期間を越えた書き込みまで救済する保証はない。 | [PR #2380](https://github.com/gitroomhq/postiz-app/pull/2380)・[更新時の照合](https://github.com/gitroomhq/postiz-app/blob/5a131eb01d91eeeb53c76ba6f76a068e89f8ee18/libraries/nestjs-libraries/src/integrations/refresh.integration.service.ts#L78-L157) |
| <a id="pe-0072"></a>PE-0072 | Postiz | 一時的な429・5xxでは同じバイト範囲の入力だけを開き直す。固定版のスタブ検査では初回込み最大4試行、403と通信例外は各1試行で終了した。 | [PR #2379](https://github.com/gitroomhq/postiz-app/pull/2379)・[チャンクの再送](https://github.com/gitroomhq/postiz-app/blob/d449f7c8b82f52a42f181419622c2d42e4cb5c8f/libraries/nestjs-libraries/src/integrations/social/tiktok.provider.ts#L806-L866) |
| <a id="pe-0073"></a>PE-0073 | Postiz | OAuth完了時に新規チャンネルの枠を再照会し、同じ組織の既存チャンネルは再接続できる。枠を調べてから保存するまでの並行競合は残る。 | [PR #2517](https://github.com/gitroomhq/postiz-app/pull/2517)・[保存直前の判定](https://github.com/gitroomhq/postiz-app/blob/2e628a9227ff42eb55306aded7281c83f65cd28e/apps/backend/src/api/routes/no.auth.integrations.controller.ts#L281-L311) |
| <a id="pe-0074"></a>PE-0074 | Postiz | 公開・確定のActivityとSNSの状態照会を分ける。公開時のタイムアウトは成否不明として記録する。外側の再試行を含む全経路の単回性は未確証。 | [PR #1813](https://github.com/gitroomhq/postiz-app/pull/1813)・[公開後の状態確認](https://github.com/gitroomhq/postiz-app/blob/e7ad24a77e2c5df1cc5ebe4066b92e4687a47a66/apps/orchestrator/src/workflows/post-workflows/post.workflow.v1.0.6.ts#L274-L352) |
| <a id="pe-0075"></a>PE-0075 | Postiz | 滞留の候補を列挙した後、未削除・予約中であることをDBで再読し、同一投稿の実行中ワークフローに合流する。再読と起動の間に競合の余地がある。 | [PR #2392](https://github.com/gitroomhq/postiz-app/pull/2392)・[再起動前の照合](https://github.com/gitroomhq/postiz-app/blob/a08559620f9a46e45c91900ad8a0662ba49eba16/apps/orchestrator/src/activities/post.activity.ts#L116-L152) |
| <a id="pe-0076"></a>PE-0076 | Postiz | 長時間Activityごとに待機中の工程をハートビートへ載せ、診断URLからクエリを外す。記録できるかどうかは、送信間隔と処理時間に依存する。 | [PR #1965](https://github.com/gitroomhq/postiz-app/pull/1965)・[待機段階の記録](https://github.com/gitroomhq/postiz-app/blob/027d4f75f282b68847ca8536493217a12dc45604/libraries/nestjs-libraries/src/temporal/temporal.heartbeat.ts#L18-L79) |
| <a id="pe-0077"></a>PE-0077 | Postiz | 連携設定の保存とセッション認証の用途を分け、署名確認後にDBで利用者の有効状態・現在の権限を読み直す。 | [GHSA-fw23-6gv6-pr5p（Critical）](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-fw23-6gv6-pr5p)・[権限の再取得](https://github.com/gitroomhq/postiz-app/blob/a5affe62c74e39c1e7ac960d50d8418b807d532c/apps/backend/src/services/auth/auth.middleware.ts#L40-L61) |
| <a id="pe-0078"></a>PE-0078 | Postiz | メディア取得では初回と各転送先の許可を確認する。実接続時の名前解決を固定する対策については別のAdvisoryで扱っている。 | [GHSA-34w8-5j2v-h6ww（High）](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-34w8-5j2v-h6ww)・[転送先の検査](https://github.com/gitroomhq/postiz-app/blob/30e8b777098157362769226d1b46d83ad616cb06/apps/backend/src/api/routes/public.controller.ts#L180-L217) |
| <a id="pe-0079"></a>PE-0079 | Postiz | 予約済みの投稿も含め、添付の選別時とワーカーの読取直前に保存領域を検査する。読取側で範囲を確定できない場合はI/Oを止める。 | [GHSA-q6r4-5ph8-gr45（Critical）](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-q6r4-5ph8-gr45)・[ワーカーの読取境界](https://github.com/gitroomhq/postiz-app/blob/12db9bd2f428b628a62809669c3d76297e07750a/libraries/nestjs-libraries/src/integrations/social.abstract.ts#L345-L366) |
| <a id="pe-0080"></a>PE-0080 | Postiz | 公開プレビューで保持する属性を許可表で定め、後段UIまで含めて解釈の範囲を絞る。通常のリンクやメンションに必要な属性は明示して残す。 | [GHSA-5p8c-ff57-jhw8（High）](https://github.com/gitroomhq/postiz-app/security/advisories/GHSA-5p8c-ff57-jhw8)・[公開表示の許可表](https://github.com/gitroomhq/postiz-app/blob/11c325045ae55cbb0573c106bd6def217cd633a3/libraries/helpers/src/utils/sanitize.post.content.ts#L19-L59) |

### Ghost　0081〜0090

[調査記録と検証範囲](../records/ghost_mature_saas_10.md) ／ [領域比較へ戻る](#coverage)

| PE番号 | OSS | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
| <a id="pe-0081"></a>PE-0081 | Ghost | 削除前に全件が下書きと分かったときだけ全体失効を省く。プレビューの共有禁止は別の修正で、実際のCDNから消えた時刻はヘッダーだけでは分からない。 | [PR #22523](https://github.com/TryGhost/Ghost/pull/22523)・[posts.js L269](https://github.com/TryGhost/Ghost/blob/40261a8a7c9d6fae34bab07ffa560ac98fa5f897/ghost/core/core/server/api/endpoints/posts.js#L269-L330)<br>[frontend-caching.js L46](https://github.com/TryGhost/Ghost/blob/84c4f3f099455f6f151ebfa2708ae69cfc9e0345/ghost/core/core/frontend/web/middleware/frontend-caching.js#L46-L78)・[GHSA-62q6-4hv4-vjrw](https://github.com/TryGhost/Ghost/security/advisories/GHSA-62q6-4hv4-vjrw) |
| <a id="pe-0082"></a>PE-0082 | Ghost | 統計取得では入力検査・変換・会員閲覧権限の確認を経てキャッシュを読む。応答が変わらないことを確かめたAPIバージョンだけをVaryから外す。 | [PR #32707](https://github.com/TryGhost/Ghost/pull/32707)・[認可と取得の順序](https://github.com/TryGhost/Ghost/blob/7486a472def08e84f11d15988ab0e546667070b1/packages/api-framework/src/pipeline.ts#L353-L370)<br>[stats.js L97](https://github.com/TryGhost/Ghost/blob/7c14206d03e4ed3922377258795caf6041b08cc0/ghost/core/server/api/endpoints/stats.js#L97-L108)・[応答のVary](https://github.com/TryGhost/Ghost/blob/8ff9259c1a6231f94f4c2b513e53fb99d1d447fa/ghost/core/server/web/api/middleware/api-version-compatibility/index.ts#L4-L14) |
| <a id="pe-0083"></a>PE-0083 | Ghost | 削除後も受信記録に残る宛先を照合する。30日は照合範囲。購読解除後の自動配信で後続処理を止めても、過去のアドレスの消去日は分からない。 | [service.js L100](https://github.com/TryGhost/Ghost/blob/4a43a30903f0ea36db034f12a24d0cd6a2866df9/ghost/core/core/server/services/members/service.js#L100-L123)・[verification-trigger.js L186](https://github.com/TryGhost/Ghost/blob/4a43a30903f0ea36db034f12a24d0cd6a2866df9/ghost/core/core/server/services/verification-trigger.js#L186-L228)<br>[poll.ts L145](https://github.com/TryGhost/Ghost/blob/81cb22e49ee60f511f1098dea0ed0e4205f9b90e/ghost/core/core/server/services/automations/poll.ts#L145-L183)・[不在・解除後に送信せず後続も積まないテスト L246](https://github.com/TryGhost/Ghost/blob/81cb22e49ee60f511f1098dea0ed0e4205f9b90e/ghost/core/test/unit/server/services/automations/poll.test.ts#L246-L280) |
| <a id="pe-0084"></a>PE-0084 | Ghost | 会員CSVを作る読取元から出力先まで例外を伝え、途中終了を検出する。受信済みの部分ファイルは回収できず、完了判定が別途必要になる。 | [PR #29607](https://github.com/TryGhost/Ghost/pull/29607)・[ストリームの例外処理](https://github.com/TryGhost/Ghost/blob/1a065a5cf8a3981ff4a840928fb1a8a469660372/ghost/core/core/server/services/members/import-export/export/exporter.ts#L150-L178)<br>[購読・顧客ID L262](https://github.com/TryGhost/Ghost/blob/1a065a5cf8a3981ff4a840928fb1a8a469660372/ghost/core/test/e2e-api/admin/members-exporter.test.js#L262-L326) |
| <a id="pe-0085"></a>PE-0085 | Ghost | 配信と区分ごとの保存済み件数・最小会員IDから降順でバッチ作成を再開する。欠けた区間や対象変更があると、最小IDだけでは未処理者を特定できない。 | [PR #30230](https://github.com/TryGhost/Ghost/pull/30230)・[宛先とバッチの結合 L573](https://github.com/TryGhost/Ghost/blob/e24e6c0b92c9a572a013bf9df973c5ad03a7926a/ghost/core/core/server/services/email-service/batch-sending-service.js#L573-L591)<br>[ID降順で境界未満 L455](https://github.com/TryGhost/Ghost/blob/e24e6c0b92c9a572a013bf9df973c5ad03a7926a/ghost/core/core/server/services/email-service/batch-sending-service.js#L455-L485)・[batch-sending-service.test.js L821](https://github.com/TryGhost/Ghost/blob/e24e6c0b92c9a572a013bf9df973c5ad03a7926a/ghost/core/test/unit/server/services/email-service/batch-sending-service.test.js#L821-L897) |
| <a id="pe-0086"></a>PE-0086 | Ghost | Checkout完了時に未入金なら待ち、入金成功と同じ判定を通す。寄付のセッションIDを一意にして同時実行を裁定する。通知メールの到達は別に照合する。 | [webhook-event.ts L450](https://github.com/TryGhost/Ghost/blob/960bb060f8017aae053ee499c1b666ffb16e5975/ghost/core/server/services/stripe/webhook/webhook-event.ts#L450-L496)・[donation-checkout.ts L36](https://github.com/TryGhost/Ghost/blob/960bb060f8017aae053ee499c1b666ffb16e5975/ghost/core/server/services/stripe/services/webhook/donation-checkout.ts#L36-L98)<br>[セッションIDの一意制約](https://github.com/TryGhost/Ghost/blob/960bb060f8017aae053ee499c1b666ffb16e5975/ghost/core/server/data/migrations/versions/6.82/2026-12-07-07-50-04-add-stripe-checkout-session-id-to-donation-payment-events.ts#L1-L8)・[WebhookのE2E L1791](https://github.com/TryGhost/Ghost/blob/960bb060f8017aae053ee499c1b666ffb16e5975/ghost/test/e2e-api/members/stripe-webhook-outcomes.test.ts#L1791-L1902) |
| <a id="pe-0087"></a>PE-0087 | Ghost | 会員作成に先着し得る請求は再送を求め、更新請求の会員不在は拒否理由を残して200を返す。応答コードと業務反映を別々に数える。 | [PR #33422](https://github.com/TryGhost/Ghost/pull/33422)・[invoice.ts L25](https://github.com/TryGhost/Ghost/blob/0920a5a2390b683a5f48974bc84cf02f7b16bb30/ghost/core/server/services/stripe/services/webhook/invoice.ts#L25-L64)<br>[応答処理 L185](https://github.com/TryGhost/Ghost/blob/0920a5a2390b683a5f48974bc84cf02f7b16bb30/ghost/core/server/services/stripe/webhook-controller.ts#L185-L202)・[回帰試験 L2308](https://github.com/TryGhost/Ghost/blob/0920a5a2390b683a5f48974bc84cf02f7b16bb30/ghost/test/e2e-api/members/stripe-webhook-outcomes.test.ts#L2308-L2335) |
| <a id="pe-0088"></a>PE-0088 | Ghost | 保存ビューを新表から旧設定に戻すとき、JSONが65,535バイトを超えれば停止する。格納できても新IDや変更履歴の粒度は戻らず、書込み後の再読照合も残る。 | [PR #33240](https://github.com/TryGhost/Ghost/pull/33240)・[逆変換と削除順](https://github.com/TryGhost/Ghost/blob/c43929815882cc87dfdbeda09f0e523af422c4eb/ghost/core/server/data/migrations/versions/6.79/2026-11-23-18-10-40-move-saved-member-views-to-segments.ts#L178-L274)<br>[65,535バイトの上限 L31](https://github.com/TryGhost/Ghost/blob/c43929815882cc87dfdbeda09f0e523af422c4eb/ghost/core/server/data/migrations/versions/6.79/2026-11-23-18-10-40-move-saved-member-views-to-segments.ts#L31-L35)・[統合テスト L60](https://github.com/TryGhost/Ghost/blob/c43929815882cc87dfdbeda09f0e523af422c4eb/ghost/test/integration/migrations/move-saved-member-views.test.ts#L60-L208) |
| <a id="pe-0089"></a>PE-0089 | Ghost | 別環境に存在しない定義者に依存した契約ビューをSQL SECURITY INVOKERへ移す。復元先のアプリ用ロールで参照先を読めることが条件になる。 | [PR #28989](https://github.com/TryGhost/Ghost/pull/28989)・[commands.js L543](https://github.com/TryGhost/Ghost/blob/4b8d8cf648397a087f60875250fea08a54b02cf9/ghost/core/core/server/data/schema/commands.js#L543-L552)<br>[実行権の移行](https://github.com/TryGhost/Ghost/blob/4b8d8cf648397a087f60875250fea08a54b02cf9/ghost/core/core/server/data/migrations/versions/6.50/2026-06-30-09-00-00-set-members-resolved-subscription-view-security-invoker.js#L6-L25)・[MySQL限定の統合テスト L26](https://github.com/TryGhost/Ghost/blob/4b8d8cf648397a087f60875250fea08a54b02cf9/ghost/core/test/integration/migrations/view-security.test.js#L26-L69) |
| <a id="pe-0090"></a>PE-0090 | Ghost | 停止スタッフのパスワード再設定を発行時と使用時に判定する。使用時に状態をロックして再読し、発行後の停止も扱う。以前に復帰したアカウントは別途点検する。 | [GHSA-q734-xjgc-vpj9](https://github.com/TryGhost/Ghost/security/advisories/GHSA-q734-xjgc-vpj9)・[user.js L220](https://github.com/TryGhost/Ghost/blob/de06ef5dc73f0c1559406e99b142e94c5924762c/ghost/core/core/server/models/user.js#L220-L224)<br>[passwordreset.js L46](https://github.com/TryGhost/Ghost/blob/de06ef5dc73f0c1559406e99b142e94c5924762c/ghost/core/core/server/services/auth/passwordreset.js#L46-L59)・[停止後の発行拒否 L38](https://github.com/TryGhost/Ghost/blob/de06ef5dc73f0c1559406e99b142e94c5924762c/ghost/core/test/e2e-api/admin/authentication.test.js#L38-L68) |

### Discourse　0091〜0100

[調査記録と検証範囲](../records/discourse_security_cache_10.md) ／ [領域比較へ戻る](#coverage)

| PE番号 | OSS | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
| <a id="pe-0091"></a>PE-0091 | Discourse | 変更前の公開状態を保持し、非公開化でも匿名向け情報の世代を更新する。別の検索結果キャッシュでは、同じ引数でも閲覧者により変わる私信の抜粋を分ける。 | [PR #43954](https://github.com/discourse/discourse/pull/43954)・[sidebar_section_updater.rb L15](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/services/sidebar_section_updater.rb#L15-L30)<br>[site.rb L272](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/models/site.rb#L272-L315)・[query_result_cache.rb L5](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-data-explorer/lib/discourse_data_explorer/query_result_cache.rb#L5-L18) |
| <a id="pe-0092"></a>PE-0092 | Discourse | 埋め込みの待機画面と2秒の状態照会を分け、照会間隔にばらつきを入れる。不可視ならIDを返さない。保存を確認する試験から並列時のDB照会数は推定できない。 | [PR #44101](https://github.com/discourse/discourse/pull/44101)・[embed_controller.rb L124](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/controllers/embed_controller.rb#L124-L152)<br>[embed-application.js L28](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/frontend/discourse/scripts/js/embed-application.js#L28-L58)・[embed_controller_spec.rb L913](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/requests/embed_controller_spec.rb#L913-L965) |
| <a id="pe-0093"></a>PE-0093 | Discourse | 匿名化で関連行を消す前に、通常・外部認証双方の旧アドレスを集める。非記録設定の下では過去の操作履歴も照合し、該当する列だけを置き換える。 | [PR #37638](https://github.com/discourse/discourse/pull/37638)・[user_anonymizer.rb L20](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/services/user_anonymizer.rb#L20-L29)<br>[user_anonymizer.rb L87](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/services/user_anonymizer.rb#L87-L104)・[anonymize_user.rb L73](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/jobs/regular/anonymize_user.rb#L73-L90) |
| <a id="pe-0094"></a>PE-0094 | Discourse | CSVワーカーで現行権限を検査してから記録とZIPを作る。2日は古い出力が回収対象になる基準。生成後の権限剥奪や実体の消去時刻は別に確認する。 | [PR #41464](https://github.com/discourse/discourse/pull/41464)・[export_csv_file.rb L61](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/jobs/regular/export_csv_file.rb#L61-L99)<br>[user_export.rb L3](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/models/user_export.rb#L3-L30)・[clean_up_exports.rb L3](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/jobs/scheduled/clean_up_exports.rb#L3-L10) |
| <a id="pe-0095"></a>PE-0095 | Discourse | グループ名と数字のIDを両方読めるようにし、解決できた設定だけ変換する。逆移行は不可逆で、新しい書き手がIDを保存した後の旧版互換性に注意する。 | [PR #42771](https://github.com/discourse/discourse/pull/42771)・[group.rb L815](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/models/group.rb#L815-L821)<br>[type_supervisor.rb L365](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/site_settings/type_supervisor.rb#L365-L368)・[名前をIDへ移行](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/db/post_migrate/20260820092502_convert_site_contact_group_name_to_id.rb#L4-L17) |
| <a id="pe-0096"></a>PE-0096 | Discourse | 現用列・トリガーの撤去と復元用テーブルが使う関数の寿命を分ける。関数の存続だけでは、撤去した列を読む旧ワーカーを再開できない。 | [PR #46922](https://github.com/discourse/discourse/pull/46922)・[関数を維持する変更](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/db/migrate/20261126120000_recreate_skip_piggyback_browser_pageview_events_function.rb#L4-L21)<br>[現用列の撤去](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/db/post_migrate/20261123051323_drop_browser_pageview_event_source.rb#L4-L20)・[column_dropper.rb L30](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/migration/column_dropper.rb#L30-L39) |
| <a id="pe-0097"></a>PE-0097 | Discourse | 送信元への制限と、正しいパスワードを確認した後のアカウント別二要素認証枠を分ける。誤ったパスワードで本人の後段の枠を消費させない。 | [PR #45796](https://github.com/discourse/discourse/pull/45796)・[session_controller.rb L395](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/controllers/session_controller.rb#L395-L443)<br>[session_controller_spec.rb L4715](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/requests/session_controller_spec.rb#L4715-L4821) |
| <a id="pe-0098"></a>PE-0098 | Discourse | 検索条件の繰り返しに区切りを要求し、既存の有効条件と処理時間を回帰試験で確認する。特定入力の時間制限から全入力の計算量までは断定できない。 | [PR #47602](https://github.com/discourse/discourse/pull/47602)・[topics_filter.rb L33](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/topics_filter.rb#L33-L39)<br>[list_controller_spec.rb L2434](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/requests/list_controller_spec.rb#L2434-L2444) |
| <a id="pe-0099"></a>PE-0099 | Discourse | チャットのMCPツールで利用資格とチャンネルごとの閲覧・投稿権限を確認する。共通サービスが許す操作と、そのツールの入口で許す操作を区別する。 | [PR #47686](https://github.com/discourse/discourse/pull/47686)・[mcp_tools.rb L22](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/chat/lib/chat/mcp_tools.rb#L22-L27)<br>[mcp_tools.rb L74](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/chat/lib/chat/mcp_tools.rb#L74-L89)・[mcp_tools_spec.rb L49](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/chat/spec/lib/chat/mcp_tools_spec.rb#L49-L108) |
| <a id="pe-0100"></a>PE-0100 | Discourse | AI応答の再試行では元の許可を扱う主体と、今見える投稿・添付を決める閲覧者を分ける。非同期処理にも両方のIDを渡す。 | [PR #43589](https://github.com/discourse/discourse/pull/43589)・[create_ai_reply.rb L29](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-ai/app/jobs/regular/create_ai_reply.rb#L29-L35)<br>[prompt_messages_builder.rb L281](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-ai/lib/completions/prompt_messages_builder.rb#L281-L290)・[prompt_messages_builder.rb L679](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-ai/lib/completions/prompt_messages_builder.rb#L679-L696) |

### Langfuse　0101〜0110

[調査記録と検証範囲](../records/langfuse_finops_observability_10.md) ／ [領域比較へ戻る](#coverage)

| PE番号 | OSS | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
| <a id="pe-0101"></a>PE-0101 | Langfuse | キャッシュ書込みの総量から保持時間別の内訳を引き、残差だけに共通単価を当てる。合計の欠損と矛盾を分け、入力から実額までを同じ試験データで追う。 | [PR #21860](https://github.com/langfuse/langfuse/pull/21860)・[types.ts L153](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/ingestion/types.ts#L153-L205)<br>[calculateModelUsageCosts.ts L112](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts#L112-L139)・[cost-cases.json L292](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/ai-gateway/tests/fixtures/cost-cases.json#L292-L327) |
| <a id="pe-0102"></a>PE-0102 | Langfuse | 組織独自と共通のモデル定義を優先順で照合し、組織・世代・モデルごとに検索結果を分ける。改定前の計算を再現するには当時の単価も残す。 | [PR #21185](https://github.com/langfuse/langfuse/pull/21185)・[Postgresの一括検索 L368](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/packages/shared/src/server/ingestion/modelMatch.ts#L368-L425)<br>[modelMatch.ts L561](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/packages/shared/src/server/ingestion/modelMatch.ts#L561-L566)・[組織定義の変更時 L799](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/packages/shared/src/server/ingestion/modelMatch.ts#L799-L839) |
| <a id="pe-0103"></a>PE-0103 | Langfuse | トレース本文と課金台帳を分ける。作成から48時間の採否、受信窓の直前24時間の重複除外、窓内の一意件数を区別する。本文を省いた台帳にも識別子は残る。 | [PR #18722](https://github.com/langfuse/langfuse/pull/18722)・[dev-tables.sh L126](https://github.com/langfuse/langfuse/blob/e6e7e35f800c80236af854394f1d53718ff125aa/packages/shared/clickhouse/scripts/dev-tables.sh#L126-L197)<br>[集計SQL L39](https://github.com/langfuse/langfuse/blob/e6e7e35f800c80236af854394f1d53718ff125aa/packages/shared/src/server/repositories/billable-events.ts#L39-L67)・[時間窓の試験 L232](https://github.com/langfuse/langfuse/blob/e6e7e35f800c80236af854394f1d53718ff125aa/worker/src/__tests__/billableEvents.test.ts#L232-L327) |
| <a id="pe-0104"></a>PE-0104 | Langfuse | 組織・時間窓・メーターで再送を識別する。観測5、トレース3、スコア2、要約4なら観測5と全体14を報告する。二つを足すと観測を二重計上する。 | [PR #20526](https://github.com/langfuse/langfuse/pull/20526)・[usageBreakdown.ts L213](https://github.com/langfuse/langfuse/blob/e67b79b30bd0ac36046a5b3e97a363296a856c06/web/src/features/organization-usage/server/usageBreakdown.ts#L213-L272)<br>[識別子 L28](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/handleCloudUsageMeteringJob.ts#L28-L37)・[モックによる5と14の検算 L309](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/__tests__/handleCloudUsageMeteringJob.test.ts#L309-L348) |
| <a id="pe-0105"></a>PE-0105 | Langfuse | 元データの開始時刻で要約・分類を期限削除し、再利用する定義は残す。個別処理と一括処理で設定を読む時点が違うため、期限を超えた秒数も追う。 | [PR #20451](https://github.com/langfuse/langfuse/pull/20451)・[削除先の選択 L72](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/ee/dataRetention/handleDataRetentionProcessingJob.ts#L72-L116)<br>[一括処理の条件生成 L108](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/features/batch-data-retention-cleaner/index.ts#L108-L145)・[期限超過秒数 L259](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/features/batch-data-retention-cleaner/index.ts#L259-L273) |
| <a id="pe-0106"></a>PE-0106 | Langfuse | プロジェクト廃止時は期限削除で残す定義も対象になる。S3の成功分をファイルログに反映し、削除直後に停止した場合は同じ対象を再処理できるようにする。 | [PR #20450](https://github.com/langfuse/langfuse/pull/20450)・[projectDelete.ts L64](https://github.com/langfuse/langfuse/blob/0e6cf6a72f6533f6f39272436f53abe774d37b6a/worker/src/queues/projectDelete.ts#L64-L105)<br>[成功したバッチの参照 L166](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/packages/shared/src/server/data-deletion/ingestionFileDeletion.ts#L166-L206)・[ファイルログに削除印 L223](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/packages/shared/src/server/data-deletion/ingestionFileDeletion.ts#L223-L230) |
| <a id="pe-0107"></a>PE-0107 | Langfuse | マスキング前のOTel原本と加工後の行では、暗号化・読取り・保持の責任が異なる。期限付きの外部加工に失敗した後、原文を流す設定と処理を止める設定がある。 | [原本の処理](https://github.com/langfuse/langfuse/blob/94d0f270f88eb13a5a7aa7995a274cb0105ab16d/packages/shared/src/server/s3/index.ts#L50-L87)・[encryptingStorageService.ts L147](https://github.com/langfuse/langfuse/blob/94d0f270f88eb13a5a7aa7995a274cb0105ab16d/packages/shared/src/server/ee/encryption/encryptingStorageService.ts#L147-L164)<br>[applyIngestionMasking.ts L145](https://github.com/langfuse/langfuse/blob/2b8701afc458e08dafdd0559dff9324dcb529da7/packages/shared/src/server/ee/ingestionMasking/applyIngestionMasking.ts#L145-L216)・[タイムアウト付きのPOST L73](https://github.com/langfuse/langfuse/blob/2b8701afc458e08dafdd0559dff9324dcb529da7/packages/shared/src/server/ee/ingestionMasking/applyIngestionMasking.ts#L73-L111) |
| <a id="pe-0108"></a>PE-0108 | Langfuse | S3の読取り制限を受けた取込を二次キューに分ける。初回込み8回の枠と通常エラー5回の打切りを使い分け、途中で種別が変わる場合もジョブの試行数で追う。 | [PR #18371](https://github.com/langfuse/langfuse/pull/18371)・[ingestionQueue.ts L144](https://github.com/langfuse/langfuse/blob/53924a83bc3873268b9f29ddf3c1cc0bf7d88f59/packages/shared/src/server/redis/ingestionQueue.ts#L144-L157)<br>[jobFailureLog.ts L9](https://github.com/langfuse/langfuse/blob/53924a83bc3873268b9f29ddf3c1cc0bf7d88f59/worker/src/queues/jobFailureLog.ts#L9-L50)・[通常エラーの予算 L37](https://github.com/langfuse/langfuse/blob/53924a83bc3873268b9f29ddf3c1cc0bf7d88f59/worker/src/queues/ingestionQueue.ts#L37-L43) |
| <a id="pe-0109"></a>PE-0109 | Langfuse | OTelの比較処理をファイル単位で標本抽出し、別のClickHouse表で照合する。並行数と受付量を抑え、再投入できずに捨てた行も記録する。比較用の複製にも保存方針が要る。 | [PR #20905](https://github.com/langfuse/langfuse/pull/20905)・[主系の処理が終わると比較を開始 L150](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/features/otel-ingestion/shadow/run.ts#L150-L166)<br>[比較側の副作用 L345](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/features/otel-ingestion/shadow/run.ts#L345-L384)・[照合SQL L275](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/features/otel-ingestion/shadow/verifyRows.ts#L275-L332) |
| <a id="pe-0110"></a>PE-0110 | Langfuse | 組織キーで選ぶプロジェクトを呼出しごとに所属と操作から認可し、確定した値を使う。通常の検査を通らない管理者・一覧などの分岐は個別に評価する。 | [PR #21078](https://github.com/langfuse/langfuse/pull/21078)・[authorize.ts L46](https://github.com/langfuse/langfuse/blob/58c78f6cdd9d2f8c5e1db08ec4af1d389f9b49c3/web/src/features/rbac/authorize.ts#L46-L59)<br>[通常のプロジェクト操作 L254](https://github.com/langfuse/langfuse/blob/58c78f6cdd9d2f8c5e1db08ec4af1d389f9b49c3/web/src/features/mcp/server/mcpServer.ts#L254-L295)・[authorizeProject.servertest.ts L10](https://github.com/langfuse/langfuse/blob/58c78f6cdd9d2f8c5e1db08ec4af1d389f9b49c3/web/src/__tests__/server/unit/policy/authorizeProject.servertest.ts#L10-L61) |

### Argo CD　0111〜0120

[調査記録と検証範囲](../records/argocd_rollback_supplychain_10.md) ／ [領域比較へ戻る](#coverage)

| PE番号 | OSS | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
| <a id="pe-0111"></a>PE-0111 | Argo CD | 履歴IDでソースとリビジョンの組を取り出し、現在の同期オプションを使って適用する。この経路ではフックを省くため、DB移行の逆実行を前提にできない。 | [履歴選択と操作生成 L2394](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/server/application/application.go#L2394-L2447)・[ソースの優先順位 L129](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/controller/sync.go#L129-L149)<br>[戦略の受け渡し L380](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/controller/sync.go#L380-L386)・[フックの組み立て L1021](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context.go#L1021-L1028) |
| <a id="pe-0112"></a>PE-0112 | Argo CD | 自動同期が有効な間は履歴への切り戻しを拒む。無効化と履歴適用は別操作で、親のApplicationSetが子の設定を再生成し得る。再開前にGitの指定も揃える。 | [有効判定 L1572](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/pkg/apis/application/v1alpha1/types.go#L1572-L1577)・[UIの二段階処理 L295](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/ui/src/app/applications/components/application-details/application-details.tsx#L295-L318)<br>[APIの認可と停止条件 L2380](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/server/application/application.go#L2380-L2401)・[親管理時の注意 L29](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/user-guide/auto_sync.md#L29-L35) |
| <a id="pe-0113"></a>PE-0113 | Argo CD | 配備の進行はヘルス判定の有無に左右される。PruneLastは削除順を変え、Prune=confirmは今回の操作に対する承認を要求する。全件を最後に寄せると段階差が消える。 | [ヘルス判定 L558](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context.go#L558-L600)・[削除順の変換 L1140](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context.go#L1140-L1188)<br>[承認待ち L1682](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context.go#L1682-L1691)・[時刻比較 L4694](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/pkg/apis/application/v1alpha1/types.go#L4694-L4704) |
| <a id="pe-0114"></a>PE-0114 | Argo CD | Gitの参照・URLへの方針適用・許可鍵を順に追う。方針が一致しないと検査されない。Helmの来歴とアーカイブを照合しても依存チャートまで確認したことにはならない。 | [方針の選択 L43](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/sourceintegrity/source_integrity.go#L43-L95)・[検証の深さ L130](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/sourceintegrity/source_integrity.go#L130-L169)<br>[署名鍵の照合 L240](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/sourceintegrity/source_integrity.go#L240-L269)・[Helmの照合 L144](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/sourceintegrity/source_integrity_helm.go#L144-L189) |
| <a id="pe-0115"></a>PE-0115 | Argo CD | Actionの完全SHAとビルド用イメージのダイジェストを固定し、配布先ごとにビルド出力を署名する。この工程からCPU別の子イメージへの個別署名までは確認できない。 | [リリースからの呼出し L19](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L19-L35)・[権限とビルド入力 L46](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/image-reuse.yaml#L46-L102)<br>[ビルドと署名 L175](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/image-reuse.yaml#L175-L204)・[不変参照の検証例 L73](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/operator-manual/signed-release-assets.md#L73-L81) |
| <a id="pe-0116"></a>PE-0116 | Argo CD | イメージ、CLI、SBOMアーカイブの来歴を別々に作る。SBOMの生成入力にはタグ参照があり、部品表のファイルが真正でも解析対象と配備物の一致は別に照合する。 | [Quay向け L93](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L93-L119)・[CLIの対象一覧 L195](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L195-L221)<br>[SBOMのハッシュと証明 L287](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L287-L313)・[SPDXの入力と梱包 L254](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L254-L285) |
| <a id="pe-0117"></a>PE-0117 | Argo CD | 設定の書出しでstatusを除いてもSecretは残る。既存環境に読み込むと元の状態表示が残り得る。復元先の名前空間と対象一覧を突き合わせ、再照合後の状態を読む。 | [対象の列挙 L73](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/admin/backup.go#L73-L143)・[出力時の変換 L485](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/admin/backup.go#L485-L512)<br>[種類別の更新 L515](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/admin/backup.go#L515-L536)・[往復の検査 L55](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/test/e2e/admin_test.go#L55-L82) |
| <a id="pe-0118"></a>PE-0118 | Argo CD | Redis消失を目印の欠落で検知し、ローカルの同値書込み抑止を解除する。担当変更後にも再登録する。検査には書込みの機会が必要で、30秒は復旧時間の上限を示さない。 | [省略条件と書込失敗 L61](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/cache/twolevelclient.go#L61-L99)・[消失と通信エラー L101](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/cache/twolevelclient.go#L101-L135)<br>[担当変更後の再登録 L3422](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/controller/appcontroller.go#L3422-L3444)・[消失後の3キー L96](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/cache/twolevelclient_test.go#L96-L119) |
| <a id="pe-0119"></a>PE-0119 | Argo CD | 拡張プロキシでもプロジェクト・名前空間・アプリ名を使って同名アプリを区別する。従来の規則との共存時には広い許可が両方に一致し得る。 | [GHSA-g3ff-q88g-chrj](https://github.com/argoproj/argo-cd/security/advisories/GHSA-g3ff-q88g-chrj)・[識別子の生成規則 L7](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/security/rbac.go#L7-L13)<br>[拡張への転送前の検査 L680](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/server/extension/extension.go#L680-L722)・[権限と到達回数の対照 L55](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/test/e2e/extension_proxy_rbac_test.go#L55-L102) |
| <a id="pe-0120"></a>PE-0120 | Argo CD | 再生成できるRedisにも接続資格情報と通信元の制約を置く。共有パスワードでは認証済みの書き手を個別に区別できず、ネットワーク制限の効き方も環境に依存する。 | [GHSA-9766-5277-j5hr](https://github.com/argoproj/argo-cd/security/advisories/GHSA-9766-5277-j5hr)・[Secret作成と確認 L61](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/admin/redis_initial_password.go#L61-L85)<br>[初期化と認証設定 L18](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/manifests/base/redis/argocd-redis-deployment.yaml#L18-L58)・[標準の受信規則 L9](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/manifests/base/redis/argocd-redis-network-policy.yaml#L9-L28) |

### Plausible　0121〜0130

[調査記録と検証範囲](../records/plausible_privacy_clickhouse_10.md) ／ [領域比較へ戻る](#coverage)

| PE番号 | OSS | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
| <a id="pe-0121"></a>PE-0121 | Plausible | ソルトを日次更新し、現・前世代で継続セッションを探す。上流試験では日付をまたぐ2 PVが1セッション、利用者IDも1種類。旧鍵の掃除条件と実際の消去時刻は分けて扱う。 | [回転と掃除 L63](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/salts.ex#L63-L95)・[event.ex L566](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/event.ex#L566-L601)<br>[キーと時間差 L72](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/cache_store.ex#L72-L97)・[external_controller_test.exs L1281](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible_web/controllers/api/external_controller_test.exs#L1281-L1297) |
| <a id="pe-0122"></a>PE-0122 | Plausible | 入口でIPを処理し、分析用イベントとセッションの保存列を限定する。URLや自由入力、転送先のヘッダー・失敗ログには識別子が残り得る。 | [PR #3761](https://github.com/plausible/analytics/pull/3761)・[IPの除外処理](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/event.ex#L239-L245)<br>[clickhouse_event_v2.ex L9](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/clickhouse_event_v2.ex#L9-L59)・[clickhouse_session_v2.ex L35](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/clickhouse_session_v2.ex#L35-L84) |
| <a id="pe-0123"></a>PE-0123 | Plausible | 統計期間のリセット、サイトの削除待ち登録、ClickHouseの削除SQL、エクスポートの回収を別の処理で扱う。削除待ちが空でも全複製先の消去時刻は分からない。 | [purge.ex L82](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/purge.ex#L82-L99)・[削除の順番 L17](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/site/removal.ex#L17-L42)<br>[削除SQL L130](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/clickhouse_clean_sites.ex#L130-L152)・[S3の期限と削除 L140](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/exports.ex#L140-L184) |
| <a id="pe-0124"></a>PE-0124 | Plausible | 同じQueryClientの同一キー20件で取得関数が1回になった限定試験。別クライアントは別に取得する。標本抽出による読取負荷の抑制は費用対策の一例で、実請求額は未測定。 | [鮮度判定 L138](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/assets/js/dashboard/hooks/api-client.ts#L138-L162)・[sampling.ex L47](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/extra/lib/plausible/stats/sampling.ex#L47-L75)<br>[同時取得の共有（TanStack Query）](https://github.com/TanStack/query/blob/v5.51.1/packages/query-core/src/query.ts#L325-L362)・[SAMPLEの付与 L29](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/extra/lib/plausible/stats/sampling.ex#L29-L40) |
| <a id="pe-0125"></a>PE-0125 | Plausible | 設定キャッシュの起動失敗を再試行し、削除時には現・旧ドメインを明示失効する。全件取得の結果が空なら更新を省く分岐があり、最後の1件が残り得る。 | [PR #6799](https://github.com/plausible/analytics/pull/6799)・[削除配信 L85](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/cache.ex#L85-L96)<br>[再試行と参照の照合 L77](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/cache/warmer.ex#L77-L123)・[差分・全件・空集合 L133](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/cache.ex#L133-L185) |
| <a id="pe-0126"></a>PE-0126 | Plausible | ClickHouse向けの行をバイト数と時間でまとめ、リンク先終了時も未送信分を保持する。投入・送信・永続化は別時点。追加後に判定するしきい値はメモリ上限を保証しない。 | [PR #6454](https://github.com/plausible/analytics/pull/6454)・[受付と初期化 L12](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/write_buffer.ex#L12-L40)<br>[バッファの送信条件](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/write_buffer.ex#L89-L115)・[リンク先終了の回帰試験 L10](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/ingestion/write_buffer_test.exs#L10-L45) |
| <a id="pe-0127"></a>PE-0127 | Plausible | 利用者ごとにワーカーを選び、旧セッションを負、新状態を正の行で記録する。呼出元が時間切れになっても更新が終わる例があり、再送前に確定状態を照合する。 | [balancer.ex L14](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/balancer.ex#L14-L36)・[更新と検索 L49](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/cache_store.ex#L49-L97)<br>[符号付き集計 L457](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/stats/sql/expression.ex#L457-L472)・[遅い先行処理 L112](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/session/cache_store_test.exs#L112-L147) |
| <a id="pe-0128"></a>PE-0128 | Plausible | インポート本体とファイル清掃の例外をワーカー名・対象ID・失敗状態で分ける。同じキューの清掃失敗で、完了済みの統計を取り消さない。 | [PR #6547](https://github.com/plausible/analytics/pull/6547)・[ジョブの識別 L9](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/import_analytics.ex#L9-L29)<br>[失敗処理 L115](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/import_analytics.ex#L115-L142)・[清掃 L361](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/workers/import_analytics_test.exs#L361-L395) |
| <a id="pe-0129"></a>PE-0129 | Plausible | 契約枠は請求期間をまたいで超過を判定し、APIの短時間枠と時間枠はノード内で加算する。短時間枠で拒否しても先に消費した時間枠は戻らない。 | [quota.ex L133](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/billing/qouta/quota.ex#L133-L165)・[一般契約 L105](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/check_usage.ex#L105-L131)<br>[キーと判定順 L6](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible_web/controllers/api/rate_limit.ex#L6-L35)・[rate_limit.ex L33](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/rate_limit.ex#L33-L57) |
| <a id="pe-0130"></a>PE-0130 | Plausible | 本番配布版から開発画面を外す変更と、ページ送りの値の発行元を検証する変更を分ける。署名の確認に加え、読める対象を毎回認可する必要がある。 | [PR #6344](https://github.com/plausible/analytics/pull/6344)・[CE 3.2.1の経路](https://github.com/plausible/analytics/blob/e4f5a87a5570bd61605217e7ceb376636db8eddb/lib/plausible_web/router.ex)<br>[署名と検証 L53](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/pagination.ex#L53-L70)・[GHSA-mhcv-h7gf-57cf](https://github.com/plausible/analytics/security/advisories/GHSA-mhcv-h7gf-57cf)<br>[GHSA-g297-gc38-5wjr](https://github.com/plausible/analytics/security/advisories/GHSA-g297-gc38-5wjr) |
