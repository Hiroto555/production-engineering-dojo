# Langfuseで追うAI SaaSの原価・観測・データ削除

Wave 3・Task 14 ｜ 2026年12月12日（日本時間） ｜ PE-0101〜PE-0110

**同じトレースに、三つの違う数値が対応する。** LLMの推論原価はモデル・料金階層・トークン内訳で決まる。観測サービスの従量課金は取り込んだ単位を重複排除して数える。使用量画面は時間帯ごとの概算を返す。トレースの削除、再送、価格の改定が起きてもそれぞれを説明できるように、どの時刻とIDを使い、どこに何が残るかを追った。

| 主領域 | 事例 | 設計レビューで確かめること |
| --- | --- | --- |
| 23 FinOps・4件 | PE-0101〜PE-0104 | 使用量の正規化、組織別の単価、削除に耐える課金台帳、外部メーターとの突合 |
| 25 Privacy・3件 | PE-0105〜PE-0107 | 保持期限と全削除の差、派生表・S3・マスキング前の原本 |
| 18 Observability／14 Queue・2件 | PE-0108〜PE-0109 | S3のスロットリング、ClickHouse書込み、二重処理を防ぐ比較試験 |
| 02 Authorization／03 Multi-tenancy・1件 | PE-0110 | 組織キーで選択したプロジェクトと許可された操作の組合せ |

## 根拠と読み方

- [重要コミット120件](../../data/candidates/wave3_langfuse_commits.json)・[マージ済みPRとレビュー](../../data/candidates/wave3_langfuse_prs.json)・[公式Advisory 4件](../../data/candidates/wave3_langfuse_advisories.json)を照合。PRは依頼書の200件に対し、実データは重複のない242件。全件を選定対象にした。レビュー内のコメント実数は958件で、集計欄の合計962件とは4件差がある。差の理由は未確認。採用したレビューの指摘はマージ後のコードで再確認した。
- ローカル部分クローンの参照点は [bd5923b37aa0e4a388de52d40d7d341673942650](https://github.com/langfuse/langfuse/commit/bd5923b37aa0e4a388de52d40d7d341673942650)。事例ごとに該当コミットのファイルと行を固定した。手元にない過去版はGitHubから個別に読み、取得した延べ22ファイルの内容から再計算したGit blob IDをローカルのツリーと照合した。PR一覧にない番号はGit履歴のコミット件名から確認した。PII対策の導入経緯はリポジトリ履歴まで遡った。
- 比較対象は[LiteLLMの事例台帳](litellm_finops_10.md)のPE-0051〜0060。[Bible v1.0](../bible/production_engineering_bible_v1.0.md)でLiteLLMだけが根拠だった「23 FinOps」に、観測サービスの課金と保存の観点を加える。
- **上流**は当該版の実装・テスト定義・コミットの説明。**設計判断**と**普遍原則**は本稿の評価。**自製品向け**は未実施の受入条件で、今回の限定検証は末尾に分けた。重要度は影響、P0は該当機能を公開する前の必須条件、P1は記載の規模・移行段階で優先する条件を表す。公式の深刻度はAdvisory表に限る。

## 23 FinOps　推論単価から組織別の計量まで

### PE-0101　キャッシュ書込みを保存時間別に分け、残りだけに共通単価を使う

- **領域タグ／重要度／公開前必須度**　23 FinOps・04 Input Validation・16 Billing ／ 高 ／ **P0**（トークン従量制・予算制御）
- **出典**　[PR #21860](https://github.com/langfuse/langfuse/pull/21860) [c633a99bafdea6bc6936357057ebec6f5fa4bada](https://github.com/langfuse/langfuse/commit/c633a99bafdea6bc6936357057ebec6f5fa4bada)。変更箇所は [`packages/shared/src/server/ingestion/types.ts` L153–205](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/ingestion/types.ts#L153-L205)、[`packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts` L112–139](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts#L112-L139)、[`ai-gateway/src/providers/usage/formats.rs` L83–106](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/ai-gateway/src/providers/usage/formats.rs#L83-L106)。
- **何が問題だったか（上流）**　PRによると、OpenAI互換の使用量内訳に入れ子の `cache_write_tokens_details` が来ると、平坦な値を想定したスキーマから汎用処理へ落ちた。正規化した入力・出力キーが揃わず、費用が空欄や0になり、総数の二重計上も起こり得た。レビューでは、後段の計算を直してもGatewayの前処理で内訳が消える点が指摘された。
- **確認した実コード（上流）**　[Responsesの正規化 L299–310](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/ingestion/types.ts#L299-L310)は数値の内訳を入力総数から控除し、その後で30分・12時間に分ける。書込み合計が欠けた場合だけTTL別の和を入力から引く。合計がある場合は下記の差額が正のときだけ集約キーに残す。料金は個別単価を優先し、欠けたTTLだけ共通の書込み単価を探す。[費用が明示された場合 L91–109](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts#L91-L109)は他の欄を推定で埋めない。[採用した価格とモデルの返却 L160–177](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts#L160-L177)も確認した。

```ts
if (result["input_cache_write_tokens"] === undefined && attributed > 0) {
  result.input = Math.max(result.input - attributed, 0);
}

const remainder = (result["input_cache_write_tokens"] ?? 0) - attributed;
if (remainder > 0) {
  result["input_cache_write_tokens"] = remainder;
} else {
  delete result["input_cache_write_tokens"];
}
```

- **設計判断とトレードオフ**　LiteLLMのPE-0053はストリームの前後に分かれた入力と出力を復元する。ここでは一つの応答の親子内訳を排他的にする。入力1,000のうち書込み600、うち30分200・12時間300なら、通常400＋共通100＋200＋300＝1,000。集約値と明細が矛盾するとき、負の残差を捨てる処理だけでは総量一致を保証できない。
- **検証テスト方法（上流）**　あり。[`packages/shared/src/server/ingestion/types.test.ts` L4–132](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/ingestion/types.test.ts#L4-L132) は合計なし、部分残差、順序、未知の入れ子を含む。[Rustの入力JSONからの試験 L128–155](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/ai-gateway/src/providers/usage/formats.rs#L128-L155)と [`packages/shared/src/server/pricing-tiers/gatewayCostFixture.test.ts` L389–419](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/pricing-tiers/gatewayCostFixture.test.ts#L389-L419) もある。[`ai-gateway/tests/fixtures/cost-cases.json` L292–327](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/ai-gateway/tests/fixtures/cost-cases.json#L292-L327) の期待原価は通常入力0.20、30分0.125、12時間0.25の計 **0.575 USD**。
- **検証テスト方法（自製品向け）**　同じ入力をSDK・Gateway・再取込の各経路へ送る。TTL合計が親を超える異常系、単価0、単価なし、明示費用0を区別し、正規化後の合計と料金明細を照合。矛盾は件数を記録して要確認に回す。
- **普遍原則**　親の合計と内訳に同じトークンを二度載せない。正規化前の入力から最終金額までを一組の試験データで固定する。

### PE-0102　組織とモデルごとに価格定義を選び、改定後のキャッシュを分離する

- **領域タグ／重要度／公開前必須度**　23 FinOps・15 Caching・03 Multi-tenancy ／ 高 ／ **P0**（組織別単価・支出上限）
- **出典**　[PR #21185](https://github.com/langfuse/langfuse/pull/21185) [8f29abfc01572a82576528ffb5ed358d7cf38061](https://github.com/langfuse/langfuse/commit/8f29abfc01572a82576528ffb5ed358d7cf38061)。変更箇所は [`packages/shared/src/server/ingestion/modelMatch.ts` L318–346](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/packages/shared/src/server/ingestion/modelMatch.ts#L318-L346)、[`web/src/features/ai-gateway/components/GatewayConnectionModelsPage/components/GatewayConnectionModelsTable/components/UnpricedModelsBanner/UnpricedModelsBanner.tsx` L7–21](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/web/src/features/ai-gateway/components/GatewayConnectionModelsPage/components/GatewayConnectionModelsTable/components/UnpricedModelsBanner/UnpricedModelsBanner.tsx#L7-L21)、[`web/src/features/ai-gateway/components/GatewayConnectionModelsPage/components/GatewayConnectionModelsTable/components/ModelPriceTooltip/fns/formatGatewayPricePerMillion.ts` L3–15](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/web/src/features/ai-gateway/components/GatewayConnectionModelsPage/components/GatewayConnectionModelsTable/components/ModelPriceTooltip/fns/formatGatewayPricePerMillion.ts#L3-L15)。価格例はPE-0101で変更されたモデル定義を参照。
- **何が問題だったか（上流）**　有効なモデルに組織用の価格がないと原価追跡に穴が開く。警告には、予算適用時に価格のないモデルへの要求が拒否されるとある。ここで確認したのは価格検索と表示で、全Gateway経路の拒否動作は未確認。
- **確認した実コード（上流）**　[`packages/shared/src/server/ingestion/modelVisibility.ts` L32–51](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/packages/shared/src/server/ingestion/modelVisibility.ts#L32-L51) と [Postgresの一括検索 L368–425](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/packages/shared/src/server/ingestion/modelMatch.ts#L368-L425)では組織独自と共通の定義を対象に正規表現で照合し、下記の順で一つを選ぶ。価格の有無は全階層を見て、表示用には既定階層を優先する。どの階層にも価格がない定義は返さない。[Redisキー L561–566](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/packages/shared/src/server/ingestion/modelMatch.ts#L561-L566)には組織ID・全体と組織の世代・モデル名が入る。[組織定義の変更時 L799–839](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/packages/shared/src/server/ingestion/modelMatch.ts#L799-L839)には組織と配下プロジェクトの世代を更新し、失敗を記録する。

```sql
ORDER BY
  r.model_name,
  vm.scope_rank,
  vm.start_date DESC NULLS LAST,
  vm.updated_at DESC,
  vm.id
```

- **設計判断とトレードオフ**　LiteLLMのPE-0055は応答したデプロイに単価を結び付ける。組織別の価格表では同じモデル名でも権限範囲と改定時点が加わる。このSQLの `start_date` は並べ替えに使われる。この検索による過去の推論時点の価格復元は未確認。キャッシュ世代は失効のための値で、請求証跡には採用した単価と版も必要になる。
- **通貨・丸め（上流と検算）**　表示はUSD単価をDecimalで100万倍し、小数を最低2桁表示する。[TSの原価計算 L125–139](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts#L125-L139)は乗算後に `toNumber()` で数値化し、[`ai-gateway/src/spend/cost.rs` L1–16](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/ai-gateway/src/spend/cost.rs#L1-L16) は `f64` を使う。[`worker/src/constants/default-model-prices.json` L7082–7115](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/worker/src/constants/default-model-prices.json#L7082-L7115) と [同ファイルの別モデル L7276–7309](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/worker/src/constants/default-model-prices.json#L7276-L7309)のStandard定義で、PE-0101の1,000入力に出力50を加えた検算は次のとおり。固定版内の例であり、提供元の現行料金、為替換算、最終請求の端数処理は未確認。

| モデル | 通常入力 | キャッシュ読出し | 書込み共通／30分 | 書込み12時間 | 出力 | 検算原価（USD） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-5.6-sol | 5 | 0.5 | 6.25 | 12.5 | 30 | 0.009125 |
| gpt-5.6-terra | 2 | 0.2 | 2.5 | 5 | 12 | 0.003650 |

単価欄は100万トークン当たりのUSD。読出しは0件。上段なら `(400×5＋300×6.25＋300×12.5＋50×30)÷1,000,000`。

- **検証テスト方法（上流）**　あり。[`web/src/__tests__/server/org-model-definitions.servertest.ts` L744–799](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/web/src/__tests__/server/org-model-definitions.servertest.ts#L744-L799) が組織ごとの価格、他組織・プロジェクト定義の除外、読取拒否を確認。[Redis試験 L799–871](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/web/src/__tests__/server/org-model-definitions.servertest.ts#L799-L871)は未登録をキャッシュした後の作成と削除を扱う。
- **検証テスト方法（自製品向け）**　同じモデル名を2組織で異なる単価にし、改定と旧世代への書戻しを競合させる。価格未登録・無料・照会失敗を別々に判定し、改定前の利用分を再送して当初の金額を再現する。少額の明細を多数集計し、契約で定めた通貨精度・丸めの時点で請求書と突合する。
- **普遍原則**　計上時のモデル、料金階層、単価の版、通貨、丸め規則を再現可能にする。価格が欠けた件数を別に監視する。

### PE-0103　トレースの保持期限から課金件数を切り離す

- **領域タグ／重要度／公開前必須度**　23 FinOps・16 Billing・08 Idempotency・25 Privacy ／ 高 ／ **P0**（取込件数課金）
- **出典**　[PR #18722](https://github.com/langfuse/langfuse/pull/18722) [e6e7e35f800c80236af854394f1d53718ff125aa](https://github.com/langfuse/langfuse/commit/e6e7e35f800c80236af854394f1d53718ff125aa)。変更箇所は [`packages/shared/clickhouse/scripts/dev-tables.sh` L126–197](https://github.com/langfuse/langfuse/blob/e6e7e35f800c80236af854394f1d53718ff125aa/packages/shared/clickhouse/scripts/dev-tables.sh#L126-L197)、[`packages/shared/src/server/repositories/billable-events.ts` L4–21](https://github.com/langfuse/langfuse/blob/e6e7e35f800c80236af854394f1d53718ff125aa/packages/shared/src/server/repositories/billable-events.ts#L4-L21)。導入時の開発用DDLと読取り関数を確認した。Cloudへの実適用時期は未確認。
- **何が問題だったか（上流）**　トレース・観測・スコアの元表から利用量を再集計すると、保持期限や手動削除で過去の値まで減る。また、異なるトレースで同じspan IDを使えるため、span IDだけで重複排除すると過少計上になる。
- **確認した実コード（上流）**　ClickHouseのマテリアライズドビューが `events_full` と `scores` から `billable_events` へ追記する。削除行と作成から48時間を超えた行を対象外にし、観測では二重書込み由来の行も除く。トレースは挿入ブロックごとにまとめる。観測のIDは下記の長さ付き連結で、`(ab,c)` と `(a,bc)` の衝突も避ける。[集計SQL L39–67](https://github.com/langfuse/langfuse/blob/e6e7e35f800c80236af854394f1d53718ff125aa/packages/shared/src/server/repositories/billable-events.ts#L39-L67)は `ingested_at` が対象の半開区間に入る行を選び、直前24時間に同じ `(project_id, event_type, event_id)` がある行を除いてから、プロジェクト・種別ごとに `uniqExact(event_id)` を取る。

```sql
concat(toString(length(trace_id)), ':', trace_id, span_id) AS event_id,
```

- **設計判断とトレードオフ**　48時間は古いデータの再投入を抑える作成時刻の条件、24時間は請求窓の開始から遡る受信時刻の条件。15分はテーブルのソートキーの粒度。三者を取り違えると再計算が変わる。台帳には本文を写さず、ID・時刻・バイト数などを残す。利用者が選んだIDを含むため、台帳自体の識別可能性と保持期限も評価する。IDの匿名化やプロジェクト全削除後の請求再現性は未確認。
- **検証テスト方法（上流）**　あり。[`worker/src/__tests__/billableEvents.test.ts` L178–230](https://github.com/langfuse/langfuse/blob/e6e7e35f800c80236af854394f1d53718ff125aa/worker/src/__tests__/billableEvents.test.ts#L178-L230) はトレースをまたぐspan ID再利用とトレース削除後の課金単位を確認。[時間窓の試験 L232–327](https://github.com/langfuse/langfuse/blob/e6e7e35f800c80236af854394f1d53718ff125aa/worker/src/__tests__/billableEvents.test.ts#L232-L327)では開始のちょうど24時間前、さらに1秒前、窓の終了ちょうどに行を置き、連続する1時間の件数を2、1とする。[台帳がない場合のスキップ条件 L17–24](https://github.com/langfuse/langfuse/blob/e6e7e35f800c80236af854394f1d53718ff125aa/worker/src/__tests__/billableEvents.test.ts#L17-L24)もある。
- **検証テスト方法（自製品向け）**　2プロジェクト・2種別で同じIDを使い、窓内重複、遅着、再送、期限削除を順に入れる。到着が落ち着いた同一窓の再計算値を比較し、IDの衝突・他組織への混入・削除での件数変化が各0であることを確認する。
- **普遍原則**　課金単位の識別子、計上する時刻、重複とみなす期間を明文化する。再計算に必要な最小限の情報を本文と分けて残す。

### PE-0104　プロジェクト別の台帳を組織へ集約し、Stripe再送と画面集計を区別する

- **領域タグ／重要度／公開前必須度**　23 FinOps・16 Billing・08 Idempotency・18 Observability ／ 高 ／ **P0**（外部メーター連携）
- **出典**　[PR #20526](https://github.com/langfuse/langfuse/pull/20526) [5f5aad1a07d79e4c42e98b397f0f2bed15a5369b](https://github.com/langfuse/langfuse/commit/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b) の [`worker/src/ee/cloudUsageMetering/handleCloudUsageMeteringJob.ts` L174–237](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/handleCloudUsageMeteringJob.ts#L174-L237)。関連する使用量表示は [PR #20597](https://github.com/langfuse/langfuse/pull/20597) [e67b79b30bd0ac36046a5b3e97a363296a856c06](https://github.com/langfuse/langfuse/commit/e67b79b30bd0ac36046a5b3e97a363296a856c06) の [`web/src/features/organization-usage/server/usageBreakdown.ts` L213–272](https://github.com/langfuse/langfuse/blob/e67b79b30bd0ac36046a5b3e97a363296a856c06/web/src/features/organization-usage/server/usageBreakdown.ts#L213-L272) と [`packages/shared/src/server/repositories/billable-events.ts` L129–175](https://github.com/langfuse/langfuse/blob/e67b79b30bd0ac36046a5b3e97a363296a856c06/packages/shared/src/server/repositories/billable-events.ts#L129-L175)。
- **何が問題だったか（上流）**　従来の元表集計から台帳へ移行すると、旧テーブルだけに書く環境では台帳に観測が揃わない。さらに、同一組織のメーターを一つ送った時点で停止すれば、再試行では送達済みと未送達が混在する。組織の使用量画面には長期間を低メモリで集計する要件もある。
- **確認した実コード（上流）**　進捗を取得する前に[旧テーブルだけに書くlegacyモードを拒否 L97–115](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/handleCloudUsageMeteringJob.ts#L97-L115)し、[集計窓の開始時刻と待機時間 L119–134](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/handleCloudUsageMeteringJob.ts#L119-L134)を確認する。未削除のプロジェクトを組織へ対応付け、毎時の全単位を `tracing_events`、そのうち観測だけを `tracing_observations` に加える。[請求事業者の確認 L250–274](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/handleCloudUsageMeteringJob.ts#L250-L274)でStripe対象外を除く。[件数が正のメーター L302–345](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/handleCloudUsageMeteringJob.ts#L302-L345)を送る際は下記の[識別子 L28–37](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/handleCloudUsageMeteringJob.ts#L28-L37)を使う。[重複の判定 L39–86](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/handleCloudUsageMeteringJob.ts#L39-L86)はHTTP 400・エラー種別・メッセージが揃ったときだけ既送分を飛ばし、[進捗更新 L406–436](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/handleCloudUsageMeteringJob.ts#L406-L436)は処理状態と開始時刻で所有権を照合する。

```ts
const meterEventIdentifier = (
  eventName: string,
  orgId: string,
  intervalStart: Date,
) => `${eventName}:${orgId}:${intervalStart.getTime()}`;
```

- **設計判断とトレードオフ**　LiteLLMのPE-0051が一度確定した原価を複数の軸で見るように、二つのメーターにも重なりがある。観測5、トレース3、スコア2、Topics要約4なら送信値は **5と14**。これを足した19を利用量にすると二重計上になる。台帳に行が残っても、送信前にプロジェクトが削除されるとこの版の現存プロジェクト対応表からは外れる。削除前の精算方法は未確認。
- **画面との差（上流）**　[請求側 L73–98](https://github.com/langfuse/langfuse/blob/e67b79b30bd0ac36046a5b3e97a363296a856c06/packages/shared/src/server/repositories/billable-events.ts#L73-L98)は窓をまたいで重複排除する。画面はUTCの各区間で `uniqCombined` を使い、区間をまたぐ同じIDもそれぞれ数える。例えば10時59分初着、11時01分再送なら、時間単位の請求件数は1件と0件、時間別表示では両区間に1件ずつ現れ得る。近似アルゴリズムの誤差がゼロでも生じる差である。
- **検証テスト方法（上流）**　あり。[`worker/src/ee/cloudUsageMetering/__tests__/handleCloudUsageMeteringJob.test.ts` L162–307](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/__tests__/handleCloudUsageMeteringJob.test.ts#L162-L307) が再実行、重複応答、別の拒否、処理権の移動を試す。[モックによる5と14の検算 L309–348](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/__tests__/handleCloudUsageMeteringJob.test.ts#L309-L348)と [`web/src/__tests__/server/organization-usage-breakdown.servertest.ts` L184–285](https://github.com/langfuse/langfuse/blob/e67b79b30bd0ac36046a5b3e97a363296a856c06/web/src/__tests__/server/organization-usage-breakdown.servertest.ts#L184-L285) の台帳読取り・週の境界も確認した。
- **検証テスト方法（自製品向け）**　片方だけ送信後に停止し、同じ窓を再処理する。受領側の組織・メーター・開始時刻ごとの受理数を1とし、同一識別子の送信数量の変更は差額処理へ回す。期限削除、組織移管、送信前のプロジェクト削除も入れ、請求事業者の受領明細と照合する。
- **普遍原則**　請求の重複排除は外部送信まで通す。画面には粒度・近似・集計開始日を示し、差異調査用に請求と同じ窓で再集計できる経路を持つ。

## 25 Privacy　期限削除、プロジェクト廃止、PIIの保護

### PE-0105　保持期限を派生した要約・分類・検索用の表まで伝える

- **領域タグ／重要度／公開前必須度**　25 Privacy・05 Database・18 Observability ／ 高 ／ **P0**（保存期間を約束する場合）
- **出典**　[PR #20451](https://github.com/langfuse/langfuse/pull/20451) [1bdd2f60f0aa4b0686b6f0f3713efb83859bf779](https://github.com/langfuse/langfuse/commit/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779)。変更箇所は [`worker/src/ee/dataRetention/handleDataRetentionProcessingJob.ts` L28–70](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/ee/dataRetention/handleDataRetentionProcessingJob.ts#L28-L70)、[`worker/src/features/batch-data-retention-cleaner/index.ts` L25–55](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/features/batch-data-retention-cleaner/index.ts#L25-L55)、[`packages/shared/src/server/topics/clickhouse.ts` L1454–1495](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/packages/shared/src/server/topics/clickhouse.ts#L1454-L1495)。
- **何が問題だったか（上流）**　トレースから作ったTopicsの要約と分類に、プロジェクトの保持期限を適用する必要があった。分類のマテリアライズドビューは挿入時に `topic_assignments_by_trace` を作るが、元表の削除がこの表へ伝わらない。
- **確認した実コード（上流）**　個別ジョブはライセンスを確認してPostgresから現在の `retentionDays` を再読込し、プロジェクトなし・null・0なら終了する。[削除先の選択 L72–116](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/ee/dataRetention/handleDataRetentionProcessingJob.ts#L72-L116)ではメディアバケット、ファイルログ、書込みモードに応じてS3・トレース・観測・スコア・イベントを処理。Topicsでは要約、分類、トレース別分類の3表に下記の条件を使い、再利用する定義は残す。[一括処理の条件生成 L108–145](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/features/batch-data-retention-cleaner/index.ts#L108-L145)はプロジェクトごとの条件をORで束ね、[削除直前 L751–769](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/features/batch-data-retention-cleaner/index.ts#L751-L769)にロックを延長する。

```ts
const where =
  "project_id = {projectId: String} AND unit_start_time < {cutoff: DateTime64(3)}";
```

- **設計判断とトレードオフ**　元データの開始時刻で判定すれば、後日要約し直しても保存期間は延びない。個別ジョブは実行ごとに設定を読み、一括処理は[開始時に全対象の期限を決める L393–405](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/features/batch-data-retention-cleaner/index.ts#L393-L405)。途中の設定変更が反映される時点に差がある。[期限超過秒数 L259–273](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/features/batch-data-retention-cleaner/index.ts#L259-L273)で遅れを測れる。[`worker/src/features/deleted-mask-cleaner/helpers.ts` L8–17](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/features/deleted-mask-cleaner/helpers.ts#L8-L17) と [削除マスク適用SQL L155–177](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/features/deleted-mask-cleaner/helpers.ts#L155-L177)も確認したが、検索不能になった時刻と物理削除の完了時刻は別に測る必要がある。
- **検証テスト方法（上流）**　あり。[`worker/src/__tests__/dataRetentionProcessing.test.ts` L903–973](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/__tests__/dataRetentionProcessing.test.ts#L903-L973) と [`worker/src/__tests__/batchDataRetentionCleaner.test.ts` L554–614](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/__tests__/batchDataRetentionCleaner.test.ts#L554-L614) は両方の処理で新しいトレースだけが残ることを3表で確認。[設定変更の試験 L975–1060](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/__tests__/dataRetentionProcessing.test.ts#L975-L1060)、[期限切れS3ファイルと参照の試験 L574–628](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/__tests__/dataRetentionProcessing.test.ts#L574-L628)、[最終ロック延長失敗の試験 L953–996](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/worker/src/__tests__/batchDataRetentionCleaner.test.ts#L953-L996)もある。
- **検証テスト方法（自製品向け）**　時計を固定し、保持7日・30日・無期限の3プロジェクトに、期限の1ms前・同時刻・1ms後を作る。Topicsでは前だけを消し、同時刻以降、他プロジェクト、再利用する定義を保つ。待機中の設定変更と実行中の変更を別に試し、残行、最古の超過秒数、物理削除完了を記録する。
- **普遍原則**　要約や検索用のコピーを作る変更には、元データの期限を適用する経路と期限切れを測る指標を含める。

### PE-0106　プロジェクトの最終削除より先に、ClickHouseとS3の削除を進める

- **領域タグ／重要度／公開前必須度**　25 Privacy・14 Queue・08 Idempotency ／ 高 ／ **P0**（プロジェクト削除）
- **出典**　[PR #20450](https://github.com/langfuse/langfuse/pull/20450) [0e6cf6a72f6533f6f39272436f53abe774d37b6a](https://github.com/langfuse/langfuse/commit/0e6cf6a72f6533f6f39272436f53abe774d37b6a)。変更箇所は [`worker/src/queues/projectDelete.ts` L64–105](https://github.com/langfuse/langfuse/blob/0e6cf6a72f6533f6f39272436f53abe774d37b6a/worker/src/queues/projectDelete.ts#L64-L105)、[`packages/shared/src/server/topics/clickhouse.ts` L1419–1452](https://github.com/langfuse/langfuse/blob/0e6cf6a72f6533f6f39272436f53abe774d37b6a/packages/shared/src/server/topics/clickhouse.ts#L1419-L1452)。S3の削除順序はPE-0105の版で [`packages/shared/src/server/data-deletion/ingestionFileDeletion.ts` L88–105](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/packages/shared/src/server/data-deletion/ingestionFileDeletion.ts#L88-L105) を追跡した。
- **何が問題だったか（上流）**　Topicsの定期清掃はPostgresの論理削除済みプロジェクトを起点にしていた。削除ジョブが先にその行を消すと清掃対象を発見できず、定期清掃のない環境でもTopicsが残り得た。
- **確認した実コード（上流）**　メディアのリンクを削除し、バケット設定時には [カーソルでファイルを分割処理 L23–42](https://github.com/langfuse/langfuse/blob/0e6cf6a72f6533f6f39272436f53abe774d37b6a/worker/src/queues/projectDelete.ts#L23-L42)する。ジョブ自身がトレース類とともに下記4表を削除対象にし、ファイルログ有効時は期限を指定せずS3削除を呼ぶ。データセット実行項目の非同期削除を要求した後、[Postgresのプロジェクト削除 L104–143](https://github.com/langfuse/langfuse/blob/0e6cf6a72f6533f6f39272436f53abe774d37b6a/worker/src/queues/projectDelete.ts#L104-L143)へ進む。後者では既に行がない場合も処理する。

```ts
const TOPIC_CLICKHOUSE_TABLES = [
  "topic_facet_summaries",
  "topic_assignments",
  "topic_assignments_by_trace",
  "topics",
] as const;
```

- **設計判断とトレードオフ**　期限削除で残す `topics` も廃止時は対象になる。[S3の分割と同時数 L133–164](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/packages/shared/src/server/data-deletion/ingestionFileDeletion.ts#L133-L164)を制限し、[成功したバッチの参照 L166–206](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/packages/shared/src/server/data-deletion/ingestionFileDeletion.ts#L166-L206)を受け取ってから、[ファイルログに削除印 L223–230](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/packages/shared/src/server/data-deletion/ingestionFileDeletion.ts#L223-L230)を追記する。途中失敗でも受取り済み分を `finally` で反映する。S3削除直後の停止では再削除が必要になる。複数ストアをまたぐ削除の原子性、ログに登録されていない原本、旧バージョン、バックアップの消去完了は未確認。
- **検証テスト方法（上流）**　あり。[`worker/src/__tests__/projectDeletionProcessing.test.ts` L211–289](https://github.com/langfuse/langfuse/blob/0e6cf6a72f6533f6f39272436f53abe774d37b6a/worker/src/__tests__/projectDeletionProcessing.test.ts#L211-L289) は対象と別プロジェクトを同居させ、4表に別プロジェクトだけ残す。[条件付きのS3試験 L291–332](https://github.com/langfuse/langfuse/blob/0e6cf6a72f6533f6f39272436f53abe774d37b6a/worker/src/__tests__/projectDeletionProcessing.test.ts#L291-L332)、[メディアのページング L432–464](https://github.com/langfuse/langfuse/blob/0e6cf6a72f6533f6f39272436f53abe774d37b6a/worker/src/__tests__/projectDeletionProcessing.test.ts#L432-L464)、[Postgres行の消失 L69–92](https://github.com/langfuse/langfuse/blob/0e6cf6a72f6533f6f39272436f53abe774d37b6a/worker/src/__tests__/projectDeletionProcessing.test.ts#L69-L92)も確認した。
- **検証テスト方法（自製品向け）**　S3第2バッチ、削除印追記、Topicsの1表、Postgres削除直前で別々に停止する。再実行で未処理対象に到達でき、対象の参照・オブジェクト・派生行が0、他組織の件数と内容が不変になることを確認する。遅れて届く再送による復活も検査し、課金証跡の残存理由を明示する。
- **普遍原則**　外部データを再発見できる状態を残して削除する。各保存先で完了を確認し、最後に管理行を閉じる。

### PE-0107　マスキング前のOTel原本と、加工後の観測データを別々に保護する

- **領域タグ／重要度／公開前必須度**　25 Privacy・10 Secrets Management・18 Observability ／ 高 ／ **P0**（PIIを含み得るトレース）
- **出典**　イベントバケット暗号化は [PR #21198](https://github.com/langfuse/langfuse/pull/21198) [94d0f270f88eb13a5a7aa7995a274cb0105ab16d](https://github.com/langfuse/langfuse/commit/94d0f270f88eb13a5a7aa7995a274cb0105ab16d) の [`packages/shared/src/server/s3/index.ts` L50–87](https://github.com/langfuse/langfuse/blob/94d0f270f88eb13a5a7aa7995a274cb0105ab16d/packages/shared/src/server/s3/index.ts#L50-L87) と [`packages/shared/src/server/ee/encryption/encryptingStorageService.ts` L147–164](https://github.com/langfuse/langfuse/blob/94d0f270f88eb13a5a7aa7995a274cb0105ab16d/packages/shared/src/server/ee/encryption/encryptingStorageService.ts#L147-L164)。マスキング導入は [PR #11906](https://github.com/langfuse/langfuse/pull/11906) [2b8701afc458e08dafdd0559dff9324dcb529da7](https://github.com/langfuse/langfuse/commit/2b8701afc458e08dafdd0559dff9324dcb529da7) の [`web/src/pages/api/public/otel/v1/traces/index.ts` L107–130](https://github.com/langfuse/langfuse/blob/2b8701afc458e08dafdd0559dff9324dcb529da7/web/src/pages/api/public/otel/v1/traces/index.ts#L107-L130)、[`packages/shared/src/server/otel/OtelIngestionProcessor.ts` L141–173](https://github.com/langfuse/langfuse/blob/2b8701afc458e08dafdd0559dff9324dcb529da7/packages/shared/src/server/otel/OtelIngestionProcessor.ts#L141-L173)、[`worker/src/queues/otelIngestionQueue.ts` L151–194](https://github.com/langfuse/langfuse/blob/2b8701afc458e08dafdd0559dff9324dcb529da7/worker/src/queues/otelIngestionQueue.ts#L151-L194)、[`packages/shared/src/server/ee/ingestionMasking/applyIngestionMasking.ts` L145–216](https://github.com/langfuse/langfuse/blob/2b8701afc458e08dafdd0559dff9324dcb529da7/packages/shared/src/server/ee/ingestionMasking/applyIngestionMasking.ts#L145-L216)。以下は導入時点と後続変更を分けて読む。
- **何が問題だったか（上流）**　導入時のNext.js受信処理は、OTelの `resourceSpans` をS3へまとめて書き、ファイルキーやプロジェクト情報をキューへ渡す。workerはダウンロード後にマスキング用HTTPコールバックを実行する。したがって、分析表に加工済みデータが入っても生の入力は先に保存境界を通る。
- **確認した実コード（上流）**　[URLとライセンスの判定 L19–57](https://github.com/langfuse/langfuse/blob/2b8701afc458e08dafdd0559dff9324dcb529da7/packages/shared/src/server/ee/ingestionMasking/applyIngestionMasking.ts#L19-L57)を通らないと下記の値を返す。有効時は [タイムアウト付きのPOST L73–111](https://github.com/langfuse/langfuse/blob/2b8701afc458e08dafdd0559dff9324dcb529da7/packages/shared/src/server/ee/ingestionMasking/applyIngestionMasking.ts#L73-L111)を行い、成功時は応答を採用。再試行を使い切るとfail-openでは原文で継続、fail-closedでは失敗を返し、workerが後続処理を止める。後続版では暗号化を有効にするとイベントバケットのクライアントに暗号処理を追加し、パスを暗号化のコンテキストに使う。[読取り時 L83–97](https://github.com/langfuse/langfuse/blob/94d0f270f88eb13a5a7aa7995a274cb0105ab16d/packages/shared/src/server/ee/encryption/encryptingStorageService.ts#L83-L97)は復号し、設定により平文の読取りを拒否できる。

```ts
if (!isIngestionMaskingEnabled(envOverride)) {
  return { success: true, data, masked: false };
}
```

- **設計判断とトレードオフ**　再処理のための原本には保護と別の期限が要る。暗号化した原本も復号後はPIIを含み得る。LiteLLMのPE-0060で支出明細から秘密を除くのと同様に、コールバックへ渡すヘッダー、失敗ログ、例外送信も点検対象になる。[参照点のworkerの一分岐 L731–757](https://github.com/langfuse/langfuse/blob/bd5923b37aa0e4a388de52d40d7d341673942650/worker/src/queues/otelIngestionQueue.ts#L731-L757)には失敗時のファイルキーと転送ヘッダーをログに渡す処理がある。ログ出力先での最終加工や実データの露出は未確認。
- **検証テスト方法（上流）**　あり。[`worker/src/__tests__/ingestionMasking.test.ts` L195–302](https://github.com/langfuse/langfuse/blob/2b8701afc458e08dafdd0559dff9324dcb529da7/worker/src/__tests__/ingestionMasking.test.ts#L195-L302) は無効時と成功時、[失敗系の試験 L327–467](https://github.com/langfuse/langfuse/blob/2b8701afc458e08dafdd0559dff9324dcb529da7/worker/src/__tests__/ingestionMasking.test.ts#L327-L467)はヘッダー伝搬、500、再試行、タイムアウトを扱う。[`worker/src/__tests__/eventBucketEncryption.test.ts` L35–51](https://github.com/langfuse/langfuse/blob/94d0f270f88eb13a5a7aa7995a274cb0105ab16d/worker/src/__tests__/eventBucketEncryption.test.ts#L35-L51) は直接読んだオブジェクトに検査文字列が含まれず、正規クライアントで復元できることを検査する。
- **検証テスト方法（自製品向け）**　合成のメールアドレスと識別文字列を本文・属性・ヘッダーに別々に入れる。成功、無効設定、500、タイムアウトで、S3、キュー、コールバック、ログ、ClickHouse、再処理後の出力を検索する。原文保存を禁じる構成では初回アップロード前に除去し、設定欠落時も未加工のまま通さない。許可した原本だけ復号権限と期限を検証する。
- **普遍原則**　最初の保存、外部送信、失敗時の分岐を個別に検査する。マスキングの成功率と無加工で通った件数を分ける。

## 18 Observability・14 Queue　高負荷時の取込と再処理

### PE-0108　S3の一時的な読取り制限だけに長い再試行時間を割り当てる

- **領域タグ／重要度／公開前必須度**　18 Observability・14 Queue・12 Retry ／ 高 ／ **P1**（大口テナントを共有キューに載せる前）
- **出典**　[PR #18371](https://github.com/langfuse/langfuse/pull/18371) [53924a83bc3873268b9f29ddf3c1cc0bf7d88f59](https://github.com/langfuse/langfuse/commit/53924a83bc3873268b9f29ddf3c1cc0bf7d88f59)。変更箇所は [`packages/shared/src/server/redis/ingestionQueue.ts` L144–157](https://github.com/langfuse/langfuse/blob/53924a83bc3873268b9f29ddf3c1cc0bf7d88f59/packages/shared/src/server/redis/ingestionQueue.ts#L144-L157)、[`worker/src/queues/ingestionQueue.ts` L121–146](https://github.com/langfuse/langfuse/blob/53924a83bc3873268b9f29ddf3c1cc0bf7d88f59/worker/src/queues/ingestionQueue.ts#L121-L146)、[`worker/src/queues/jobFailureLog.ts` L9–50](https://github.com/langfuse/langfuse/blob/53924a83bc3873268b9f29ddf3c1cc0bf7d88f59/worker/src/queues/jobFailureLog.ts#L9-L50)。対象は通常の取込処理の二次キュー。[一次キューの既定6回 L62–74](https://github.com/langfuse/langfuse/blob/53924a83bc3873268b9f29ddf3c1cc0bf7d88f59/packages/shared/src/server/redis/ingestionQueue.ts#L62-L74)やOTel専用キューの設定と区別する。
- **何が問題だったか（上流）**　コミット説明によれば、S3の `SlowDown` が数分続くと従来の5回では復旧を待ち切れなかった。一斉に失敗したジョブの再試行が重なると負荷が再集中する。一律に回数を増やせば、処理エラーも長く滞留する。
- **確認した実コード（上流）**　[失敗時 L343–381](https://github.com/langfuse/langfuse/blob/53924a83bc3873268b9f29ddf3c1cc0bf7d88f59/worker/src/queues/ingestionQueue.ts#L343-L381)にプロジェクトへフラグを付ける。転送が有効でフラグまたは設定が該当すれば、プロジェクトとイベント本体IDから転送先を選び、二次キュー追加を待って終了。[S3の読取り L170–224](https://github.com/langfuse/langfuse/blob/53924a83bc3873268b9f29ddf3c1cc0bf7d88f59/worker/src/queues/ingestionQueue.ts#L170-L224)は直接取得か、一覧を並列数ごとに分割して取得する。二次キューを初回込み8回、初期待機5秒の指数バックオフ、`jitter: 0.5` とし、[通常エラーの予算 L37–43](https://github.com/langfuse/langfuse/blob/53924a83bc3873268b9f29ddf3c1cc0bf7d88f59/worker/src/queues/ingestionQueue.ts#L37-L43)は5回で打ち切る。

```ts
export function exceedsNonSlowDownAttemptBudget(
  job: AttemptState,
  error: unknown,
  budget: number,
): boolean {
  return !isS3SlowDownError(error) && (job.attemptsMade ?? 0) >= budget - 1;
}
```

- **設計判断とトレードオフ**　揺らぎを除く名目待機合計は `5×(2⁴−1)＝75秒` から `5×(2⁷−1)＝635秒` へ延びる。実際の待機は揺らぎ・キュー待ち・処理時間で変わる。試行数はジョブ全体の値なので途中でエラー種別が変わる場合も確認する。[ログの判定 L24–64](https://github.com/langfuse/langfuse/blob/53924a83bc3873268b9f29ddf3c1cc0bf7d88f59/worker/src/queues/jobFailureLog.ts#L24-L64)は再試行可能なSlowDownを警告、最終失敗をエラーとし、worker側の試行数加算タイミングを補正する。
- **検証テスト方法（上流）**　あり。[`worker/src/queues/jobFailureLog.test.ts` L34–123](https://github.com/langfuse/langfuse/blob/53924a83bc3873268b9f29ddf3c1cc0bf7d88f59/worker/src/queues/jobFailureLog.test.ts#L34-L123) は途中と最終のログ、加算前後、通常エラーの `attemptsMade` が3と4の境界、SlowDownを早期終了しない点を試す。実S3での回復時間は未確認。
- **検証テスト方法（自製品向け）**　合成トレースを2組織から流し、片方だけ一時制限、恒久的な読取り失敗、制限後の別エラーを順に模擬する。転送直後のworker停止も入れ、組織別の最古待機時間、再取得バイト数、最終失敗数、復旧後の欠落・重複課金を照合する。
- **普遍原則**　回復を待つ価値のある失敗に再試行を配分する。再試行中の負荷と、回復できなかった件数を別々に観測する。

### PE-0109　OTelの新旧実装を並走させ、書込み先と比較負荷を制限する

- **領域タグ／重要度／公開前必須度**　18 Observability・14 Queue・06 Migration・25 Privacy ／ 高 ／ **P1**（取込実装の移行時。実データ複製の許可は開始前に確認）
- **出典**　[PR #20905](https://github.com/langfuse/langfuse/pull/20905) [aceb43ed472311418efc356f2fedfc42723beb14](https://github.com/langfuse/langfuse/commit/aceb43ed472311418efc356f2fedfc42723beb14)。変更箇所は [`worker/src/queues/otelIngestionQueue.ts` L650–683](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/queues/otelIngestionQueue.ts#L650-L683)、[`worker/src/features/otel-ingestion/shadow/run.ts` L91–119](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/features/otel-ingestion/shadow/run.ts#L91-L119)、[`worker/src/features/otel-ingestion/shadow/verifyRows.ts` L57–82](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/features/otel-ingestion/shadow/verifyRows.ts#L57-L82)、[`worker/src/services/ClickhouseWriter/index.ts` L140–159](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/services/ClickhouseWriter/index.ts#L140-L159)。
- **何が問題だったか（上流）**　TypeScriptからRustへ移す前に、同じファイルを与えたときの行、評価処理、失敗を比較したい。双方が通常どおりに書くとメディアや評価ジョブ、課金対象の行まで増える。比較の読取りが遅いとサンプルが滞留する。
- **確認した実コード（上流）**　早期メディア処理の経路で、TSが主系、標本率が正、マスキング無効のときにプロジェクトとファイルキーで標本を選ぶ。同じファイルの再試行では選択判定が変わらない。[イベント表へ書き込む対象 L995–1009](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/queues/otelIngestionQueue.ts#L995-L1009)について、[主系の処理が終わると比較を開始 L150–166](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/features/otel-ingestion/shadow/run.ts#L150-L166)する。[Rustの同時実行は最大2件 L265–290](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/features/otel-ingestion/shadow/run.ts#L265-L290)。次の条件で比較への新規受入を絞る。10,000行は受入判定時のしきい値であり、バッチ追加後の行数はこれを超え得る。

```ts
/** Whether the comparison has room for the rows of another batch. */
export const hasComparisonCapacity = (): boolean =>
  pendingRows + (current?.rows ?? 0) < MAX_WAITING_ROWS;
```

- **設計判断とトレードオフ**　[比較側の副作用 L345–384](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/features/otel-ingestion/shadow/run.ts#L345-L384)はメディアIDの計算や評価の記録にとどめ、イベント行だけを `events_native_test` へ書く。[定期処理と終了時の排出 L180–208](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/services/ClickhouseWriter/index.ts#L180-L208)、[表の制限とバッチサイズ到達時の書込み L580–606](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/services/ClickhouseWriter/index.ts#L580-L606)があり、[失敗行 L515–554](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/services/ClickhouseWriter/index.ts#L515-L554)はメモリ内で再投入し、上限で破棄して `rows_dropped` を増やす。比較の流量制御は主系全体のメモリ上限や永続再送を保証しない。
- **観測と保持（上流）**　[照合SQL L275–332](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/features/otel-ingestion/shadow/verifyRows.ts#L275-L332)はファイル・プロジェクト・trace・span・開始時刻で対象を絞り、[結果 L408–439](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/features/otel-ingestion/shadow/verifyRows.ts#L408-L439)で片側欠損、両側未発見、読取失敗、値違いを区別する。[最終読取り時 L154–178](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/features/otel-ingestion/shadow/verifyRows.ts#L154-L178)は例外でも比較枠を解放する。[`packages/shared/clickhouse/scripts/otel-shadow-table.sql` L1–26](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/packages/shared/clickhouse/scripts/otel-shadow-table.sql#L1-L26) によると、比較表は通常のプロジェクト・トレース削除の対象外。TTLの基準は作成日のUTC翌日06時で、作成後一律6時間ではない。実際の物理消去時刻は未確認。
- **検証テスト方法（上流）**　あり。[`worker/src/services/ClickhouseWriter/ClickhouseWriter.unit.test.ts` L165–189](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/services/ClickhouseWriter/ClickhouseWriter.unit.test.ts#L165-L189) が本番表指定を拒否し、比較表だけに書くことを検査。[バッチとタイマー L211–235](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/services/ClickhouseWriter/ClickhouseWriter.unit.test.ts#L211-L235)、[書込み失敗後の再投入 L341–393](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/services/ClickhouseWriter/ClickhouseWriter.unit.test.ts#L341-L393)、[破棄計測 L468–490](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/services/ClickhouseWriter/ClickhouseWriter.unit.test.ts#L468-L490)もある。比較処理全体を実ClickHouseで検証する上流E2Eの有無は未確認。
- **検証テスト方法（自製品向け）**　照合待ち9,999／10,000行、3本目のRust処理、照合読取り失敗、主系だけの書込み失敗を模擬する。比較対象外と値一致を分け、[実効標本率と抑制理由 L121–139](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/features/otel-ingestion/shadow/run.ts#L121-L139)を測る。評価・メディア・課金への増分は0とし、削除要求時は比較表も期限内に処理する。
- **普遍原則**　比較処理の保存先、副作用、同時数、寿命を先に決める。比較できなかった量を一致率と併記する。

## 02 Authorization・03 Multi-tenancy　観測データの境界

### PE-0110　組織キーによるMCP呼出しごとに、対象プロジェクトと操作を認可する

- **領域タグ／重要度／公開前必須度**　02 Authorization・03 Multi-tenancy・25 Privacy ／ 高 ／ **P0**（複数プロジェクト対応）
- **出典**　[PR #21078](https://github.com/langfuse/langfuse/pull/21078) [58c78f6cdd9d2f8c5e1db08ec4af1d389f9b49c3](https://github.com/langfuse/langfuse/commit/58c78f6cdd9d2f8c5e1db08ec4af1d389f9b49c3) の [`web/src/features/mcp/server/mcpServer.ts` L154–202](https://github.com/langfuse/langfuse/blob/58c78f6cdd9d2f8c5e1db08ec4af1d389f9b49c3/web/src/features/mcp/server/mcpServer.ts#L154-L202) と [`web/src/features/rbac/authorize.ts` L46–59](https://github.com/langfuse/langfuse/blob/58c78f6cdd9d2f8c5e1db08ec4af1d389f9b49c3/web/src/features/rbac/authorize.ts#L46-L59)。限定ロールの追試は [PR #21851](https://github.com/langfuse/langfuse/pull/21851) [fff071c122511279b561f5eb0e765bfd61a28853](https://github.com/langfuse/langfuse/commit/fff071c122511279b561f5eb0e765bfd61a28853)。下表のGHSA 4件は関連する統制の根拠で、これらのPRとの直接の修正対応は未確認。
- **何が問題だったか（上流）**　プロジェクトに固定したキーに加えて組織キーを許可すると、接続時に本人を確認できても個々のツールが対象にするプロジェクトは決まらない。組織への所属と、データ閲覧・書込みの許可も別々に判定する必要がある。
- **確認した実コード（上流）**　[通常のプロジェクト操作 L254–295](https://github.com/langfuse/langfuse/blob/58c78f6cdd9d2f8c5e1db08ec4af1d389f9b49c3/web/src/features/mcp/server/mcpServer.ts#L254-L295)は呼出引数またはキーから対象を選び、[所有組織の解決 L123–134](https://github.com/langfuse/langfuse/blob/58c78f6cdd9d2f8c5e1db08ec4af1d389f9b49c3/web/src/features/rbac/authorize.ts#L123-L134)では通常の主体が持つ組織とプロジェクトの対応を使う。所属範囲で解決できなければ存在と権限不足を区別しない。解決後にポリシーで操作を確認し、ツール入力から `projectId` を取り除く。[ClickHouseの計測用コンテキスト L186–203](https://github.com/langfuse/langfuse/blob/58c78f6cdd9d2f8c5e1db08ec4af1d389f9b49c3/web/src/features/mcp/server/mcpServer.ts#L186-L203)にも選択後のプロジェクトID・APIキーID・ツール名が渡る。管理者の扱いと、明示的に認可を省くツールは別分岐にある。

```ts
const projectId = requireProjectId(context, args);
const decision = authorizeProject(context.auth, action, projectId);
if (!decision.success) throw decision.error;
return { ...context, projectId };
```

- **設計判断とトレードオフ**　LiteLLMのPE-0058で支出明細の集計前に閲覧範囲を限定した考え方を、ツール実行にも適用できる。対象選択を共通化すると各ツールの間違いを減らせる一方、一覧取得など例外経路の返す範囲を個別に検証する必要がある。
- **検証テスト方法（上流）**　あり。[`web/src/__tests__/server/unit/policy/authorizeProject.servertest.ts` L10–61](https://github.com/langfuse/langfuse/blob/58c78f6cdd9d2f8c5e1db08ec4af1d389f9b49c3/web/src/__tests__/server/unit/policy/authorizeProject.servertest.ts#L10-L61) は許可・権限不足・組織外を、[`web/src/__tests__/server/unit/mcp-multi-project.servertest.ts` L91–137](https://github.com/langfuse/langfuse/blob/58c78f6cdd9d2f8c5e1db08ec4af1d389f9b49c3/web/src/__tests__/server/unit/mcp-multi-project.servertest.ts#L91-L137) は指定なしや対象切替を検査する。[`web/src/__tests__/server/mcp-route-auth.servertest.ts` L287–460](https://github.com/langfuse/langfuse/blob/fff071c122511279b561f5eb0e765bfd61a28853/web/src/__tests__/server/mcp-route-auth.servertest.ts#L287-L460) はVIEWER、APPLICATION、SCORES_INGESTを同じ組織の2プロジェクトと組織外で検査し、拒否した書込みで行が増えない点まで確認。レビューで指摘されたHTTPステータスは [拒否時の共通検査 L125–135](https://github.com/langfuse/langfuse/blob/fff071c122511279b561f5eb0e765bfd61a28853/web/src/__tests__/server/mcp-route-auth.servertest.ts#L125-L135)で200とJSON-RPCの `InvalidRequest` の両方を確認している。
- **検証テスト方法（自製品向け）**　隔離したテスト用の2組織に同名の合成データを置く。ロール×対象×読取・変更・集計で許可表を作り、拒否時は別組織の名称・件数の露出0、永続行・外部ジョブの増分0を確認する。HTTP成功率とツールの許可・拒否件数を分けて集計する。
- **普遍原則**　認証済みの主体から所属範囲を求め、選ばれた対象と操作の組で許可を決める。結果本文と実際の副作用まで検証する。

#### 公式Advisory 4件から追加する確認項目

| 公式記録 | 公式深刻度 | 公表された問題 | 自製品向けの受入条件 |
| --- | --- | --- | --- |
| [GHSA-2524-j966-gfgh](https://github.com/langfuse/langfuse/security/advisories/GHSA-2524-j966-gfgh) | Low | 同一プロジェクトのmemberに保存済みLLM接続キーが露出し得た。 | 接続設定の変更と保存済み秘密の利用に必要な権限を個別に試す。 |
| [GHSA-pvq7-vvfj-p98x](https://github.com/langfuse/langfuse/security/advisories/GHSA-pvq7-vvfj-p98x) | Medium | Slack連携の登録時に対象プロジェクトへのアクセス制御が不足した。 | 連携の開始・確定時に主体と対象を照合し、許可がないときの設定変更を0件にする。 |
| [GHSA-w9pw-c549-5m6w](https://github.com/langfuse/langfuse/security/advisories/GHSA-w9pw-c549-5m6w) | Medium | SSOのフローでアカウント乗っ取りのリスクが公表された。 | 本人が承認した認証処理と対応しないアカウントの関連付けを拒否する。 |
| [GHSA-94hf-6gqq-pj69](https://github.com/langfuse/langfuse/security/advisories/GHSA-94hf-6gqq-pj69) | Medium | メンバー・招待一覧が組織境界を越えて参照できた。 | 一覧・合計・ページ送りの全てを許可範囲に絞り、別組織の招待情報を含めない。 |

## 今回の限定検証とセルフチェック

リポジトリの依存関係を変更せず、固定版から選んだ関数をメモリ上で実行した。TypeScriptはNode.js 24.20.0の `stripTypeScriptTypes` を使用。判定はNodeのassertとPythonのassertで行った。下表の結果は記載した範囲に限る。

| 事例 | 今回動かした範囲 | 確認結果 |
| --- | --- | --- |
| PE-0101・0102 | [使用量スキーマ L89–330](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/ingestion/types.ts#L89-L330)と上流の3テスト本体を簡易ハーネスで実行。手元の `zod/v4` 実装は4.0.0。別途Python Decimalで料金表とfixtureを検算し、組織価格のキー生成関数を実行。 | 3テストが通過。明示費用0・部分明細・空欄の3分岐も確認。料金は0.575、0.009125、0.003650 USD。2組織×全体2世代×組織2世代で8キー。実RedisとRustでの同値性は未確認。 |
| PE-0103 | 課金SQLの日時を整数秒、パラメータをSQLite形式、`uniqExact` を `COUNT(DISTINCT ...)` に変換し、メモリ内の表で再計算。 | 上流例の2件→1件を再現。同一IDの別プロジェクト・別種別は独立。毎時境界を挟む再送は請求規則で1件→0件、各時間内の個別集計で1件→1件。ClickHouseの近似精度は未確認。 |
| PE-0104 | メーター識別子と重複応答の判定関数を実行。 | 2メーター×2組織×2時間で8個の一意な値を得て再実行時に一致。重複に合致する1例と条件を一つずつ外した3例を区別。 |
| PE-0105・0106 | 日時変換を代替して2プロジェクトの一括条件を生成。ファイル削除のストリーム処理はS3・参照更新をスタブにし、4件を2件ずつ、同時数1で処理。 | 各IDに固有の期限と厳密な「未満」が結び付いた。第2バッチを失敗させると第1バッチにだけ削除印が付き、再試行では第2バッチのみ処理。削除呼出順は `[a,b] → [c,d]失敗 → [c,d]成功`。実際のプロジェクト削除は行っていない。 |
| PE-0107 | マスキング導入版でライセンス有効、HTTP応答と計測をスタブ化、再試行0回。 | URL未設定はコールバックなし、500では設定によって失敗と原文継続に分岐、正常時は加工済みデータを返す4条件が通過。暗号化の実行は未確認。 |
| PE-0108・0109 | SlowDown判定を代替し、通常エラーの試行上限関数と比較受入関数を実行。 | 試行済み3・4・7回×エラー2種の6条件が通過。待機と処理中の合計9,999行は受入、10,000・10,001行は抑制。実負荷時の遅延や損失率は未確認。 |
| PE-0110 | プロジェクト引数の抽出・除去を実行。例外型と引数名をテスト用に与えた。 | 指定なし、空文字、キーの対象、明示対象、ツール入力からの除去の5条件が通過。実APIキーや認可ポリシーとの統合は未確認。 |

**未確認の範囲**　上流のテストスイート全体、CI結果、実サービスの設定・バージョン、実際のStripe請求書、ClickHouse・Postgres・Redis・S3を結合したE2E、バックアップを含む消去完了。本文のテストの「あり」は定義を確認した意味である。

**構成と出典**　PE-0101〜PE-0110は欠番・重複なし。主領域は4＋3＋2＋1、P0は8件、P1は2件。各事例に変更ファイル、固定SHAの実コード、上流テスト、自製品向け条件、普遍原則を付した。PR 13件とコミットの対応、51パスの計55バージョンに対する参照範囲、コード抜粋10か所、公式GHSA 4件を照合した。

## AI SaaS における FinOps × Observability × Privacy（PII/保持期限）の実装パターン5選

以下は自製品への実装案。リンクは各案を導いた上流の実装箇所を示す。

1. **推論ごとに単価の根拠を残す。** 通常入力・読出し・TTL別書込み・出力を分け、実モデル、組織、料金階層、価格版、通貨、明示費用の有無を記録する。本文を消した後も金額を再計算できるようにする。  
   [`packages/shared/src/server/ingestion/types.ts` L173–192](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/ingestion/types.ts#L173-L192) ・ [`packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts` L160–177](https://github.com/langfuse/langfuse/blob/c633a99bafdea6bc6936357057ebec6f5fa4bada/packages/shared/src/server/pricing-tiers/calculateModelUsageCosts.ts#L160-L177) ・ [`packages/shared/src/server/ingestion/modelMatch.ts` L379–424](https://github.com/langfuse/langfuse/blob/8f29abfc01572a82576528ffb5ed358d7cf38061/packages/shared/src/server/ingestion/modelMatch.ts#L379-L424)
2. **請求値と利用状況のグラフを別の集計として扱う。** 受信時刻と複合IDを使って請求窓を確定し、組織・メーター・窓ごとに同じ識別子で送る。表示には再送の扱いと近似の有無を添える。  
   [`packages/shared/src/server/repositories/billable-events.ts` L43–67](https://github.com/langfuse/langfuse/blob/e6e7e35f800c80236af854394f1d53718ff125aa/packages/shared/src/server/repositories/billable-events.ts#L43-L67) ・ [`worker/src/ee/cloudUsageMetering/handleCloudUsageMeteringJob.ts` L28–37](https://github.com/langfuse/langfuse/blob/5f5aad1a07d79e4c42e98b397f0f2bed15a5369b/worker/src/ee/cloudUsageMetering/handleCloudUsageMeteringJob.ts#L28-L37) ・ [`packages/shared/src/server/repositories/billable-events.ts` L129–175](https://github.com/langfuse/langfuse/blob/e67b79b30bd0ac36046a5b3e97a363296a856c06/packages/shared/src/server/repositories/billable-events.ts#L129-L175)
3. **マスキングの境界を最初の保存先から決める。** 原文を許す範囲をS3、コールバック、キュー、ログごとに決める。原本を許す場合は暗号化・復号権限・再処理期限を一緒に設定し、加工失敗時の継続件数を測る。  
   [`packages/shared/src/server/otel/OtelIngestionProcessor.ts` L141–172](https://github.com/langfuse/langfuse/blob/2b8701afc458e08dafdd0559dff9324dcb529da7/packages/shared/src/server/otel/OtelIngestionProcessor.ts#L141-L172) ・ [`worker/src/queues/otelIngestionQueue.ts` L151–185](https://github.com/langfuse/langfuse/blob/2b8701afc458e08dafdd0559dff9324dcb529da7/worker/src/queues/otelIngestionQueue.ts#L151-L185) ・ [`packages/shared/src/server/ee/encryption/encryptingStorageService.ts` L147–164](https://github.com/langfuse/langfuse/blob/94d0f270f88eb13a5a7aa7995a274cb0105ab16d/packages/shared/src/server/ee/encryption/encryptingStorageService.ts#L147-L164)
4. **保持期限とプロジェクト全削除の対象表を作る。** トレース、要約、分類、検索用コピー、比較表、S3、課金台帳について、対象時刻・削除契機・確認方法・残す理由を指定する。参照を消す順序と最終的な残数も試験する。  
   [`packages/shared/src/server/topics/clickhouse.ts` L1454–1489](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/packages/shared/src/server/topics/clickhouse.ts#L1454-L1489) ・ [`packages/shared/src/server/topics/clickhouse.ts` L1419–1447](https://github.com/langfuse/langfuse/blob/0e6cf6a72f6533f6f39272436f53abe774d37b6a/packages/shared/src/server/topics/clickhouse.ts#L1419-L1447) ・ [`packages/shared/src/server/data-deletion/ingestionFileDeletion.ts` L166–206](https://github.com/langfuse/langfuse/blob/1bdd2f60f0aa4b0686b6f0f3713efb83859bf779/packages/shared/src/server/data-deletion/ingestionFileDeletion.ts#L166-L206) ・ [`packages/shared/clickhouse/scripts/otel-shadow-table.sql` L1–17](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/packages/shared/clickhouse/scripts/otel-shadow-table.sql#L1-L17)
5. **取込の再試行と検証処理に別々の上限を設ける。** 本番は原因別に待機時間を決め、書込み失敗と破棄を追う。新旧比較は追加の課金・評価・外部送信を抑え、待機行数で減速させる。比較不能も独立に数える。  
   [`packages/shared/src/server/redis/ingestionQueue.ts` L144–157](https://github.com/langfuse/langfuse/blob/53924a83bc3873268b9f29ddf3c1cc0bf7d88f59/packages/shared/src/server/redis/ingestionQueue.ts#L144-L157) ・ [`worker/src/services/ClickhouseWriter/index.ts` L515–554](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/services/ClickhouseWriter/index.ts#L515-L554) ・ [`worker/src/features/otel-ingestion/shadow/run.ts` L345–384](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/features/otel-ingestion/shadow/run.ts#L345-L384) ・ [`worker/src/features/otel-ingestion/shadow/verifyRows.ts` L408–439](https://github.com/langfuse/langfuse/blob/aceb43ed472311418efc356f2fedfc42723beb14/worker/src/features/otel-ingestion/shadow/verifyRows.ts#L408-L439)
