# LiteLLMの原価・予算制御とAI Gatewayの本番設計

Wave 2の事例台帳。Wave 1で0件だった「23 FinOps（原価・予算管理）」に5件を採録し、AI Gatewayの信頼性2件、セキュリティ3件を加えた。調査日は2026年12月10日（日本時間）。[Wave 1の領域別台帳](../bible/production_engineering_bible_v0.2.md)

Advisory 31件を全数分類した。10事例はレビューコメント付きのマージ済みPR 200件、重要コミット120件、および該当する修正履歴から選び、実装と試験を各コミット時点で読んだ。重要度・P0（該当機能の公開前に必須）・P1（記載の運用条件で優先）は本台帳の設計評価である。[Advisory入力](../../data/candidates/wave2_litellm_advisories.json)・[PR入力](../../data/candidates/wave2_litellm_prs.json)・[コミット入力](../../data/candidates/wave2_litellm_commits.json)・[参照チェックアウト](https://github.com/BerriAI/litellm/commit/2eb1421848c2f6452bf5319ffd028a862bd6697c)

## Advisory 31件の根本原因と上位3分類

分類単位はGHSA ID。複数のCWEや影響がある案件は、対策を置くべき主な境界を1件につき一つ選んだ。たとえば保存した秘密の露出は資格情報、他テナントの支出の露出は認可、要求を越えて設定が残る問題は共有状態として数えた。順位はこの31件の内訳を示す。

| 根本原因 | 件数 | 分類の範囲 |
| --- | ---: | --- |
| **認証・認可の境界** | 10 | 本人確認4件、テナント・モデル・公開範囲の認可6件。 |
| **資格情報の分離・保護** | 6 | 鍵の用途分離、パスワードの保管・照合、秘密値の出力制御。 |
| **コード実行の隔離不備** | 4 | プロキシがコード・コマンドを実行する機能の検証または隔離。 |
| 送信先検証の不備（SSRF） | 3 | 代理送信するホストや経路に対する制約。 |
| インジェクション | 3 | SQL、テンプレート、ブラウザーの各解釈系でデータと命令が混在。 |
| ファイル境界の検証不備 | 3 | 外部指定のパスや参照がゲートウェイ側のファイル操作に到達。 |
| 要求間の共有状態汚染 | 2 | 一つの要求が後続の利用者にも有効なワーカー状態を書き換えた。 |
| **合計** | **31** | **10＋6＋4＋3＋3＋3＋2＝31** |

**AI SaaS／AI Gatewayが踏みやすい上位3分類**

1. **認証・認可の境界（10件）**。入口で本人を特定できても、集計、代替モデル、管理操作にはそれぞれ対象範囲がある。最終的に読む行・呼ぶモデル・変更する設定で権限を評価する。
2. **資格情報の分離・保護（6件）**。暗号化・セッション発行の鍵を用途別にし、資格情報をログ・例外・コールバックへ運ぶ経路まで追う。障害時の分岐や一括更新も対象に含める。
3. **コード実行の隔離不備（4件）**。モデル連携の資格情報、MCPツール、Guardrailにはプロキシの権限で処理を起動する機能がある。試験・登録・本番実行で同じ検証と隔離を適用する。

上位3分類は20/31件（64.5%）。公式の深刻度別内訳は Critical 5件、High 10件、Medium 13件、Low 3件で、こちらも合計31件。各行のリンクは公式の個別Advisoryを指す。[公式Advisory一覧](https://github.com/BerriAI/litellm/security/advisories)

| 主分類 | 主な欠陥 | 深刻度 | 公式記録 |
| --- | --- | --- | --- |
| 認証・認可の境界 | キャッシュ利用統計の集計範囲に、閲覧者の権限を適用しなかった。 | Medium | [GHSA-2364-6whj-g7vx](https://github.com/BerriAI/litellm/security/advisories/GHSA-2364-6whj-g7vx) |
| 認証・認可の境界 | タグ別支出の集計で、閲覧者が参照できる明細に絞り込まなかった。 | Medium | [GHSA-fjxr-j47c-4x2x](https://github.com/BerriAI/litellm/security/advisories/GHSA-fjxr-j47c-4x2x) |
| 認証・認可の境界 | 保存済みルーティング設定から決まる代替モデルの利用権限を確認しなかった。 | Medium | [GHSA-wpm4-hgr2-xjwr](https://github.com/BerriAI/litellm/security/advisories/GHSA-wpm4-hgr2-xjwr) |
| 認証・認可の境界 | MCPサーバーへの外部接続許可を、公開カタログへの掲載許可にも流用した。 | Medium | [GHSA-28j3-9x3h-556f](https://github.com/BerriAI/litellm/security/advisories/GHSA-28j3-9x3h-556f) |
| 認証・認可の境界 | 所有ユーザーが未設定の仮想キー同士を、同じ所有者として扱った。 | Medium | [GHSA-4xm2-x5g5-wc8q](https://github.com/BerriAI/litellm/security/advisories/GHSA-4xm2-x5g5-wc8q) |
| 認証・認可の境界 | プロキシ構成の変更時に管理者権限を確認しなかった。 | High | [GHSA-53mr-6c8q-9789](https://github.com/BerriAI/litellm/security/advisories/GHSA-53mr-6c8q-9789) |
| 認証・認可の境界 | SSO/JWTの本人照合で、確認されていないメールや別IDに結び付いたメールを信頼した。 | High | [GHSA-w5h5-479w-p5hx](https://github.com/BerriAI/litellm/security/advisories/GHSA-w5h5-479w-p5hx) |
| 認証・認可の境界 | 認証層とルーティング層で、保護対象の経路の解釈が一致しなかった。 | Critical | [GHSA-4xpc-pv4p-pm3w](https://github.com/BerriAI/litellm/security/advisories/GHSA-4xpc-pv4p-pm3w) |
| 認証・認可の境界 | MCPのOAuth転送用の分岐で、プロキシ側のキー認証の失敗を引き継がなかった。 | High | [GHSA-7488-6r32-c95q](https://github.com/BerriAI/litellm/security/advisories/GHSA-7488-6r32-c95q) |
| 認証・認可の境界 | OIDCの利用者情報をキャッシュするキーが、異なる本人のトークンを区別できなかった。 | Critical | [GHSA-jjhc-v7c2-5hh6](https://github.com/BerriAI/litellm/security/advisories/GHSA-jjhc-v7c2-5hh6) |
| 資格情報の分離・保護 | 保存データの暗号化とセッションの発行に、同じ鍵を使った。 | Critical | [GHSA-7hp6-4w63-5g45](https://github.com/BerriAI/litellm/security/advisories/GHSA-7hp6-4w63-5g45) |
| 資格情報の分離・保護 | パスワード一括更新がハッシュ化処理を通らなかった。 | Medium | [GHSA-p377-4hwj-f3fh](https://github.com/BerriAI/litellm/security/advisories/GHSA-p377-4hwj-f3fh) |
| 資格情報の分離・保護 | パスワード由来のハッシュを露出し、同じ値を認証にも使えた。 | High | [GHSA-69x8-hrgq-fjj8](https://github.com/BerriAI/litellm/security/advisories/GHSA-69x8-hrgq-fjj8) |
| 資格情報の分離・保護 | Azure Entraの資格情報パラメータから解決した秘密値が、上流のエラー応答に現れた。 | High | [GHSA-2rwg-2wh4-7c4f](https://github.com/BerriAI/litellm/security/advisories/GHSA-2rwg-2wh4-7c4f) |
| 資格情報の分離・保護 | 認可失敗のログとコールバックに、仮想キーの生値が残った。 | Low | [GHSA-mpqq-3cc5-fgh2](https://github.com/BerriAI/litellm/security/advisories/GHSA-mpqq-3cc5-fgh2) |
| 資格情報の分離・保護 | プロンプト保存時に、内部処理用の認証ヘッダーまで支出明細に保存した。 | Medium | [GHSA-xpf6-jpp2-mm7r](https://github.com/BerriAI/litellm/security/advisories/GHSA-xpf6-jpp2-mm7r) |
| コード実行の隔離不備 | 変換処理に渡すプロバイダー資格情報が、サーバー側の実行機能を選べた。 | High | [GHSA-g5ff-637f-6q2m](https://github.com/BerriAI/litellm/security/advisories/GHSA-g5ff-637f-6q2m) |
| コード実行の隔離不備 | カスタムGuardrailの本番登録・更新経路に、試験経路と同じ安全性検査がなかった。 | Low | [GHSA-72m8-9m7m-h278](https://github.com/BerriAI/litellm/security/advisories/GHSA-72m8-9m7m-h278) |
| コード実行の隔離不備 | MCPサーバーの事前確認処理が、受け取った構成に従ってプロセスを起動した。 | High | [GHSA-v4p8-mg3p-g94g](https://github.com/BerriAI/litellm/security/advisories/GHSA-v4p8-mg3p-g94g) |
| コード実行の隔離不備 | カスタムGuardrailを試験する実行環境の隔離が不十分だった。 | Medium | [GHSA-wxxx-gvqv-xp7p](https://github.com/BerriAI/litellm/security/advisories/GHSA-wxxx-gvqv-xp7p) |
| 送信先検証の不備（SSRF） | リクエストのルーティング情報で、サービス側の資格情報を伴う送信先を変更できた。 | Medium | [GHSA-3cv6-jpf6-8222](https://github.com/BerriAI/litellm/security/advisories/GHSA-3cv6-jpf6-8222) |
| 送信先検証の不備（SSRF） | Geminiの管理エージェント経路に、通常の宛先制約が一貫して適用されなかった。 | High | [GHSA-mr5r-2ffj-28wp](https://github.com/BerriAI/litellm/security/advisories/GHSA-mr5r-2ffj-28wp) |
| 送信先検証の不備（SSRF） | リクエスト内のルーティング設定に含まれる送信先を検証しきれなかった。 | Medium | [GHSA-hx8v-g79f-8w5f](https://github.com/BerriAI/litellm/security/advisories/GHSA-hx8v-g79f-8w5f) |
| インジェクション | キー照会のSQLで、入力値とクエリ本文が分離されていなかった。 | Critical | [GHSA-r75f-5x8p-qvmc](https://github.com/BerriAI/litellm/security/advisories/GHSA-r75f-5x8p-qvmc) |
| インジェクション | 利用者が渡したプロンプトテンプレートを、制約のない環境で評価した。 | High | [GHSA-xqmj-j6mv-4862](https://github.com/BerriAI/litellm/security/advisories/GHSA-xqmj-j6mv-4862) |
| インジェクション | SSOの診断画面で、IdP由来の値をHTML内の出力先に適した方法で符号化しなかった。 | Medium | [GHSA-hhww-mrg2-969h](https://github.com/BerriAI/litellm/security/advisories/GHSA-hhww-mrg2-969h) |
| ファイル境界の検証不備 | Enterpriseプロキシのコールバック設定で、サーバー側のファイルを読み出せた。 | Critical | [GHSA-w4c7-34wj-hqm8](https://github.com/BerriAI/litellm/security/advisories/GHSA-w4c7-34wj-hqm8) |
| ファイル境界の検証不備 | 接続試験が、リクエスト由来のOIDCファイル参照をローカルで解決した。 | Low | [GHSA-4g5m-c9r5-49xf](https://github.com/BerriAI/litellm/security/advisories/GHSA-4g5m-c9r5-49xf) |
| ファイル境界の検証不備 | Skillsアーカイブの保存先が展開ディレクトリ内に収まることを保証しなかった。 | Medium | [GHSA-5jmr-gcrj-2c9q](https://github.com/BerriAI/litellm/security/advisories/GHSA-5jmr-gcrj-2c9q) |
| 要求間の共有状態汚染 | 要求限定の接続先・資格情報を、ルーターの共有デプロイ一覧に登録した。 | High | [GHSA-m8fp-3f3g-j5p7](https://github.com/BerriAI/litellm/security/advisories/GHSA-m8fp-3f3g-j5p7) |
| 要求間の共有状態汚染 | 要求限定のコールバックをワーカー全体の登録リストへ追加した。 | Medium | [GHSA-34v7-jqrg-944p](https://github.com/BerriAI/litellm/security/advisories/GHSA-34v7-jqrg-944p) |

## FinOpsの本番設計 5事例

### PE-0051 1回の推論原価を確定し、キー・ユーザー・チームに同額を帰属させる

- **領域タグ** 23 FinOps / 16 Billing / 07 Concurrency
- **重要度／公開前必須度** 高／**P0**（利用量課金または予算控除を提供する場合）
- **出典** [PR #48993](https://github.com/BerriAI/litellm/pull/48993)（[a0a8ca97d9462f6e14c591b19ab770919b6564b9](https://github.com/BerriAI/litellm/commit/a0a8ca97d9462f6e14c591b19ab770919b6564b9)）
- **何が問題だったか** モデルの使用量が同じでも、共有の検索無料枠やGuardrail費用の反映時点がずれると、応答ヘッダー、Spend Logs、予算残高に別々の金額が載る。プロバイダーの処理が済んだ後でローカルのフックが失敗する場合にも原価は発生する。
- **確認した実装構造** `_finalize_response_cost` が要求単位の `cost_finalization_lock` を取り、使用量・単価・付帯費用を基に `finalized_cost` を一度確定する。支出コールバックは同じ `response_cost` を `user_api_key`、`user_id`、`team_id` とともにDB・カウンタ更新へ渡す。これらは1件の支出を集計する三つの軸である。 [litellm/proxy/spend_tracking/cost_finalization.py](https://github.com/BerriAI/litellm/blob/a0a8ca97d9462f6e14c591b19ab770919b6564b9/litellm/proxy/spend_tracking/cost_finalization.py#L22-L95)・[litellm/proxy/hooks/proxy_track_cost_callback.py](https://github.com/BerriAI/litellm/blob/a0a8ca97d9462f6e14c591b19ab770919b6564b9/litellm/proxy/hooks/proxy_track_cost_callback.py#L711-L747)
- **設計判断とトレードオフ** 無料枠を割り当てる処理は要求内で直列化し、その途中のキャンセルでも確定処理を待つ。金額をその場で確定できない場合は既存コールバックが計上を引き継ぐため、その経路の照合も必要になる。
- **検証テスト方法** 上流単体を確認。試験単価は入力0.01ドル、出力0.02ドル、検索1回0.01ドル。入力10・出力5・検索3回のうち2回無料なら `10×0.01 + 5×0.02 + (3−2)×0.01 = 0.21` ドルになる。別の試験は同じ要求の確定処理を3並行で呼び、無料枠の割当1回とヘッダー・明細の一致を検査する。追加検証では2キーを同じユーザー／チームに割り当て、各明細の和と各軸の増分を突き合わせる。 [tests/unit/proxy/spend_tracking/test_cost_finalization.py](https://github.com/BerriAI/litellm/blob/a0a8ca97d9462f6e14c591b19ab770919b6564b9/tests/unit/proxy/spend_tracking/test_cost_finalization.py#L281-L288)・[並行確定の試験](https://github.com/BerriAI/litellm/blob/a0a8ca97d9462f6e14c591b19ab770919b6564b9/tests/unit/proxy/spend_tracking/test_cost_finalization.py#L89-L108)
- **普遍原則** 要求ごとに使用量から金額を一度確定し、請求表示・明細・予算控除に渡す。全社原価は一意な明細から合計し、異なる集計軸の小計を足し合わせない。

### PE-0052 並行リクエストの推定原価を、上流に送る前に予算枠から予約する

- **領域タグ** 23 FinOps / 07 Concurrency
- **重要度／公開前必須度** 重大／**P0**（共有の max_budget を約束する場合）
- **出典** [PR #51752](https://github.com/BerriAI/litellm/pull/51752)（[748b06dcf3fa2f8c9c5ffac95e6337bcddd8d0c3](https://github.com/BerriAI/litellm/commit/748b06dcf3fa2f8c9c5ffac95e6337bcddd8d0c3)）
- **何が問題だったか** 確定済み残高だけを読んで複数の要求を通すと、すべてが同じ残額を使える。さらに、経路が無視する小さな出力上限で予約額を見積もると、予約を設けても同時に通る要求が増える。
- **確認した実装構造** 修正は経路とデプロイが実際に採用する出力上限を見積もりに使う。予約エンジンは共有カウンタの `increment_many` が返す加算後の値を各 `max_budget` と照合し、拒否時は適用済み予約の解放を試みる。精算差額は「該当期間の実額 − 予約額 − 適用済みの調整額」。同じ精算で残った差だけを動かす。 [litellm/proxy/spend_tracking/budget_reservation.py](https://github.com/BerriAI/litellm/blob/748b06dcf3fa2f8c9c5ffac95e6337bcddd8d0c3/litellm/proxy/spend_tracking/budget_reservation.py#L1637-L1675)・[litellm/rust/crates/callbacks-budgets/src/engine.rs](https://github.com/BerriAI/litellm/blob/748b06dcf3fa2f8c9c5ffac95e6337bcddd8d0c3/litellm/rust/crates/callbacks-budgets/src/engine.rs#L288-L395)・[精算差額](https://github.com/BerriAI/litellm/blob/748b06dcf3fa2f8c9c5ffac95e6337bcddd8d0c3/litellm/rust/crates/callbacks-budgets/src/engine.rs#L433-L469)
- **設計判断とトレードオフ** `fail_closed_budget_enforcement` が有効なら、予約を書けない場合や、通常の上限で見積額が残枠を超える場合に拒否する。無効なら、正の残枠だけを予約して通す分岐や、書けない枠の予約を省く分岐がある。単価不明で見積もれない経路もあり、上限保証の範囲は単価設定と障害時方針に依存する。
- **検証テスト方法** 上流単体を確認。予算1ドル・10並行の `/v1/responses` で、実効出力上限1,000の条件は5件許可／5件拒否。経路が採用しない上限項目だけを渡した条件は1件許可／9件拒否。どちらもキーのローカルカウンタは1ドル。追加検証では2台のプロキシから同じ予算へ送り、厳格設定での予約総額と、完了・キャンセル後の残高を共有ストアで照合する。 [tests/unit/proxy/spend_tracking/test_budget_reservation.py](https://github.com/BerriAI/litellm/blob/748b06dcf3fa2f8c9c5ffac95e6337bcddd8d0c3/tests/unit/proxy/spend_tracking/test_budget_reservation.py#L1464-L1509)
- **普遍原則** 支出上限は「見積もる・予約する・実費との差を精算する」までを一組にする。商品として保証する上限には、料金不明時と予約基盤停止時の扱いを含める。

### PE-0053 ストリームの開始時と終了時の使用量を項目別に合成する

- **領域タグ** 23 FinOps / 16 Billing / 09 Rate Limiting
- **重要度／公開前必須度** 高／**P0**（ストリーミング利用量を計上する場合）
- **出典** [PR #57279](https://github.com/BerriAI/litellm/pull/57279)（[bc23c46729f34615fce9218dc35833d65716172c](https://github.com/BerriAI/litellm/commit/bc23c46729f34615fce9218dc35833d65716172c)）
- **何が問題だったか** Anthropic互換Messagesの開始イベントには入力やキャッシュのトークン数がある。末尾のusageが同じ欄に `null` やプレースホルダーの `0` を返すと、先の値が消え、出力だけを原価に計上していた。
- **確認した実装構造** `merge` は `input_tokens`、`cache_creation_input_tokens`、`cache_read_input_tokens` の正の既報値を保持し、後続の正の値で更新する。出力の明示的な0は確定値として採用する。金額のメーターと、リミッター向けに使用量を再構成する `Counts::over` の双方にこの規則がある。 [litellm/rust/crates/inference-messages/src/pricing.rs](https://github.com/BerriAI/litellm/blob/bc23c46729f34615fce9218dc35833d65716172c/litellm/rust/crates/inference-messages/src/pricing.rs#L510-L550)・[litellm/rust/crates/gateway-inference/src/stream_event.rs](https://github.com/BerriAI/litellm/blob/bc23c46729f34615fce9218dc35833d65716172c/litellm/rust/crates/gateway-inference/src/stream_event.rs#L19-L46)
- **設計判断とトレードオフ** 使用量イベントの意味はプロバイダーごとに異なるため、累積値をチャンクごとに加算すると過大計上になる。PRの記録では、末尾に埋め込むオプションの `usage.cost` に出力分だけが残る条件がある。同コミットでは保存原価とクライアント表示を個別に検算する必要がある。
- **検証テスト方法** 上流Rust単体を確認。末尾の入力が `null` または0でも、試験レートで通常のストリームは0.0011ドル、キャッシュを含むものは0.0084ドルとなる。末尾の出力0は開始時の仮値2を置き換える。追加検証では最終usage直前の切断も含め、受けたイベント、Spend Logs、TPM精算、クライアント表示を照合する。 [原価の試験（pricing.rs）](https://github.com/BerriAI/litellm/blob/bc23c46729f34615fce9218dc35833d65716172c/litellm/rust/crates/inference-messages/src/pricing.rs#L1522-L1554)・[使用量の試験（stream_event.rs）](https://github.com/BerriAI/litellm/blob/bc23c46729f34615fce9218dc35833d65716172c/litellm/rust/crates/gateway-inference/src/stream_event.rs#L128-L157)
- **普遍原則** ストリームの課金仕様に、項目ごとの欠損・プレースホルダー・確定ゼロの意味を持たせる。途中で切れた場合も、すでに発生した入力原価を追跡できるようにする。

### PE-0054 期間予算を正しい日にリセットし、Spend Logsの書き込み競合をチーム単位に抑える

- **領域タグ** 23 FinOps / 05 Database / 14 Queue / 08 Idempotency
- **重要度／公開前必須度** 高／**P0**（期間予算と非同期の支出台帳を併用する場合）
- **出典** [PR #57593](https://github.com/BerriAI/litellm/pull/57593)（[aa36c86146f4f4f44dc04002749badf1529cb7eb](https://github.com/BerriAI/litellm/commit/aa36c86146f4f4f44dc04002749badf1529cb7eb)）・[PR #55601](https://github.com/BerriAI/litellm/pull/55601)（[cf1ebf8577c0ca640693485c681d34bd73125aa9](https://github.com/BerriAI/litellm/commit/cf1ebf8577c0ca640693485c681d34bd73125aa9)）
- **何が問題だったか** タグ等の期間予算に初回リセット日時が入らず、ジョブが最初の期間内に支出をゼロへ戻していた。別の不具合では、特定チームの集計行がロックされると、同じバッチに入った他チームの会計反映まで遅れた。
- **確認した実装構造** 期間については、有効な `budget_duration` から算出した `budget_reset_at` をタグ・アクセスグループの新規予算行と同時に保存する。ジョブは対象支出と次の期限を更新し、コミット後にキャッシュを無効にする。 [litellm/proxy/management_helpers/utils.py](https://github.com/BerriAI/litellm/blob/aa36c86146f4f4f44dc04002749badf1529cb7eb/litellm/proxy/management_helpers/utils.py#L382-L404)・[litellm/proxy/common_utils/reset_budget_job.py](https://github.com/BerriAI/litellm/blob/aa36c86146f4f4f44dc04002749badf1529cb7eb/litellm/proxy/common_utils/reset_budget_job.py#L1552-L1567)
- **Spend Logsの書き込み** DB書き込みについては、同時点の `spend_log_write_batches` が行数と符号化後のバイト数で明細を分割する。台帳経路では受理したIDに対応する明細をトランザクションで保存する。後段のworkerは既定500件単位で会計反映を取り出し、初回の競合でロールバックしたバッチを更新対象のチーム集合別に再処理する。 [litellm/proxy/db/spend_log_batching.py](https://github.com/BerriAI/litellm/blob/cf1ebf8577c0ca640693485c681d34bd73125aa9/litellm/proxy/db/spend_log_batching.py#L104-L144)・[litellm/repositories/spend_logs_repository.py](https://github.com/BerriAI/litellm/blob/cf1ebf8577c0ca640693485c681d34bd73125aa9/litellm/repositories/spend_logs_repository.py#L84-L150)・[litellm/accounting/worker.py](https://github.com/BerriAI/litellm/blob/cf1ebf8577c0ca640693485c681d34bd73125aa9/litellm/accounting/worker.py#L48-L82)・[litellm/repositories/accounting_delivery_repository.py](https://github.com/BerriAI/litellm/blob/cf1ebf8577c0ca640693485c681d34bd73125aa9/litellm/repositories/accounting_delivery_repository.py#L285-L315)
- **設計判断とトレードオフ** 単独でサイズ上限を超える明細は1件で書く。競合時の分割には最大2グループの競合または5秒の打ち切りがあり、残りは後の処理に回る。その分、支出集計には遅延が生じる。期間パッチは未対応の期間文字列を修復しないため、期間の入力検証も別途確認する。
- **検証テスト方法** 上流のバッチ分割単体テスト全17関数を同じSHAの実装とともにメモリ上で直接実行し、17件成功。上流の期間単体では、新規予算の `30d` に将来の期限が設定され、期間なし・未対応の期間指定には期限が付かないことを検査する。PostgreSQL統合試験では2チーム各2件のうち、ロックのない2件が反映され、残り2件は試行回数0で保留になる。期間単体とDB統合は定義を確認。両修正を組み合わせた期間境界・再配送の実測は未確認。 [tests/unit/proxy/db/test_spend_log_batching.py](https://github.com/BerriAI/litellm/blob/cf1ebf8577c0ca640693485c681d34bd73125aa9/tests/unit/proxy/db/test_spend_log_batching.py#L35-L235)・[tests/unit/proxy/management_helpers/test_management_helpers_utils.py](https://github.com/BerriAI/litellm/blob/aa36c86146f4f4f44dc04002749badf1529cb7eb/tests/unit/proxy/management_helpers/test_management_helpers_utils.py#L432-L471)・[tests/integration/database/test_spendlogs_delivery.py](https://github.com/BerriAI/litellm/blob/cf1ebf8577c0ca640693485c681d34bd73125aa9/tests/integration/database/test_spendlogs_delivery.py#L301-L322)
- **普遍原則** 予算期間は作成時に確定する。明細の受理と集計への反映を区別し、再実行時に重複せず、競合したチーム以外の反映を進められる単位で保存する。

### PE-0055 リトライ・フォールバック後は応答したデプロイの単価で原価を確定する

- **領域タグ** 23 FinOps / 12 Retry / 16 Billing
- **重要度／公開前必須度** 高／**P0**（異なる料金のデプロイを切り替える場合）
- **出典** [PR #57490](https://github.com/BerriAI/litellm/pull/57490)（[8fcfcae91429ba6caf40b6d82fe3bf0c55003b72](https://github.com/BerriAI/litellm/commit/8fcfcae91429ba6caf40b6d82fe3bf0c55003b72)）
- **何が問題だったか** Messagesの再試行時、ロガーが直前に失敗したデプロイを指したまま価格を解決していた。代替先の単価や契約単価が異なると、同じ使用量でも過少・過大計上が起きる。
- **確認した実装構造** `_pricing_identity` は現在の試行へルーティング済みの要求からデプロイID、基底モデル、地域などを取得する。カスタム単価や pricing provider の指定時はPython側の計算に委ねる。同じSHAのロガーには、上流費用が残った過去の試行の使用量・金額を成功分に合算する経路もある。 [litellm/rust_bridge/host/routes/messages.py](https://github.com/BerriAI/litellm/blob/8fcfcae91429ba6caf40b6d82fe3bf0c55003b72/litellm/rust_bridge/host/routes/messages.py#L1724-L1745)・[litellm/litellm_core_utils/litellm_logging.py](https://github.com/BerriAI/litellm/blob/8fcfcae91429ba6caf40b6d82fe3bf0c55003b72/litellm/litellm_core_utils/litellm_logging.py#L3705-L3725)
- **設計判断とトレードオフ** 公開用のモデル名が同じでも、契約単価・地域・実際の供給元で支出は変わる。複数の価格計算経路を残す設計では、どちらがその試行を価格決定したかを記録できることが重要になる。
- **検証テスト方法** 上流単体を確認。失敗したデプロイをロガーに残し、成功先の別の基底モデルとIDが価格設定に渡ること、カスタム単価等では委譲を示す `None` が返ることを検査する。この試験の観測点は価格計算の入力。追加検証では単価の異なるA・Bに既知の使用量を与え、Aの課金対象分とBの実額の和を明細・上流請求と照合する。実請求との一致は未確認。 [tests/unit/rust_bridge/host/routes/test_messages.py](https://github.com/BerriAI/litellm/blob/8fcfcae91429ba6caf40b6d82fe3bf0c55003b72/tests/unit/rust_bridge/host/routes/test_messages.py#L4305-L4345)
- **普遍原則** 料金表を引くキーには、その試行を処理したデプロイと契約条件を使う。論理要求IDと各試行のIDを結び、途中で発生した費用も照合できるようにする。

## AI Gatewayの信頼性・セキュリティ 5事例

### PE-0056 RedisでRPM・TPMを同時判定し、遅れて届くトークンを失わない

- **領域タグ** 09 Rate Limiting / 07 Concurrency / 15 Caching
- **重要度／公開前必須度** 高／**P0**（複数レプリカで共通の利用枠を提供する場合）
- **出典** [PR #54401](https://github.com/BerriAI/litellm/pull/54401)（[9513084d92d07223c3f31e867fdfbe4700a70c18](https://github.com/BerriAI/litellm/commit/9513084d92d07223c3f31e867fdfbe4700a70c18)）
- **何が問題だったか** RPMは1分のリクエスト数、TPMは1分のトークン数を制限する。処理完了時に元の計数窓が失効していると、トークンだけを加算しても次の受付が窓を初期化し、その使用量を消すことがあった。
- **確認した実装構造** 受付は `atomic_check_and_increment` を呼ぶ。Redisの `CHECK_AND_INCREMENT_BY_N` はサーバー時刻を基準に、同じスクリプトに渡した全カウンタを先に検査し、許可した分だけ加算する。修正後の `TOKEN_INCREMENT` は、正の加算時に窓が失効していれば窓とTTLを作ってから加算する。期限切れの窓に対する返金だけでは新しい窓を作らない。 [litellm/rust/crates/callbacks-parallel-request-limiter/src/limiter.rs](https://github.com/BerriAI/litellm/blob/9513084d92d07223c3f31e867fdfbe4700a70c18/litellm/rust/crates/callbacks-parallel-request-limiter/src/limiter.rs#L853-L866)・[litellm/rust/crates/redis-store/src/rate_limits/lua.rs](https://github.com/BerriAI/litellm/blob/9513084d92d07223c3f31e867fdfbe4700a70c18/litellm/rust/crates/redis-store/src/rate_limits/lua.rs#L46-L139)・[完了時の加算](https://github.com/BerriAI/litellm/blob/9513084d92d07223c3f31e867fdfbe4700a70c18/litellm/rust/crates/redis-store/src/rate_limits/lua.rs#L240-L270)
- **設計判断とトレードオフ** 判断を共有ストアに集めるとレプリカ間の時計差を排除できる。Redis Clusterで原子的に扱えるのは同じハッシュスロット内のスクリプト実行単位であり、テナント全体・全モデルにまたがる複数スロットへの原子性は別の設計課題になる。
- **検証テスト方法** 上流Rust統合試験は単体構成とClusterの双方で、RPM・TPMの一括拒否と、遅着の360＋720トークンを次の受付が認識することを検査する。今回は同じSHAから抽出したLuaをローカルの単体Redis 8.0.0で直接実行した。12並行・各20トークン・上限4 RPM／1,000 TPMは4許可・8拒否、残ったカウンタは4件・80トークン。各30トークン・上限4 RPM／100 TPMは3許可・9拒否、3件・90トークン。窓の失効後に360と720トークンを加算すると1,080が維持され、上限1,000に対する次の要求も拒否された。ClusterおよびHTTP経由の今回の実測は未確認。 [litellm/rust/crates/redis-store/tests/rate_limits.rs](https://github.com/BerriAI/litellm/blob/9513084d92d07223c3f31e867fdfbe4700a70c18/litellm/rust/crates/redis-store/tests/rate_limits.rs#L385-L452)・[遅着分の統合試験](https://github.com/BerriAI/litellm/blob/9513084d92d07223c3f31e867fdfbe4700a70c18/litellm/rust/crates/redis-store/tests/rate_limits.rs#L635-L687)
- **普遍原則** リクエスト数とトークン数を同じ受付判断で更新する。完了時の使用量も窓を持つデータとして扱い、期限切れ前後の精算を検査する。

### PE-0057 モデル障害のリトライ・フォールバックと、共有クールダウンの対象を決める

- **領域タグ** 12 Retry / 11 Error Handling / 03 Multi-tenancy
- **重要度／公開前必須度** 高／**P1**（複数デプロイ間で自動復旧する構成）
- **出典** [PR #53431](https://github.com/BerriAI/litellm/pull/53431)（[23ca45756a8185dccf198bd954e57c57115a410a](https://github.com/BerriAI/litellm/commit/23ca45756a8185dccf198bd954e57c57115a410a)）
- **何が問題だったか** 利用者が持ち込んだ資格情報による失敗で、共有デプロイまでクールダウンに入ると、正常な資格情報を使う他の利用者も処理できなくなる。一方、プロバイダー側が本当に停止していれば、同じ宛先への再試行は障害中の負荷になる。
- **確認した実装構造** ルーターはグループ内の `with_retries` が尽きたときに代替先へ進み、`max_fallbacks` で深さを制限する。修正は `is_caller_credential_failure` でプロバイダー、失敗種別、実際に送った値とデプロイ設定の差を評価し、該当する失敗を共有デプロイのクールダウン判定から外す。 [litellm/rust/crates/router-core/src/call.rs](https://github.com/BerriAI/litellm/blob/23ca45756a8185dccf198bd954e57c57115a410a/litellm/rust/crates/router-core/src/call.rs#L342-L359)・[代替経路の上限](https://github.com/BerriAI/litellm/blob/23ca45756a8185dccf198bd954e57c57115a410a/litellm/rust/crates/router-core/src/call.rs#L473-L493)・[litellm/router_utils/cooldown_handlers.py](https://github.com/BerriAI/litellm/blob/23ca45756a8185dccf198bd954e57c57115a410a/litellm/router_utils/cooldown_handlers.py#L952-L981)・[litellm/router_rust/surface/health.py](https://github.com/BerriAI/litellm/blob/23ca45756a8185dccf198bd954e57c57115a410a/litellm/router_rust/surface/health.py#L289-L322)
- **設計判断とトレードオフ** 発生源を狭く判定すると他テナントへの波及を防げる。一方、要求に追加項目があるだけで共有障害を免除すると、実際に止まったデプロイへトラフィックを送り続ける。共通資格情報の失敗と稼働中の利用者固有の失敗を別々に試験する必要がある。
- **検証テスト方法** 上流のゲートウェイ統合試験を確認。利用者固有の失敗が主系と代替系の2試行に及んでも、別の利用者は両グループで成功する。共有デプロイ自体の資格情報が拒否された条件ではクールダウンする。追加検証は障害中の試行回数と経過時間を測り、設定した再試行回数・代替深度・復帰時間と照合する。 [tests/integration/routing/test_caller_credential_failure_cooldown.py](https://github.com/BerriAI/litellm/blob/23ca45756a8185dccf198bd954e57c57115a410a/tests/integration/routing/test_caller_credential_failure_cooldown.py#L546-L563)・[共有デプロイ障害の対照試験](https://github.com/BerriAI/litellm/blob/23ca45756a8185dccf198bd954e57c57115a410a/tests/integration/routing/test_caller_credential_failure_cooldown.py#L478-L507)
- **普遍原則** 失敗を発生源に帰属させ、影響が共有されるときだけデプロイを休止する。再試行と代替経路は、利用者の待ち時間と上流へ送る試行数の両方に上限を持たせる。

### PE-0058 タグ別支出レポートを、閲覧可能な明細だけで集計する

- **領域タグ** 02 Authorization / 03 Multi-tenancy / 23 FinOps
- **重要度／公開前必須度** 高／**P0**（複数テナントに利用状況を表示する場合）
- **出典** [PR #46194](https://github.com/BerriAI/litellm/pull/46194)（[84e8204d7faad99726b17c32ec9df4f877239eb2](https://github.com/BerriAI/litellm/commit/84e8204d7faad99726b17c32ec9df4f877239eb2)）・[GHSA-fjxr-j47c-4x2x](https://github.com/BerriAI/litellm/security/advisories/GHSA-fjxr-j47c-4x2x)
- **何が問題だったか** 共有プロキシの一般ユーザーが、他テナントのタグ名・件数・金額を含む集計を閲覧できた。顧客名や案件名をタグに使うと、利用内容を直接保存しなくても取引関係や支出規模が伝わる。指定した日付範囲も集計に反映されていなかった。
- **確認した実装構造** 管理者には `AllRows`、それ以外には本人・閲覧を許可されたチーム等の `ReadScope` を渡す。`get_spend_by_tags` は閲覧範囲とUTCの開始日・終了日条件を `WHERE` に組み込み、その行集合に `COUNT` と `SUM(spend)` を適用する。 [litellm/proxy/spend_tracking/spend_management_endpoints.py](https://github.com/BerriAI/litellm/blob/84e8204d7faad99726b17c32ec9df4f877239eb2/litellm/proxy/spend_tracking/spend_management_endpoints.py#L618-L630)・[集計クエリ](https://github.com/BerriAI/litellm/blob/84e8204d7faad99726b17c32ec9df4f877239eb2/litellm/proxy/spend_tracking/spend_management_endpoints.py#L4404-L4439)
- **設計判断とトレードオフ** 明細画面と集計画面で閲覧範囲の解決を共有すれば、どの画面でも同じ許可を適用できる。公式Advisoryの版表記では1.108.0が影響範囲の末尾と修正版欄の双方に現れる。上流Gitタグ `v1.108.0` のコードには修正済みの範囲指定がある。配布wheelの照合は未確認。 [v1.108.0タグの実装](https://github.com/BerriAI/litellm/blob/b48077ff9ef6b14dd3f188d020ee7f40e2c5ebca/litellm/proxy/spend_tracking/spend_management_endpoints.py#L620-L632)
- **検証テスト方法** 上流単体を確認。DB呼び出しを置き換え、一般ユーザーでは本人と許可チームを表す条件・バインド値を、管理者では全体に対する期間条件を検査する。所有者IDのないキーの期待結果は空。追加検証では合成データを実DBに置き、同じタグを使う2チームを別々に集計して、各金額が許可された明細の和になることを確かめる。 [tests/unit/proxy/spend_tracking/test_spend_management_endpoints.py](https://github.com/BerriAI/litellm/blob/84e8204d7faad99726b17c32ec9df4f877239eb2/tests/unit/proxy/spend_tracking/test_spend_management_endpoints.py#L4183-L4278)
- **普遍原則** 集計の入力行に明細と同じ認可を適用する。件数、タグ名、金額だけを返す画面もテナント境界の内側に置く。

### PE-0059 保存済みフォールバックの代替モデルにも呼出者の利用権限を適用する

- **領域タグ** 02 Authorization / 03 Multi-tenancy / 12 Retry
- **重要度／公開前必須度** 高／**P0**（キー・チームごとに利用可能モデルを制限する場合）
- **出典** [PR #46127](https://github.com/BerriAI/litellm/pull/46127)（[0976c0889a66bbdd51c77edc1876315c8e754493](https://github.com/BerriAI/litellm/commit/0976c0889a66bbdd51c77edc1876315c8e754493)）・[GHSA-wpm4-hgr2-xjwr](https://github.com/BerriAI/litellm/security/advisories/GHSA-wpm4-hgr2-xjwr)
- **何が問題だったか** 要求の最初のモデルを認可した後に、キーやチームの保存設定から代替候補が加わっていた。個別契約やデータ取扱条件のため利用を制限したモデルへ、ルーターが代理で送信するおそれがあった。
- **確認した実装構造** `RouterFallbackAccessCheck` が選ばれた候補を呼出者の権限で確認し、`can_key_call_resolved_model` が拒否した場合や権限照会が失敗した場合、その候補を許可しない。採録PRは通常のモデル経路の `enforce_fallback_model_access` を既定で有効にした。Advisoryでは検査が1.100.0から利用可能、1.108.0から既定で有効とされる。 [litellm/proxy/auth/fallback_model_access.py](https://github.com/BerriAI/litellm/blob/0976c0889a66bbdd51c77edc1876315c8e754493/litellm/proxy/auth/fallback_model_access.py#L30-L47)・[候補決定時の検査](https://github.com/BerriAI/litellm/blob/0976c0889a66bbdd51c77edc1876315c8e754493/litellm/proxy/auth/fallback_model_access.py#L85-L112)
- **設計判断とトレードオフ** 権限情報が取得できない間は利用できる代替先が減る。管理者の事前設定、要求時の設定の双方が経路を変えるため、許可の判定を実際の候補決定時にも置く必要がある。
- **検証テスト方法** 上流単体を確認。既定設定でキー単独のモデル制限が空でもチームの範囲が適用され、許可候補は真、対象外候補は偽になる。権限ストアの読み取り失敗も偽になる。追加検証はテスト用の候補集合と送信回数の記録を使い、送信した全候補が呼出者の許可集合に含まれることを確かめる。 [tests/unit/proxy/auth/test_fallback_model_access.py](https://github.com/BerriAI/litellm/blob/0976c0889a66bbdd51c77edc1876315c8e754493/tests/unit/proxy/auth/test_fallback_model_access.py#L185-L194)・[権限照会失敗の試験](https://github.com/BerriAI/litellm/blob/0976c0889a66bbdd51c77edc1876315c8e754493/tests/unit/proxy/auth/test_fallback_model_access.py#L58-L67)
- **普遍原則** モデルを選び直すたびに、元の呼出者がそのモデルを直接使えるか判定する。通常の代替、コンテキスト長超過時、コンテンツポリシー適用時の各経路を同じ方針にそろえる。

### PE-0060 支出明細に保存する要求から認証ヘッダーを除く

- **領域タグ** 10 Secrets Management / 18 Observability / 23 FinOps
- **重要度／公開前必須度** 高／**P0**（要求情報を支出明細に保存する場合）
- **出典** [PR #27143](https://github.com/BerriAI/litellm/pull/27143)（実装コミット [5923c3209b2ef78235bb7b3977199e01b4607c01](https://github.com/BerriAI/litellm/commit/5923c3209b2ef78235bb7b3977199e01b4607c01)）・[GHSA-xpf6-jpp2-mm7r](https://github.com/BerriAI/litellm/security/advisories/GHSA-xpf6-jpp2-mm7r)
- **何が問題だったか** `store_prompts_in_spend_logs` を有効にした環境で、内部転送用のヘッダーが要求のスナップショットに入り、仮想キーやセッションCookieが支出明細に残った。影響は明細の閲覧者、エクスポート先、バックアップに広がる。
- **確認した実装構造** 入口で保存用の要求コピーを作る際に `secret_fields` を除外する。さらに、明細用ペイロードをJSON化する前に、サニタイザーが入れ子の辞書から同じ項目を除く。公式の修正版は1.84.0。 [litellm/proxy/litellm_pre_call_utils.py](https://github.com/BerriAI/litellm/blob/5923c3209b2ef78235bb7b3977199e01b4607c01/litellm/proxy/litellm_pre_call_utils.py#L1468-L1477)・[litellm/proxy/spend_tracking/spend_tracking_utils.py](https://github.com/BerriAI/litellm/blob/5923c3209b2ef78235bb7b3977199e01b4607c01/litellm/proxy/spend_tracking/spend_tracking_utils.py#L613-L699)・[永続化前の処理](https://github.com/BerriAI/litellm/blob/5923c3209b2ef78235bb7b3977199e01b4607c01/litellm/proxy/spend_tracking/spend_tracking_utils.py#L794-L806)
- **設計判断とトレードオフ** ヘッダーが必要な内部処理には元の情報を渡し、保存用のコピーは用途別に作る。修正が効くのは以後の書き込みで、Advisoryは既存行の是正と対象資格情報のローテーションも案内している。
- **検証テスト方法** 上流単体を確認。入口のスナップショットと、保存直前JSONを読み戻した結果の双方で、認証情報用の項目が消え、許可されたモデル名・メッセージが保持されることを検査する。追加検証では合成の識別文字列を使い、診断・エクスポートにも残らず、必要な原価項目は保持されることを確かめる。 [tests/test_litellm/proxy/test_litellm_pre_call_utils.py](https://github.com/BerriAI/litellm/blob/5923c3209b2ef78235bb7b3977199e01b4607c01/tests/test_litellm/proxy/test_litellm_pre_call_utils.py#L453-L485)・[tests/test_litellm/proxy/spend_tracking/test_spend_tracking_utils.py](https://github.com/BerriAI/litellm/blob/5923c3209b2ef78235bb7b3977199e01b4607c01/tests/test_litellm/proxy/spend_tracking/test_spend_tracking_utils.py#L1528-L1589)
- **普遍原則** 支出監査に必要な項目を定義し、転送用の資格情報が保存用オブジェクトに入らないようにする。既存データの是正と、新規書き込みの修正をそれぞれ検証する。

## 証拠と検証の範囲

Advisoryは保存データと公式APIでID・深刻度・URLが31件すべて一致した。事例はPE-0051〜PE-0060の10件。PE-0054は期間リセットと会計のバッチ反映に関する独立した2件の修正を扱うため、採録PRは11件となる。PRのマージ情報、掲載したコミット、各実装・試験のパスを照合した。

上流テストは10事例すべてで定義と期待値を確認した。「上流テストを確認」はソースを読んだことを表す。今回実行したのは、PE-0054のバッチ分割単体17関数（17件成功）と、PE-0056のLuaを使った単体Redisでの独立検証。その他の上流テストの実行結果、実環境のプロバイダー請求書との一致、本番負荷での遅延は未確認。各事例の「追加検証」は自社実装へ転用する際の試験案である。

## AIアプリでAPI原価の暴走・赤字を防ぐ5つのFinOps設計ルール

1. **要求ごとの原価を一度確定し、主体別の合計を照合する。** 入力・出力・検索等の数量と適用単価から1件の金額を決め、キー・ユーザー・チームの該当集計に同じ金額を反映する。無料枠の消費や付帯費用の加算も要求内で一度にする（PE-0051）。 [litellm/proxy/spend_tracking/cost_finalization.py](https://github.com/BerriAI/litellm/blob/a0a8ca97d9462f6e14c591b19ab770919b6564b9/litellm/proxy/spend_tracking/cost_finalization.py#L22-L95)・[PR #48993](https://github.com/BerriAI/litellm/pull/48993)
2. **予算上限を受付時に予約し、完了時に実額との差を戻す。** 経路が実際に守る出力上限から見積もり、共有枠で同時受付を裁定する。料金が引けない場合と予約ストア障害時の挙動を、保証する予算に合わせて決める（PE-0052）。 [litellm/rust/crates/callbacks-budgets/src/engine.rs](https://github.com/BerriAI/litellm/blob/748b06dcf3fa2f8c9c5ffac95e6337bcddd8d0c3/litellm/rust/crates/callbacks-budgets/src/engine.rs#L288-L395)・[PR #51752](https://github.com/BerriAI/litellm/pull/51752)
3. **ストリームの使用量を項目ごとに引き継ぐ。** 開始時の入力・キャッシュと、末尾の出力を対応づける。明示的なゼロと欠損を区別し、切断時を含め、明細に残った数量から原価を再計算する（PE-0053）。 [litellm/rust/crates/inference-messages/src/pricing.rs](https://github.com/BerriAI/litellm/blob/bc23c46729f34615fce9218dc35833d65716172c/litellm/rust/crates/inference-messages/src/pricing.rs#L510-L550)・[PR #57279](https://github.com/BerriAI/litellm/pull/57279)
4. **試行ごとの実デプロイと契約単価を保存する。** 切替先のモデル・地域で成功分を計算し、先行試行に課金対象の使用量があれば合計に含める。上流請求との照合には論理要求と各試行の対応を使う（PE-0055）。 [litellm/rust_bridge/host/routes/messages.py](https://github.com/BerriAI/litellm/blob/8fcfcae91429ba6caf40b6d82fe3bf0c55003b72/litellm/rust_bridge/host/routes/messages.py#L1724-L1745)・[PR #57490](https://github.com/BerriAI/litellm/pull/57490)
5. **期間境界と遅延書き込みを台帳で管理する。** 有効な期間には初回リセット日時を持たせる。Spend Logsは行数・バイト数で分割し、受理済みIDの再配送を重複控除から守る。未反映件数と最も古い未反映明細の待ち時間を観測し、期間をまたぐ再配送でも明細と残高が合うか検査する（PE-0054）。 [litellm/proxy/management_helpers/utils.py](https://github.com/BerriAI/litellm/blob/aa36c86146f4f4f44dc04002749badf1529cb7eb/litellm/proxy/management_helpers/utils.py#L382-L404)・[litellm/repositories/spend_logs_repository.py](https://github.com/BerriAI/litellm/blob/cf1ebf8577c0ca640693485c681d34bd73125aa9/litellm/repositories/spend_logs_repository.py#L84-L150)・[PR #57593](https://github.com/BerriAI/litellm/pull/57593)・[PR #55601](https://github.com/BerriAI/litellm/pull/55601)
