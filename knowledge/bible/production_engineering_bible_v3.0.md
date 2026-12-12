# Production Engineering Bible v3.0

2026年12月12日　｜　Wave 1〜4　｜　設計・レビュー・公開判定

**16 OSS・18リポジトリ・178事例。** Web SaaSの基本25領域は全て複数のOSSで裏付け、新設した4領域は各1 OSSから12事例ずつを収録した。公式Security Advisoryは**旧版649件 ＋ Wave 4の32件 ＝ 681件**。変更内容から事例と出典を引き、[本番開発標準](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md)で合格条件を決め、[52問の演習](../drills/review_drill_v3.0_52q.md)でレビューを試せる。

[29領域の比較](#coverage) ／ [変更ごとの索引](#index) ／ [Advisoryの集計と再検算](#failures) ／ [横断原則](#principles) ／ [出典台帳](#ledger) ／ [OSSコード外に残る領域](#limits)

## 「処理済み」を何で確かめるか

音声アプリで会員Aが10回分の追加枠を購入し、文書を検索して予約を変更した。返答の途中で回線が切れ、会員Bが同じ端末にログインしたとする。次の表は複数の事例を組み合わせた設計演習である。

| 観測したこと | まだ分からないこと | 公開前に照合する値 |
| --- | --- | --- |
| 購入が未完了一覧から消えた | 元の会員に10回分を付与したか | ストア環境・アプリ・取引IDごとの提供記録を照合し、Aに＋10、Bに＋0、再送による増分0を確認する。[PE-0041](#pe-0041)・[PE-0131](#pe-0131)・[PE-0132](#pe-0132)・[PE-0137](#pe-0137) |
| 検索結果が空だった | 権限外の文書を外部検索に送った後で表示だけを隠した可能性 | 現在の候補集合、実効DBロール、検索先が受け取った文書ID、引用に出たIDを照合する。[PE-0040](#pe-0040)・[PE-0146](#pe-0146)・[PE-0147](#pe-0147)・[PE-0161](#pe-0161) |
| 停止要求に応答があった | 外部で予約が確定したか、前の音声が再開するか | 操作IDで予約を再照会する。確定済みの結果は履歴に1件、旧世代への新規再生は0件とする。[PE-0074](#pe-0074)・[PE-0154](#pe-0154)・[PE-0167](#pe-0167)・[PE-0172](#pe-0172) |
| 再接続に成功した | 旧購読が残っていないか、何秒分の費用が発生したか | 失効後の受信件数と、各試行で送信した音声秒を別々に集める。接続秒と音声秒に対応する請求明細を確認する。[PE-0052](#pe-0052)・[PE-0101](#pe-0101)・[PE-0170](#pe-0170)・[PE-0173](#pe-0173)・[PE-0174](#pe-0174) |

<a id="coverage"></a>

## 全29領域のカバレッジ

### Web SaaSの基本25領域の推移

[v0.2](production_engineering_bible_v0.2.md)・[v1.0](production_engineering_bible_v1.0.md)・[v2.0](production_engineering_bible_v2.0.md)の比較対象を固定した。SupabaseのAuthとStorage、LiveKitのAgentsとServerは、製品の集計では各1 OSS、リポジトリの集計では各2件。Wave 1の共通10例も各行の所属製品に含める。

| 版 | OSS | リポジトリ | 累計事例 | 根拠あり／基本25 | 未収録 | 単一OSS | 複数OSS | 特化領域 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v0.2 | 3 | 3 | 40 | 21 / 25 | 4 | 2 | 19 | — |
| v1.0 | 7 | 7 | 80 | 25 / 25 | 0 | 4 | 21 | — |
| v2.0 | 12 | 12 | 130 | 25 / 25 | 0 | 0 | 25 | — |
| **v3.0** | **16** | **18** | **178** | **25 / 25** | **0** | **0** | **25** | **4 / 4** |

以下の各版の値は **事例数 / 異なるOSS数**。同じ事例でも、実装・差分・上流試験・限定検証に直接の根拠があれば複数の領域に置く。同じ領域では各IDを1回だけ数える。試験の提案だけでは加算しない。追加欄はWave 4で増えた事例数とその製品。17・20・21・22・24に新たな根拠は加えていない。例えば端末の取引再配信をWebhookに、通話のノード移行を災害復旧に含めていない。

| 基本領域 | v0.2 | v1.0 | v2.0 | v3.0 | Wave 4の追加 |
| --- | ---: | ---: | ---: | ---: | --- |
| [01 Authentication（認証）](#domain-01) | 7 / 3 | 10 / 5 | 13 / 8 | **22 / 11** | +9　Dify・Supabase・LiveKit |
| [02 Authorization（認可）](#domain-02) | 15 / 2 | 21 / 5 | 32 / 10 | **44 / 13** | +12　Dify・Supabase・LiveKit |
| [03 Multi-tenancy（テナント分離）](#domain-03) | 7 / 2 | 14 / 5 | 17 / 7 | **23 / 9** | +6　Dify・Supabase |
| [04 Input Validation（入力検証）](#domain-04) | 7 / 3 | 10 / 4 | 14 / 7 | **27 / 10** | +13　RevenueCat・Dify・Supabase |
| [05 Database（DB設計）](#domain-05) | 9 / 3 | 15 / 5 | 28 / 9 | **32 / 12** | +4　Dify・Supabase・LiveKit |
| [06 Migration（移行）](#domain-06) | 3 / 3 | 6 / 5 | 11 / 8 | **12 / 9** | +1　RevenueCat |
| [07 Concurrency（並行処理）](#domain-07) | 7 / 3 | 16 / 6 | 22 / 8 | **43 / 12** | +21　RevenueCat・Dify・Supabase・LiveKit |
| [08 Idempotency（冪等性）](#domain-08) | 2 / 1 | 11 / 4 | 16 / 6 | **21 / 9** | +5　RevenueCat・Dify・Supabase |
| [09 Rate Limiting（流量制限）](#domain-09) | 2 / 2 | 5 / 4 | 7 / 6 | **10 / 9** | +3　RevenueCat・Supabase・LiveKit |
| [10 Secrets Management（秘密管理）](#domain-10) | 4 / 2 | 9 / 5 | 12 / 7 | **17 / 9** | +5　Dify・Supabase |
| [11 Error Handling（エラー処理）](#domain-11) | 7 / 3 | 12 / 6 | 19 / 10 | **35 / 14** | +16　RevenueCat・Dify・Supabase・LiveKit |
| [12 Retry（再試行）](#domain-12) | 3 / 2 | 11 / 5 | 18 / 9 | **28 / 13** | +10　RevenueCat・Dify・Supabase・LiveKit |
| [13 Timeout（タイムアウト）](#domain-13) | 3 / 2 | 4 / 3 | 6 / 5 | **13 / 7** | +7　Dify・LiveKit |
| [14 Queue（キュー）](#domain-14) | 4 / 3 | 11 / 6 | 22 / 10 | **26 / 12** | +4　Dify・LiveKit |
| [15 Caching（キャッシュ）](#domain-15) | 1 / 1 | 2 / 2 | 12 / 7 | **20 / 10** | +8　RevenueCat・Supabase・LiveKit |
| [16 Billing（課金）](#domain-16) | 4 / 3 | 16 / 6 | 22 / 9 | **30 / 11** | +8　RevenueCat・LiveKit |
| [17 Webhook（Webhook）](#domain-17) | 5 / 2 | 7 / 3 | 9 / 4 | **9 / 4** | 0 |
| [18 Observability（可観測性）](#domain-18) | 3 / 2 | 5 / 4 | 12 / 7 | **15 / 9** | +3　Dify・LiveKit |
| [19 Testing（テスト）](#domain-19) | 12 / 2 | 16 / 4 | 20 / 6 | **32 / 10** | +12　RevenueCat・Dify・Supabase・LiveKit |
| [20 CI/CD（継続的検査・配備）](#domain-20) | 3 / 2 | 6 / 3 | 13 / 5 | **13 / 5** | 0 |
| [21 Rollback（リリースの切り戻し）](#domain-21) | 0 / 0 | 3 / 1 | 9 / 4 | **9 / 4** | 0 |
| [22 Disaster Recovery（災害復旧）](#domain-22) | 0 / 0 | 4 / 1 | 7 / 3 | **7 / 3** | 0 |
| [23 FinOps（原価・予算管理）](#domain-23) | 0 / 0 | 7 / 1 | 12 / 3 | **14 / 5** | +2　Dify・LiveKit |
| [24 Supply Chain Security（供給網の保護）](#domain-24) | 0 / 0 | 3 / 1 | 6 / 2 | **6 / 2** | 0 |
| [25 Privacy（個人情報保護）](#domain-25) | 2 / 2 | 2 / 2 | 17 / 6 | **19 / 8** | +2　RevenueCat・Dify |

### 特化4領域の対象と公開前の問い

| 新設領域 | 調査記録と対象リポジトリ | 事例 | リポ数 | 評価すること |
| --- | --- | ---: | ---: | --- |
| [26 Mobile IAP & Offline](#domain-26) | [RevenueCat/purchases-ios](../records/revenuecat_mobile_iap_12.md) | 12 | 1 | 購入・更新をID集合で回収し、会員別の付与と未完了残数を照合する。<br>[チェックリスト](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#check-mobile) ／ [Q41〜43](../drills/review_drill_v3.0_52q.md#q41) |
| [27 AI App Security & OWASP AISVS](#domain-27) | [langgenius/dify](../records/dify_ai_app_security_12.md) | 12 | 1 | 実行直前の認可、文書の検索範囲、隔離、出力先、再試行の累積枠を追う。<br>[チェックリスト](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#check-ai) ／ [Q44〜46](../drills/review_drill_v3.0_52q.md#q44) |
| [28 Supabase & PostgreSQL RLS](#domain-28) | [supabase/auth・supabase/storage](../records/supabase_auth_storage_rls_12.md) | 12 | 2 | 外部IDからDB実効ロール、署名の用途、配信期限までを経路ごとに追う。<br>[チェックリスト](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#check-rls) ／ [Q47〜49](../drills/review_drill_v3.0_52q.md#q47) |
| [29 Realtime Voice & WebSocket](#domain-29) | [livekit/agents・livekit/livekit](../records/livekit_realtime_voice_12.md) | 12 | 2 | 有効な初出力、割り込み後の副作用、退室後の再接続と購読を分ける。<br>[チェックリスト](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#check-voice) ／ [Q50〜52](../drills/review_drill_v3.0_52q.md#q50) |

**収録範囲は29/29領域、複数OSSの裏付けは25/29領域。** 特化領域の件数はWave 4で主題として採録した事例に限定した。例えば既存のAI検索やFinOpsは、27の比較材料として使える。異なるモバイルOS、別のRAG実装、別の認証基盤、別の音声基盤への転用には、それぞれの環境での再検証が要る。

<a id="index"></a>

## 変更ごとの事例索引

左の問いをPRのレビューに使う。右の番号から台帳の要点・一次出典へ進める。旧版の376組に基本領域への追加151組と特化48組を加え、**領域と事例の組は延べ575組**。異なる事例は178件。

| 領域と問い | Wave 1〜3 | Wave 4 |
| --- | --- | --- |
| <a id="domain-01"></a>**01 Authentication（認証）**<br>ログイン・招待・再設定の途中で停止された主体をいつ読み直すか。二要素の枠を消費するのはどの時点か。 | [PE-0001](#pe-0001)・[PE-0002](#pe-0002)・[PE-0012](#pe-0012)・[PE-0013](#pe-0013)<br>[PE-0027](#pe-0027)・[PE-0036](#pe-0036)・[PE-0040](#pe-0040)・[PE-0050](#pe-0050)<br>[PE-0073](#pe-0073)・[PE-0077](#pe-0077)・[PE-0090](#pe-0090)・[PE-0097](#pe-0097)<br>[PE-0120](#pe-0120) | [PE-0143](#pe-0143)・[PE-0144](#pe-0144)・[PE-0155](#pe-0155)・[PE-0156](#pe-0156)<br>[PE-0157](#pe-0157)・[PE-0158](#pe-0158)・[PE-0159](#pe-0159)・[PE-0160](#pe-0160)<br>[PE-0173](#pe-0173) |
| <a id="domain-02"></a>**02 Authorization（認可）**<br>ワーカー、MCP、キャッシュ命中、代理・再試行でも、現在の実行者が最終対象にその操作を行えるか。 | [PE-0001](#pe-0001)・[PE-0003](#pe-0003)・[PE-0008](#pe-0008)・[PE-0013](#pe-0013)<br>[PE-0015](#pe-0015)・[PE-0016](#pe-0016)・[PE-0017](#pe-0017)・[PE-0018](#pe-0018)<br>[PE-0031](#pe-0031)・[PE-0034](#pe-0034)・[PE-0035](#pe-0035)・[PE-0036](#pe-0036)<br>[PE-0037](#pe-0037)・[PE-0039](#pe-0039)・[PE-0040](#pe-0040)・[PE-0049](#pe-0049)<br>[PE-0050](#pe-0050)・[PE-0058](#pe-0058)・[PE-0059](#pe-0059)・[PE-0073](#pe-0073)<br>[PE-0077](#pe-0077)・[PE-0082](#pe-0082)・[PE-0090](#pe-0090)・[PE-0091](#pe-0091)<br>[PE-0092](#pe-0092)・[PE-0094](#pe-0094)・[PE-0099](#pe-0099)・[PE-0100](#pe-0100)<br>[PE-0110](#pe-0110)・[PE-0112](#pe-0112)・[PE-0119](#pe-0119)・[PE-0130](#pe-0130) | [PE-0144](#pe-0144)・[PE-0146](#pe-0146)・[PE-0147](#pe-0147)・[PE-0159](#pe-0159)<br>[PE-0160](#pe-0160)・[PE-0161](#pe-0161)・[PE-0162](#pe-0162)・[PE-0163](#pe-0163)<br>[PE-0165](#pe-0165)・[PE-0166](#pe-0166)・[PE-0173](#pe-0173)・[PE-0174](#pe-0174) |
| <a id="domain-03"></a>**03 Multi-tenancy（テナント分離）**<br>同名のアプリ、同じ外部IDやモデルが複数の組織にあるとき、検索・価格選択・集計をどこで分離するか。 | [PE-0001](#pe-0001)・[PE-0011](#pe-0011)・[PE-0015](#pe-0015)・[PE-0031](#pe-0031)<br>[PE-0035](#pe-0035)・[PE-0036](#pe-0036)・[PE-0040](#pe-0040)・[PE-0049](#pe-0049)<br>[PE-0050](#pe-0050)・[PE-0057](#pe-0057)・[PE-0058](#pe-0058)・[PE-0059](#pe-0059)<br>[PE-0073](#pe-0073)・[PE-0077](#pe-0077)・[PE-0102](#pe-0102)・[PE-0110](#pe-0110)<br>[PE-0119](#pe-0119) | [PE-0146](#pe-0146)・[PE-0147](#pe-0147)・[PE-0148](#pe-0148)・[PE-0161](#pe-0161)<br>[PE-0163](#pe-0163)・[PE-0166](#pe-0166) |
| <a id="domain-04"></a>**04 Input Validation（入力検証）**<br>型と量、検索文法、署名済み値、HTMLの解釈を利用地点で確かめたか。内訳が合計を超えた場合はどう扱うか。 | [PE-0002](#pe-0002)・[PE-0007](#pe-0007)・[PE-0014](#pe-0014)・[PE-0019](#pe-0019)<br>[PE-0020](#pe-0020)・[PE-0030](#pe-0030)・[PE-0032](#pe-0032)・[PE-0078](#pe-0078)<br>[PE-0079](#pe-0079)・[PE-0080](#pe-0080)・[PE-0098](#pe-0098)・[PE-0101](#pe-0101)<br>[PE-0122](#pe-0122)・[PE-0130](#pe-0130) | [PE-0135](#pe-0135)・[PE-0143](#pe-0143)・[PE-0144](#pe-0144)・[PE-0145](#pe-0145)<br>[PE-0148](#pe-0148)・[PE-0149](#pe-0149)・[PE-0150](#pe-0150)・[PE-0151](#pe-0151)<br>[PE-0156](#pe-0156)・[PE-0158](#pe-0158)・[PE-0160](#pe-0160)・[PE-0163](#pe-0163)<br>[PE-0165](#pe-0165) |
| <a id="domain-05"></a>**05 Database（DB設計）**<br>一意制約・トランザクション・読取順・集計を確認したか。追記型の表で業務上の確定値をどう復元するか。 | [PE-0004](#pe-0004)・[PE-0006](#pe-0006)・[PE-0009](#pe-0009)・[PE-0021](#pe-0021)<br>[PE-0022](#pe-0022)・[PE-0023](#pe-0023)・[PE-0024](#pe-0024)・[PE-0026](#pe-0026)<br>[PE-0039](#pe-0039)・[PE-0041](#pe-0041)・[PE-0042](#pe-0042)・[PE-0043](#pe-0043)<br>[PE-0044](#pe-0044)・[PE-0047](#pe-0047)・[PE-0054](#pe-0054)・[PE-0085](#pe-0085)<br>[PE-0086](#pe-0086)・[PE-0088](#pe-0088)・[PE-0089](#pe-0089)・[PE-0095](#pe-0095)<br>[PE-0096](#pe-0096)・[PE-0103](#pe-0103)・[PE-0105](#pe-0105)・[PE-0123](#pe-0123)<br>[PE-0124](#pe-0124)・[PE-0126](#pe-0126)・[PE-0127](#pe-0127)・[PE-0128](#pe-0128) | [PE-0146](#pe-0146)・[PE-0161](#pe-0161)・[PE-0164](#pe-0164)・[PE-0178](#pe-0178) |
| <a id="domain-06"></a>**06 Migration（移行）**<br>旧ジョブ・退避表・旧設定の読取りはいつまで必要か。分割処理の中断後、どの位置から再開するか。 | [PE-0010](#pe-0010)・[PE-0024](#pe-0024)・[PE-0034](#pe-0034)・[PE-0047](#pe-0047)<br>[PE-0065](#pe-0065)・[PE-0067](#pe-0067)・[PE-0088](#pe-0088)・[PE-0089](#pe-0089)<br>[PE-0095](#pe-0095)・[PE-0096](#pe-0096)・[PE-0109](#pe-0109) | [PE-0136](#pe-0136) |
| <a id="domain-07"></a>**07 Concurrency（並行処理）**<br>残り1枠や同時PVで勝者を決めるのはどの操作か。プロセス内の直列化が効く範囲はどこまでか。 | [PE-0001](#pe-0001)・[PE-0003](#pe-0003)・[PE-0006](#pe-0006)・[PE-0009](#pe-0009)<br>[PE-0021](#pe-0021)・[PE-0026](#pe-0026)・[PE-0036](#pe-0036)・[PE-0041](#pe-0041)<br>[PE-0044](#pe-0044)・[PE-0047](#pe-0047)・[PE-0051](#pe-0051)・[PE-0052](#pe-0052)<br>[PE-0056](#pe-0056)・[PE-0071](#pe-0071)・[PE-0073](#pe-0073)・[PE-0075](#pe-0075)<br>[PE-0086](#pe-0086)・[PE-0090](#pe-0090)・[PE-0121](#pe-0121)・[PE-0124](#pe-0124)<br>[PE-0127](#pe-0127)・[PE-0129](#pe-0129) | [PE-0131](#pe-0131)・[PE-0133](#pe-0133)・[PE-0134](#pe-0134)・[PE-0136](#pe-0136)<br>[PE-0137](#pe-0137)・[PE-0138](#pe-0138)・[PE-0139](#pe-0139)・[PE-0152](#pe-0152)<br>[PE-0153](#pe-0153)・[PE-0155](#pe-0155)・[PE-0157](#pe-0157)・[PE-0164](#pe-0164)<br>[PE-0167](#pe-0167)・[PE-0169](#pe-0169)・[PE-0171](#pe-0171)・[PE-0172](#pe-0172)<br>[PE-0174](#pe-0174)・[PE-0175](#pe-0175)・[PE-0176](#pe-0176)・[PE-0177](#pe-0177)<br>[PE-0178](#pe-0178) |
| <a id="domain-08"></a>**08 Idempotency（冪等性）**<br>再送と同じ業務効果をもつ別通知をどう区別するか。部分成功からの再開で何を一度に収束させるか。 | [PE-0006](#pe-0006)・[PE-0024](#pe-0024)・[PE-0041](#pe-0041)・[PE-0042](#pe-0042)<br>[PE-0044](#pe-0044)・[PE-0046](#pe-0046)・[PE-0047](#pe-0047)・[PE-0048](#pe-0048)<br>[PE-0054](#pe-0054)・[PE-0074](#pe-0074)・[PE-0075](#pe-0075)・[PE-0085](#pe-0085)<br>[PE-0086](#pe-0086)・[PE-0103](#pe-0103)・[PE-0104](#pe-0104)・[PE-0106](#pe-0106) | [PE-0131](#pe-0131)・[PE-0133](#pe-0133)・[PE-0152](#pe-0152)・[PE-0157](#pe-0157)<br>[PE-0164](#pe-0164) |
| <a id="domain-09"></a>**09 Rate Limiting（流量制限）**<br>主体・宛先・窓のどれを数えるか。先に一つの枠を消費し、後の枠で拒否した場合に残る値は何か。 | [PE-0029](#pe-0029)・[PE-0033](#pe-0033)・[PE-0053](#pe-0053)・[PE-0056](#pe-0056)<br>[PE-0072](#pe-0072)・[PE-0097](#pe-0097)・[PE-0129](#pe-0129) | [PE-0140](#pe-0140)・[PE-0159](#pe-0159)・[PE-0176](#pe-0176) |
| <a id="domain-10"></a>**10 Secrets Management（秘密管理）**<br>設定、トークン、観測原本、復元用の書出しに含む秘密を、誰がどの目的で読めるか。 | [PE-0011](#pe-0011)・[PE-0013](#pe-0013)・[PE-0036](#pe-0036)・[PE-0037](#pe-0037)<br>[PE-0048](#pe-0048)・[PE-0060](#pe-0060)・[PE-0071](#pe-0071)・[PE-0076](#pe-0076)<br>[PE-0077](#pe-0077)・[PE-0107](#pe-0107)・[PE-0117](#pe-0117)・[PE-0120](#pe-0120) | [PE-0151](#pe-0151)・[PE-0157](#pe-0157)・[PE-0158](#pe-0158)・[PE-0162](#pe-0162)<br>[PE-0165](#pe-0165) |
| <a id="domain-11"></a>**11 Error Handling（エラー処理）**<br>拒否、成否不明、一部完了、清掃だけの失敗を区別できるか。成功済みの何を保護するか。 | [PE-0005](#pe-0005)・[PE-0006](#pe-0006)・[PE-0009](#pe-0009)・[PE-0025](#pe-0025)<br>[PE-0026](#pe-0026)・[PE-0033](#pe-0033)・[PE-0037](#pe-0037)・[PE-0048](#pe-0048)<br>[PE-0057](#pe-0057)・[PE-0071](#pe-0071)・[PE-0072](#pe-0072)・[PE-0074](#pe-0074)<br>[PE-0084](#pe-0084)・[PE-0087](#pe-0087)・[PE-0107](#pe-0107)・[PE-0108](#pe-0108)<br>[PE-0118](#pe-0118)・[PE-0126](#pe-0126)・[PE-0128](#pe-0128) | [PE-0132](#pe-0132)・[PE-0134](#pe-0134)・[PE-0135](#pe-0135)・[PE-0141](#pe-0141)<br>[PE-0145](#pe-0145)・[PE-0148](#pe-0148)・[PE-0150](#pe-0150)・[PE-0154](#pe-0154)<br>[PE-0156](#pe-0156)・[PE-0164](#pe-0164)・[PE-0168](#pe-0168)・[PE-0169](#pe-0169)<br>[PE-0171](#pe-0171)・[PE-0172](#pe-0172)・[PE-0173](#pe-0173)・[PE-0178](#pe-0178) |
| <a id="domain-12"></a>**12 Retry（再試行）**<br>再送単位と最大試行数を何で決めるか。失敗種別の変化や再実行者の権限変更を扱えるか。 | [PE-0006](#pe-0006)・[PE-0025](#pe-0025)・[PE-0036](#pe-0036)・[PE-0046](#pe-0046)<br>[PE-0048](#pe-0048)・[PE-0055](#pe-0055)・[PE-0057](#pe-0057)・[PE-0059](#pe-0059)<br>[PE-0071](#pe-0071)・[PE-0072](#pe-0072)・[PE-0074](#pe-0074)・[PE-0085](#pe-0085)<br>[PE-0087](#pe-0087)・[PE-0092](#pe-0092)・[PE-0100](#pe-0100)・[PE-0108](#pe-0108)<br>[PE-0125](#pe-0125)・[PE-0128](#pe-0128) | [PE-0133](#pe-0133)・[PE-0134](#pe-0134)・[PE-0140](#pe-0140)・[PE-0152](#pe-0152)<br>[PE-0154](#pe-0154)・[PE-0155](#pe-0155)・[PE-0164](#pe-0164)・[PE-0168](#pe-0168)<br>[PE-0171](#pe-0171)・[PE-0178](#pe-0178) |
| <a id="domain-13"></a>**13 Timeout（タイムアウト）**<br>1試行と処理全体の期限は何か。呼出元が諦めた後に更新が確定する経路をどう照合するか。 | [PE-0005](#pe-0005)・[PE-0025](#pe-0025)・[PE-0036](#pe-0036)・[PE-0074](#pe-0074)<br>[PE-0107](#pe-0107)・[PE-0127](#pe-0127) | [PE-0145](#pe-0145)・[PE-0153](#pe-0153)・[PE-0154](#pe-0154)・[PE-0168](#pe-0168)<br>[PE-0169](#pe-0169)・[PE-0172](#pe-0172)・[PE-0177](#pe-0177) |
| <a id="domain-14"></a>**14 Queue（キュー）**<br>投入、取得、結果の永続化のどこで止まったか。滞留、破棄、再開と完了を個別に観測できるか。 | [PE-0006](#pe-0006)・[PE-0010](#pe-0010)・[PE-0014](#pe-0014)・[PE-0037](#pe-0037)<br>[PE-0041](#pe-0041)・[PE-0048](#pe-0048)・[PE-0054](#pe-0054)・[PE-0074](#pe-0074)<br>[PE-0075](#pe-0075)・[PE-0076](#pe-0076)・[PE-0079](#pe-0079)・[PE-0083](#pe-0083)<br>[PE-0085](#pe-0085)・[PE-0093](#pe-0093)・[PE-0094](#pe-0094)・[PE-0100](#pe-0100)<br>[PE-0106](#pe-0106)・[PE-0108](#pe-0108)・[PE-0109](#pe-0109)・[PE-0123](#pe-0123)<br>[PE-0126](#pe-0126)・[PE-0128](#pe-0128) | [PE-0148](#pe-0148)・[PE-0154](#pe-0154)・[PE-0171](#pe-0171)・[PE-0176](#pe-0176) |
| <a id="domain-15"></a>**15 Caching（キャッシュ）**<br>誰が書き、どの閲覧者が再利用できるか。単一フライトの範囲、失効と再生成の競合、全消失後の復帰を試したか。 | [PE-0003](#pe-0003)・[PE-0056](#pe-0056)・[PE-0081](#pe-0081)・[PE-0082](#pe-0082)<br>[PE-0091](#pe-0091)・[PE-0092](#pe-0092)・[PE-0102](#pe-0102)・[PE-0118](#pe-0118)<br>[PE-0120](#pe-0120)・[PE-0124](#pe-0124)・[PE-0125](#pe-0125)・[PE-0127](#pe-0127) | [PE-0135](#pe-0135)・[PE-0136](#pe-0136)・[PE-0137](#pe-0137)・[PE-0138](#pe-0138)<br>[PE-0139](#pe-0139)・[PE-0141](#pe-0141)・[PE-0162](#pe-0162)・[PE-0175](#pe-0175) |
| <a id="domain-16"></a>**16 Billing（課金）**<br>受理数・計量単位・利用権・入金額は何を数えた値か。税・前払・部分返金を元伝票まで戻せるか。 | [PE-0001](#pe-0001)・[PE-0018](#pe-0018)・[PE-0028](#pe-0028)・[PE-0038](#pe-0038)<br>[PE-0041](#pe-0041)・[PE-0042](#pe-0042)・[PE-0043](#pe-0043)・[PE-0044](#pe-0044)<br>[PE-0045](#pe-0045)・[PE-0046](#pe-0046)・[PE-0047](#pe-0047)・[PE-0049](#pe-0049)<br>[PE-0051](#pe-0051)・[PE-0053](#pe-0053)・[PE-0055](#pe-0055)・[PE-0073](#pe-0073)<br>[PE-0086](#pe-0086)・[PE-0087](#pe-0087)・[PE-0101](#pe-0101)・[PE-0103](#pe-0103)<br>[PE-0104](#pe-0104)・[PE-0129](#pe-0129) | [PE-0131](#pe-0131)・[PE-0132](#pe-0132)・[PE-0133](#pe-0133)・[PE-0134](#pe-0134)<br>[PE-0137](#pe-0137)・[PE-0140](#pe-0140)・[PE-0142](#pe-0142)・[PE-0170](#pe-0170) |
| <a id="domain-17"></a>**17 Webhook（Webhook）**<br>署名元と対象が属する組織は同じか。重複・逆順・遅延時に応答と業務状態を区別できるか。 | [PE-0004](#pe-0004)・[PE-0007](#pe-0007)・[PE-0025](#pe-0025)・[PE-0032](#pe-0032)<br>[PE-0038](#pe-0038)・[PE-0048](#pe-0048)・[PE-0049](#pe-0049)・[PE-0086](#pe-0086)<br>[PE-0087](#pe-0087) | 追加なし |
| <a id="domain-18"></a>**18 Observability（可観測性）**<br>どの工程で何件遅れ、何件捨てたか。秘密や本文を記録せず、処理の未反映を見つけられるか。 | [PE-0010](#pe-0010)・[PE-0031](#pe-0031)・[PE-0033](#pe-0033)・[PE-0060](#pe-0060)<br>[PE-0076](#pe-0076)・[PE-0087](#pe-0087)・[PE-0104](#pe-0104)・[PE-0105](#pe-0105)<br>[PE-0107](#pe-0107)・[PE-0108](#pe-0108)・[PE-0109](#pe-0109)・[PE-0125](#pe-0125) | [PE-0151](#pe-0151)・[PE-0153](#pe-0153)・[PE-0170](#pe-0170) |
| <a id="domain-19"></a>**19 Testing（テスト）**<br>入力から最終金額・復元取引までの期待値は独立に算出したか。比較処理自身の副作用を分離したか。 | [PE-0005](#pe-0005)・[PE-0007](#pe-0007)・[PE-0009](#pe-0009)・[PE-0010](#pe-0010)<br>[PE-0022](#pe-0022)・[PE-0024](#pe-0024)・[PE-0025](#pe-0025)・[PE-0026](#pe-0026)<br>[PE-0027](#pe-0027)・[PE-0028](#pe-0028)・[PE-0029](#pe-0029)・[PE-0030](#pe-0030)<br>[PE-0043](#pe-0043)・[PE-0045](#pe-0045)・[PE-0062](#pe-0062)・[PE-0063](#pe-0063)<br>[PE-0098](#pe-0098)・[PE-0101](#pe-0101)・[PE-0103](#pe-0103)・[PE-0109](#pe-0109) | [PE-0131](#pe-0131)・[PE-0132](#pe-0132)・[PE-0136](#pe-0136)・[PE-0139](#pe-0139)<br>[PE-0140](#pe-0140)・[PE-0142](#pe-0142)・[PE-0147](#pe-0147)・[PE-0161](#pe-0161)<br>[PE-0168](#pe-0168)・[PE-0170](#pe-0170)・[PE-0174](#pe-0174)・[PE-0176](#pe-0176) |
| <a id="domain-20"></a>**20 CI/CD（継続的検査・配備）**<br>対象コミットの検査から公開物、実際の配備まで同じ証拠を追えるか。必要な検査が欠ければ停止するか。 | [PE-0003](#pe-0003)・[PE-0010](#pe-0010)・[PE-0037](#pe-0037)・[PE-0068](#pe-0068)<br>[PE-0069](#pe-0069)・[PE-0070](#pe-0070)・[PE-0111](#pe-0111)・[PE-0112](#pe-0112)<br>[PE-0113](#pe-0113)・[PE-0114](#pe-0114)・[PE-0115](#pe-0115)・[PE-0116](#pe-0116)<br>[PE-0130](#pe-0130) | 追加なし |
| <a id="domain-21"></a>**21 Rollback（リリースの切り戻し）**<br>現在の設定で履歴を適用したとき、旧アプリは新しいデータを読めるか。再同期後の版は何か。 | [PE-0065](#pe-0065)・[PE-0066](#pe-0066)・[PE-0067](#pe-0067)・[PE-0088](#pe-0088)<br>[PE-0095](#pe-0095)・[PE-0096](#pe-0096)・[PE-0111](#pe-0111)・[PE-0112](#pe-0112)<br>[PE-0113](#pe-0113) | 追加なし |
| <a id="domain-22"></a>**22 Disaster Recovery（災害復旧）**<br>復元先で業務ロールが読み書きできるか。時点指定の前後、書き手の数、再計算した状態を照合したか。 | [PE-0061](#pe-0061)・[PE-0062](#pe-0062)・[PE-0063](#pe-0063)・[PE-0064](#pe-0064)<br>[PE-0089](#pe-0089)・[PE-0117](#pe-0117)・[PE-0118](#pe-0118) | 追加なし |
| <a id="domain-23"></a>**23 FinOps（原価・予算管理）**<br>誰の何の原価か。見積・予約・試行別単価・観測サービスの計量・分析負荷をどう突き合わせるか。 | [PE-0051](#pe-0051)・[PE-0052](#pe-0052)・[PE-0053](#pe-0053)・[PE-0054](#pe-0054)<br>[PE-0055](#pe-0055)・[PE-0058](#pe-0058)・[PE-0060](#pe-0060)・[PE-0101](#pe-0101)<br>[PE-0102](#pe-0102)・[PE-0103](#pe-0103)・[PE-0104](#pe-0104)・[PE-0124](#pe-0124) | [PE-0152](#pe-0152)・[PE-0170](#pe-0170) |
| <a id="domain-24"></a>**24 Supply Chain Security（供給網の保護）**<br>許可したソース、署名者、来歴の対象、部品表の解析対象、配備するCPUの実体はつながるか。 | [PE-0068](#pe-0068)・[PE-0069](#pe-0069)・[PE-0070](#pe-0070)・[PE-0114](#pe-0114)<br>[PE-0115](#pe-0115)・[PE-0116](#pe-0116) | 追加なし |
| <a id="domain-25"></a>**25 Privacy（個人情報保護）**<br>匿名化・非表示・期限削除・組織廃止で残すものは何か。旧鍵・連携先・派生表・ファイルまで確かめたか。 | [PE-0016](#pe-0016)・[PE-0027](#pe-0027)・[PE-0081](#pe-0081)・[PE-0083](#pe-0083)<br>[PE-0084](#pe-0084)・[PE-0093](#pe-0093)・[PE-0094](#pe-0094)・[PE-0100](#pe-0100)<br>[PE-0103](#pe-0103)・[PE-0105](#pe-0105)・[PE-0106](#pe-0106)・[PE-0107](#pe-0107)<br>[PE-0109](#pe-0109)・[PE-0110](#pe-0110)・[PE-0121](#pe-0121)・[PE-0122](#pe-0122)<br>[PE-0123](#pe-0123) | [PE-0136](#pe-0136)・[PE-0151](#pe-0151) |
| <a id="domain-26"></a>**26 Mobile IAP & Offline**<br>再起動で拾った購入・更新を誰に何回反映するか。旧版から引き継いだ会員、未送信分、購入直前のSKUは一致するか。 | 新設 | [PE-0131](#pe-0131)・[PE-0132](#pe-0132)・[PE-0133](#pe-0133)・[PE-0134](#pe-0134)<br>[PE-0135](#pe-0135)・[PE-0136](#pe-0136)・[PE-0137](#pe-0137)・[PE-0138](#pe-0138)<br>[PE-0139](#pe-0139)・[PE-0140](#pe-0140)・[PE-0141](#pe-0141)・[PE-0142](#pe-0142) |
| <a id="domain-27"></a>**27 AI App Security & OWASP AISVS**<br>文書やモデルが選んだ宛先・検索対象・ツールを最終的に誰が許可するか。出力の再試行で権限や予算は広がらないか。 | 新設 | [PE-0143](#pe-0143)・[PE-0144](#pe-0144)・[PE-0145](#pe-0145)・[PE-0146](#pe-0146)<br>[PE-0147](#pe-0147)・[PE-0148](#pe-0148)・[PE-0149](#pe-0149)・[PE-0150](#pe-0150)<br>[PE-0151](#pe-0151)・[PE-0152](#pe-0152)・[PE-0153](#pe-0153)・[PE-0154](#pe-0154) |
| <a id="domain-28"></a>**28 Supabase & PostgreSQL RLS**<br>認証の強度や組織が変わった後、同じ接続と署名URLでどの行・オブジェクトが読めるか。誰のロールで書けるか。 | 新設 | [PE-0155](#pe-0155)・[PE-0156](#pe-0156)・[PE-0157](#pe-0157)・[PE-0158](#pe-0158)<br>[PE-0159](#pe-0159)・[PE-0160](#pe-0160)・[PE-0161](#pe-0161)・[PE-0162](#pe-0162)<br>[PE-0163](#pe-0163)・[PE-0164](#pe-0164)・[PE-0165](#pe-0165)・[PE-0166](#pe-0166) |
| <a id="domain-29"></a>**29 Realtime Voice & WebSocket**<br>割り込み・再接続で何を止め、何を引き継ぐか。発話、業務結果、購読、実費の四つはそれぞれ収束したか。 | 新設 | [PE-0167](#pe-0167)・[PE-0168](#pe-0168)・[PE-0169](#pe-0169)・[PE-0170](#pe-0170)<br>[PE-0171](#pe-0171)・[PE-0172](#pe-0172)・[PE-0173](#pe-0173)・[PE-0174](#pe-0174)<br>[PE-0175](#pe-0175)・[PE-0176](#pe-0176)・[PE-0177](#pe-0177)・[PE-0178](#pe-0178) |

### Webの切り戻し・災害復旧・原価・供給網で残る実測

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

<a id="failures"></a>

## 公式Security Advisory 681件を「守る境界」で読む

**認証・認可・失効が258件（37.9%）で最多。** CriticalとHighの計212件では、権限に関する77件と入力解釈に関する66件で143件（67.5%）を占める。Wave 4だけでも権限が17/32件。ログイン後に選び直すDataset、署名付き要求から決まる操作、接続が続いている間の購読までをレビュー範囲に入れる。

1件は1つの `ghsa_id`。複数の影響を扱う公表も、主に守る境界を一つ選んで数えた。深刻度は保存データの値、境界は本書の編集分類。事例はPR・テスト・公表を組み合わせた教材で、件数をGHSAと足し合わせない。Discourseだけで346件を占める。収録期間、規模、公表方針の異なるOSSの安全性や障害発生率を比較する指標には使えない。

### 18リポジトリ × 7境界

| リポジトリと記録 | B1 権限 | B2 秘密 | B3 接続 | B4 保存 | B5 解釈 | B6 出力 | B7 共有・負荷 | 計 | 集計元 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [Zulip](../records/zulip_advisories_55_analysis.md) | 35 | 1 | 4 | 6 | 5 | 2 | 2 | 55 | [JSON](../../data/candidates/zulip_advisories.json) |
| [Healthchecks](../records/healthchecks_deep_10.md) | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | [保存DB](../../data/lab.sqlite)・[公式公表](https://github.com/healthchecks/healthchecks/security/advisories/GHSA-frxj-v529-jv6w) |
| [Papermark](../records/papermark_deep_10.md) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | [保存DB](../../data/lab.sqlite) |
| [Lago](../records/lago_billing_10.md) | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | [JSON](../../data/candidates/wave2_lago_advisories.json) |
| [LiteLLM](../records/litellm_finops_10.md) | 10 | 6 | 3 | 3 | 7 | 0 | 2 | 31 | [JSON](../../data/candidates/wave2_litellm_advisories.json) |
| [CloudNativePG](../records/cloudnativepg_dr_supplychain_10.md) | 2 | 1 | 0 | 0 | 1 | 0 | 0 | 4 | [JSON](../../data/candidates/wave2_cloudnative-pg_advisories.json) |
| [Postiz](../records/postiz_queue_oauth_10.md) | 9 | 5 | 8 | 3 | 6 | 0 | 1 | 32 | [JSON](../../data/candidates/wave2_postiz_advisories.json) |
| **Wave 1〜2** | **58** | **13** | **15** | **12** | **19** | **3** | **5** | **125** |  |
| [Ghost](../records/ghost_mature_saas_10.md) | 31 | 3 | 12 | 12 | 30 | 3 | 5 | 96 | [JSON](../../data/candidates/wave3_ghost_advisories.json) |
| [Discourse](../records/discourse_security_cache_10.md) | 123 | 2 | 21 | 8 | 77 | 56 | 59 | 346 | [JSON](../../data/candidates/wave3_discourse_advisories.json) |
| [Langfuse](../records/langfuse_finops_observability_10.md) | 3 | 1 | 0 | 0 | 0 | 0 | 0 | 4 | [JSON](../../data/candidates/wave3_langfuse_advisories.json) |
| [Argo CD](../records/argocd_rollback_supplychain_10.md) | 25 | 11 | 1 | 9 | 13 | 2 | 15 | 76 | [JSON](../../data/candidates/wave3_argo-cd_advisories.json) |
| [Plausible](../records/plausible_privacy_clickhouse_10.md) | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 2 | [JSON](../../data/candidates/wave3_plausible_advisories.json) |
| **Wave 3** | **183** | **17** | **34** | **29** | **121** | **61** | **79** | **524** |  |
| **v2.0 累計** | **241** | **30** | **49** | **41** | **140** | **64** | **84** | **649** |  |
| [RevenueCat iOS](../records/revenuecat_mobile_iap_12.md) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | [JSON](../../data/candidates/wave4_revenuecat-ios_advisories.json) |
| [Dify](../records/dify_ai_app_security_12.md) | 10 | 2 | 3 | 0 | 5 | 1 | 1 | 22 | [JSON](../../data/candidates/wave4_dify_advisories.json) |
| [Supabase Auth](../records/supabase_auth_storage_rls_12.md) | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 4 | [JSON](../../data/candidates/wave4_supabase-auth_advisories.json) |
| [Supabase Storage](../records/supabase_auth_storage_rls_12.md) | 4 | 1 | 0 | 0 | 0 | 0 | 0 | 5 | [JSON](../../data/candidates/wave4_supabase-storage_advisories.json) |
| [LiveKit Agents](../records/livekit_realtime_voice_12.md) | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | [JSON](../../data/candidates/wave4_livekit-agents_advisories.json) |
| [LiveKit Server](../records/livekit_realtime_voice_12.md) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | [JSON](../../data/candidates/wave4_livekit-server_advisories.json) |
| **Wave 4** | **17** | **4** | **4** | **0** | **5** | **1** | **1** | **32** |  |
| **v3.0 累計** | **258** | **34** | **53** | **41** | **145** | **65** | **85** | **681** |  |

### 境界別の深刻度

| 守る境界 | Critical | High | Medium | Low | 合計 | 構成比 | レビューで照合するもの |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| B1 権限・認証・失効 | 17 | 60 | 153 | 28 | 258 | 37.9% | 権限変更後にも読めた行、更新・購読・再入室の可否 |
| B2 秘密・資格情報・引換証明 | 5 | 7 | 19 | 3 | 34 | 5.0% | ログや応答に残った再利用可能な値、署名の有効期間 |
| B3 外部接続先・遷移先 | 0 | 12 | 31 | 10 | 53 | 7.8% | 定義取得・転送後の接続先、認証リンクの宛先、埋込み元 |
| B4 ファイル・保存領域 | 7 | 12 | 20 | 2 | 41 | 6.0% | 展開・保存・復元時の実際の格納先と読める範囲 |
| B5 入力の解釈・実行の隔離 | 12 | 54 | 59 | 20 | 145 | 21.3% | 表示や評価の直前にデータが命令へ変わる箇所、拒否後の実行数 |
| B6 公開応答・出力項目 | 0 | 4 | 45 | 16 | 65 | 9.5% | 余分な応答項目、登録の有無で変化する文言・遷移 |
| B7 共有状態・資源の消費 | 1 | 21 | 52 | 11 | 85 | 12.5% | 主体間の混在、重複消費、処理量・待ち行列の最大値 |
| **全体** | 42 | 170 | 379 | 90 | 681 | 100% | 各行の比率は小数第1位に丸めた。 |

### 母集団と分類の決め方

- **保存範囲**　公表日は2021年3月2日〜2026年12月10日（UTC）。2026年12月12日に手元の16本のJSONと[SQLite](../../data/lab.sqlite)を照合した。JSONの680件とDBの56件のうち55件は双方にあるZulipで、深刻度も一致した。DBからはHealthchecksの1件を加え、**680 ＋ 56 − 55 ＝ 681**。PapermarkはDBで0行、RevenueCat iOS・LiveKit Serverは空配列。未修正件数や脆弱性の不存在は判断できない。
- **分類の連続性**　[v2.0](production_engineering_bible_v2.0.md#failures)の649件はIDの順序とリポジトリ別の全セルを照合して維持した。過去の判断例では、非公開統計の権限漏れをB1、SMTP秘密の露出をB2、匿名キャッシュでの混在をB7に置いた。
- **Wave 4**　Difyで件数を他組織から読めるA04は、対象テナントの認可が欠けるためB1。A10は応答差からの推測でB6。A22の埋込み元は従来のB3。Supabase Storageでは署名の寿命をB2、意図と異なる操作を許す問題をB1に分けた。保存先がファイルでも、主因が権限ならB1、表示時の再解釈ならB5に置く。LiveKit Agentsの鍵露出は[別の修正PR](https://github.com/livekit/agents/pull/6740)で、[PE-0169](#pe-0169)の接続交代と同じ修正として扱わない。

<details>
<summary>Wave 4の32件を公式IDから引く</summary>

| 記録 | 公式ID | 深刻度 | 境界 | 分類対象 |
| --- | --- | --- | --- | --- |
| Dify A01 | [GHSA-6j8g-rp8v-55vr](https://github.com/langgenius/dify/security/advisories/GHSA-6j8g-rp8v-55vr) | Medium | B7 | IP単位の制限枠 |
| Dify A02 | [GHSA-ccrj-frp2-c945](https://github.com/langgenius/dify/security/advisories/GHSA-ccrj-frp2-c945) | High | B1 | MCP更新の対象アプリ |
| Dify A03 | [GHSA-9c9q-5rj5-mjj2](https://github.com/langgenius/dify/security/advisories/GHSA-9c9q-5rj5-mjj2) | High | B1 | 文書プレビューの所属 |
| Dify A04 | [GHSA-fj5w-7rc8-3f3f](https://github.com/langgenius/dify/security/advisories/GHSA-fj5w-7rc8-3f3f) | Medium | B1 | 利用件数の所属 |
| Dify A05 | [GHSA-5vmp-5q9h-hmr7](https://github.com/langgenius/dify/security/advisories/GHSA-5vmp-5q9h-hmr7) | High | B1 | 接続設定の所属 |
| Dify A06 | [GHSA-qqjx-5h5w-x5vj](https://github.com/langgenius/dify/security/advisories/GHSA-qqjx-5h5w-x5vj) | High | B5 | チャット図表の解釈 |
| Dify A07 | [GHSA-qpv6-75c2-75h4](https://github.com/langgenius/dify/security/advisories/GHSA-qpv6-75c2-75h4) | Medium | B5 | 保存済み回答の解釈 |
| Dify A08 | [GHSA-phpv-94hg-fv9g](https://github.com/langgenius/dify/security/advisories/GHSA-phpv-94hg-fv9g) | High | B2 | 設定応答に含むAPIキー |
| Dify A09 | [GHSA-cg94-8v83-7hjj](https://github.com/langgenius/dify/security/advisories/GHSA-cg94-8v83-7hjj) | Medium | B5 | SVGの能動的解釈 |
| Dify A10 | [GHSA-9qpf-wcv3-w3qx](https://github.com/langgenius/dify/security/advisories/GHSA-9qpf-wcv3-w3qx) | Low | B6 | 登録状況の推測 |
| Dify A11 | [GHSA-fxq3-hh7x-c63p](https://github.com/langgenius/dify/security/advisories/GHSA-fxq3-hh7x-c63p) | Medium | B1 | 会話削除の権限 |
| Dify A12 | [GHSA-jg5j-c9pq-w894](https://github.com/langgenius/dify/security/advisories/GHSA-jg5j-c9pq-w894) | Medium | B1 | ログ照会の権限 |
| Dify A13 | [GHSA-9jch-j9qf-vqfw](https://github.com/langgenius/dify/security/advisories/GHSA-9jch-j9qf-vqfw) | High | B5 | OAuth画面での解釈 |
| Dify A14 | [GHSA-8235-vv5j-mmvg](https://github.com/langgenius/dify/security/advisories/GHSA-8235-vv5j-mmvg) | High | B3 | 外部ファイルの取得先 |
| Dify A15 | [GHSA-fw4f-cghv-2v33](https://github.com/langgenius/dify/security/advisories/GHSA-fw4f-cghv-2v33) | Medium | B2 | APIキーの予測耐性 |
| Dify A16 | [GHSA-grmh-ww4v-5cgj](https://github.com/langgenius/dify/security/advisories/GHSA-grmh-ww4v-5cgj) | Medium | B5 | 表示時の解釈 |
| Dify A17 | [GHSA-cg9f-q34p-p9h3](https://github.com/langgenius/dify/security/advisories/GHSA-cg9f-q34p-p9h3) | Low | B3 | 拡張機能の接続先 |
| Dify A18 | [GHSA-6pw4-jqhv-3626](https://github.com/langgenius/dify/security/advisories/GHSA-6pw4-jqhv-3626) | High | B1 | オーケストレーション権限 |
| Dify A19 | [GHSA-jp6m-v4gw-5vgp](https://github.com/langgenius/dify/security/advisories/GHSA-jp6m-v4gw-5vgp) | Medium | B1 | 構成の書出し権限 |
| Dify A20 | [GHSA-hqcx-598m-pjq4](https://github.com/langgenius/dify/security/advisories/GHSA-hqcx-598m-pjq4) | Medium | B1 | 公開状態の変更権限 |
| Dify A21 | [GHSA-gg5w-m2vw-vmmj](https://github.com/langgenius/dify/security/advisories/GHSA-gg5w-m2vw-vmmj) | Medium | B1 | アプリ編集権限 |
| Dify A22 | [GHSA-jhgq-cx3f-vj5p](https://github.com/langgenius/dify/security/advisories/GHSA-jhgq-cx3f-vj5p) | Low | B3 | フレームの埋込み元 |
| Supabase Auth | [GHSA-v36f-qvww-8w8m](https://github.com/supabase/auth/security/advisories/GHSA-v36f-qvww-8w8m) | Medium | B1 | 外部IDの発行者 |
| Supabase Auth | [GHSA-3529-5m8x-rpv3](https://github.com/supabase/auth/security/advisories/GHSA-3529-5m8x-rpv3) | High | B3 | 認証メールの遷移先 |
| Supabase Auth | [GHSA-9wqv-qhrh-87f4](https://github.com/supabase/auth/security/advisories/GHSA-9wqv-qhrh-87f4) | Medium | B1 | OIDC発行者の信頼 |
| Supabase Auth | [GHSA-5hvv-9cqv-894r](https://github.com/supabase/auth/security/advisories/GHSA-5hvv-9cqv-894r) | High | B1 | 外部応答とアカウントの対応 |
| Supabase Storage | [GHSA-fgvp-cqg6-q8h2](https://github.com/supabase/storage/security/advisories/GHSA-fgvp-cqg6-q8h2) | Critical | B1 | DB実効ロール |
| Supabase Storage | [GHSA-2p28-q2vx-mw6w](https://github.com/supabase/storage/security/advisories/GHSA-2p28-q2vx-mw6w) | Medium | B2 | 署名を再利用できる時間 |
| Supabase Storage | [GHSA-8rrf-w776-x75g](https://github.com/supabase/storage/security/advisories/GHSA-8rrf-w776-x75g) | Critical | B1 | 再開操作の認可 |
| Supabase Storage | [GHSA-3m3f-pjv4-x2fp](https://github.com/supabase/storage/security/advisories/GHSA-3m3f-pjv4-x2fp) | High | B1 | 委任した操作の範囲 |
| Supabase Storage | [GHSA-67rp-h2mf-ph72](https://github.com/supabase/storage/security/advisories/GHSA-67rp-h2mf-ph72) | Critical | B1 | 分析ファイルのサービス権限 |
| LiveKit Agents | [GHSA-q77r-q2p5-68vf](https://github.com/livekit/agents/security/advisories/GHSA-q77r-q2p5-68vf) | Medium | B2 | ログに残るプラグイン鍵 |

</details>

<details>
<summary>681件の境界・深刻度・重複を再集計するPython</summary>

`oss-production-lab` 直下で通常のPython 3を使う。数字列は各ファイルの配列順で、1桁が1件の境界番号。DBのみの2リポジトリは実際の行を読む。先頭649 IDのハッシュを旧版と比較し、さらに全件のID・境界・深刻度を順序込みで検査する。ファイルが更新された場合はID別に対応を作り直す。

```python
from collections import Counter
from pathlib import Path
import hashlib, json, sqlite3

mapping = {
    "zulip_advisories.json": "1133444411111351117111114115511611161111511413111151217",
    "healthchecks": "6",
    "papermark": "",
    "wave2_lago_advisories.json": "11",
    "wave2_litellm_advisories.json": "2112423734431151251725155551211",
    "wave2_cloudnative-pg_advisories.json": "1521",
    "wave2_postiz_advisories.json": "75551125114121224111553433332333",
    "wave3_ghost_advisories.json": (
        "71515163751171117755543354155554411111161154541121111135"
        "5411543543253553336455155511353145541525"
    ),
    "wave3_discourse_advisories.json": (
        "11111661177111175555554534174441161111156616611121116466"
        "15555655561555531116153553353555173111511641111211316611"
        "61133151561166315111115111635111556161111656111511111611"
        "71111613661151711117555155157513717755517167511575117677"
        "77563577371653757761171517177775577717555617755733536577"
        "77666611775671756561766511677314777516156766716667177571"
        "5565615655"
    ),
    "wave3_langfuse_advisories.json": "2111",
    "wave3_argo-cd_advisories.json": (
        "55457251715254123212771777177717161217111552272711111414"
        "17455151414442521651"
    ),
    "wave3_plausible_advisories.json": "51",
    "wave4_revenuecat-ios_advisories.json": "",
    "wave4_dify_advisories.json": "7111155256115325311113",
    "wave4_supabase-auth_advisories.json": "1311",
    "wave4_supabase-storage_advisories.json": "12111",
    "wave4_livekit-agents_advisories.json": "2",
    "wave4_livekit-server_advisories.json": "",
}
files = Path("data/candidates")
assert {p.name for p in files.glob("*_advisories.json")} == {
    k for k in mapping if k.endswith(".json")
}
db = sqlite3.connect("file:data/lab.sqlite?mode=ro", uri=True)
sql = "SELECT repo_id, ghsa_id, severity, raw_json FROM security_advisories"
stored = list(db.execute(sql))
assert {r[0] for r in db.execute("SELECT repo_id FROM repos")} == {
    "zulip", "healthchecks", "papermark"
}
db.close()
sqlite_ids = {}
for repo, gh, level, raw in stored:
    r = json.loads(raw)
    assert (gh, level) == (r["ghsa_id"], r["severity"])
    assert gh not in sqlite_ids
    sqlite_ids[gh] = (repo, level)

levels = ("critical", "high", "medium", "low")
matrix = Counter()
ids, lines, from_json, waves = [], [], {}, Counter()
for file, codes in mapping.items():
    if file.endswith(".json"):
        data = json.loads((files / file).read_text(encoding="utf-8"))
        assert isinstance(data, list)
        for r in data:
            gh = r["ghsa_id"]
            assert gh not in from_json
            from_json[gh] = (file, r["severity"])
    else:
        data = [json.loads(x[3]) for x in stored if x[0] == file]
    assert len(codes) == len(data)
    wave = int(file[4]) if file.startswith("wave") else 1
    waves[wave] += len(data)
    for r, code in zip(data, codes):
        gh, level = r["ghsa_id"], r["severity"].lower()
        assert gh.startswith("GHSA-") and code in "1234567" and level in levels
        ids.append(gh)
        lines.append(f"{gh} {code} {level}")
        matrix[code, level] += 1
    print(file, [codes.count(i) for i in "1234567"], len(data))

common = from_json.keys() & sqlite_ids.keys()
assert len(from_json) == 680 and len(sqlite_ids) == 56 and len(common) == 55
assert all(sqlite_ids[g][0] == "zulip" and
           from_json[g] == ("zulip_advisories.json", sqlite_ids[g][1]) for g in common)
assert sqlite_ids.keys() - common == {"GHSA-frxj-v529-jv6w"}
assert waves == {1: 56, 2: 69, 3: 524, 4: 32}
assert len(ids) == len(set(ids)) == 681
assert set(ids) == from_json.keys() | sqlite_ids.keys()
assert hashlib.sha256("\n".join(ids[:649]).encode()).hexdigest() == "6796cdc8d85e47bb757078edb1b3b4793a44bedbd49ec5456e7c8171fedbe1aa"
assert hashlib.sha256("\n".join(lines).encode()).hexdigest() == "c6dd73069b5fccfa2d5e14643bc5d1831f6b51a37b8f90c96a7f9a6c9bf4a4e8"
grid = [[matrix[i, s] for s in levels] for i in "1234567"]
assert list(map(sum, grid)) == [258, 34, 53, 41, 145, 65, 85]
assert list(map(sum, zip(*grid))) == [42, 170, 379, 90]
for i, values in enumerate(grid, 1):
    print(f"B{i}", values, sum(values))
print("ユニークGHSA", len(set(ids)), "二重計上", len(ids) - len(set(ids)))
```

</details>

<a id="principles"></a>

## Web・Mobile・AI・Realtimeを横断する普遍原則（18項目）

1. **使う直前に認可する。** ログイン後に選び直した対象を、現在の主体・組織・操作で再評価する。検索、代理実行、再試行、購読の登録完了時にも同じ問いを置く。 [PE-0001](#pe-0001)・[PE-0040](#pe-0040)・[PE-0059](#pe-0059)・[PE-0110](#pe-0110)・[PE-0144](#pe-0144)・[PE-0147](#pe-0147)・[PE-0174](#pe-0174)
2. **失効の時刻を経路ごとに測る。** 降格後に古い鍵・一覧・署名URL・接続を使い、最後に読めた時刻を記録する。失効の保存が未確認なら完了の表示を保留する。 [PE-0003](#pe-0003)・[PE-0013](#pe-0013)・[PE-0090](#pe-0090)・[PE-0159](#pe-0159)・[PE-0162](#pe-0162)・[PE-0173](#pe-0173)
3. **内容を解釈する地点で検査する。** 値をテンプレート・SQL・図表の構文と分離する。保存や共有の後でも、元のデータが命令に変わる箇所を残さない。 [PE-0019](#pe-0019)・[PE-0098](#pe-0098)・[PE-0130](#pe-0130)・[PE-0149](#pe-0149)・[PE-0150](#pe-0150)
4. **再送と競合を分ける。** 一つの取引を二度受けたら元の結果を返す。異なる二取引が最後の枠を争うなら、制約か予約で一方を確定させる。 [PE-0009](#pe-0009)・[PE-0044](#pe-0044)・[PE-0052](#pe-0052)・[PE-0086](#pe-0086)・[PE-0131](#pe-0131)・[PE-0152](#pe-0152)
5. **外部の結果が分からない状態を記録する。** 受付・外部確定・通知・清掃に別の記録を置く。応答消失時は操作IDで照合し、確定した効果を残して未完了分から再開する。 [PE-0037](#pe-0037)・[PE-0048](#pe-0048)・[PE-0074](#pe-0074)・[PE-0087](#pe-0087)・[PE-0134](#pe-0134)・[PE-0154](#pe-0154)・[PE-0164](#pe-0164)
6. **待機に上限を置き、小さな仕事を通す。** ロックやDB接続を返してから時間のかかる処理に移る。キュー満杯や停滞を想定し、捨てた通知から状態を再構成できるか確かめる。 [PE-0004](#pe-0004)・[PE-0005](#pe-0005)・[PE-0025](#pe-0025)・[PE-0108](#pe-0108)・[PE-0138](#pe-0138)・[PE-0153](#pe-0153)・[PE-0176](#pe-0176)
7. **共有できる結果の範囲を決める。** 閲覧者・要求集合・世代を確認して計算を共有する。古い処理を後で完了させても、現在のキャッシュを上書きせず各人の結果だけを返す。 [PE-0082](#pe-0082)・[PE-0091](#pe-0091)・[PE-0092](#pe-0092)・[PE-0124](#pe-0124)・[PE-0137](#pe-0137)・[PE-0139](#pe-0139)
8. **金銭と利用権を元取引に戻す。** 計量・注文・決済・付与を別々に数える。税、返金、充当の累計は元伝票と突き合わせる。商品の再表示や通知の受理で利用権を増やさない。 [PE-0028](#pe-0028)・[PE-0042](#pe-0042)・[PE-0045](#pe-0045)・[PE-0046](#pe-0046)・[PE-0086](#pe-0086)・[PE-0132](#pe-0132)・[PE-0141](#pe-0141)
9. **予算は予約し、実試行で精算する。** 送信前に共有枠を確保し、失敗・代替を含む試行量を価格版に結ぶ。内訳を二重に加えず、接続秒・音声秒・トークンを別メーターで追う。 [PE-0052](#pe-0052)・[PE-0053](#pe-0053)・[PE-0055](#pe-0055)・[PE-0101](#pe-0101)・[PE-0104](#pe-0104)・[PE-0152](#pe-0152)・[PE-0170](#pe-0170)
10. **消せる単位で収集する。** 識別子、原本、派生物、請求根拠、書出しを分けて保持期限を置く。バックアップからの復帰後も削除対象を識別できるようにする。 [PE-0016](#pe-0016)・[PE-0083](#pe-0083)・[PE-0093](#pe-0093)・[PE-0105](#pe-0105)・[PE-0106](#pe-0106)・[PE-0121](#pe-0121)・[PE-0123](#pe-0123)
11. **欠損を検出できる最小の記録を残す。** 処理別に受理・保留・破棄・確定を数える。診断に必要なIDを保護し、秘密や会話本文を検索語、配信、観測ログへ複製しない。 [PE-0060](#pe-0060)・[PE-0076](#pe-0076)・[PE-0107](#pe-0107)・[PE-0126](#pe-0126)・[PE-0151](#pe-0151)・[PE-0169](#pe-0169)
12. **旧版が読める最後の状態を決める。** 移行を拡張・書換え・撤去に分け、旧アプリ、旧ワーカー、更新を待つ端末で再読する。不可逆点を越えた場合の前進修正と差分回収を用意する。 [PE-0024](#pe-0024)・[PE-0034](#pe-0034)・[PE-0065](#pe-0065)・[PE-0088](#pe-0088)・[PE-0096](#pe-0096)・[PE-0111](#pe-0111)・[PE-0136](#pe-0136)
13. **復旧は業務取引で判定する。** 隔離先で境界時刻の前後を照合し、業務ロールで読み書きする。唯一の書き手と同期再開後の稼働版を確認し、欠損と再開までの時間を測る。 [PE-0061](#pe-0061)・[PE-0062](#pe-0062)・[PE-0063](#pe-0063)・[PE-0089](#pe-0089)・[PE-0112](#pe-0112)・[PE-0117](#pe-0117)・[PE-0118](#pe-0118)
14. **検査結果を配備物に結び付ける。** 対象SHA、固定した入力、署名者、来歴、SBOM、配備するダイジェストを追う。別の成果物の正しい署名でも通らないことを試す。 [PE-0010](#pe-0010)・[PE-0068](#pe-0068)・[PE-0069](#pe-0069)・[PE-0070](#pe-0070)・[PE-0114](#pe-0114)・[PE-0115](#pe-0115)・[PE-0116](#pe-0116)
15. **要求を始めた人と今表示する人を区別する。** 処理開始時の主体と世代を保存し、戻り値の保存先・通知先をそれぞれ再確認する。遅着した結果が次の利用者や別の接続へ渡る経路を閉じる。 [PE-0013](#pe-0013)・[PE-0036](#pe-0036)・[PE-0137](#pe-0137)・[PE-0161](#pe-0161)・[PE-0177](#pe-0177)
16. **委任する操作と実行環境を制限する。** 外部データやモデルは操作の候補を返せる。接続先、ファイル、許可する操作、予算は実行側で絞る。定義取得と本実行の両方に適用する。 [PE-0032](#pe-0032)・[PE-0078](#pe-0078)・[PE-0143](#pe-0143)・[PE-0145](#pe-0145)・[PE-0165](#pe-0165)・[PE-0166](#pe-0166)
17. **生存と進捗を別の時計で測る。** 受信が続いても目的の結果が届かない状態を作る。接続、初出力、利用者に届く初音、処理完了を分け、再試行にも共通の終了時刻を持たせる。 [PE-0025](#pe-0025)・[PE-0127](#pe-0127)・[PE-0140](#pe-0140)・[PE-0153](#pe-0153)・[PE-0168](#pe-0168)・[PE-0169](#pe-0169)
18. **中断したものだけを止める。** 停止の要求、実行側の確認、確定済みの結果、端末での再生を分ける。終了後に空き枠や遅い応答が届いても、終了済みの仕事を再開させない。 [PE-0075](#pe-0075)・[PE-0128](#pe-0128)・[PE-0154](#pe-0154)・[PE-0167](#pe-0167)・[PE-0171](#pe-0171)・[PE-0172](#pe-0172)・[PE-0178](#pe-0178)

<a id="ledger"></a>

## 178事例の出典台帳

PE番号は判断を追跡する単位。各行の一次出典は公開PR、コミット、コード、試験または公式公表。異なる固定版の挙動は併記している。上流試験を読んだ範囲と、調査時に限定実行した範囲は各記録を参照。統合作業では実請求、実障害からの復旧、各OSSの本番稼働や外部サービスとの通し試験は行っていない。

### リポジトリから事例を引く

Wave 1の[共通事例10件](#pe-0001)は所属する3製品に振り分けた。例えばPapermarkの12件は、共通事例の2件と個別調査の10件からなる。

| 調査対象 | GitHubリポジトリ | 共通事例 | 個別調査 | 計 |
| --- | --- | --- | --- | ---: |
| Zulip | `zulip/zulip` | [PE-0002](#pe-0002)・[PE-0008](#pe-0008)・[PE-0009](#pe-0009)・[PE-0010](#pe-0010) | [PE-0011](#pe-0011)〜[PE-0020](#pe-0020) | 14 |
| Healthchecks | `healthchecks/healthchecks` | [PE-0004](#pe-0004)・[PE-0005](#pe-0005)・[PE-0006](#pe-0006)・[PE-0007](#pe-0007) | [PE-0021](#pe-0021)〜[PE-0030](#pe-0030) | 14 |
| Papermark | `papermark/papermark` | [PE-0001](#pe-0001)・[PE-0003](#pe-0003) | [PE-0031](#pe-0031)〜[PE-0040](#pe-0040) | 12 |
| Lago | `getlago/lago-api` | — | [PE-0041](#pe-0041)〜[PE-0050](#pe-0050) | 10 |
| LiteLLM | `BerriAI/litellm` | — | [PE-0051](#pe-0051)〜[PE-0060](#pe-0060) | 10 |
| CloudNativePG | `cloudnative-pg/cloudnative-pg` | — | [PE-0061](#pe-0061)〜[PE-0070](#pe-0070) | 10 |
| Postiz | `gitroomhq/postiz-app` | — | [PE-0071](#pe-0071)〜[PE-0080](#pe-0080) | 10 |
| Ghost | `TryGhost/Ghost` | — | [PE-0081](#pe-0081)〜[PE-0090](#pe-0090) | 10 |
| Discourse | `discourse/discourse` | — | [PE-0091](#pe-0091)〜[PE-0100](#pe-0100) | 10 |
| Langfuse | `langfuse/langfuse` | — | [PE-0101](#pe-0101)〜[PE-0110](#pe-0110) | 10 |
| Argo CD | `argoproj/argo-cd` | — | [PE-0111](#pe-0111)〜[PE-0120](#pe-0120) | 10 |
| Plausible | `plausible/analytics` | — | [PE-0121](#pe-0121)〜[PE-0130](#pe-0130) | 10 |
| RevenueCat iOS | `RevenueCat/purchases-ios` | — | [PE-0131](#pe-0131)〜[PE-0142](#pe-0142) | 12 |
| Dify | `langgenius/dify` | — | [PE-0143](#pe-0143)〜[PE-0154](#pe-0154) | 12 |
| Supabase Auth | `supabase/auth` | — | [PE-0155](#pe-0155)〜[PE-0160](#pe-0160) | 6 |
| Supabase Storage | `supabase/storage` | — | [PE-0161](#pe-0161)〜[PE-0166](#pe-0166) | 6 |
| LiveKit Agents | `livekit/agents` | — | [PE-0167](#pe-0167)〜[PE-0172](#pe-0172) | 6 |
| LiveKit Server | `livekit/livekit` | — | [PE-0173](#pe-0173)〜[PE-0178](#pe-0178) | 6 |
| **18リポジトリ** | 16 OSS | 10 | 168 | **178** |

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

### RevenueCat　0131〜0142

[調査記録と検証範囲](../records/revenuecat_mobile_iap_12.md) ／ [26 Mobile IAP & Offline](#domain-26) ／ [チェックリスト](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#check-mobile) ／ [Q41〜43](../drills/review_drill_v3.0_52q.md#q41) ／ [領域比較へ戻る](#coverage)

iOS SDKの固定版。0131・0132・0140はテストのみの変更。XCTest、実端末、Apple Sandbox、実課金、Androidでの同等性は未確認。

| PE番号 | リポジトリ | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
| <a id="pe-0131"></a>PE-0131 | RevenueCat iOS | SK1の結合試験は完了要求のログ回数を固定せず、取引IDと商品IDが未完了キューから消えることも調べる。提供台帳に一度だけ反映されたかは別に照合する。 | [PR #8270](https://github.com/RevenueCat/purchases-ios/pull/8270)・[BaseStoreKitIntegrationTests+Verification.swift L165](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Tests/BackendIntegrationTests/Helpers/BaseStoreKitIntegrationTests%2BVerification.swift#L165-L188)<br>[BaseStoreKitIntegrationTests+Verification.swift L36](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Tests/BackendIntegrationTests/Helpers/BaseStoreKitIntegrationTests%2BVerification.swift#L36-L48)・[TransactionPoster.swift L233](https://github.com/RevenueCat/purchases-ios/blob/11db169874c04042f0e1e6be5f5de1d58c2f2520/Sources/Purchasing/Purchases/TransactionPoster.swift#L233-L285) |
| <a id="pe-0132"></a>PE-0132 | RevenueCat iOS | サーバー停止中の購入と更新を2取引として列挙し、復帰後に権限と未完了ゼロを確かめる。POST投入のログでは更新IDごとの受理まで分からない。 | [PR #8224](https://github.com/RevenueCat/purchases-ios/pull/8224)・[OfflineStoreKitIntegrationTests.swift L342](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/BackendIntegrationTests/OfflineStoreKitIntegrationTests.swift#L342-L396)<br>[OfflineStoreKitIntegrationTests.swift L163](https://github.com/RevenueCat/purchases-ios/blob/0dfc773979e6d0af57561373fa2898eda91f3613/Tests/BackendIntegrationTests/OfflineStoreKitIntegrationTests.swift#L163-L172) |
| <a id="pe-0133"></a>PE-0133 | RevenueCat iOS | Observer Modeで送信中の取引を除外し、特定の拒否だけ5分待つ。保存するのは取引IDと再試行時刻の1組で、過去の全取引を記録する台帳とは役割が違う。 | [PR #8142](https://github.com/RevenueCat/purchases-ios/pull/8142)・[StoreKit2ObserverModePurchaseDetector.swift L67](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Sources/Purchasing/StoreKit2/Observer%20Mode/StoreKit2ObserverModePurchaseDetector.swift#L67-L122)<br>[DeviceCache.swift L566](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Sources/Caching/DeviceCache.swift#L566-L581)・[StoreKit2ObserverModePurchaseDetectorTests.swift L115](https://github.com/RevenueCat/purchases-ios/blob/1bae5cf915905007ca81c643c3521b589c6e552a/Tests/StoreKitUnitTests/StoreKit2/StoreKit2ObserverModePurchaseDetectorTests.swift#L115) |
| <a id="pe-0134"></a>PE-0134 | RevenueCat iOS | 起動・前景復帰で購入時の保存情報を再送する。開始時の会員を取り込み、重なる処理を抑える。通信に失敗した2件を両方試し、どちらも消さない上流試験がある。 | [PR #6073](https://github.com/RevenueCat/purchases-ios/pull/6073)・[PurchasesOrchestrator.swift L948](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Sources/Purchasing/Purchases/PurchasesOrchestrator.swift#L948-L989)<br>[TransactionPoster.swift L416](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Sources/Purchasing/Purchases/TransactionPoster.swift#L416-L428)・[TransactionPosterTests.swift L1309](https://github.com/RevenueCat/purchases-ios/blob/5f9143563cb4a58e80a7e2905d3c01b5df15e815/Tests/UnitTests/Purchasing/Purchases/TransactionPosterTests.swift#L1309) |
| <a id="pe-0135"></a>PE-0135 | RevenueCat iOS | 代替設定の304では署名対象の本文を省略し、通常応答の本文欠損はエラーにする。ETagで再利用する内容と応答の検証状態を追う。商品設定から利用権は決められない。 | [PR #7753](https://github.com/RevenueCat/purchases-ios/pull/7753)・[RemoteConfigSignatureContextProvider.swift L30](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Sources/Networking/RemoteConfigSignatureContextProvider.swift#L30-L50)<br>[ETagManager.swift L320](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Sources/Networking/HTTPClient/ETagManager.swift#L320-L339)・[ProductionRemoteConfigIntegrationTests.swift L221](https://github.com/RevenueCat/purchases-ios/blob/f0cbdcaf84a0c6e7862dcfa2ff742e71aa26e0e4/Tests/BackendIntegrationTests/ProductionRemoteConfigIntegrationTests.swift#L221) |
| <a id="pe-0136"></a>PE-0136 | RevenueCat iOS | 新キャッシュで読めない場合に旧Documents領域の対応表を移す。上流は10並列読取後の内容も検査する。本人のID、壊れたキャッシュ、未送信購入を一括消去しない。 | [PR #6020](https://github.com/RevenueCat/purchases-ios/pull/6020)・[DeviceCache.swift L821](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Sources/Caching/DeviceCache.swift#L821-L883)<br>[DeviceCacheTests.swift L965](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Tests/UnitTests/Caching/DeviceCacheTests.swift#L965)・[DeviceCacheTests.swift L1116](https://github.com/RevenueCat/purchases-ios/blob/d3b845c8e5717215619639e4401a5b6f0d5a8746/Tests/UnitTests/Caching/DeviceCacheTests.swift#L1116-L1187) |
| <a id="pe-0137"></a>PE-0137 | RevenueCat iOS | 匿名Aの取得やレシート送信が会員Bのログイン後に終わる。要求の所有者への保存と、現在の利用者への通知を分ける。戻り値、delegate、キャッシュを別々に照合する。 | [PR #7758](https://github.com/RevenueCat/purchases-ios/pull/7758)・[CustomerInfoManager.swift L268](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Sources/Identity/CustomerInfoManager.swift#L268-L286)<br>[OtherIntegrationTests.swift L196](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/BackendIntegrationTests/OtherIntegrationTests.swift#L196)・[PurchasesOrchestratorSK2Tests.swift L1034](https://github.com/RevenueCat/purchases-ios/blob/747250d1f82ea637e807085037cf47d0c8c9cbda/Tests/StoreKitUnitTests/PurchasesOrchestratorSK2Tests.swift#L1034) |
| <a id="pe-0138"></a>PE-0138 | RevenueCat iOS | 会員情報のロックとUserDefaults書込みの待ち合わせで画面が止まり得る。保存を待たせたまま読取が進むかを検査する。実機での発生頻度は不明。 | [PR #6276](https://github.com/RevenueCat/purchases-ios/pull/6276)・[CustomerInfoManager.swift L239](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Sources/Identity/CustomerInfoManager.swift#L239-L245)<br>[CustomerInfoManagerTests.swift L105](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Tests/UnitTests/Identity/CustomerInfoManagerTests.swift#L105)・[SynchronizedUserDefaultsTests.swift L69](https://github.com/RevenueCat/purchases-ios/blob/5f7ebdb33add0232f89bdeae6643bbf205722309/Tests/UnitTests/Misc/SynchronizedUserDefaultsTests.swift#L69) |
| <a id="pe-0139"></a>PE-0139 | RevenueCat iOS | 同じ世代で不足商品を全て含む進行中の要求に合流する。返す集合は呼出元ごとに絞り、失効前の遅い応答による再保存も検査する。 | [PR #8084](https://github.com/RevenueCat/purchases-ios/pull/8084)・[CachingProductsManager.swift L116](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Sources/Purchasing/CachingProductsManager.swift#L116-L136)<br>[CachingProductsManagerTests.swift L341](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Tests/UnitTests/Purchasing/CachingProductsManagerTests.swift#L341-L359)・[CachingProductsManagerTests.swift L365](https://github.com/RevenueCat/purchases-ios/blob/ed0fd063a3f0aad467a9cc646fc0f441e84c1861/Tests/UnitTests/Purchasing/CachingProductsManagerTests.swift#L365-L367) |
| <a id="pe-0140"></a>PE-0140 | RevenueCat iOS | 429試験は最初の購入要求のnonceに属する再送回数を取り出す。別のStoreKit再配信を含む総POST数と、取引ごとの付与回数を分けて読む。 | [PR #8213](https://github.com/RevenueCat/purchases-ios/pull/8213)・[StoreKitIntegrationTests.swift L1162](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Tests/BackendIntegrationTests/StoreKitIntegrationTests.swift#L1162-L1199)<br>[HTTPClient.swift L1169](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Sources/Networking/HTTPClient/HTTPClient.swift#L1169-L1203)・[StoreKitIntegrationTests.swift L1162](https://github.com/RevenueCat/purchases-ios/blob/ea3596122d10cfc4b7aaf49587d9ff0a30526fa8/Tests/BackendIntegrationTests/StoreKitIntegrationTests.swift#L1162-L1199) |
| <a id="pe-0141"></a>PE-0141 | RevenueCat iOS | 販売設定を保存値で補う条件をエラーの種類で変える。HTTPステータスがある場合と取り出せない場合で経路が違う。代替表示後も発注する商品と資格は再確認する。 | [PR #5707](https://github.com/RevenueCat/purchases-ios/pull/5707)・[NetworkError.swift L233](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Sources/Networking/HTTPClient/NetworkError.swift#L233-L259)<br>[OfferingsManager.swift L119](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Sources/Purchasing/OfferingsManager.swift#L119-L146)・[CachedOfferingsUsageIntegrationTest.swift L44](https://github.com/RevenueCat/purchases-ios/blob/d11c054407df364a4f9e529fe2330fd12277b1d8/Tests/BackendIntegrationTests/CachedOfferingsUsageIntegrationTest.swift#L44-L71) |
| <a id="pe-0142"></a>PE-0142 | RevenueCat iOS | iOS 16でシート終了時に古い描画値を使う問題に対し、選択を調整するときに表示状態を評価する。選択の復元から実際の購入SKUまでの一致は自製品で試す。 | [PR #8226](https://github.com/RevenueCat/purchases-ios/pull/8226)・[PlanSelectionDefaultPackage.swift L24](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/RevenueCatUI/Templates/V2/EnvironmentObjects/PlanSelectionDefaultPackage.swift#L24-L40)<br>[PaywallsV2View.swift L826](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/RevenueCatUI/Templates/V2/PaywallsV2View.swift#L826-L843)・[RootViewSheetDismissalTests.swift L58](https://github.com/RevenueCat/purchases-ios/blob/05faffdd81dc5aa7750841468ccc55c8a0d16a90/Tests/RevenueCatUITests/PaywallsV2/RootViewSheetDismissalTests.swift#L58) |

### Dify　0143〜0154

[調査記録と検証範囲](../records/dify_ai_app_security_12.md) ／ [27 AI App Security & OWASP AISVS](#domain-27) ／ [チェックリスト](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#check-ai) ／ [Q44〜46](../drills/review_drill_v3.0_52q.md#q44) ／ [領域比較へ戻る](#coverage)

調査記録の[OWASP AISVS 1.01](https://github.com/OWASP/AISVS/tree/main/1.01)の対応を付記する。要件を選ぶための参照で、製品の適合認定は扱わない。独立モデルと条件式の限定検証を含み、実ランナーの隔離、実ネットワークとLLM連携は未確認。

| PE番号 | リポジトリ | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
| <a id="pe-0143"></a>PE-0143 | Dify | リモート取込のログイン検査と、ツール定義取得・HTTPノードが使う通信経路を追う。モックで代理処理の呼出しを確認しても、実際の転送先への遮断は未確認。<br>AISVS C9.3.7・C9.5.1 | [GHSA-8235-vv5j-mmvg](https://github.com/langgenius/dify/security/advisories/GHSA-8235-vv5j-mmvg)・[PR #32236](https://github.com/langgenius/dify/pull/32236)<br>[api_tools_manage_service.py L233](https://github.com/langgenius/dify/blob/ae0d6ee21466bb0b8799c80619a6977f3fb285f2/api/services/tools/api_tools_manage_service.py#L233-L235)・[test_ssrf_proxy_config.sh L175](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/docker/ssrf_proxy/test_ssrf_proxy_config.sh#L175-L183) |
| <a id="pe-0144"></a>PE-0144 | Dify | 有効な設定でMCPツールに転送された本人情報をアプリに結び付けて検証する。別の変更で配列等の引数型を保持する。本人確認と実行対象の認可を分ける。<br>AISVS C9.5.2・C10.2.5・C10.4.4 | [PR #47079](https://github.com/langgenius/dify/pull/47079)・[PR #44182](https://github.com/langgenius/dify/pull/44182)<br>[mcp.py L348](https://github.com/langgenius/dify/blob/675b6da2c933605a1a103350178f8af1ec876a04/api/controllers/mcp/mcp.py#L348-L376)・[tool.py L279](https://github.com/langgenius/dify/blob/3941e2d925a4ad715e01739d0301898f21b04ff3/api/core/tools/mcp_tool/tool.py#L279-L291) |
| <a id="pe-0145"></a>PE-0145 | Dify | LinuxのLandlock ABIに応じたファイル制限と失敗の伝播を確認。別サービスのコードノードには通信・待ち時間の設定がある。実配備のCPUやメモリ上限は未測定。<br>AISVS C9.3.1・C9.1.1 | [PR #46739](https://github.com/langgenius/dify/pull/46739)・[landlock_linux.go L15](https://github.com/langgenius/dify/blob/5b63b2940e97beddadb7cf40ce4ea5b85cd1b56a/dify-agent-runtime/internal/landlock/landlock_linux.go#L15-L52)<br>[code_executor.py L77](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/core/helper/code_executor/code_executor.py#L77-L106)・[landlock_linux_test.go L62](https://github.com/langgenius/dify/blob/5b63b2940e97beddadb7cf40ce4ea5b85cd1b56a/dify-agent-runtime/internal/landlock/landlock_linux_test.go#L62-L106) |
| <a id="pe-0146"></a>PE-0146 | Dify | 外部ナレッジの使用件数をテナントとAPI IDで絞る。文書プレビューの所有判定は別経路。独立モデルではBの関連付けが2→3件に増えてもAは1件のまま。<br>AISVS C5.2.1・C5.2.2 | [GHSA-fj5w-7rc8-3f3f](https://github.com/langgenius/dify/security/advisories/GHSA-fj5w-7rc8-3f3f)・[GHSA-9c9q-5rj5-mjj2](https://github.com/langgenius/dify/security/advisories/GHSA-9c9q-5rj5-mjj2)<br>[external_knowledge_service.py L151](https://github.com/langgenius/dify/blob/b90fe73c9650fdaf6de58539e07557571675f555/api/services/external_knowledge_service.py#L151-L167)・[files.py L190](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/controllers/console/files.py#L190-L201) |
| <a id="pe-0147"></a>PE-0147 | Dify | 同じテナント内の候補外Datasetを選ばせる。先行試験はSQL未実行を検査し、後続版は候補を再照会する。共通条件は許可外の本文が検索・生成へ渡らないこと。<br>AISVS C5.2.2・C8.1.3・C7.4.2 | [PR #45194](https://github.com/langgenius/dify/pull/45194)・[test_dataset_retrieval.py L5112](https://github.com/langgenius/dify/blob/8ba1adfbc414292c4b4e84a8514e0262cc3257b5/api/tests/unit_tests/core/rag/retrieval/test_dataset_retrieval.py#L5112-L5154)<br>[application.py L172](https://github.com/langgenius/dify/blob/5d50d5fe8d92389db5d88655c72331e8e0410dff/api/services/knowledge/retrieval/application.py#L172-L191)・[application.py L194](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/services/knowledge/retrieval/application.py#L194-L219) |
| <a id="pe-0148"></a>PE-0148 | Dify | 解析前のスキャンは感染・資格不良・利用不能で分岐する。方針次第で未走査を許す経路がある。削除失敗と解析開始の可否、文書単位の失敗を別々に追う。<br>AISVS C8.3.3・C9.3.5・C12.5.4 | [PR #46090](https://github.com/langgenius/dify/pull/46090)・[file_scan_service.py L78](https://github.com/langgenius/dify/blob/74bdfd1fe4ab554f0608200bacb3b0a58924cfdf/api/services/file_scan/file_scan_service.py#L78-L114)<br>[file_scan_service.py L275](https://github.com/langgenius/dify/blob/74bdfd1fe4ab554f0608200bacb3b0a58924cfdf/api/services/file_scan/file_scan_service.py#L275-L291)・[pipeline_generator.py L445](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/core/app/apps/pipeline/pipeline_generator.py#L445-L461) |
| <a id="pe-0149"></a>PE-0149 | Dify | Jinja2の通常実行と事前読込に制限環境を使い、テンプレート本文と値を分ける。式の実行を防いでも、外部文書に従ってモデルが選ぶ操作には別の認可が要る。<br>AISVS C2.1.6・C9.3.1 | [PR #39609](https://github.com/langgenius/dify/pull/39609)・[jinja2_transformer.py L42](https://github.com/langgenius/dify/blob/989039db6eb35b56a51610502a182b4b50d2e96b/api/core/helper/code_executor/jinja2/jinja2_transformer.py#L42-L78)<br>[jinja2_transformer.py L24](https://github.com/langgenius/dify/blob/989039db6eb35b56a51610502a182b4b50d2e96b/api/core/helper/code_executor/jinja2/jinja2_transformer.py#L24-L35)・[test_jinja2_sandbox.py L48](https://github.com/langgenius/dify/blob/989039db6eb35b56a51610502a182b4b50d2e96b/api/tests/unit_tests/core/helper/code_executor/jinja2/test_jinja2_sandbox.py#L48-L67) |
| <a id="pe-0150"></a>PE-0150 | Dify | チャットの図表設定を解析できないときに動的評価へ進む処理を除いた。受信中の断片、完成後の構文エラー、保存済みの再表示で扱いをそろえる。<br>AISVS C7.1.1・C7.3.3 | [GHSA-qqjx-5h5w-x5vj](https://github.com/langgenius/dify/security/advisories/GHSA-qqjx-5h5w-x5vj)・[code-block.tsx L195](https://github.com/langgenius/dify/blob/378a1d7d08bd0ac5c75eaadc075a0f35211fcb8e/web/app/components/base/markdown-blocks/code-block.tsx#L195-L241)<br>[code-block.tsx L192](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/web/app/components/base/markdown-blocks/code-block.tsx#L192-L221)・[code-block.browser.spec.tsx L87](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/web/app/components/base/markdown-blocks/__tests__/code-block.browser.spec.tsx#L87-L102) |
| <a id="pe-0151"></a>PE-0151 | Dify | 秘密型の入力を検索語に使わせず、観測用の変換とSSEでも伏せる。外部検索へ送られる値と、履歴・トレースに出る値の双方を確かめる。<br>AISVS C9.5.4・C5.2.7・C12.1.4 | [PR #47862](https://github.com/langgenius/dify/pull/47862)・[knowledge_retrieval_node.py L99](https://github.com/langgenius/dify/blob/26d1e3658486a177a59f5bac66f48c4b98e9cb25/api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py#L99-L106)<br>[retrieval.py L90](https://github.com/langgenius/dify/blob/26d1e3658486a177a59f5bac66f48c4b98e9cb25/api/extensions/otel/parser/retrieval.py#L90-L95)・[workflow_response_converter.py L265](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/core/app/apps/common/workflow_response_converter.py#L265-L282) |
| <a id="pe-0152"></a>PE-0152 | Dify | 出力検証でやり直す際、累積ツール枠と直近の会話状態を次の試行へ渡す。予約条件の限定検証は通算3件。並列での上限や金額精算には別の検査が要る。<br>AISVS C9.1.1・C9.1.2・C7.1.3 | [PR #48107](https://github.com/langgenius/dify/pull/48107)・[agent_node.py L380](https://github.com/langgenius/dify/blob/53304bf6e8736ba3b7056b50a28a19c054a42d82/api/core/workflow/nodes/agent_v2/agent_node.py#L380-L401)<br>[tool_call_limits.py L69](https://github.com/langgenius/dify/blob/53304bf6e8736ba3b7056b50a28a19c054a42d82/dify-agent/src/dify_agent/runtime/tool_call_limits.py#L69-L134)・[test_tool_call_limits.py L17](https://github.com/langgenius/dify/blob/53304bf6e8736ba3b7056b50a28a19c054a42d82/dify-agent/tests/local/dify_agent/runtime/test_tool_call_limits.py#L17-L107) |
| <a id="pe-0153"></a>PE-0153 | Dify | AgentのHTTP待機接続を20本・30秒から4本・5秒へ変更した版。トレース送信とSSEの配信も追う。総接続上限と待機上限、プロキシでの滞留を分けて測る。<br>AISVS C9.1.1・C12.2.2（関連） | [PR #47420](https://github.com/langgenius/dify/pull/47420)・[settings.py L148](https://github.com/langgenius/dify/blob/566f12c72bfb3669edb023e9d1debdbccfb05e4b/dify-agent/src/dify_agent/server/settings.py#L148-L154)<br>[application_trace_exporter.py L84](https://github.com/langgenius/dify/blob/566f12c72bfb3669edb023e9d1debdbccfb05e4b/dify-agent/src/dify_agent/runtime/application_trace_exporter.py#L84-L91)・[helper.py L382](https://github.com/langgenius/dify/blob/566f12c72bfb3669edb023e9d1debdbccfb05e4b/api/libs/helper.py#L382-L393) |
| <a id="pe-0154"></a>PE-0154 | Dify | 外部タスクIDより先に停止を要求した場合も、後着したIDから取消を手配する。要求済み・停止確認済み・期限内に確認不能の履歴を残し、再試行を制限する。<br>AISVS C9.1.2・C9.6.1・C12.4.3 | [PR #48012](https://github.com/langgenius/dify/pull/48012)・[invocation_agg.py L365](https://github.com/langgenius/dify/blob/2f0923470bc50e92dcd7cd298ee345cb9c2b273c/api/services/external_agents/invocation_agg.py#L365-L419)<br>[invocation_agg.py L173](https://github.com/langgenius/dify/blob/2f0923470bc50e92dcd7cd298ee345cb9c2b273c/api/services/external_agents/invocation_agg.py#L173-L189)・[test_runtime_repository.py L2866](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/tests/unit_tests/repositories/external_agents/test_runtime_repository.py#L2866-L2890) |

### Supabase　0155〜0166

[調査記録と検証範囲](../records/supabase_auth_storage_rls_12.md) ／ [28 Supabase & PostgreSQL RLS](#domain-28) ／ [チェックリスト](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#check-rls) ／ [Q47〜49](../drills/review_drill_v3.0_52q.md#q47) ／ [領域比較へ戻る](#coverage)

0155〜0160はAuth、0161〜0166はStorage。調査時はPKCEの再計算とStorageの一部関数を限定検証した。自製品の組織ごとのRLS、実IdP、プーラー、CDN、実S3は別途検証する。

| PE番号 | リポジトリ | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
| <a id="pe-0155"></a>PE-0155 | Supabase Auth | カウンター方式は応答消失時の再取得と許可外の古い値を区別する。ローテーション有効時のセッション失効、ログアウト対象、既発行JWTの残存時間を個別に調べる。 | [PR #2216](https://github.com/supabase/auth/pull/2216)・[service.go L481](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service.go#L481-L585)<br>[logout.go L25](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/logout.go#L25-L64)・[service_test.go L399](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service_test.go#L399-L566) |
| <a id="pe-0156"></a>PE-0156 | Supabase Auth | 外部APIの非2xx応答をJSON解釈前に退け、プロバイダーに応じてIDトークン発行者と受信者を照合する。HTTP成功と本人性の検証には別の失敗条件がある。 | [GHSA-5hvv-9cqv-894r](https://github.com/supabase/auth/security/advisories/GHSA-5hvv-9cqv-894r)・[GHSA-v36f-qvww-8w8m](https://github.com/supabase/auth/security/advisories/GHSA-v36f-qvww-8w8m)<br>[provider.go L164](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/provider/provider.go#L164-L184)・[token_oidc.go L163](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token_oidc.go#L163-L185) |
| <a id="pe-0157"></a>PE-0157 | Supabase Auth | 戻り先を選び、コールバックで使用済み状態を再確認する。PKCEの検証子を確かめるコード交換は別の段階。両段階の同時要求を別々に試す。 | [PR #2483](https://github.com/supabase/auth/pull/2483)・[request.go L75](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/utilities/request.go#L75-L138)<br>[external.go L233](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/external.go#L233-L248)・[token.go L299](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token.go#L299-L352) |
| <a id="pe-0158"></a>PE-0158 | Supabase Auth | 許可されたホストから認証メールの宛先URLを決める。OTPの用途と期限、外部ID連携でのメール確認を個別に扱う。設定や確認経路により判断が変わる。 | [GHSA-3529-5m8x-rpv3](https://github.com/supabase/auth/security/advisories/GHSA-3529-5m8x-rpv3)・[middleware.go L313](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/middleware.go#L313-L351)<br>[verify_ott.go L134](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/verify_ott.go#L134-L171)・[linking.go L69](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/linking.go#L69-L124) |
| <a id="pe-0159"></a>PE-0159 | Supabase Auth | MFA成功時にv2更新カウンターを2進める。解除時のセッション降格と、既発行JWTを受けるDB側で権限が下がる時点は別に測る。要求と検証には別の流量枠がある。 | [PR #2284](https://github.com/supabase/auth/pull/2284)・[mfa.go L978](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/mfa.go#L978-L1017)<br>[token.go L405](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/token.go#L405-L428)・[factor.go L432](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/models/factor.go#L432-L463) |
| <a id="pe-0160"></a>PE-0160 | Supabase Auth | 匿名登録でも利用者とトークンを作る。本人確認による昇格とAuth Hook後のクレーム検査を追う。型が合うロールでも、その利用者への付与可否を検査する必要がある。 | [PR #1460](https://github.com/supabase/auth/pull/1460)・[anonymous.go L27](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/api/anonymous.go#L27-L53)<br>[service.go L713](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service.go#L713-L757)・[service.go L1033](https://github.com/supabase/auth/blob/3272cc4d3e9abbacc11c7699ecaa76ca0015119f/internal/tokens/service.go#L1033-L1095) |
| <a id="pe-0161"></a>PE-0161 | Supabase Storage | 予約値のロールを拒否し、実効ロールとクレームをトランザクション内に限定する。入れ子からの復帰と行の読書きを確認する。プロジェクト内の組織別ポリシーは自製品で定義する。 | [GHSA-fgvp-cqg6-q8h2](https://github.com/supabase/storage/security/advisories/GHSA-fgvp-cqg6-q8h2)・[scope.ts L59](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/internal/database/postgres/scope.ts#L59-L87)<br>[pg.ts L284](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/database/pg.ts#L284-L352)・[jwt-role.test.ts L95](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/jwt-role.test.ts#L95-L129)<br>[object-versioning-rls.test.ts L342](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/object-versioning-rls.test.ts#L342-L367) |
| <a id="pe-0162"></a>PE-0162 | Supabase Storage | 署名URLの発行時に読取とアップロードを区別する。取得時の対象・用途・鍵・期限を検証しても、キャッシュに残る応答の配信期限は別に確かめる。 | [object.ts L1888](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/object.ts#L1888-L1930)・[object.ts L2003](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/object.ts#L2003-L2031)<br>[getSignedObject.ts L58](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/object/getSignedObject.ts#L58-L81)・[renderer.ts L172](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/renderer/renderer.ts#L172-L185) |
| <a id="pe-0163"></a>PE-0163 | Supabase Storage | 署名必須の判定はTUSのルート設定に置く。再開時は対象と上書き可否を確かめ、署名確認前の特権照会を防ぐ。アップロードIDから解決する保存先も制限する。 | [GHSA-8rrf-w776-x75g](https://github.com/supabase/storage/security/advisories/GHSA-8rrf-w776-x75g)・[index.ts L376](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/index.ts#L376-L392)<br>[lifecycle.ts L63](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/tus/lifecycle.ts#L63-L84)・[secure-path.ts L8](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/backend/secure-path.ts#L8-L43) |
| <a id="pe-0164"></a>PE-0164 | Supabase Storage | 再開時は既に数えた部分を引き、同一版の再完了では通知を重ねない。DB参照の再確認に失敗したときは実体を残す。確定と清掃で判定する情報が異なる。 | [limits.ts L57](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/limits.ts#L57-L67)・[s3-store.ts L165](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/tus/s3-store.ts#L165-L181)<br>[uploader.ts L254](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/uploader.ts#L254-L317)・[uploader.ts L400](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/uploader.ts#L400-L449)<br>[uploader.test.ts L598](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/test/uploader.test.ts#L598-L688) |
| <a id="pe-0165"></a>PE-0165 | Supabase Storage | SigV4の鮮度・期限と、操作を変えるヘッダーの署名範囲を独立に検査する。期限に関する告知の本文と版欄に差があるため、版名だけで合格にしない。 | [GHSA-2p28-q2vx-mw6w](https://github.com/supabase/storage/security/advisories/GHSA-2p28-q2vx-mw6w)・[GHSA-3m3f-pjv4-x2fp](https://github.com/supabase/storage/security/advisories/GHSA-3m3f-pjv4-x2fp)<br>[signature-v4.ts L200](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/storage/protocols/s3/signature-v4.ts#L200-L219)・[signed-header-guard.ts L3](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/commands/signed-header-guard.ts#L3-L40)<br>[s3-wire.test.ts L119](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/acceptance/specs/s3-wire.test.ts#L119-L160) |
| <a id="pe-0166"></a>PE-0166 | Supabase Storage | Icebergの対象をプロジェクトとメタストアから解決し、サービス用のロールを要求する。コピー非対応の判定も残る。通常オブジェクト用の行認可とは別経路。 | [GHSA-67rp-h2mf-ph72](https://github.com/supabase/storage/security/advisories/GHSA-67rp-h2mf-ph72)・[iceberg.ts L84](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/plugins/iceberg.ts#L84-L143)<br>[index.ts L269](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/index.ts#L269-L284)・[copy-object.ts L69](https://github.com/supabase/storage/blob/0e527567792391007f259e78679e8df8dfc1a284/src/http/routes/s3/commands/copy-object.ts#L69) |

### LiveKit　0167〜0178

[調査記録と検証範囲](../records/livekit_realtime_voice_12.md) ／ [29 Realtime Voice & WebSocket](#domain-29) ／ [チェックリスト](../standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md#check-voice) ／ [Q50〜52](../drills/review_drill_v3.0_52q.md#q50) ／ [領域比較へ戻る](#coverage)

0167〜0172はAgents、0173〜0178はServer。調査時はAgentsの抜粋84条件、Serverの独立モデル42条件を確認した。後者はGo実装の実行件数には含めない。実通話・実負荷・請求照合は未実施。

| PE番号 | リポジトリ | 要点と検証範囲 | 一次出典 |
| --- | --- | --- | --- |
| <a id="pe-0167"></a>PE-0167 | LiveKit Agents | 割り込み判定中は最新の文字起こしを保持し、前の発話が完了した後に再評価する。会話履歴へツール結果が入ったかと、次の生成回数を追う。 | [PR #8892](https://github.com/livekit/agents/pull/8892)・[agent_activity.py L2931](https://github.com/livekit/agents/blob/47433c785b01fb9af74c77eb965307e0541871ef/livekit-agents/livekit/agents/voice/agent_activity.py#L2931-L2986)<br>[test_agent_interruptions.py L825](https://github.com/livekit/agents/blob/47433c785b01fb9af74c77eb965307e0541871ef/tests/test_agent_interruptions.py#L825-L839)・[test_agent_interruptions.py L965](https://github.com/livekit/agents/blob/47433c785b01fb9af74c77eb965307e0541871ef/tests/test_agent_interruptions.py#L965-L980) |
| <a id="pe-0168"></a>PE-0168 | LiveKit Agents | 初出力の期限は任意設定で試行ごとに一度決める。使用量だけの通知では解除されず、文かツール呼出しで解除される。利用者が初音を聞くまでの遅延は別指標。 | [PR #8691](https://github.com/livekit/agents/pull/8691)・[fallback_adapter.py L259](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/livekit-agents/livekit/agents/llm/fallback_adapter.py#L259-L279)<br>[llm.py L89](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/livekit-agents/livekit/agents/llm/llm.py#L89-L96)・[test_llm_fallback.py L640](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/tests/test_llm_fallback.py#L640-L650) |
| <a id="pe-0169"></a>PE-0169 | LiveKit Agents | 音声認識、合成、リアルタイム応答は接続を交代できる時点が違う。待ち行列の時間を含む期限と、引継ぎ失敗時に入力が欠ける区間を段階ごとに追う。 | [PR #8506](https://github.com/livekit/agents/pull/8506)・[stt.py L1131](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/inference/stt.py#L1131-L1188)<br>[tts.py L702](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/inference/tts.py#L702-L742)・[openai.py L1310](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/llm/_realtime/openai.py#L1310-L1344)<br>[test_inference_stt.py L1586](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/tests/test_inference_stt.py#L1586-L1642) |
| <a id="pe-0170"></a>PE-0170 | LiveKit Agents | 音声フレームは送信成功後に加算する。終了が遅れても接続秒を音声秒に加えない。上流には二重計上を検査する試験がある。請求単価と実額は未照合。 | [PR #8974](https://github.com/livekit/agents/pull/8974)・[stt.py L660](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py#L660-L665)<br>[usage.py L204](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/livekit-agents/livekit/agents/metrics/usage.py#L204-L258)・[test_plugin_deepgram_stt.py L653](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/tests/test_plugin_deepgram_stt.py#L653-L655)<br>[test_plugin_deepgram_stt.py L659](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/tests/test_plugin_deepgram_stt.py#L659-L663) |
| <a id="pe-0171"></a>PE-0171 | LiveKit Agents | 空きプロセスを待つジョブが終了要求と同時に割り当てられたときも、取得後に取消を再確認する。待機、起動の再試行、終端状態の通知を分けて追う。 | [PR #8865](https://github.com/livekit/agents/pull/8865)・[proc_pool.py L183](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/ipc/proc_pool.py#L183-L199)<br>[worker.py L1683](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/worker.py#L1683-L1700)・[test_worker.py L580](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/tests/test_worker.py#L580-L581) |
| <a id="pe-0172"></a>PE-0172 | LiveKit Agents | 割り込みで待機を抜けても、戻ったツール結果は履歴に残す。上流試験は同じ呼出しの出力1件を検査する。再接続後の業務上の一意性は別途確かめる。 | [PR #8492](https://github.com/livekit/agents/pull/8492)・[agent_activity.py L4989](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/livekit-agents/livekit/agents/voice/agent_activity.py#L4989-L5008)<br>[tool_executor.py L369](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/livekit-agents/livekit/agents/voice/tool_executor.py#L369-L378)・[test_interrupt_timeout_release_tool.py L112](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/tests/test_interrupt_timeout_release_tool.py#L112-L167) |
| <a id="pe-0173"></a>PE-0173 | LiveKit Server | 退出時の失効基準を参加者と部屋にひも付ける。設定と保存可否、再入室時の時刻照合を区別する。強制退出の成功だけでは旧資格が全ノードで無効になったか分からない。 | [PR #4344](https://github.com/livekit/livekit/pull/4344)・[roomservice.go L251](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/roomservice.go#L251-L277)<br>[auth.go L89](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/auth.go#L89-L126)・[auth.go L139](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/auth.go#L139-L156)<br>[tokenrevocation_test.go L266](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/tokenrevocation_test.go#L266-L282) |
| <a id="pe-0174"></a>PE-0174 | LiveKit Server | 購読権限の撤回時にメディアとデータの両方を解除する。後続試験は登録途中の撤回を再現する。発行側と受信側の両方で残存を確認する。 | [PR #5011](https://github.com/livekit/livekit/pull/5011)・[participant.go L901](https://github.com/livekit/livekit/blob/7dc6483fdc464d1b023a14d71862f5a50c6c344d/pkg/rtc/participant.go#L901-L909)<br>[PR #5056](https://github.com/livekit/livekit/pull/5056)・[subscriptionmanager_test.go L860](https://github.com/livekit/livekit/blob/04f7cb71e3eed5264c773841a910f1ebe8227b90/pkg/rtc/subscriptionmanager_test.go#L860-L919) |
| <a id="pe-0175"></a>PE-0175 | LiveKit Server | 最後に処理したPongの時刻を使って退出履歴をたどる期間を広げる。未来の値で範囲を狭めない。対象SDKから時刻が送られるかは未確認。 | [PR #5291](https://github.com/livekit/livekit/pull/5291)・[participant_signal.go L290](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/rtc/participant_signal.go#L290-L322)<br>[participant_signal.go L302](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/rtc/participant_signal.go#L302-L322)・[participant_internal_test.go L630](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/rtc/participant_internal_test.go#L630-L666) |
| <a id="pe-0176"></a>PE-0176 | LiveKit Server | 購読キュー満杯時には種別ごとに印を付け、次の処理後に全希望と照合する。上流は容量＋10件で周期処理に依存しない回復を試す。映像の流量制御は別の変更。 | [PR #4948](https://github.com/livekit/livekit/pull/4948)・[subscriptionmanager.go L709](https://github.com/livekit/livekit/blob/b955b799531b7972606ca3de99b9cd97a0ae4461/pkg/rtc/subscriptionmanager.go#L709-L767)<br>[subscribepacer.go L73](https://github.com/livekit/livekit/blob/704c3280fe4a22742043a2a084e03d831c48b203/pkg/rtc/subscribepacer.go#L73-L93)・[subscriptionmanager_test.go L492](https://github.com/livekit/livekit/blob/b955b799531b7972606ca3de99b9cd97a0ae4461/pkg/rtc/subscriptionmanager_test.go#L492-L575) |
| <a id="pe-0177"></a>PE-0177 | LiveKit Server | 移行待ちの上限をタイマー設定時から測る。ロック外での判定後にタイマーが現役か再確認し、解除済みの処理による退出を防ぐ。複数ノードでの実測は未実施。 | [PR #5293](https://github.com/livekit/livekit/pull/5293)・[participant.go L2877](https://github.com/livekit/livekit/blob/db082fbd2671b49ca23b5176e0c676ea9f7e70de/pkg/rtc/participant.go#L2877-L2912)<br>[participant.go L80](https://github.com/livekit/livekit/blob/db082fbd2671b49ca23b5176e0c676ea9f7e70de/pkg/rtc/participant.go#L80-L81)・[participant_internal_test.go L2249](https://github.com/livekit/livekit/blob/db082fbd2671b49ca23b5176e0c676ea9f7e70de/pkg/rtc/participant_internal_test.go#L2249-L2326) |
| <a id="pe-0178"></a>PE-0178 | LiveKit Server | Redisの競合を5回使い切れば失敗を返す。更新中に消えた入力経路を再作成しない。設定と状態には別々の書込みが残り、両方の確定を照合する。 | [PR #5049](https://github.com/livekit/livekit/pull/5049)・[redisstore.go L533](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore.go#L533-L545)<br>[redisstore.go L565](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore.go#L565-L575)・[redisstore_ingress_test.go L68](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore_ingress_test.go#L68-L107)<br>[redisstore_ingress_test.go L136](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore_ingress_test.go#L136-L163) |

<a id="limits"></a>

## OSSコード外に残る最後の領域（盲点⑤）

**クラウドIAM・DNS/TLS・DDoS/WAF・オンコールPostmortem** は、採録した29領域を実運用につなぐときに別の証拠を要する。たとえば隔離復元が成功しても、当番が復旧用の権限を取得し、利用者が同じ名前で再接続できるまでの時間はコードからは求められない。以下は運用側で集める証拠の例であり、本書の達成件数には入れていない。

| 残る領域 | 実環境で答える問い | 確かめる記録 |
| --- | --- | --- |
| クラウドIAM | 平常時と復旧時に誰がどの鍵・データ・配備先を扱えるか。緊急権限はいつ消えたか。 | 実効権限、権限取得と返却の監査記録、越境拒否の結果 |
| DNS/TLS | 切替・証明書更新後、各経路でいつから正しい名前と証明書で接続できたか。 | 複数地点の名前解決、証明書チェーン・期限、切戻し時の再接続時刻 |
| DDoS/WAF | 急増時に正規のログイン、決済通知、音声再接続をどこまで維持できたか。 | 許可された負荷試験での誤遮断、到達率、上流負荷、縮退・復旧の記録 |
| オンコールPostmortem | 検知から誰がいつ判断し、どの利用者影響がいつ解消したか。次回の再発防止をどう証明するか。 | 当番への通知・応答、判断の時系列、影響範囲、復旧手順、改善の担当・期限・再試験結果 |

この台帳でたどれるのは、変更が壊し得る条件、その根拠、検査で観測すべき結果まで。サービスごとの公開判断には、対象の配備物と運用環境で得た試験記録を添える。
