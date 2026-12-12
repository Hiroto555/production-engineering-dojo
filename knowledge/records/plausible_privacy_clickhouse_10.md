# Plausible Analytics のプライバシー設計と大量イベント処理を検証する10事例

2026年12月12日　｜　Wave 3　｜　PE-0121〜PE-0130

**2回のページビューが日付をまたいだら、何人と数えるか。** ソルト更新を挟んでもセッションが続いていれば、上流テストの期待値は2 PV、1セッション、1種類の利用者IDになる。短時間の連続性を保つために、後日の再訪まで照合する恒久IDは要らない。この区別は、何を保存し、何をキャッシュし、いつ削除完了と判定するかにも関わる。[日付境界の回帰試験 L1281–1297](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible_web/controllers/api/external_controller_test.exs#L1281-L1297)

| ID | 主題 | 公開前必須度 | 判定に使う観測値 |
| --- | --- | --- | --- |
| PE-0121 | 日次ソルトとユニーク集計 | P0 | 更新をまたぐイベントとセッションのID |
| PE-0122 | 訪問者IPを分析行に残さない処理 | P0 | 受信項目、保存列、自由入力、ログ |
| PE-0123 | サイト削除とエクスポートの保持期限 | P0 | 削除待ち、残存行、アーカイブの有無 |
| PE-0124 | 統計結果の再利用とサンプリング | P1 | 取得回数、推定母数、集計誤差 |
| PE-0125 | サイト設定の再読込と失効 | P0 | 旧ドメインの残存、再試行回数 |
| PE-0126 | RowBinaryの一括書き込み | P0 | 受理・送信・永続化の件数差 |
| PE-0127 | セッション更新の直列化と相殺 | P0 | 符号付き合計と確定状態の一致 |
| PE-0128 | インポート後の清掃失敗 | P0 | ジョブ種別、完了状態、統計の残数 |
| PE-0129 | 契約枠の猶予とAPIの流量制限 | P0 | 連続する請求期間の利用量、窓別の拒否数 |
| PE-0130 | 本番ルートと署名付きカーソル | P0 | 配布版のルート、カーソルの検証結果 |

**証拠の読み方**　[候補コミット120件](../../data/candidates/wave3_plausible_commits.json)、[マージ済みPRとレビュー](../../data/candidates/wave3_plausible_prs.json)（説明は200件、実ファイルは重複を除いて225件）、[公式Advisory 2件](../../data/candidates/wave3_plausible_advisories.json)を照合した。PRは変更の経緯を示す。候補外の過去PRはGitのコミット件名と変更パスで確認した。実コードとテストの行番号は、版を別記したものを除き、調査時点の [`9e2c4467f8ca404a6fb510db16949a4aa6e73c3b`](https://github.com/plausible/analytics/commit/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b) に固定した。各PRのマージ時点と、その後の実装を区別した。

**検証範囲**　「上流テスト」はテストコードと期待値の確認を表す。「今回の実測」に限りローカルで実行した。Elixir 1.19.5／OTP 28とNode.js 24.20.0を使い、依存部分を代替した箇所を各件に記した。実DB、ブラウザ、本番負荷、配布コンテナの統合試験は未実施。CEはCommunity Edition、EEはコード上のEnterprise Edition分岐を指す。重要度・P0（該当機能の公開前に必須）・P1（規模拡大前に検証）と「自製品の検証条件」は本記録の評価である。

## PE-0121　日次ソルトを替えても、続いている訪問を二重に数えない

**領域タグ**　25 Privacy・07 Concurrency　｜　**重要度**　高　｜　**公開前必須度**　P0

**出典**　[PR #5065](https://github.com/plausible/analytics/pull/5065) [`40926686f844428c8022060dd9cf5eff2ba5d13c`](https://github.com/plausible/analytics/commit/40926686f844428c8022060dd9cf5eff2ba5d13c) · [lib/plausible/clickhouse_event_v2.ex L86–110](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/clickhouse_event_v2.ex#L86-L110) · [lib/plausible/session/cache_store.ex L16–35](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/cache_store.ex#L16-L35)  
日次化は [PR #224](https://github.com/plausible/analytics/pull/224) [`4d55c4657affdd3eb601aa32e63be353642826a1`](https://github.com/plausible/analytics/commit/4d55c4657affdd3eb601aa32e63be353642826a1)、他ノードの追随は [PR #5496](https://github.com/plausible/analytics/pull/5496) [`dad00d26c23086d16abd561ddd4f8b52edf733ae`](https://github.com/plausible/analytics/commit/dad00d26c23086d16abd561ddd4f8b52edf733ae)。[lib/plausible/session/salts.ex L32–51](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/salts.ex#L32-L51)

**何が問題だったか**　修正コミットによれば、1 PV目と2 PV目の間でソルトが切り替わると、同じ訪問が2セッションに分かれ、イベントの `user_id` も食い違った。イベント側の訪問者数と、セッションを使う指標の両方に影響する。訪問者数の式は `uniq(?)` に `e.user_id` を渡し、標本抽出時の補正をかける。[訪問者の式 L314–319](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/stats/sql/expression.ex#L314-L319)

**確認した実コード（上流）**　通常の処理を3段階で追う。

1. 基本cronの `0 0 * * *` で `RotateSalts` が起動し、`:crypto.strong_rand_bytes(16)` で鍵を生成する。Postgresには作成時刻とともに挿入し、ETSに現世代と前世代を置く。起動・回転時の掃除条件は `s.inserted_at < ^h48_ago`。他ノードの再読込は既定90秒間隔。[日次設定 L846–849](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/config/runtime.exs#L846-L849) · [lib/workers/rotate_salts.ex L9–12](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/rotate_salts.ex#L9-L12) · [起動 L14–28](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/salts.ex#L14-L28) · [回転と掃除 L63–95](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/salts.ex#L63-L95)
2. `SipHash.hash!` にソルトを鍵として渡す。入力は `user_agent <> request.remote_ip <> domain <> root_domain <> replay_session_id`。末尾はCEでは空文字列。現世代でイベントを組み、前世代の値もセッション照合に渡す。[lib/plausible/ingestion/event.ex L566–601](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/event.ex#L566-L601) · [現世代 L396–409](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/event.ex#L396-L409) · [前世代 L427–438](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/event.ex#L427-L438)
3. `find_session(event, event.user_id) || find_session(event, prev_user_id)` の順で探す。通常キーは `{event.site_id, user_id}`、時刻差の判定は `NaiveDateTime.diff(event.timestamp, session.timestamp, :minute) <= 30`。Embedded経路は `Map.merge(event, Map.take(session, @session_properties))` でセッション側の `user_id` と `session_id` を確定してからイベントを渡す。[キーと時間差 L72–97](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/cache_store.ex#L72-L97) · [lib/plausible/ingestion/persistor/embedded.ex L18–37](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/persistor/embedded.ex#L18-L37)

**設計判断とトレードオフ**　鍵付きの一方向ハッシュで、長期間固定の訪問者IDを持たずに重複を抑える。日付をまたぐ短い継続訪問には前のIDを使い得る。共有IP・同じUAの別人をまとめる可能性もある。48時間は古い鍵を選ぶ条件であり、毎秒の消去保証ではない。cron停止、バックアップ内の鍵の寿命、全ノード同時切替は未確認。[cronの有効化 L935–945](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/config/runtime.exs#L935-L945) · [別ノードの追随 L50–66](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/session/salts_test.exs#L50-L66)

**上流テスト（あり）**　回転1回を挟む2 PVで、両イベントとセッションのIDが各1種類。異なる計測ドメインではIDが異なり、同じルートドメインのサブドメイン間では一致する例もある。[test/plausible_web/controllers/api/external_controller_test.exs L1281–1297](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible_web/controllers/api/external_controller_test.exs#L1281-L1297) · [ドメイン境界 L2456–2526](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible_web/controllers/api/external_controller_test.exs#L2456-L2526) · [古い鍵の掃除 L22–48](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/session/salts_test.exs#L22-L48)

**今回の実測**　現・前IDを合成値で与え、実際の `Balancer`、`CacheStore`、`Embedded` とセッション結合関数を分離実行した。CE相当の分岐、簡易構造体、プロセス内キャッシュ、記録用バッファを使用。日付をまたぐ3 PVは同一ID・同一セッション、最後から31分後は新ID・新セッションになった。乱数生成・SipHash・DBはこの試験の対象外。

**自製品の検証条件**　同一入力で鍵を1回替え、継続中は1訪問、31分空けた再訪は別訪問とする。新旧ノードの更新を意図的にずらし、保存後のイベントとセッションでIDの不一致が0件か照合する。鍵を2回更新した後は最初の鍵で検索できないことも調べる。

**転用原則**　利用者を区別する期間と、訪問の連続性を認める期間を別々に定める。ユニーク数の説明には、集計単位と日付境界の扱いを添える。

## PE-0122　IPを使う場所を入口に絞り、分析用の保存列を限定する

**領域タグ**　25 Privacy・04 Input Validation　｜　**重要度**　最重要　｜　**公開前必須度**　P0

**出典**　[PR #3761](https://github.com/plausible/analytics/pull/3761) [`99fe03701e8a4990ce3c167b73060f98e53b3d9b`](https://github.com/plausible/analytics/commit/99fe03701e8a4990ce3c167b73060f98e53b3d9b) · [lib/plausible/ingestion/request.ex L42–55](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/request.ex#L42-L55) · [lib/plausible/ingestion/event.ex L137–157](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/event.ex#L137-L157) · [lib/plausible/shield/ip_rule.ex L10–27](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/shield/ip_rule.ex#L10-L27)

**何が問題だったか**　特定IPの除外、地域集計、日次IDの計算にはリクエストのIPが要る。リクエスト全体をイベントとして渡す設計では、集計を終えた後も生の値を保持し得る。ここで確認したのは保存範囲を決める設計であり、過去の漏えい事故は未確認。

**確認した実コード（上流）**　`Request` が `PlausibleWeb.RemoteIP.get(conn)` を受け、`Plausible.Shields.ip_blocked?(event.domain, event.request.remote_ip)` ならそこで打ち切る。通常の位置検索は国、2段階の行政区、都市のGeoNames IDを返す。匿名VPN分類では国コードを `"A1"` とする。[受信 L176–178](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/request.ex#L176-L178) · [除外 L239–245](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/event.ex#L239-L245) · [停止条件 L170–174](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/event.ex#L170-L174) · [地域分岐 L337–345](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/event.ex#L337-L345) · [lib/plausible/ingestion/geolocation.ex L4–25](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/geolocation.ex#L4-L25)

イベントとセッションのスキーマには `user_id`、地域、ブラウザ等があり、生の `remote_ip`・`user_agent` の専用列はない。書き込み列は `schema.__schema__(:fields)` から除外項目を引いて作り、行は列ごとに `Map.fetch!(event, field)` で取り出す。一方、管理者が登録する除外ルールには `field :inet, EctoNetwork.INET` がある。[lib/plausible/clickhouse_event_v2.ex L9–59](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/clickhouse_event_v2.ex#L9-L59) · [lib/plausible/clickhouse_session_v2.ex L35–84](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/clickhouse_session_v2.ex#L35-L84) · [列の準備 L117–139](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/write_buffer.ex#L117-L139) · [行の組立 L25–32](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/event/write_buffer.ex#L25-L32)

**設計判断とトレードオフ**　分析行から専用列を省いても、パスや自由入力の `meta.value` に識別子を入れられる余地がある。Remote経路は新旧IDをヘッダーで渡し、一部の失敗ログにも両値を含める。ログを長く残せば世代間の照合材料になり得る。実運用のログ保存期間、プロキシやバックアップを含む非保存、法的な匿名性は未確認。[属性検証 L316–343](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/request.ex#L316-L343) · [パス L407–419](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/request.ex#L407-L419) · [属性転記 L375–383](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/event.ex#L375-L383) · [ヘッダー L11–25](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/persistor/remote.ex#L11-L25) · [エラー分岐 L26–49](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/persistor/remote.ex#L26-L49) · [失敗ログ L158–162](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/persistor/remote.ex#L158-L162)

**上流テスト（あり）**　除外対象は `buffered: []` かつ理由が `:site_ip_blocklist`。位置検索ではイベントとセッションの国・行政区・都市の一致を確認する。全出力先に生IPがないことを保証する試験は未確認。[test/plausible/ingestion/event_test.exs L216–234](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/ingestion/event_test.exs#L216-L234) · [test/plausible_web/controllers/api/external_controller_test.exs L909–931](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible_web/controllers/api/external_controller_test.exs#L909-L931)

**今回の実測**　両スキーマの `field` 宣言を静的に抽出し、`remote_ip` と `user_agent` が双方に含まれないことを検査した。DDL差分や実際の保存値は未確認。

**自製品の検証条件**　テスト用のIP・UA・架空のメールアドレスをヘッダー、パス、カスタム属性へ別々に入れる。通常・除外・保存失敗の各経路で、分析表、転送メッセージ、ログ、例外通知、CSVに禁止値が0件であることを検査する。管理用の例外リストは閲覧権限と削除期限を別に試験する。

**転用原則**　入力、計算中、保存後の項目を分けて棚卸しする。許可した列と、文字列列の中に許可する内容の両方を決める。

## PE-0123　履歴の非表示、サイト削除、書き出したファイルの消去を分ける

**領域タグ**　25 Privacy・05 Database・14 Queue　｜　**重要度**　最重要　｜　**公開前必須度**　P0

**出典**　[PR #6591](https://github.com/plausible/analytics/pull/6591) [`8d54c4d5779420454d4c9a7ee91b74a35bdb51e9`](https://github.com/plausible/analytics/commit/8d54c4d5779420454d4c9a7ee91b74a35bdb51e9) · [lib/plausible/site/removal.ex L13–43](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/site/removal.ex#L13-L43) · [lib/workers/clickhouse_clean_sites.ex L35–65](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/clickhouse_clean_sites.ex#L35-L65)  
削除理由による取りこぼしの修正は [PR #6658](https://github.com/plausible/analytics/pull/6658) [`4d2371426deb536e28a0084917c5fed78a5fad03`](https://github.com/plausible/analytics/commit/4d2371426deb536e28a0084917c5fed78a5fad03) · [lib/plausible/pending_stats_deletions.ex L13–35](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/pending_stats_deletions.ex#L13-L35)

**何が問題だったか**　サイトごとの削除はClickHouseの負荷が大きく、まとめて処理する方式に移った。さらに後続PRの説明では、`:user_request` 以外の理由で削除したサイトが清掃対象から漏れていた。契約終了やトライアル失効も含めて、何をもって消去とするかが問題になる。

**確認した実コード（上流）**

| 操作 | 実際に変わるもの | 完了の意味 |
| --- | --- | --- |
| ネイティブ統計のリセット | `native_stats_start_at` を現在時刻にし、`stats_start_date: nil`。集計の開始時刻を切り上げる。[lib/plausible/purge.ex L82–99](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/purge.ex#L82-L99) · [期間の制限 L15–32](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/stats/time.ex#L15-L32) | 過去の統計を参照する範囲が変わる。この関数内にはClickHouseの行削除がない。 |
| サイト削除 | `Repo.transaction` 内で `PendingStatsDeletions.store(site, reason)` の後にサイトを削除。現・旧ドメインのキャッシュ削除を発行。[削除の順番 L17–42](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/site/removal.ex#L17-L42) | Postgresに削除対象のIDが残る。キャッシュ通知は非同期。 |
| 統計の清掃 | 理由を絞らず異なるサイトIDを取得。イベント・セッション別に `_partition_id` を調べて削除。インポート表は一括、投影がある `ingest_counters` は `ALTER TABLE` で削除。[処理順と対象月 L85–124](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/clickhouse_clean_sites.ex#L85-L124) · [削除SQL L130–152](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/clickhouse_clean_sites.ex#L130-L152) | SQL発行後に削除待ちを消す。テスト時の同期設定は2、通常設定は0。削除待ち0件だけでは全レプリカや物理媒体からの消去を証明できない。 |
| エクスポート | ローカルでは `expires_at: nil`、S3では存在する場合に `x-amz-expiration` を読む。各保存先に明示削除用の関数がある。[lib/plausible/exports.ex L108–131](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/exports.ex#L108-L131) · [S3の期限と削除 L140–184](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/exports.ex#L140-L184) | オブジェクトの期限、手動削除、元サイトの削除は独立して照合する必要がある。 |

**設計判断とトレードオフ**　まとめて消すことで対話処理から負荷を外す。`ClickhouseCleanSites` の定期実行はクラウド用cronの火曜03時UTCで、自己ホスト用の基本cronに含まれない。旧データ用の照合処理はClickHouseとPostgresのサイトID差を使うが、対象表リストに `ingest_counters` は含まれない。自動実行の有無、全ファイルへの削除連動、物理消去の期限は未確認。[実行環境と周期 L867–898](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/config/runtime.exs#L867-L898) · [既存データの補完 L37–71](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/pending_stats_deletions.ex#L37-L71) · [差集合 L73–100](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/pending_stats_deletions.ex#L73-L100)

**上流テスト（あり）**　サイトに統計がなくても削除待ちを記録する。別サイトのデータ保持、トライアル失効・契約終了、1月と3月にまたがるデータの削除、リセット時の開始日時の移動、ZIP内のCSVを検査する。[test/plausible/site/site_removal_test.exs L9–42](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/site/site_removal_test.exs#L9-L42) · [test/workers/clickhouse_clean_sites_test.exs L39–101](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/workers/clickhouse_clean_sites_test.exs#L39-L101) · [test/plausible/purge_test.exs L163–170](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/purge_test.exs#L163-L170) · [test/plausible/exports_test.exs L78–118](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/exports_test.exs#L78-L118)

**自製品の検証条件**　A・Bを同じ2か月のパーティションに入れ、Aだけを書き出して削除する。Postgresのコミット前と、最初の月の削除直後にそれぞれ停止して再開する。前者でAのサイト行が残り、削除待ちが追加されないことを確認する。後者では再試行後にAの全対象行が0件、Bの件数が不変であることを確認する。別途、遅着イベント、失効済みURL、保存先オブジェクト、復元後の再削除を期限内に検査する。

**転用原則**　利用者への削除回答には、アクセス停止、削除命令の発行、残存確認を区別して記録する。エクスポートと復元先も消去対象に入れる。

## PE-0124　同じ統計の再取得を減らし、大規模サイトでは読む行数も減らす

**領域タグ**　15 Caching・23 FinOps・05 Database　｜　**重要度**　高　｜　**公開前必須度**　P1

**出典**　画面の結果再利用は [PR #6274](https://github.com/plausible/analytics/pull/6274) [`b2ee87331398ccb3246b1cd909e444ab2e2ee248`](https://github.com/plausible/analytics/commit/b2ee87331398ccb3246b1cd909e444ab2e2ee248) · [assets/js/dashboard/hooks/api-client.ts L18–21](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/assets/js/dashboard/hooks/api-client.ts#L18-L21) · [鮮度判定 L138–162](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/assets/js/dashboard/hooks/api-client.ts#L138-L162)  
推定処理は [PR #4839](https://github.com/plausible/analytics/pull/4839) [`969f094e613575c7ada590c1afb25be539a0ad13`](https://github.com/plausible/analytics/commit/969f094e613575c7ada590c1afb25be539a0ad13) · [extra/lib/plausible/stats/sampling_cache.ex L30–58](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/extra/lib/plausible/stats/sampling_cache.ex#L30-L58) · [extra/lib/plausible/stats/sampling.ex L47–75](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/extra/lib/plausible/stats/sampling.ex#L47-L75)  
ClickHouse側の条件キャッシュの対処は [PR #6562](https://github.com/plausible/analytics/pull/6562) [`43f714efa5349e79967be8145df9f1c4012bbb6d`](https://github.com/plausible/analytics/commit/43f714efa5349e79967be8145df9f1c4012bbb6d) · [config/runtime.exs L678–688](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/config/runtime.exs#L678-L688)

**何が問題だったか**　明細で並び順を戻すだけでも再取得が起こり得る。さらに、サーバーが大きな統計を計算する際、旧方式では固定行数の `SAMPLE` を使うと結合する表の標本率がずれる問題があった。結果を再利用する処理と、初回の集計負荷を抑える処理には異なるキーが要る。

**確認した実コード（上流）**

- **統計結果**　明細は次元、画面状態、指標、並び順、常設フィルター、検索語などをキーにして `useInfiniteQuery` を使う。`staleTime` は過去期間12時間、進行中で日・時・分のいずれかが選べるとき5分、それ以外の進行中は1時間。リアルタイムには専用値を使う。明細の後片付けでは先頭ページに絞り、通常の `useQueryApi` はリアルタイムの `tick` に合わせて対象レポートを失効させる。[assets/js/dashboard/stats/modals/details-breakdown.tsx L124–144](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/assets/js/dashboard/stats/modals/details-breakdown.tsx#L124-L144) · [assets/js/dashboard/hooks/use-query-api.ts L161–203](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/assets/js/dashboard/hooks/use-query-api.ts#L161-L203) · [通常表示の失効 L89–128](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/assets/js/dashboard/hooks/use-query-api.ts#L89-L128)
- **単一フライト**　依存版は `@tanstack/query-core` 5.51.1。同一Queryで取得中、既存データを伴うキャンセル再取得の分岐に入らず、実行中の処理があれば `return this.#retryer.promise` で共有する。これは同じクライアント内の同時取得についての根拠になる。[assets/package-lock.json L1575–1590](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/assets/package-lock.json#L1575-L1590) · [依存ライブラリの取得中の分岐 L325–339](https://github.com/TanStack/query/blob/v5.51.1/packages/query-core/src/query.ts#L325-L339)
- **集計コストの推定**　EEの `Plausible.Stats.SamplingCache` はサイト別の `sumIf(value, metric = 'buffered')` を保持する。対象はUTCの当日から30日前の日付**以上**。全更新は24時間に最大60分のばらつきを加える。複数サイトは欠損を0として合算し、合計0なら `nil`。`Sampling` は推定件数に対する1,000万件の比を小数2桁に丸め、期間が1日未満か比率が0.4超なら抽出せず、抽出時の下限を0.013とする。[lib/plausible/ingestion/counters/record.ex L9–16](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/counters/record.ex#L9-L16) · [lib/plausible/application.ex L155–168](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/application.ex#L155-L168) · [SAMPLEの付与 L29–40](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/extra/lib/plausible/stats/sampling.ex#L29-L40) · [期間・フィルター補正 L82–125](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/extra/lib/plausible/stats/sampling.ex#L82-L125)

**設計判断とトレードオフ**　`staleTime` は再取得の判断に使う値で、保存データの消去期限とは異なる。推定値が欠ければ抽出なしになり得るし、最小標本率があるので1,000万件は上限保証にならない。さらに固定版では、標本抽出後に全数クエリが誤った結果を返す問題への対処としてCE系以外で `use_query_condition_cache: 0` を設定する。これは設定コメントに基づく説明で、該当DB障害の再現は未確認。アプリ全体でSQLを一度に束ねる `Stats.Cache` の存在も未確認。[読取用Repoへの適用 L678–706](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/config/runtime.exs#L678-L706)

**上流テスト（あり）**　降順→昇順→降順でリクエストは合計2回。サーバー側は更新後の値、データなし、標本率0.40と下限0.013、フィルター追加を検査する。画面での同時20呼び出しを検証する上流テストは未確認。[assets/js/dashboard/stats/modals/details-breakdown.test.tsx L247–262](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/assets/js/dashboard/stats/modals/details-breakdown.test.tsx#L247-L262) · [鮮度 L25–55](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/assets/js/dashboard/hooks/api-client.test.ts#L25-L55) · [test/plausible/stats/sampling_cache_test.exs L79–99](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/stats/sampling_cache_test.exs#L79-L99) · [空の合算 L194–203](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/stats/sampling_cache_test.exs#L194-L203) · [test/plausible/stats/sampling_test.exs L98–128](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/stats/sampling_test.exs#L98-L128)

**今回の実測**　ロックファイルのSHA-512と一致した配布物をメモリ内で読み、`QueryClient.fetchQuery` の取得関数を保留した。同一キー20件で呼び出しは1回、別の並び順で1回追加、別クライアントで1回追加。完了後の鮮度内は追加0回、明示失効後の再取得で1回追加。React画面やSQL回数は測っていない。別途、期間と標本率の実関数を最小構造体で分離実行し、十分な履歴、30日推定9,000万件、対象14日で0.24、フィルター1つで抽出なしを確認した。

**自製品の検証条件**　同一テナント・同一権限・同一条件の並行20要求で、ブラウザの取得数、HTTP数、DBの実行数を個別に測る。テナントや権限を変えた要求には結果を共有しない。標本→全数と全数→標本で、全数側の結果が独立した全数計算と一致するか確認する。権限取消や削除では鮮度内でも旧結果を破棄する。

**転用原則**　完成した結果、進行中の取得、集計量の見積もりを別々に管理する。削減した処理の回数と、結果が正しい条件を同じ試験で測る。

## PE-0125　設定キャッシュの起動失敗を回復し、旧ドメインまで失効させる

**領域タグ**　15 Caching・12 Retry・18 Observability　｜　**重要度**　高　｜　**公開前必須度**　P0

**出典**　[PR #6799](https://github.com/plausible/analytics/pull/6799) [`24ea392a0f9d55cd01957923573386351c3b1005`](https://github.com/plausible/analytics/commit/24ea392a0f9d55cd01957923573386351c3b1005) · [lib/plausible/cache/warmer.ex L77–123](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/cache/warmer.ex#L77-L123) · [lib/plausible/cache.ex L221–234](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/cache.ex#L221-L234) · [lib/plausible/site/cache.ex L46–68](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/site/cache.ex#L46-L68)  
受信可否の判定は [PR #2472](https://github.com/plausible/analytics/pull/2472) [`356575ef78da26cf8dfaa3fb1d05ace24d7f5442`](https://github.com/plausible/analytics/commit/356575ef78da26cf8dfaa3fb1d05ace24d7f5442) · [lib/plausible/site/gate_keeper.ex L30–61](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/site/gate_keeper.ex#L30-L61)。サイト削除との接続はPE-0123の変更。[lib/plausible/site/removal.ex L35–40](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/site/removal.ex#L35-L40) · [削除配信 L85–96](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/cache.ex#L85-L96)

**何が問題だったか**　PRの報告では、起動時の全件取得でDB接続待ちがタイムアウトしても成功扱いになり、次の全更新まで空のままになった。報告の約3時間・readiness 500は `TrackerScriptCache` の例。`Site.Cache` は別の周期で同じ更新機構を使う。直近15分の変更だけを読む差分更新では、古くから変わらない設定を復元できない。[トラッカーの更新設定 L188–202](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/application.ex#L188-L202)

**確認した実コード（上流）**　`Site.Cache` はサイトID、現・旧ドメイン、取り込み制限の値を選び、チームと売上目標も読み込む。`{domain, object}` と `{domain_changed_from, object}` を同時に登録する。全件更新は15分＋最大10秒のばらつき、差分は30秒ごと。キャッシュ有効時の `get` は `Adapter.get(cache_name, key)` を返し、無効時にDBを読む。通常のミスごとにDBを引く構造ではない。[保持項目 L26–32](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/site/cache.ex#L26-L32) · [別名 L93–102](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/site/cache.ex#L93-L102) · [lib/plausible/application.ex L67–81](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/application.ex#L67-L81) · [読取分岐 L98–110](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/cache.ex#L98-L110) · [格納先 L57–65](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/cache/adapter.ex#L57-L65)

サイトの受信可否にも影響する。`GateKeeper` はキャッシュでサイトが見つからなければ `{:deny, :not_found}` を返す。通常サイトで受信期限を過ぎていれば `:payment_required`、流量制限の判定に進むと閾値なしは許可、0は遮断、正の閾値を超えると `:throttle` になる。受信を拒否したイベントはパイプラインへ進まない。[受信条件 L43–80](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/site/gate_keeper.ex#L43-L80) · [ドメイン別の判定 L64–86](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/event.ex#L64-L86)

全件更新の取得・マージで失敗を捕捉すると `{:error, e}`。再試行間隔を設定した場合に限り、`backoff = retry_interval * Integer.pow(2, retry - 1)` と最大約3分の1の乱数を使う。サイト全件用は初期値30秒、既定上限3回で、待ち時間は順に30〜40秒、60〜80秒、120〜160秒。`{:retry, ref}` が現在の参照と一致するときだけ再実行する。[既定値 L27–30](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/cache/warmer.ex#L27-L30) · [再試行と参照の照合 L77–123](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/cache/warmer.ex#L77-L123)

**設計判断とトレードオフ**　差分は旧キーを消さず、非空の全件更新は集合差を消す。例外として `def merge_items([], _), do: :ok` があるため、最後の1件を消して次の全更新が空でも前の値は残り得る。削除時には現・旧キーの両方へ明示通知する。`Task.start` 内のRPCで全ノードの削除完了を待つ保証は未確認。[差分・全件・空集合 L133–185](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/cache.ex#L133-L185)

**上流テスト（あり）**　DB障害時のエラー、成功後の再試行停止、回数制限、通常周期後の遅延通知無視、空の更新で現状維持、削除後に新旧キーが消えることを検査する。別のテストでは、削除サービスを経由せずDBから直接サイトを消した直後はキャッシュで許可され、別サイトを残して全更新すると拒否に変わる。[test/plausible/site/gate_keeper_test.exs L112–133](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/site/gate_keeper_test.exs#L112-L133) · [test/plausible/cache_test.exs L77–83](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/cache_test.exs#L77-L83) · [再試行 L219–274](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/cache_test.exs#L219-L274) · [古い通知 L297–320](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/cache_test.exs#L297-L320) · [test/plausible/site/cache_test.exs L252–268](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/site/cache_test.exs#L252-L268) · [test/plausible/site/site_removal_test.exs L127–147](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/site/site_removal_test.exs#L127-L147)

**今回の実測**　`Warmer` のコールバックを直接呼び、最初の2回が失敗する取得関数を与えた。古い参照を再送しても取得回数は2回のまま。正しい参照で3回目に成功し、同じ通知を再送しても追加呼び出しはなかった。スケジューラの動作や実DBは未検証。

**自製品の検証条件**　2ノードで旧名のある最終サイトを削除し、片方に通知が届かない状況を作る。空の全件応答を含めて、新旧名の受理が設定期限内に両ノードで0件になるか検査する。完全な空集合と取得失敗を区別し、最後に成功した全件取得の時刻と未回復ノード数を監視する。

**転用原則**　起動時の復元、日常の差分更新、削除の伝播にそれぞれ完了条件を置く。最後の1件を消す試験で、古い値が残る経路を探す。

## PE-0126　イベントをバイト数と時間で束ね、リンク先の終了からバッファを守る

**領域タグ**　14 Queue・11 Error Handling・05 Database　｜　**重要度**　最重要　｜　**公開前必須度**　P0

**出典**　[PR #6454](https://github.com/plausible/analytics/pull/6454) [`7259b4857c50721db43d33fdb971076fb2aa43d1`](https://github.com/plausible/analytics/commit/7259b4857c50721db43d33fdb971076fb2aa43d1) · [lib/plausible/ingestion/write_buffer.ex L43–86](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/write_buffer.ex#L43-L86) · [test/plausible/ingestion/write_buffer_test.exs L8–45](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/ingestion/write_buffer_test.exs#L8-L45)

**何が問題だったか**　`WriteBuffer` は終了シグナルをメッセージとして受け取る。リンク先の終了で届いた `:EXIT` を処理できずにバッファ自身が停止すると、まだ送信していない行が影響を受ける。これはイベントごとのINSERTを避けてメモリに束ねたときの故障単位になる。

**確認した実コード（上流）**　コンパイル時にスキーマから列・型・ヘッダーと `FORMAT RowBinaryWithNamesAndTypes` のSQLを準備する。イベント用とセッション用のバッファは別プロセス。各呼び出し側でバイナリ化し、`GenServer.cast(server, {:insert, row_binary})` で渡す。[事前準備 L117–156](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/write_buffer.ex#L117-L156) · [lib/plausible/event/write_buffer.ex L25–33](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/event/write_buffer.ex#L25-L33) · [lib/plausible/session/write_buffer.ex L25–38](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/write_buffer.ex#L25-L38) · [起動 L211–214](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/application.ex#L211-L214) · [受付と初期化 L12–40](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/write_buffer.ex#L12-L40)

`IO.iodata_length(row_binary)` を加算し、`state.buffer_size >= state.max_buffer_size` か `:tick` でフラッシュする。既定は100,000**バイト**と5,000ミリ秒。非空なら `IngestRepo.query!(insert_sql, [header | buffer], insert_opts)` を呼ぶ。修正後は `handle_info({:EXIT, _from, reason}, state)` で警告を出して `{:noreply, state}` を返す。正常な停止処理でも残りを送る。[config/runtime.exs L137–151](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/config/runtime.exs#L137-L151) · [IngestRepo設定 L708–715](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/config/runtime.exs#L708-L715) · [送信と既定値 L89–115](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/write_buffer.ex#L89-L115)

**設計判断とトレードオフ**　バイト基準なら行幅の差を扱いやすく、時間基準なら低流量でも送れる。ただし追加した後で閾値を判定するため、最大メモリの保証にはならない。送信処理中もメールボックスには届き得る。非同期投入成功、ClickHouseの受付、イベントとセッション両方の保存は別々の時点になる。強制停止後の復旧や応答喪失時の重複排除は未確認。

**上流テスト（あり）**　実際にプロセスをリンクし、終了後の生存、明示フラッシュの成功、警告と理由を確認する。テストは行を投入していないため、未送信データの内容までは検査していない。[リンク先終了の回帰試験 L10–45](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/ingestion/write_buffer_test.exs#L10-L45)

**今回の実測**　実際の `WriteBuffer` でDB呼び出しを記録用関数に置き換え、閾値5バイト、ヘッダー `H` を設定した。`abc` を保持したままリンク先が終了し、`de` を追加すると `Habcde` が1回だけ届いた。手動の `:tick` で `Hf`、正常停止で `Hg`、空の明示フラッシュで追加送信0回。入力は合成バイト列で、RowBinaryの互換性検査は含まない。

**自製品の検証条件**　最大サイズの直前・一致・超過、低流量、DB遅延、送信直後の切断、強制終了を試す。試験用連番で受理数、DBの異なる連番数、重複数、最古の未送信時間を突合する。損失許容0件の用途では、再送可能な永続記録ができるまで成功応答を返さない方式を検証する。

**転用原則**　まとめ書きの閾値と耐久性の約束を分ける。ピーク時にはバッファ内のバイト数、待ちメッセージ数、最古の受理時刻を一緒に見る。

## PE-0127　並行するPVを直列化し、旧セッションを負の行で打ち消す

**領域タグ**　07 Concurrency・05 Database・15 Caching　｜　**重要度**　最重要　｜　**公開前必須度**　P0

**出典**　[PR #4493](https://github.com/plausible/analytics/pull/4493) [`8a1c6e0913697a082a5467ee1042c91668ceea53`](https://github.com/plausible/analytics/commit/8a1c6e0913697a082a5467ee1042c91668ceea53) · [lib/plausible/session/cache_store.ex L16–47](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/cache_store.ex#L16-L47) · [test/plausible/session/cache_store_test.exs L39–108](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/session/cache_store_test.exs#L39-L108)  
明示的なロックからワーカーへの振り分けに移った変更は [PR #5113](https://github.com/plausible/analytics/pull/5113) [`ccdf50b7349b1cc1da3f8804b583f32ab3563eb9`](https://github.com/plausible/analytics/commit/ccdf50b7349b1cc1da3f8804b583f32ab3563eb9) · [lib/plausible/session/balancer.ex L14–36](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/balancer.ex#L14-L36)

**何が問題だったか**　同じセッションに2件のPVが並行到着し、どちらも「1 PV」の状態を読んで「2 PV」を作ると、同じ旧行を二度取り消してしまう。後からDBでまとめる方式では、書き込み前の更新順序も正しさの条件になる。

**確認した実コード（上流）**　通常経路では `:erlang.phash2(user_id, Plausible.Session.BalancerSupervisor.size()) + 1` でワーカーを決め、`GenServer.call` で検索・更新を直列化する。セッション検索のキーにはサイトIDも入る。新規は正の1行、既存の通常イベントでは `buffer_insert.([%{found_session | sign: -1}, %{updated_session | sign: 1}])`。`engagement` は既存キャッシュの時刻を更新し、同じ加算はしない。[更新と検索 L49–97](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/cache_store.ex#L49-L97) · [PVとイベントの加算 L121–149](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/cache_store.ex#L121-L149)

| 表 | 固定版のDDLで確認した構成 | 集計での扱い |
| --- | --- | --- |
| `events_v2` | `MergeTree`、月は `toYYYYMM(timestamp)`。整列はサイト、日、名称、利用者、時刻。[priv/ingest_repo/structure.sql L309–314](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/priv/ingest_repo/structure.sql#L309-L314) | イベントの発生月に入る。 |
| `sessions_v2` | `VersionedCollapsingMergeTree(sign, events)`、月は `toYYYYMM(start)`。整列はサイト、開始日、利用者、セッション。[priv/ingest_repo/structure.sql L51–56](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/priv/ingest_repo/structure.sql#L51-L56) | セッション開始月に入る。`events` が版になる。両表とも `SAMPLE BY user_id`。 |

集計式は訪問数に符号の和、PVに符号とPV数の積の和を使い、0を下限にして標本補正する。たとえば連続3 PVは、マージ前に `+1, −1, +2, −2, +3` のPV寄与になる。行数5、訪問数1、正味3 PVである。[符号付き集計 L457–472](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/stats/sql/expression.ex#L457-L472)

**設計判断とトレードオフ**　都度の行更新を追記に変えられる一方、同じワーカーに割り当てた別の利用者も待つ可能性がある。呼び出しのタイムアウトは1,000ミリ秒。時間切れ後も先行処理が完了する例がある。複数ノードをまたぐ排他、重複配信の自動排除、稼働中クラスタとDDLダンプの一致は未確認。[待ち時間 L10–35](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/cache_store.ex#L10-L35) · [遅い先行処理 L112–147](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/session/cache_store_test.exs#L112-L147)

**上流テスト（あり）**　遅い処理を挟み、取消行と更新行の順、2 PV、3 PVを検査する。単一・複数のパートに分けて書いた後の入口と出口、直帰判定も確認する。[更新の順序 L75–108](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/session/cache_store_test.exs#L75-L108) · [パートをまたぐ相殺 L613–663](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/session/cache_store_test.exs#L613-L663)

**今回の実測**　PE-0121と同じ分離試験で、3 PVの出力は符号が `[1, -1, 1, -1, 1]`、符号の和1、PVとの積の和3だった。さらに、利用者ごとに同じ時刻の20 PVを20個のTaskから1ワーカーへ並行投入した。異なる利用者で10回試し、毎回、更新行39件・セッションID 1種類・正味1訪問・20 PVを確認した。実キャッシュの競合、複数ノード、ClickHouseのマージは未確認。

**自製品の検証条件**　同一セッションに固有の3 PVを並行送信する。1回の送信と分割送信で、符号付き集計、`FINAL` での読取、元イベント数を突合する。月末開始・翌月終了でも結果を1訪問・3 PVとし、別サイトの同時書き込みは混ぜない。負の中間値は0に丸める前にも記録する。

**転用原則**　取消行を使う設計では、誰がどの旧版を一度だけ取り消すかを決める。マージ前後と月境界で同じ数になることを確かめる。

## PE-0128　後片付けの失敗で、取り込み済みの統計を消さない

**領域タグ**　05 Database・11 Error Handling・12 Retry・14 Queue　｜　**重要度**　最重要　｜　**公開前必須度**　P0

**出典**　[PR #6547](https://github.com/plausible/analytics/pull/6547) [`fb0f0a251d99387781a5b04ea7527084d6c1a903`](https://github.com/plausible/analytics/commit/fb0f0a251d99387781a5b04ea7527084d6c1a903) · [lib/workers/import_analytics.ex L58–100](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/import_analytics.ex#L58-L100) · [test/workers/import_analytics_test.exs L328–395](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/workers/import_analytics_test.exs#L328-L395)

**何が問題だったか**　PRによれば、自己ホスト環境で取り込み元ファイルを消せず `LocalImportAnalyticsCleaner` が落ちると、同じキューを扱うエラー処理が取り込み本体の失敗とみなした。すでに完了したインポートのClickHouse統計まで消え得た。清掃のリトライと、統計のやり直しは目的が違う。

**確認した実コード（上流）**　`ImportAnalytics` が `[:oban, :job, :exception]` にハンドラーを登録する。`@worker inspect(__MODULE__)` と `worker: @worker`、引数の `import_id`、例外の `state` を照合して分岐する。他のジョブは `defp on_job_exception(_meta), do: :ignore`。[ジョブの識別 L9–29](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/import_analytics.ex#L9-L29) · [失敗処理 L115–142](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/import_analytics.ex#L115-L142)

| 例外の発生元 | 一時失敗 `:failure` | 最終失敗 `:discard` |
| --- | --- | --- |
| 取り込み本体 | 対象の統計を消し、`:transient_fail` を通知。 | `import_fail(site_import, [])` で統計を消し、失敗状態の記録・通知・メール送信を行う。 |
| 清掃ジョブ | 取り込み本体の例外ハンドラーは無視。 | 同じく無視。清掃自体の失敗は残る。 |

削除SQLは `WHERE site_id = {$0:UInt64} AND import_id = {$1:UInt64}`。従来形式の `legacy` では同じサイトの `import_id = 0` も対象とする。サイト全体を渡す別の関数とは消す範囲が違う。[lib/plausible/purge.ex L48–79](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/purge.ex#L48-L79)

**設計判断とトレードオフ**　キューを増やさず、失敗した作業だけに補償を限定できる。ただし、Postgresの状態変更とClickHouseでの削除は別々に進む。削除発行直後のプロセス停止、再取り込みとの競合、清掃が最終失敗したファイルの回収期限は未確認。

**上流テスト（あり）**　本体の一時失敗でClickHouseの対象行が0件かつメールなし、最終失敗でPostgresの状態が失敗かつメールあり。清掃側の2通りはいずれも1行・完了状態を保持し、メールなし。他のインポートを残す試験もある。[本体 L336–359](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/workers/import_analytics_test.exs#L336-L359) · [清掃 L361–395](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/workers/import_analytics_test.exs#L361-L395) · [test/plausible/purge_test.exs L71–92](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/purge_test.exs#L71-L92)

**自製品の検証条件**　同一サイトに完了済みA・B、別サイトにCを用意する。Aの清掃だけを権限エラーにし、再試行中・上限到達時とも3件の完了状態と統計を保持する。Aの本体失敗ではAの部分行だけを0件にし、再実行後の件数と合計を元CSVに合わせる。残ったファイルの期限超過は別のアラートにする。

**転用原則**　補償処理の条件には、失敗した作業、対象ID、再試行の段階を含める。後片付けだけが失敗したときに、成功済みの成果を残す試験を置く。

## PE-0129　契約超過は請求期間で判定し、APIの集中は秒・時間単位で抑える

**領域タグ**　16 Billing・09 Rate Limiting・07 Concurrency　｜　**重要度**　高　｜　**公開前必須度**　P0

**出典**　利用通知は [PR #6056](https://github.com/plausible/analytics/pull/6056) [`31198391b232ad7d0b6f6ed47646f0a619be100f`](https://github.com/plausible/analytics/commit/31198391b232ad7d0b6f6ed47646f0a619be100f) · [lib/plausible/billing/qouta/quota.ex L133–165](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/billing/qouta/quota.ex#L133-L165) · [lib/plausible/teams/grace_period.ex L30–40](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/teams/grace_period.ex#L30-L40)  
チーム単位の制限は [PR #6010](https://github.com/plausible/analytics/pull/6010) [`400bdecf3ea898eac2dbaa9ce40e11f30bac6c2c`](https://github.com/plausible/analytics/commit/400bdecf3ea898eac2dbaa9ce40e11f30bac6c2c) · [lib/plausible_web/plugs/authorize_public_api.ex L115–159](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible_web/plugs/authorize_public_api.ex#L115-L159)、共通処理への切り出しは [PR #6752](https://github.com/plausible/analytics/pull/6752) [`535a4fc1b079e47754f2d1ea7d7133022dbb5a7f`](https://github.com/plausible/analytics/commit/535a4fc1b079e47754f2d1ea7d7133022dbb5a7f) · [lib/plausible_web/controllers/api/rate_limit.ex L27–69](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible_web/controllers/api/rate_limit.ex#L27-L69)

**何が問題だったか**　契約量を一時的に超えた顧客には説明と猶予が要る。一方、1時間分のAPI要求が短時間に集中すれば、月次の判定では読取負荷を抑えられない。APIキーを追加するたびに契約枠まで増える設計も避けたい。

**確認した実コード（上流）**

1. **計量**　請求日から当期・前期・前々期の範囲を作る。`events_v2` で `e.name != "engagement"` に絞り、`total: pageviews + custom_events` とする。サイトIDを1,000件ずつに分け、この読取は `parallel_tasks(max_concurrency: 10)` で合算する。通常の並列実行関数の既定値は3。[lib/plausible/teams/billing.ex L513–549](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/teams/billing.ex#L513-L549) · [lib/plausible/stats/clickhouse.ex L57–81](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/stats/clickhouse.ex#L57-L81) · [lib/plausible/clickhouse_repo.ex L21–48](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/clickhouse_repo.ex#L21-L48)
2. **通知と猶予**　画面向け関数は `with_margin: false`。他の優先条件がなければ当期90%以上で接近を知らせる。一般契約のクラウド側ジョブは `ceil(limit * (1 + margin))`（既定0.1）を使い、`usage < limit` でなければ到達と判定する。`:penultimate_cycle in exceeded && :last_cycle in exceeded` なら所有者・請求担当へ通知し、7日間の猶予を開始する。既存の猶予解除は直近完了期を使い、企業契約には手動管理の分岐がある。[通知の優先順位 L219–250](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/billing/qouta/quota.ex#L219-L250) · [通知境界 L266–285](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/billing/qouta/quota.ex#L266-L285) · [lib/plausible/billing/qouta/limits.ex L7–12](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/billing/qouta/limits.ex#L7-L12) · [lib/workers/check_usage.ex L74–87](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/check_usage.ex#L74-L87) · [一般契約 L105–131](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/check_usage.ex#L105-L131) · [企業契約と判定 L144–185](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/check_usage.ex#L144-L185) · [クラウド用cron L867–876](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/config/runtime.exs#L867-L876)
3. **即時制限**　チームを解決できれば `team.identifier`、該当する旧方式ではユーザーIDがキーになる。時間枠を先に消費し、通れば短時間枠を判定する。ETSの `{key, bucket}` を `div(now(), scale)` で切り替え、初期化は `:ets.insert_new`、加算は `:atomics.add_get`。`count <= limit` の間は許可し、超過はHTTP 429にする。基本設定とCEの値は異なる。[キーと判定順 L6–35](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible_web/controllers/api/rate_limit.ex#L6-L35) · [lib/plausible/rate_limit.ex L33–57](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/rate_limit.ex#L33-L57) · [応答 L372–378](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible_web/plugs/authorize_public_api.ex#L372-L378) · [config/config.exs L92–95](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/config/config.exs#L92-L95) · [config/ce.exs L19–22](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/config/ce.exs#L19-L22)

**設計判断とトレードオフ**　2期の判定で一過性の増加を吸収できるが、即時の負荷対策には別の制限が要る。短時間枠で拒否しても先に使った時間枠を戻す処理はこの経路にない。固定窓の境界前後には要求が集中し得る。ETSはノード内の状態で、全ノード合算の厳密な枠、実請求額、超過時の全取り込み停止は未確認。

**上流テスト（あり）**　1期だけの超過、10%未満の超過、2期連続の超過、回復時の解除、90%通知を確認する。APIでは同時4件に対して上限3件、短時間・時間枠の拒否、旧方式キーでも対象サイトのチーム枠を使う例を検査する。[test/workers/check_usage_test.exs L172–248](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/workers/check_usage_test.exs#L172-L248) · [猶予解除 L328–361](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/workers/check_usage_test.exs#L328-L361) · [test/plausible/billing/quota_test.exs L1454–1470](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/billing/quota_test.exs#L1454-L1470) · [test/plausible/rate_limit_test.exs L69–85](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/rate_limit_test.exs#L69-L85) · [test/plausible_web/controllers/api/rate_limit_test.exs L13–59](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible_web/controllers/api/rate_limit_test.exs#L13-L59) · [test/plausible_web/plugs/authorize_public_api_test.exs L589–631](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible_web/plugs/authorize_public_api_test.exs#L589-L631)

**今回の実測**　流量制限の2モジュールを直接読み、テスト補助関数だけを抜き出して基本設定で`RateLimit` のExUnitテスト2ファイルを分離実行した。**9件成功、失敗0件**。別途、時間枠2・短時間枠1で連続3件を送り、許可→短時間枠拒否→時間枠拒否になった。HTTPやDBを使う試験は実行していない。[環境設定 L8–30](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/support/test_utils.ex#L8-L30) · [非同期の待機 L276–287](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/support/test_utils.ex#L276-L287) · [5件 L10–85](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/rate_limit_test.exs#L10-L85) · [4件 L13–59](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible_web/controllers/api/rate_limit_test.exs#L13-L59)

課金側は実際の `Limits` と判定関数の抜粋を使った。上限10,000で前々期・前期が10,999と11,000なら偽、両方11,000なら真。上限100では閾値111、100,000では110,001になった。小数の乗算を切り上げるため、整数による10%増の計算と1件ずれる入力がある。実プランへの影響は未確認。

**自製品の検証条件**　契約の閾値を整数比で定義し、ちょうど・前後1件、月末、遅着、通知ジョブ再実行で使用量・猶予開始・メール回数を照合する。2キー・2ノード・別チームで同時送信し、拒否要求の消費、窓の切替、再起動後まで測る。契約で全体上限を約束する場合は全ノードの許可総数で判定する。

**転用原則**　課金の計量単位、猶予の判定単位、瞬間負荷の制限単位を契約と実装の両方に書く。閾値と等しい場合を試験から外さない。

## PE-0130　公開ルートとサーバー発行値を、配布版ごとに点検する

**領域タグ**　04 Input Validation・02 Authorization・20 CI/CD　｜　**重要度**　最重要　｜　**公開前必須度**　P0

**出典**　Storybookの取り外しは [PR #6344](https://github.com/plausible/analytics/pull/6344) [`ca8156a964b05f1619c0cf102fc6f46728625a53`](https://github.com/plausible/analytics/commit/ca8156a964b05f1619c0cf102fc6f46728625a53)、CE向け変更は [`ce6c8468e7f9c2a57fd09000f80c2ef8d922a0d6`](https://github.com/plausible/analytics/commit/ce6c8468e7f9c2a57fd09000f80c2ef8d922a0d6)。変更先は [lib/plausible_web/router.ex の旧登録 L112–117](https://github.com/plausible/analytics/blob/5a7c3ca9f86c73c6e549d0f08cb724eef66863a6/lib/plausible_web/router.ex#L112-L117) と [同ファイルのCE 3.2.1版](https://github.com/plausible/analytics/blob/e4f5a87a5570bd61605217e7ceb376636db8eddb/lib/plausible_web/router.ex)。  
カーソルの修正は [PR #6912](https://github.com/plausible/analytics/pull/6912) [`e83d0bad07c0d2258ab87af2cbea1cd02bae594d`](https://github.com/plausible/analytics/commit/e83d0bad07c0d2258ab87af2cbea1cd02bae594d)、CE向け変更は [`2f1c271b09b92b50fefbfaa6830770e43763b556`](https://github.com/plausible/analytics/commit/2f1c271b09b92b50fefbfaa6830770e43763b556)。[lib/plausible/pagination.ex L10–36](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/pagination.ex#L10-L36) · [署名と検証 L53–70](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/pagination.ex#L53-L70)

**何が問題だったか**　公式公表の2件は、到達に必要な権限と、修正を確認する場所が異なる。

| 公表・重要度 | 公式の対象範囲 | 守るべき境界と修正版 |
| --- | --- | --- |
| [GHSA-mhcv-h7gf-57cf](https://github.com/plausible/analytics/security/advisories/GHSA-mhcv-h7gf-57cf)・Critical | CE 3以上、3.2.1未満 | 認証なしで到達できた開発用画面に起因するリモートコード実行。3.2.1で該当エンドポイントを除去。 |
| [GHSA-g297-gc38-5wjr](https://github.com/plausible/analytics/security/advisories/GHSA-g297-gc38-5wjr)・High | CE 2.1.0以上、3.2.2未満 | 有効なPlugins APIトークンがある場合でも、ページ送りの値の発行元未検証がリモートコード実行につながった。3.2.2で修正。 |

**確認した実コード（上流）**　CE 3.2.0のルーターにある `live_storybook` の登録は3.2.1で消える。もう一方では、返却する前後のカーソルに `sign_cursor` を適用し、入力時は `Phoenix.Token.verify(PlausibleWeb.Endpoint, @cursor_salt, signed_cursor)` の成功値だけをページング処理に渡す。不正な値・非文字列は `ArgumentError`。3.2.1は後者の対象範囲に残る。

**設計判断とトレードオフ**　開発用の画面は本番ビルドの公開面から外し、外部を経由して戻る値は利用者の認証と別に発行元を確かめる。旧カーソルを保持する利用者にはページの再取得が必要になり得る。署名対象からはテナントや操作権限の再検証まで保証できない。実環境の侵害有無と既存トークンの運用状況は未確認。

**上流テスト（署名はあり、ルート除去の専用試験は未確認）**　次ページと前ページの往復、不正な値を両方向で拒否する試験、目標と共有リンクのページ送りを確認した。StorybookのCE向け削除コミットにテストファイルの変更はなく、固定版のテスト群にも該当ルート専用の試験は見つからなかった。[test/plausible/pagination_test.exs L46–79](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible/pagination_test.exs#L46-L79) · [test/plausible_web/plugins/api/controllers/goals_test.exs L782–814](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible_web/plugins/api/controllers/goals_test.exs#L782-L814) · [test/plausible_web/plugins/api/controllers/shared_links_test.exs L251–305](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/test/plausible_web/plugins/api/controllers/shared_links_test.exs#L251-L305)

**今回の実測**　公表2件を候補JSONと突合し、CE 3.2.0・3.2.1のルーター各1ファイルをGitのblob IDと照合した。3.2.1から3.2.2でページング実装のblobが替わり、[3.2.2の署名検証 L53–70](https://github.com/plausible/analytics/blob/8ace1f34f6ebc1d6257ffdc6f9e5a16b6728045c/lib/plausible/pagination.ex#L53-L70)と署名導入PRの実装は同一だった。配布イメージの起動や脆弱性の再現は実施していない。

**自製品の検証条件**　本番相当のビルドからルート一覧を取得し、開発専用ルートの登録0件を確認する。正規カーソルの往復、無効な署名の拒否、権限取消後の再認可、旧版からの更新直後の再取得を試す。無効入力で未検証値が下流に渡らず、他テナントの行が返らないことを検査する。

**転用原則**　公開する機能と受け取る値の両方に許可条件を置く。修正の判定には、実際に配る版のルートと実装を使う。

## 個人データを持たずに事業を成立させる Privacy-by-Design × 大量イベント処理の設計原則（5項目）

ここで最小化するのは、訪問者の生の識別情報と長期の行動履歴を結び付ける材料である。契約者の連絡先、管理者の除外設定、個々の出力ファイルには、用途ごとの管理が別途必要になる。

1. **数えたい期間から識別子の寿命を決める。** 日次の鍵と継続セッションの照合を分け、鍵の掃除と日付境界の集計を一緒に試す。[lib/plausible/session/salts.ex L63–95](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/salts.ex#L63-L95) · [lib/plausible/session/cache_store.ex L72–97](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/session/cache_store.ex#L72-L97)
2. **受信した項目をそのまま書き込まない。** IPから必要な地域属性を作り、分析用に定義した列だけを送る。自由入力と失敗ログにも同じ保存基準を適用する。[lib/plausible/ingestion/geolocation.ex L4–21](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/geolocation.ex#L4-L21) · [lib/plausible/clickhouse_event_v2.ex L10–59](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/clickhouse_event_v2.ex#L10-L59) · [lib/plausible/ingestion/persistor/remote.ex L158–162](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/persistor/remote.ex#L158-L162)
3. **何を共有できるかに合わせてキャッシュを分ける。** 画面の統計、サーバーの推定量、サイトの受理設定には、それぞれ別のキー・鮮度・削除方法を設ける。[assets/js/dashboard/hooks/use-query-api.ts L89–120](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/assets/js/dashboard/hooks/use-query-api.ts#L89-L120) · [extra/lib/plausible/stats/sampling_cache.ex L31–54](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/extra/lib/plausible/stats/sampling_cache.ex#L31-L54) · [lib/plausible/site/removal.ex L35–40](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/site/removal.ex#L35-L40)
4. **高速化した後も正味の件数を説明できるようにする。** 受理、バッチ送信、符号付き集計を照合する。課金には期間と対象イベントを固定した計量値を使い、ダッシュボードの標本推定を持ち込まない。[lib/plausible/ingestion/write_buffer.ex L43–66](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/ingestion/write_buffer.ex#L43-L66) · [lib/plausible/stats/sql/expression.ex L457–472](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/stats/sql/expression.ex#L457-L472) · [lib/plausible/stats/clickhouse.ex L57–78](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/stats/clickhouse.ex#L57-L78)
5. **DBをまたぐ処理は、残ったデータで完了を判定する。** メタデータを消す前に削除対象を記録し、対象月の統計、別サイトの無傷、書き出したファイルの期限を確認する。清掃失敗で完了済みの処理を巻き戻さない。[lib/plausible/site/removal.ex L17–24](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/site/removal.ex#L17-L24) · [lib/workers/clickhouse_clean_sites.ex L85–123](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/clickhouse_clean_sites.ex#L85-L123) · [lib/plausible/exports.ex L140–184](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/plausible/exports.ex#L140-L184) · [lib/workers/import_analytics.ex L76–100](https://github.com/plausible/analytics/blob/9e2c4467f8ca404a6fb510db16949a4aa6e73c3b/lib/workers/import_analytics.ex#L76-L100)
