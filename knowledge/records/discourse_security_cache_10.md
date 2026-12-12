# Discourseの本番運用で繰り返す不具合と公開前の検証

Wave 3・Task 13 ｜ 2026-12-12 JST ｜ PE-0091〜PE-0100

**公開範囲を狭めた直後に、誰が何を受け取れるか。** この問いを、画面、Redis、配信待ちジョブ、CSV、AIへの送信まで通して点検する。指定された346件のうち、認可と情報露出を合わせると160件（46.2%）。一方で、critical 3件のうち2件は復元・外部連携などの「その他」に入る。件数と重大性は別々に読む。

## 1. Advisory全件の分類

### 母集団と数え方

- [公式Advisoryの保存データ](../../data/candidates/wave3_discourse_advisories.json)を固定。公開日は2021-07-15〜2026-11-24（UTC）。[2013年末の履歴](https://github.com/discourse/discourse/commit/cab6a3f339bb769029dc844b7e5866174f9d690f)まで遡れるプロジェクトでも、この標本から読み取れるのは約5年4か月分の公表傾向に限る。公開年と発生年は一致するとは限らず、実被害数、未公表件数、現行版の脆弱性や10年間の事故率は推定しない。
- `ghsa_id` を単位に、全件の `summary` と `description` の影響・原因記述を読み、`cwes` は補助にした（268件は空）。深刻度はJSONの `severity` をそのまま使用。同一表題でも [GHSA-58vv-9j8h-hw2v](https://github.com/discourse/discourse/security/advisories/GHSA-58vv-9j8h-hw2v) と [GHSA-2352-252q-qc82](https://github.com/discourse/discourse/security/advisories/GHSA-2352-252q-qc82) は別ID。複数の不具合を含む [GHSA-rw8j-p2gv-q33w](https://github.com/discourse/discourse/security/advisories/GHSA-rw8j-p2gv-q33w) は1件。附表の番号はソート前のJSONの1始まりの添字とする。
- **主因の決め方**　最初に破れた制御を優先する。本人・認証要素・登録資格・Webhook送信元の確認はB、確定した主体が操作できる対象、役割、スコープ、配信先のチェックはA。許可された画面への余分な属性、派生物の残存、集計からの推測はP。明示された対象認可漏れは漏えいを伴ってもAとした。例としてチャットDMの出力許可 [GHSA-5cp2-jq8m-33mf](https://github.com/discourse/discourse/security/advisories/GHSA-5cp2-jq8m-33mf) はA、活動出力に混ざる非公開カテゴリ名 [GHSA-c3cq-w899-f343](https://github.com/discourse/discourse/security/advisories/GHSA-c3cq-w899-f343) はP。
- HTMLの解釈・サニタイズ・CSPの不備はX、サーバーの接続先・遷移先・埋め込み元のURL検証はU、頻度・件数・容量・計算量による負荷はD。SQLやシェルへの混入、ファイル境界、キャッシュの誤配信、その他の整合性不備はO。たとえば [GHSA-qx4v-rg4v-pm2g](https://github.com/discourse/discourse/security/advisories/GHSA-qx4v-rg4v-pm2g) は属性値の未処理をXとし、キャッシュは影響の拡大要因とした。[GHSA-x6mr-wjq6-495j](https://github.com/discourse/discourse/security/advisories/GHSA-x6mr-wjq6-495j) や [GHSA-gw88-2jw8-jf2h](https://github.com/discourse/discourse/security/advisories/GHSA-gw88-2jw8-jf2h) のように原因記述が短いものは、判明する露出をPに置き、未記載の実装を推定しない。この分類は本分析の判断である。

### 主カテゴリ × 深刻度

| 主カテゴリ | critical | high | medium | low | 件数 | 構成比 |
|:---|---:|---:|---:|---:|---:|---:|
| A　認可／Guardian不備 | 0 | 17 | 67 | 18 | 102 | 29.5% |
| X　XSS／HTMLサニタイズ | 1 | 14 | 33 | 12 | 60 | 17.3% |
| P　情報露出／Privacy | 0 | 3 | 39 | 16 | 58 | 16.8% |
| D　DoS／Rate Limit | 0 | 9 | 32 | 8 | 49 | 14.2% |
| O　その他 | 2 | 17 | 12 | 4 | 35 | 10.1% |
| B　認証／SSO | 0 | 7 | 11 | 3 | 21 | 6.1% |
| U　SSRF／外部URL | 0 | 3 | 12 | 6 | 21 | 6.1% |
| **計** | 3 | 70 | 206 | 67 | 346 | 100.0% |

構成比は各行を個別に四捨五入。critical は色設定のHTML出力 [GHSA-qx4v-rg4v-pm2g](https://github.com/discourse/discourse/security/advisories/GHSA-qx4v-rg4v-pm2g)、圧縮アーカイブの展開境界 [GHSA-grvh-qcpg-hfmv](https://github.com/discourse/discourse/security/advisories/GHSA-grvh-qcpg-hfmv)、SNS連携ライブラリ [GHSA-jcjx-pvpc-qgwq](https://github.com/discourse/discourse/security/advisories/GHSA-jcjx-pvpc-qgwq) の3件。Oの35件中19件がhigh以上であり、分類外としてレビューから落とせない。

### 主カテゴリ × 公開年（UTC）

| 主カテゴリ | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | 件数 |
|:---|---:|---:|---:|---:|---:|---:|---:|
| A　認可／Guardian不備 | 1 | 3 | 7 | 4 | 5 | 82 | 102 |
| X　XSS／HTMLサニタイズ | 4 | 1 | 12 | 5 | 8 | 30 | 60 |
| P　情報露出／Privacy | 3 | 10 | 10 | 4 | 1 | 30 | 58 |
| D　DoS／Rate Limit | 0 | 7 | 23 | 9 | 4 | 6 | 49 |
| O　その他 | 6 | 5 | 2 | 1 | 5 | 16 | 35 |
| B　認証／SSO | 2 | 4 | 2 | 2 | 2 | 9 | 21 |
| U　SSRF／外部URL | 0 | 1 | 4 | 2 | 1 | 13 | 21 |
| **計** | 16 | 31 | 60 | 27 | 26 | 186 | 346 |

2026年分が186件（53.8%）を占める。認可は2021〜2025年に160件中20件（12.5%）、2026年に186件中82件（44.1%）。2025年までに限るとDoSが43件で最多となる。全期間の順位を各年にそのまま当てはめると、資源制限の優先度を見誤る。年ごとの公表方針・対象機能・発見数の影響は未確認。

### 長期運用で繰り返した事故パターン5選

Oは異なる原因の集合なので、ここでは具体的な主因がある6分類から件数順に選んだ。5位はBとUが各21件で並び、公表年の広がりが6年のBを採用した。例示した個別パターンの件数と各分類の総数は区別する。

| 順位・分類 | 年をまたぐ一次証拠 | 設計レビューに落とす問い |
|:---|:---|:---|
| 1　認可 102件 | 既存のタグ購読 [GHSA-pq2x-vq37-8522](https://github.com/discourse/discourse/security/advisories/GHSA-pq2x-vq37-8522)、テーマ編集API [GHSA-6crr-3662-263q](https://github.com/discourse/discourse/security/advisories/GHSA-6crr-3662-263q)、AI解説の返信元 [GHSA-7h76-fwxc-j586](https://github.com/discourse/discourse/security/advisories/GHSA-7h76-fwxc-j586) | 過去の購読や親の閲覧権で、現在の子要素・別操作まで許していないか。入口、対象、実行時点を変えて比較する。 |
| 2　XSS 60件 | 動画プレビュー [GHSA-9x4c-29xg-56hw](https://github.com/discourse/discourse/security/advisories/GHSA-9x4c-29xg-56hw)、メールプレビュー [GHSA-g4qg-5q2h-m8ph](https://github.com/discourse/discourse/security/advisories/GHSA-g4qg-5q2h-m8ph)、LLM出力 [GHSA-95hc-42c6-wvvr](https://github.com/discourse/discourse/security/advisories/GHSA-95hc-42c6-wvvr) | 入力時に整形した値は表示先で再解釈される。HTML本文・属性・メール・エディタごとに最後の描画処理を特定する。 |
| 3　情報露出 58件 | 私信の件名と参加者 [GHSA-vm3x-w6jm-j9vv](https://github.com/discourse/discourse/security/advisories/GHSA-vm3x-w6jm-j9vv)、非公開プロフィールのメタ情報 [GHSA-jwww-46gv-564m](https://github.com/discourse/discourse/security/advisories/GHSA-jwww-46gv-564m)、古いAI要約 [GHSA-hjmg-2mww-vfvx](https://github.com/discourse/discourse/security/advisories/GHSA-hjmg-2mww-vfvx) | 本文が消えても内容や存在を復元できるか。出力項目を列挙し、公開範囲変更後に欠落すべき値まで検査する。 |
| 4　DoS 49件 | 招待送信頻度 [GHSA-q2rg-m477-8wg7](https://github.com/discourse/discourse/security/advisories/GHSA-q2rg-m477-8wg7)、URIの正規表現 [GHSA-h96p-fjq6-7jmg](https://github.com/discourse/discourse/security/advisories/GHSA-h96p-fjq6-7jmg)、アップロード頻度 [GHSA-58vw-246g-fjj4](https://github.com/discourse/discourse/security/advisories/GHSA-58vw-246g-fjj4)、検索語数 [GHSA-5549-q35w-w4m6](https://github.com/discourse/discourse/security/advisories/GHSA-5549-q35w-w4m6) | 入力頻度のほか、1件当たりの処理時間・展開件数・共有キュー占有時間に上限があるか。 |
| 5　認証 21件 | サイト間セッション [GHSA-g9xm-f6q8-f2qw](https://github.com/discourse/discourse/security/advisories/GHSA-g9xm-f6q8-f2qw)、メール変更後の再設定リンク [GHSA-5www-jxvf-vrc3](https://github.com/discourse/discourse/security/advisories/GHSA-5www-jxvf-vrc3)、WebAuthn [GHSA-hv49-93h5-4wcv](https://github.com/discourse/discourse/security/advisories/GHSA-hv49-93h5-4wcv) | 誰の、どのサイトの、どの時点の証明か。消費後、属性変更後、別のログイン経路で無効になるか。 |

同数のUでは、内部アドレスの制限 [GHSA-rcc5-28r3-23rr](https://github.com/discourse/discourse/security/advisories/GHSA-rcc5-28r3-23rr) から画像の転送先 [GHSA-46pq-7958-fc68](https://github.com/discourse/discourse/security/advisories/GHSA-46pq-7958-fc68)、メール設定の接続先 [GHSA-5976-77mj-m4h3](https://github.com/discourse/discourse/security/advisories/GHSA-5976-77mj-m4h3) へと、同じ接続先ポリシーを適用すべき処理が広がる。キャッシュに注目して表題に `cache` を含むものを大文字小文字を問わず別途数えると12件（O 9、X・P・D各1）。主分類の合計には加算しない。

## 2. 重要10事例

[重要コミット120件](../../data/candidates/wave3_discourse_commits.json)と[マージ済みPR 200件・レビュー](../../data/candidates/wave3_discourse_prs.json)から関連変更を確認し、候補にない匿名化・移行などはローカルGitの個別履歴で補った。参照点は [0ff6b3bb682d213489813c50d72b72f587d343aa](https://github.com/discourse/discourse/commit/0ff6b3bb682d213489813c50d72b72f587d343aa) （以下「基準版」）。変更ファイルは当該コミットのtree、行番号付きリンクと実コード抜粋は基準版に固定した。抜粋間の中間行は省略する。以前の挙動はコミット説明・PR・Advisoryに基づく。PRリンクは保存JSONまたは確定したコミット件名の番号から作成した。

**読み方**　「関連GHSA」は比較用の別記録。修正SHAとGHSAの一対一対応は、指定データで確定できない場合に推測しない。重要度とP0/P1は同種の機能を持つ自製品向けの判断。P0は公開判定を止める条件、P1は性能・運用の次優先課題とする。上流テストの確認範囲は各節に記載した。RSpec・実環境の負荷試験・本番移行は実行していない。自製品のテスト条件はすべて提案である。

| ID | 着眼点 | 公開前に判定する結果 | 優先 |
|:---|:---|:---|:---:|
| PE-0091 | サイドバーと閲覧者別キャッシュ | 非公開化後の新規応答に旧データがない | P0 |
| PE-0092 | 埋め込みコメントの同時照会 | 公開可能な状態だけを短時間共有し、DB照会の集中を抑える | P1 |
| PE-0093 | 匿名化と削除 | 連携先メールと監査履歴を追跡し、残す情報を説明できる | P0 |
| PE-0094 | CSVの生成と削除 | 降格後に生成せず、期限経過後に成果物を回収できる | P0 |
| PE-0095 | 連絡先グループの形式変更 | 新旧混在時も通知先を誤らない | P0 |
| PE-0096 | 旧ワーカーと復元用トリガー | 現用列の撤去後も退避表の依存関係が保たれる | P0 |
| PE-0097 | 二要素認証の制限順序 | 誤パスワードで本人の二要素認証枠が減らない | P0 |
| PE-0098 | 検索フィルタの正規表現 | 従来の有効な検索条件を保ち、無効値の処理を制限する | P0 |
| PE-0099 | ChatのMCPツール | 通常APIと同じ利用資格を3操作で要求する | P0 |
| PE-0100 | AI再試行時の可視性 | 現在の実行者に見えない情報を送信しない | P0 |

### PE-0091　非公開化と同時に匿名向けのキャッシュを失効させる

**領域タグ** Caching・Redis・Guardian ｜ **重要度** 高 ｜ **公開前必須度** P0

**出典**　[67c4c3c5315ae520157517e105459b0e191b0954](https://github.com/discourse/discourse/commit/67c4c3c5315ae520157517e105459b0e191b0954) ・ [PR #43954](https://github.com/discourse/discourse/pull/43954)。変更は [`app/services/sidebar_section_updater.rb`](https://github.com/discourse/discourse/blob/67c4c3c5315ae520157517e105459b0e191b0954/app/services/sidebar_section_updater.rb)、[`app/controllers/sidebar_sections_controller.rb`](https://github.com/discourse/discourse/blob/67c4c3c5315ae520157517e105459b0e191b0954/app/controllers/sidebar_sections_controller.rb)。比較する閲覧者別キーの変更は [71d7e3e547efd1315bef019b90092c6612477492](https://github.com/discourse/discourse/commit/71d7e3e547efd1315bef019b90092c6612477492) （PR番号は未確認）、[`plugins/discourse-data-explorer/lib/discourse_data_explorer/query_result_cache.rb`](https://github.com/discourse/discourse/blob/71d7e3e547efd1315bef019b90092c6612477492/plugins/discourse-data-explorer/lib/discourse_data_explorer/query_result_cache.rb)。関連GHSAは派生物の残存 [GHSA-hjmg-2mww-vfvx](https://github.com/discourse/discourse/security/advisories/GHSA-hjmg-2mww-vfvx) とテナント間の混在 [GHSA-rm67-289w-c7wv](https://github.com/discourse/discourse/security/advisories/GHSA-rm67-289w-c7wv)。

**何が問題だったか｜上流**　管理者が公開セクションを非公開化・削除したり、Communityのリンクをリセットしたりしても、匿名向けのサイト情報に以前のタイトル・リンクが最長30分残った。変更後の公開フラグだけでは「公開から外れた」遷移を拾えない。一方、Data Explorerでは同じクエリ・引数でも、付随する私信のタイトルや抜粋は実行者の権限で変わった。

**確認した実コード｜上流**　[`app/services/sidebar_section_updater.rb L15-30`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/services/sidebar_section_updater.rb#L15-L30) でロック中に変更前の状態を記録し、公開状態に関係する更新を通知する。[`app/models/site.rb L272-315`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/models/site.rb#L272-L315) で匿名向けRedis値を世代・コード版と照合する。

```ruby
was_public = @sidebar_section.public?
publish_public_update if was_public || @sidebar_section.public?
```

```ruby
seq = MessageBus.last_id("/site_json")
if cached_json && seq == cached_seq.to_i && Discourse.git_version == cached_version
  return cached_json
end
```

`Site.clear_anon_cache!` がMessageBusの世代を進める。削除とリセットでもこの処理を呼ぶ（[`app/controllers/sidebar_sections_controller.rb L83-95`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/controllers/sidebar_sections_controller.rb#L83-L95)、[`app/controllers/sidebar_sections_controller.rb L153-164`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/controllers/sidebar_sections_controller.rb#L153-L164)）。本文のTTLは1,800秒で、ローカライズ時は言語ごとにキーを分ける。[`plugins/discourse-data-explorer/lib/discourse_data_explorer/query_result_cache.rb L5-18`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-data-explorer/lib/discourse_data_explorer/query_result_cache.rb#L5-L18) と [`plugins/discourse-data-explorer/lib/discourse_data_explorer/query_result_cache/key.rb L12-31`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-data-explorer/lib/discourse_data_explorer/query_result_cache/key.rb#L12-L31) ではクエリID・可視範囲・引数のダイジェストを組み合わせる。制限カテゴリを管理者から隠す設定がオフの管理者だけが共通の `admin`、それ以外はユーザーIDとなる。

**設計判断とトレードオフ**　世代の更新は同じ閲覧者の時間差を、キーの分離は同時点の閲覧者差を扱う。後者では管理者の事前計算を再利用できる一方、キー数が増える。[`plugins/discourse-data-explorer/lib/discourse_data_explorer/query_result_cache.rb L33-60`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-data-explorer/lib/discourse_data_explorer/query_result_cache.rb#L33-L60) では、クエリごとに50件を目安に古いものを除く。権限変更時の全経路での失効、更新から通知までの障害時の回復、並行書込下での厳密な上限は未確認。

**検証テスト方法**

- **上流テストあり**　[`spec/requests/sidebar_sections_controller_spec.rb L1149-1214`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/requests/sidebar_sections_controller_spec.rb#L1149-L1214) は匿名応答を先に取得し、非公開化・削除・リセット後の消失を検査。[`plugins/discourse-data-explorer/spec/requests/query_controller_spec.rb L1150-1157`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-data-explorer/spec/requests/query_controller_spec.rb#L1150-L1157) は他人の保存結果を返さないことを、[`plugins/discourse-data-explorer/spec/lib/query_result_cache_spec.rb L66-75`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-data-explorer/spec/lib/query_result_cache_spec.rb#L66-L75) は古い項目の追い出しを検査。
- **自製品向け**　2プロセス・2言語の匿名キャッシュを温め、片方で変更後、他方の最初のリクエストから旧ラベルとURLが0件であること。世代を進める直前に開始した古い再計算を遅れて完了させても旧値が復活しないこと。管理者→会員と逆順でも同一クエリを実行し、権限縮小後に同一IDで再読した結果も未キャッシュ時と一致させる。

**普遍原則**　共有できる相手と再利用できる期間を別々に定義する。削除や非公開化もキャッシュを更新するイベントに含める。

### PE-0092　埋め込みコメントの一斉ポーリングを分散する

**領域タグ** Caching・スタンピード・負荷制御 ｜ **重要度** 中 ｜ **公開前必須度** P1（非公開情報の遮断はP0）

**出典**　[778f26ba626e7884bff91924f91bae55ce359ca9](https://github.com/discourse/discourse/commit/778f26ba626e7884bff91924f91bae55ce359ca9) ・ [PR #44101](https://github.com/discourse/discourse/pull/44101)。変更は [`app/controllers/embed_controller.rb`](https://github.com/discourse/discourse/blob/778f26ba626e7884bff91924f91bae55ce359ca9/app/controllers/embed_controller.rb)、[`frontend/discourse/scripts/js/embed-application.js`](https://github.com/discourse/discourse/blob/778f26ba626e7884bff91924f91bae55ce359ca9/frontend/discourse/scripts/js/embed-application.js)。関連GHSAは匿名応答の混同 [GHSA-58vv-9j8h-hw2v](https://github.com/discourse/discourse/security/advisories/GHSA-58vv-9j8h-hw2v) と [GHSA-2352-252q-qc82](https://github.com/discourse/discourse/security/advisories/GHSA-2352-252q-qc82)。両Advisoryは別の修正を扱う。

**何が問題だったか｜上流**　埋め込みの待機画面が30秒固定で更新され、読み込み中と表示可能なコメントがともに1分間、匿名向けにキャッシュされていた。取り込みが終わっても待機画面が続く。確認頻度を一律に上げれば、同じ記事へ同時に来た読者の照会が重なる。

**確認した実コード｜上流**　[`app/controllers/embed_controller.rb L124-152`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/controllers/embed_controller.rb#L124-L152) は待機画面に `no-cache` を設定し、許可済みホストの状態照会でトピックの可視性を確認。[`frontend/discourse/scripts/js/embed-application.js L28-58`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/frontend/discourse/scripts/js/embed-application.js#L28-L58) は待ち時間の上限を1,500msから10,000msまで倍増させ、区間内でランダム化する。

```ruby
topic_id = nil if topic.nil? || !guardian.can_see?(topic)
discourse_expires_in 2.seconds
render json: { topic_id: topic_id }
```

```javascript
const wait = Math.random() * retryDelay;
retryDelay = Math.min(retryDelay * 2, POLL_MAX_DELAY);
setTimeout(poll, wait);
```

**設計判断とトレードオフ**　本文と状態を分け、取り込み前も不可視でもIDを返さない。[`lib/middleware/anonymous_cache.rb L163-182`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/middleware/anonymous_cache.rb#L163-L182) では埋め込み元の参照情報もキーに含める。[`lib/middleware/anonymous_cache.rb L334-370`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/middleware/anonymous_cache.rb#L334-L370) と [`lib/middleware/anonymous_cache.rb L432-436`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/middleware/anonymous_cache.rb#L432-L436) で、保存しきい値を満たした応答をRedisに保存する。共有によるDB負荷軽減と引き換えに、取り込み完了の認識には短い遅れが生じる。同時ミスを必ず1回の再計算に束ねる保証や実測削減率は未確認。

**検証テスト方法**

- **上流テストあり**　[`spec/requests/embed_controller_spec.rb L615-626`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/requests/embed_controller_spec.rb#L615-L626) は待機画面、[`spec/requests/embed_controller_spec.rb L913-965`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/requests/embed_controller_spec.rb#L913-L965) は未取込・取込済み・閲覧制限と保存を確認。「同時照会」の例が実際に検査するのは、しきい値1で1回取得した応答の `X-Discourse-Cached` が `store` になること。並列時のDB回数の証明には使えない。
- **自製品向け**　隔離したテスト環境で同じ記事を読む仮想クライアントに固定待機とランダム待機を適用する。状態遷移は同じ時刻に固定し、秒ごとの最大DB照会数、取込完了から表示までのp95、期限境界の同時計算数を比較。最大照会数が低下し、p95が製品の表示目標内、公開範囲の異なる読者へのID混入が0件なら合格。上限超過時は同じキーの再計算をまとめる方式を検討する。

**普遍原則**　短い状態照会と重い本文を分ける。再試行の時刻を散らし、キャッシュ期限を迎えた瞬間の負荷も測る。

### PE-0093　匿名化・削除前に連携先のメールと過去ログを特定する

**領域タグ** Privacy・UserAnonymizer・削除 ｜ **重要度** 高 ｜ **公開前必須度** P0

**出典**　[4aed472271cd9f6374c61231793586ded75f4220](https://github.com/discourse/discourse/commit/4aed472271cd9f6374c61231793586ded75f4220) ・ [PR #37638](https://github.com/discourse/discourse/pull/37638)。変更は [`app/services/user_anonymizer.rb`](https://github.com/discourse/discourse/blob/4aed472271cd9f6374c61231793586ded75f4220/app/services/user_anonymizer.rb)、[`app/services/user_destroyer.rb`](https://github.com/discourse/discourse/blob/4aed472271cd9f6374c61231793586ded75f4220/app/services/user_destroyer.rb)、[`app/jobs/regular/anonymize_user.rb`](https://github.com/discourse/discourse/blob/4aed472271cd9f6374c61231793586ded75f4220/app/jobs/regular/anonymize_user.rb)。同じジョブで履歴を処理する変更は [1fd17242d19faf6e21d2d008ce9295810537ef30](https://github.com/discourse/discourse/commit/1fd17242d19faf6e21d2d008ce9295810537ef30) ・ [PR #36936](https://github.com/discourse/discourse/pull/36936) と [7a15be0366f809f8c6f6c397b75c7c9eda548447](https://github.com/discourse/discourse/commit/7a15be0366f809f8c6f6c397b75c7c9eda548447) ・ [PR #37242](https://github.com/discourse/discourse/pull/37242)。関連GHSAはログに残る機微情報 [GHSA-hwjv-9gqj-m7h6](https://github.com/discourse/discourse/security/advisories/GHSA-hwjv-9gqj-m7h6)。匿名化そのものの対応GHSAは未確認。

**何が問題だったか｜上流**　削除時のブロック候補に外部認証のアドレスが含まれず、匿名化時も招待・受信メールなどに別名義が残った。さらに、匿名化時の履歴に旧名を書かない設定でも、過去のスタッフ操作のURLや変更前欄には旧ユーザー名が残った。

**確認した実コード｜上流**　[`app/services/user_anonymizer.rb L20-29`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/services/user_anonymizer.rb#L20-L29) は認証情報のロック内で、関連行が消える前にアドレスの和集合を作る。[`app/services/user_anonymizer.rb L87-104`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/services/user_anonymizer.rb#L87-L104) では旧名・旧アドレス・任意のIP置換値をジョブへ渡す。

```ruby
@prev_emails =
  UserEmail.where(user_id: @user.id).pluck(:email) |
    UserAssociatedAccount.where(user_id: @user.id).pluck(Arel.sql("info->>'email'")).compact
```

[`app/jobs/regular/anonymize_user.rb L19-35`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/jobs/regular/anonymize_user.rb#L19-L35) は対象の招待・メール関係を削除し、削除状態を含む投稿の `raw_email` を空にする。[`app/jobs/regular/anonymize_user.rb L73-90`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/jobs/regular/anonymize_user.rb#L73-L90) では対象ユーザーの履歴を絞り、4列を個別に判定する。

```ruby
anonymize_username if @prev_username && !SiteSetting.log_anonymizer_details?
```

```sql
context = CASE WHEN context LIKE :pattern THEN :reason ELSE context END,
```

**設計判断とトレードオフ**　最初の履歴対応は1列が一致すると4列とも置換し、後続変更で一致列だけを置換するようになった。該当列の値全体は失うが、無関係の値やNULLを保持する。[`app/services/user_destroyer.rb L61-103`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/services/user_destroyer.rb#L61-L103) は削除時に招待を整理し、`block_email` 指定時は再登録防止用にアドレスを残す。詳細ログを有効にした場合の旧名・メール記録は [`app/services/user_anonymizer.rb L116-129`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/services/user_anonymizer.rb#L116-L129) にあり、IP置換もオプション。キュー内の旧値、バックアップ、外部ログまでの削除は未確認。

**検証テスト方法**

- **上流テストあり**　[`spec/services/user_anonymizer_spec.rb L474-509`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/services/user_anonymizer_spec.rb#L474-L509) で一致列・非該当列、[`spec/services/user_anonymizer_spec.rb L590-666`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/services/user_anonymizer_spec.rb#L590-L666) で関連メール、[`spec/services/user_destroyer_spec.rb L91-123`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/services/user_destroyer_spec.rb#L91-L123) と [`spec/services/user_destroyer_spec.rb L543-558`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/services/user_destroyer_spec.rb#L543-L558) で重複・ブロック・招待の扱いを検査。
- **今回の限定検証**　基準版から4つのSQLの `CASE` 式を取り出し、メモリ内SQLiteで合成4行に対象ID条件を付けて2回適用。一致列だけが置換され、NULL、別ユーザー、無関係の値を保持。Railsのジョブ、LIKEの特殊文字、PostgreSQLでの照合規則は検証外。
- **自製品向け**　主アドレス・追加アドレス・外部認証のアドレスに重複と欠損を入れ、匿名化と退会を別々に実行。完了ジョブを再送し、招待・削除済み投稿の原文・履歴・再試行キューを照合する。処理中は完了と表示せず、残す項目に目的・閲覧者・期限が定義され、その他の旧識別子が0件なら合格。

**普遍原則**　関連付けを失う前に識別子を集める。非同期の処理完了、意図して残す情報、消去対象を区別して記録する。

### PE-0094　CSVを作る時点で再認可し、期限を過ぎた成果物を回収する

**領域タグ** Privacy・Export・Guardian ｜ **重要度** 高 ｜ **公開前必須度** P0

**出典**　[b55494454d2688d2e5c61ab3a165a104e273d830](https://github.com/discourse/discourse/commit/b55494454d2688d2e5c61ab3a165a104e273d830) ・ [PR #41464](https://github.com/discourse/discourse/pull/41464)、[`app/jobs/regular/export_csv_file.rb`](https://github.com/discourse/discourse/blob/b55494454d2688d2e5c61ab3a165a104e273d830/app/jobs/regular/export_csv_file.rb)。別の出力対象制御は [33aec61281b74d06550590fab4d37a5f33f1b6e0](https://github.com/discourse/discourse/commit/33aec61281b74d06550590fab4d37a5f33f1b6e0) （PR番号未確認）、[`lib/guardian.rb`](https://github.com/discourse/discourse/blob/33aec61281b74d06550590fab4d37a5f33f1b6e0/lib/guardian.rb)。[GHSA-5cp2-jq8m-33mf](https://github.com/discourse/discourse/security/advisories/GHSA-5cp2-jq8m-33mf) はモデレーターのチャットDM出力許可を扱い、同日・同主題の後者と内容が整合する。ジョブ再認可との直接対応を示す記載はない。

**何が問題だったか｜上流**　受付時に許可されていても、処理待ちの間に管理者が降格し得る。さらに、出力できる種類の定義が広いと、正しい時点で判定しても権限外のデータを含むファイルが生成される。一度できたファイルは元の権限が変わっても別に残る。

**確認した実コード｜上流**　[`lib/guardian.rb L563-581`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/guardian.rb#L563-L581) で出力種別・役割・レポート条件を判定。[`app/jobs/regular/export_csv_file.rb L61-99`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/jobs/regular/export_csv_file.rb#L61-L99) の処理順は次のとおり。

```ruby
@current_user = User.find_by(id: args[:user_id])
Guardian.new(@current_user).ensure_can_export_entity!(@entity, nil, @extra)
user_export = UserExport.create(file_name: filename, user_id: @current_user.id)
zip_filename = write_to_csv_and_zip(filename, entity)
```

別途、[`app/models/user_export.rb L3-30`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/models/user_export.rb#L3-L30) の `DESTROY_CREATED_BEFORE = 2.days` と `created_at <` が回収対象を決める。投稿を消してからエクスポート行を破棄し、アップロード・トピックにも関連削除を設定。[`app/jobs/scheduled/clean_up_exports.rb L3-10`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/jobs/scheduled/clean_up_exports.rb#L3-L10) は日次で回収を呼ぶ。

**設計判断とトレードオフ**　処理時点の確認は待ち時間中の権限剥奪に効く。許可された拡張用の出力経路にも同等の認可が要る。2日は回収対象に入る条件で、48時間後ちょうどの物理消去を保証しない。回収中の例外は警告に記録される。生成後の降格時のリンク失効、複製先・オブジェクトストレージの実削除時刻は未確認。

**検証テスト方法**

- **上流テストあり**　[`spec/jobs/export_csv_file_spec.rb L40-86`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/jobs/export_csv_file_spec.rb#L40-L86) は管理者成功と、降格後・一般会員・モデレーターの拒否および成果物行の不在を確認。[`plugins/chat/spec/requests/admin/export_controller_spec.rb L32-43`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/chat/spec/requests/admin/export_controller_spec.rb#L32-L43) は汎用CSV経由でもジョブ0件を確認。[`spec/models/user_export_spec.rb L6-42`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/models/user_export_spec.rb#L6-L42) は3日前のデータと関連物を除き、1日前のものを残す。
- **自製品向け**　受付後・生成後・配布直前の3時点で権限を剥奪する。生成前の拒否では成果物・通知0件、生成後の拒否では旧リンクから取得不可を要求。時刻を進め、回収失敗後の再試行でDB、通知先、保存オブジェクトの残存数が方針どおりになるまでを検査する。

**普遍原則**　エクスポートは新しい個人情報の保管場所を作る。受付、生成、受渡し、回収の各時点で責任を持つ処理を決める。

### PE-0095　連絡先グループを名前とIDの両方で読めるようにしてから変換する

**領域タグ** Migration・旧版互換・Rollback ｜ **重要度** 高 ｜ **公開前必須度** P0

**出典**　[6c7ef4dfec9288dbe3c707079eb0e3b7e3c05128](https://github.com/discourse/discourse/commit/6c7ef4dfec9288dbe3c707079eb0e3b7e3c05128) ・ [PR #42771](https://github.com/discourse/discourse/pull/42771)。変更は [`app/models/group.rb`](https://github.com/discourse/discourse/blob/6c7ef4dfec9288dbe3c707079eb0e3b7e3c05128/app/models/group.rb)、[`lib/site_settings/type_supervisor.rb`](https://github.com/discourse/discourse/blob/6c7ef4dfec9288dbe3c707079eb0e3b7e3c05128/lib/site_settings/type_supervisor.rb)、[`lib/discourse.rb`](https://github.com/discourse/discourse/blob/6c7ef4dfec9288dbe3c707079eb0e3b7e3c05128/lib/discourse.rb)、[`lib/system_message.rb`](https://github.com/discourse/discourse/blob/6c7ef4dfec9288dbe3c707079eb0e3b7e3c05128/lib/system_message.rb)、[`db/post_migrate/20260820092502_convert_site_contact_group_name_to_id.rb`](https://github.com/discourse/discourse/blob/6c7ef4dfec9288dbe3c707079eb0e3b7e3c05128/db/post_migrate/20260820092502_convert_site_contact_group_name_to_id.rb)。対応GHSAは未確認。

**何が問題だったか｜上流**　管理画面によって同じ `site_contact_group_name` にグループ名またはIDが保存された。設定画面で選択が正しく見えても、旧 `SystemMessage` は名前でしか引けず、自動私信の宛先から連絡先グループが外れた。旧コード稼働中に全行をIDへ変換すると、この不整合を広げる。

**確認した実コード｜上流**　[`app/models/group.rb L815-821`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/models/group.rb#L815-L821) は空値を除き、数字だけならID、それ以外なら名前で解決する。[`lib/site_settings/type_supervisor.rb L365-368`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/site_settings/type_supervisor.rb#L365-L368) は解決できたグループをID文字列に変換。[`lib/discourse.rb L1014-1016`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/discourse.rb#L1014-L1016) と [`lib/system_message.rb L63-77`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/system_message.rb#L63-L77) が名前で設定された環境変数にも対応する。

```ruby
return find_by(id: value) if value.match?(/\A\d+\z/)
find_by("lower(name) = ?", value.downcase)
```

既存の設定行のうち一致するものは [`db/post_migrate/20260820092502_convert_site_contact_group_name_to_id.rb L4-17`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/db/post_migrate/20260820092502_convert_site_contact_group_name_to_id.rb#L4-L17) で次の条件に限り更新する。

```sql
UPDATE site_settings
SET value = groups.id::text, updated_at = NOW()
FROM groups
WHERE site_settings.name = 'site_contact_group_name'
  AND lower(site_settings.value) = lower(groups.name)
  AND site_settings.value NOT IN (SELECT id::text FROM groups)
```

**設計判断とトレードオフ**　名前変更の影響を減らし、既存の設定キーと外部からの名前入力を保つ。既存IDを誤変換しない反面、名前に一致しない旧値は残る。`down` は `ActiveRecord::IrreversibleMigration`。データ変換を後ろに送っても、新版がIDを書いた時点で旧版が読めない可能性がある。実際の混在中の設定変更抑止や変換後の旧版復帰は未確認。

**検証テスト方法**

- **上流テストあり**　[`spec/lib/discourse_spec.rb L302-329`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/lib/discourse_spec.rb#L302-L329) はID、削除済み、名前、数字で始まる名前など、[`spec/lib/system_message_spec.rb L109-115`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/lib/system_message_spec.rb#L109-L115) は私信の参加グループを検査。[`spec/migrations/convert_site_contact_group_name_to_id_spec.rb`](https://github.com/discourse/discourse/blob/6c7ef4dfec9288dbe3c707079eb0e3b7e3c05128/spec/migrations/convert_site_contact_group_name_to_id_spec.rb) は当該コミットで追加され、後続の [9b70db7630eb0540ce155ddb321293de5af805d4](https://github.com/discourse/discourse/commit/9b70db7630eb0540ce155ddb321293de5af805d4) ・ [PR #47587](https://github.com/discourse/discourse/pull/47587) で削除された。過去の専用specは追加・削除履歴を確認し、本文と実行結果は未確認。
- **今回の限定検証**　メモリ内SQLite用にキャストと時計関数を置き換え、大小文字の異なる名前、数値の名前にも一致する既存ID、未知名、数字始まり、空文字、別設定の合成6行に適用。初回更新1行、再実行0行。数値の衝突は優先順位を調べるための仮想データ。実際の名前制約・PostgreSQLのロックは検証外。
- **自製品向け**　名前とIDを読める版を全Web・ワーカーに先行配布する。旧版が残る間は設定更新を保留するか旧形式で書き、既存のID行も事前に列挙する。旧読取処理が0になってから一括変換し、宛先集合の差分と未解決件数が0であること。変換後の切戻し先は両形式を読める版に限定し、それ以前に戻す場合は保存しておいた変換前の値を復元してから再照合する。

**普遍原則**　新形式を読める版を先に配り、新形式を書く時刻を制御する。旧コードが読めなくなる最初の書込を切戻し計画に含める。

### PE-0096　現用の列を撤去しても、復元用テーブルが呼ぶ関数は残す

**領域タグ** Migration・PostgreSQL・Rollback ｜ **重要度** 高 ｜ **公開前必須度** P0

**出典**　[460e972fe000d9480f8591b4ba23d62e42862b94](https://github.com/discourse/discourse/commit/460e972fe000d9480f8591b4ba23d62e42862b94) ・ [PR #46922](https://github.com/discourse/discourse/pull/46922)。変更は [`db/migrate/20261126120000_recreate_skip_piggyback_browser_pageview_events_function.rb`](https://github.com/discourse/discourse/blob/460e972fe000d9480f8591b4ba23d62e42862b94/db/migrate/20261126120000_recreate_skip_piggyback_browser_pageview_events_function.rb)、[`db/post_migrate/20261123051323_drop_browser_pageview_event_source.rb`](https://github.com/discourse/discourse/blob/460e972fe000d9480f8591b4ba23d62e42862b94/db/post_migrate/20261123051323_drop_browser_pageview_event_source.rb)、[`db/structure.sql`](https://github.com/discourse/discourse/blob/460e972fe000d9480f8591b4ba23d62e42862b94/db/structure.sql)。対応GHSAは未確認。

**何が問題だったか｜上流**　バックアップの復元で旧テーブルを退避すると、退避表のトリガーが共有関数を参照し続ける。現用表から古い列を撤去するときに関数まで落とすと、退避表が存在するサイトで `PG::DependentObjectsStillExist` によりデプロイが失敗した。旧ワーカーが書く行を捨てるトリガーは、新版への切替中も必要だった。

**確認した実コード｜上流**　[`db/migrate/20261126120000_recreate_skip_piggyback_browser_pageview_events_function.rb L4-21`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/db/migrate/20261126120000_recreate_skip_piggyback_browser_pageview_events_function.rb#L4-L21) で関数を作成・再定義する。[`db/post_migrate/20261123051323_drop_browser_pageview_event_source.rb L4-20`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/db/post_migrate/20261123051323_drop_browser_pageview_event_source.rb#L4-L20) で現用表のトリガーと `source` 列を除き、関数と退避表を維持する。

```sql
CREATE OR REPLACE FUNCTION discourse_functions.skip_piggyback_browser_pageview_events()
```

```sql
DROP TRIGGER IF EXISTS skip_piggyback_browser_pageview_events ON browser_pageview_events;
```

```ruby
DROPPED_COLUMNS.each { |table, columns| Migration::ColumnDropper.execute_drop(table, columns) }
```

[`lib/migration/column_dropper.rb L30-39`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/migration/column_dropper.rb#L30-L39) は列を `DROP COLUMN IF EXISTS` で削除する。[`lib/discourse.rb L1276-1278`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/discourse.rb#L1276-L1278) と [`config/initializers/000-post_migration.rb L3-8`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/config/initializers/000-post_migration.rb#L3-L8) で `SKIP_POST_DEPLOYMENT_MIGRATIONS` が `1` または `true` のときは後段のパスを追加しない。2段階で実行するにはデプロイ側でこの切替を行う必要がある。ファイルの時刻順だけでは分離できない。

**設計判断とトレードオフ**　関数を残すことで、現用表と復元用の表の寿命を分ける。列の撤去後に旧ワーカーを戻せる保証はなく、どちらの `down` も不可逆。関数の最終撤去時期、実DBのロック待ち、無停止の達成、復元所要時間は未確認。

**検証テスト方法**

- **上流専用テストは確認できず**　当該変更は上記3ファイルで専用specを含まない。基準版の [`spec/lib/migration/column_dropper_spec.rb L15-29`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/lib/migration/column_dropper_spec.rb#L15-L29) は共通処理による列削除を検査する。復元スキーマの依存関係を含む同一シナリオの実行証拠は未確認。
- **自製品向け**　隔離したPostgreSQLで新規DB・退避表あり・旧処理を適用済みの3状態を用意。前段後に新旧ワーカーを共存させ、旧イベントが二重計上されないことを確認。旧プロセスと旧形式の待ちジョブが0になった時点で後段を実施する。現用列の消失、退避表のトリガーの動作、共通関数の存続、復元後の書込成功を検査する。許容ロック時間を超えた場合は後段を中止し、列撤去後は互換版への切戻しまたはデータ復元を実演する。

**普遍原則**　破壊的変更の前に、旧プロセス、滞留ジョブ、復元用スキーマからの依存を調べる。アプリの切戻しとデータの復元は別々に試験する。

### PE-0097　二要素認証のアカウント別制限をパスワード確認後に適用する

**領域タグ** Rate Limiting・認証・DoS ｜ **重要度** 高 ｜ **公開前必須度** P0

**出典**　[fd7b62cb87cf3a22110b9938cce962242a06b31f](https://github.com/discourse/discourse/commit/fd7b62cb87cf3a22110b9938cce962242a06b31f) ・ [PR #45796](https://github.com/discourse/discourse/pull/45796)、[`app/controllers/application_controller.rb`](https://github.com/discourse/discourse/blob/fd7b62cb87cf3a22110b9938cce962242a06b31f/app/controllers/application_controller.rb)、[`app/controllers/session_controller.rb`](https://github.com/discourse/discourse/blob/fd7b62cb87cf3a22110b9938cce962242a06b31f/app/controllers/session_controller.rb)。関連GHSAは、別の認証経路で二要素確認の適用がずれた [GHSA-65j5-56p7-h6v8](https://github.com/discourse/discourse/security/advisories/GHSA-65j5-56p7-h6v8) と、頻度制限に関する [GHSA-m5w9-8gp8-2hrf](https://github.com/discourse/discourse/security/advisories/GHSA-m5w9-8gp8-2hrf)。

**何が問題だったか｜上流**　パスワードが正しいと分かる前に、アカウントにひもづく二要素認証の枠を消費していた。コミットは、本人のログイン機会を奪い得ること、応答の違いがアカウントの存在を推測する手掛かりになることを問題としている。

**確認した実コード｜上流**　[`app/controllers/session_controller.rb L395-443`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/controllers/session_controller.rb#L395-L443) の `create` における順序。誤パスワード・ユーザー不在・承認待ちなどで戻る処理がアカウント別制限の前にある。

```ruby
rate_limit_second_factor_by_ip!
if !user.confirm_password?(password)
  invalid_credentials
  return
end
```

```ruby
rate_limit_second_factor_by_account!(user)
second_factor_auth_result = authenticate_second_factor(user)
```

[`app/controllers/application_controller.rb L693-701`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/app/controllers/application_controller.rb#L693-L701) は二要素トークンのない場合に両処理を省略し、アカウント別処理ではユーザーの存在も要求する。ここでいう枠は二要素認証用であり、パスワード試行全体の制限値とは別に扱う。

**設計判断とトレードオフ**　本人確認前に送信元の負荷を抑え、確認後に本人の二要素認証枠を使う。共有IPの正規ユーザーへの影響や、全ログイン経路での応答時間差の解消は未確認。

**検証テスト方法**

- **上流テストあり**　[`spec/requests/session_controller_spec.rb L4715-4821`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/requests/session_controller_spec.rb#L4715-L4821) はIP別・ログイン別制限と、誤パスワードが本人の二要素認証枠に加算されないことを検査し、正しい認証後のセッションも確認する。
- **自製品向け**　偽時計とテスト専用のカウンターを使い、誤パスワード・存在しないユーザー・正しいパスワードと不正な第二要素・正常ログインを表にする。最初の2条件では本人枠の増分0と同じ公開エラー、3条件目では本人枠の消費、期間経過後は正常ログインを期待する。監視には制限の種別と件数だけを残す。

**普遍原則**　どの主体の利用枠を、何を証明した後に消費してよいかを、認証フローの各段階で定義する。

### PE-0098　タグ・カテゴリ検索の正規表現で反復の区切りを明示する

**領域タグ** ReDoS・計算資源・検索 ｜ **重要度** 高 ｜ **公開前必須度** P0

**出典**　[df9c83fe5c328e4a2ab95ec998975bc0eb32b1ec](https://github.com/discourse/discourse/commit/df9c83fe5c328e4a2ab95ec998975bc0eb32b1ec) ・ [PR #47602](https://github.com/discourse/discourse/pull/47602)、[`lib/topics_filter.rb`](https://github.com/discourse/discourse/blob/df9c83fe5c328e4a2ab95ec998975bc0eb32b1ec/lib/topics_filter.rb)、[`spec/requests/list_controller_spec.rb`](https://github.com/discourse/discourse/blob/df9c83fe5c328e4a2ab95ec998975bc0eb32b1ec/spec/requests/list_controller_spec.rb)。保存PRのマージSHAと照合。関連GHSAはURI解析 [GHSA-h96p-fjq6-7jmg](https://github.com/discourse/discourse/security/advisories/GHSA-h96p-fjq6-7jmg) とMarkdown画像寸法 [GHSA-gx6q-cmhc-xmrw](https://github.com/discourse/discourse/security/advisories/GHSA-gx6q-cmhc-xmrw)。いずれも別のパーサーでの正規表現の問題。

**何が問題だったか｜上流**　検索フィルタの正規表現で、連続する反復部分が同じ文字列を複数通りに分けられ、無効な入力を拒否するまでの処理量が二次的に増加した。PRは、2種類の検索条件で有効な文法と名前付きキャプチャを維持しつつ、区切りを必須にする意図を説明している。

**確認した実コード｜上流**　[`lib/topics_filter.rb L33-39`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/topics_filter.rb#L33-L39) の修正後の反復部分をカテゴリ、タグの順に抜粋。同じ区切り文字を参照してから、次の名前を読み取る。

```regexp
(?:\k<delimiter>[\p{L}\p{N}\-:]+)*
(?:\k<delimiter>[\p{N}\p{L}\-_.]+)*
```

[`lib/topics_filter.rb L541-558`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/topics_filter.rb#L541-L558) と [`lib/topics_filter.rb L763-778`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/lib/topics_filter.rb#L763-L778) は一致しない値を無効と記録する。通常の包含フィルタでは結果を空にし、除外フィルタとは挙動を区別している。

**設計判断とトレードオフ**　曖昧な分割を文法から減らし、既存の絞り込み機能を残す。タイムアウト付きの回帰例は特定の入力・実行環境での検査であり、すべての入力で線形時間になる証明ではない。上流PRの時間値は独立に再測定していない。実運用でのCPU予算や正規表現以外の処理コストは未確認。

**検証テスト方法**

- **上流テストあり**　[`spec/requests/list_controller_spec.rb L2434-2444`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/spec/requests/list_controller_spec.rb#L2434-L2444) は `Regexp.timeout = 0.1` の範囲で無効なタグ・カテゴリ条件を扱い、HTTP 200、空の一覧、`ensure` での設定復元を確認する。この秒数はテスト内の値である。
- **自製品向け**　自社パーサーの単体試験で、多言語の有効名、複数指定、末尾区切り、未定義の組み合わせを固定し、結果集合とキャプチャの互換性を比較する。隔離した実行環境で製品の許容長までの複数サイズについて拒否時CPU時間とメモリを測り、既定の処理予算超過とタイムアウトが0件であることを確認する。

**普遍原則**　受け入れる入力と拒否する入力の両方に計算量の予算を設ける。既存の有効な検索結果も回帰試験に残す。

### PE-0099　ChatのMCPツールでも利用資格と対象の閲覧・投稿権限を確認する

**領域タグ** Guardian・MCP・Chat ｜ **重要度** 高 ｜ **公開前必須度** P0

**出典**　[12c8cb984fc0e37de65c4948ca1711e040d98e7d](https://github.com/discourse/discourse/commit/12c8cb984fc0e37de65c4948ca1711e040d98e7d) ・ [PR #47686](https://github.com/discourse/discourse/pull/47686)、[`plugins/chat/lib/chat/mcp_tools.rb`](https://github.com/discourse/discourse/blob/12c8cb984fc0e37de65c4948ca1711e040d98e7d/plugins/chat/lib/chat/mcp_tools.rb)、[`plugins/chat/spec/lib/chat/mcp_tools_spec.rb`](https://github.com/discourse/discourse/blob/12c8cb984fc0e37de65c4948ca1711e040d98e7d/plugins/chat/spec/lib/chat/mcp_tools_spec.rb)。[保存PRのレビュー](../../data/candidates/wave3_discourse_prs.json) で #47686 の `reviews[0].comments[0]` とマージ後の実装を突合。関連GHSAはMCPの私信読取範囲 [GHSA-jf9f-j6c5-hx4v](https://github.com/discourse/discourse/security/advisories/GHSA-jf9f-j6c5-hx4v)、チャット配信先 [GHSA-gh4f-qr62-vx8q](https://github.com/discourse/discourse/security/advisories/GHSA-gh4f-qr62-vx8q)。

**何が問題だったか｜上流**　通常のチャットAPIで要求する `can_chat?` がMCPツールに揃っていなかった。チャンネル一覧と送信に加え、公開チャンネルをゲストが閲覧できる設定では、チャット利用対象外のログインユーザーに対するメッセージ一覧の判定もずれた。保存レビューは特に `ListMessages` にも同じ確認を入れるよう指摘した。

**確認した実コード｜上流**　[`plugins/chat/lib/chat/mcp_tools.rb L22-27`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/chat/lib/chat/mcp_tools.rb#L22-L27)、[`plugins/chat/lib/chat/mcp_tools.rb L74-89`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/chat/lib/chat/mcp_tools.rb#L74-L89)、[`plugins/chat/lib/chat/mcp_tools.rb L135-149`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/chat/lib/chat/mcp_tools.rb#L135-L149) の3か所で各サービスの呼出しに先立って利用資格を確認し、同じGuardianをサービスに渡す。以下は一覧の一例。

```ruby
if !request_context.guardian.can_chat?
  raise DiscourseMcp::ToolError, "Unable to list chat messages"
end
```

**設計判断とトレードオフ**　共通サービスのゲスト向け挙動を維持したまま、ツール固有の利用条件を適用できる。個別の入口に条件が分かれており、新しいツールにも同じ確認が必要になる。対象チャンネルの権限とMCPクライアントのスコープも別に検査する必要がある。全MCPツールの網羅性や実クライアントでの動作は未確認。

**検証テスト方法**

- **上流テストあり**　[`plugins/chat/spec/lib/chat/mcp_tools_spec.rb L49-108`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/chat/spec/lib/chat/mcp_tools_spec.rb#L49-L108) は非公開チャンネル、ゲスト閲覧可・会員利用不可の組み合わせ、利用資格のない会員によるチャンネル一覧・送信の拒否を確認。送信時は保存メッセージが空であることも検査する。
- **自製品向け**　ゲスト、対象外会員、対象グループ、グループ離脱直後の各主体で、通常APIとツールの3操作を比較する。公開・非公開、所属あり・なし、読取・書込スコープの各条件で、通常APIが許さない操作はツールでも不許可、許可した正常系は成功、拒否時の本文・副作用は0件とする。

**普遍原則**　機能を使う資格、対象データに対する権限、委任された操作範囲をそれぞれ確認する。入口を増やすたびに判定結果を比較する。

### PE-0100　AIの再試行で、元の投稿者と現在の閲覧者を区別する

**領域タグ** Guardian・AI・非同期ジョブ・Privacy ｜ **重要度** 高 ｜ **公開前必須度** P0

**出典**　[ba4821b9db2ea5ef84c562377d070a3c439550bb](https://github.com/discourse/discourse/commit/ba4821b9db2ea5ef84c562377d070a3c439550bb) ・ [PR #43589](https://github.com/discourse/discourse/pull/43589)、[`plugins/discourse-ai/app/controllers/discourse_ai/ai_bot/bot_controller.rb`](https://github.com/discourse/discourse/blob/ba4821b9db2ea5ef84c562377d070a3c439550bb/plugins/discourse-ai/app/controllers/discourse_ai/ai_bot/bot_controller.rb)、[`plugins/discourse-ai/app/jobs/regular/create_ai_reply.rb`](https://github.com/discourse/discourse/blob/ba4821b9db2ea5ef84c562377d070a3c439550bb/plugins/discourse-ai/app/jobs/regular/create_ai_reply.rb)、[`plugins/discourse-ai/lib/ai_bot/playground.rb`](https://github.com/discourse/discourse/blob/ba4821b9db2ea5ef84c562377d070a3c439550bb/plugins/discourse-ai/lib/ai_bot/playground.rb)、[`plugins/discourse-ai/lib/completions/prompt_messages_builder.rb`](https://github.com/discourse/discourse/blob/ba4821b9db2ea5ef84c562377d070a3c439550bb/plugins/discourse-ai/lib/completions/prompt_messages_builder.rb)。関連GHSA [GHSA-5r2q-fr9x-wfxv](https://github.com/discourse/discourse/security/advisories/GHSA-5r2q-fr9x-wfxv) は再試行時のツールによる私的情報の読取、[GHSA-7h76-fwxc-j586](https://github.com/discourse/discourse/security/advisories/GHSA-7h76-fwxc-j586) は解説機能の返信元参照を扱う。プロンプト組立てとツール実行の修正は区別する。

**何が問題だったか｜上流**　他人が始めた会話で回答を再生成するとき、元の投稿者と再試行者で閲覧できる内容が異なる場合がある。保存したカスタムプロンプトが参照する添付も、保存後に閲覧権が失われ得る。生成文を画面で隠しても、送信済みの原文や添付は回収できない。

**確認した実コード｜上流**　[`plugins/discourse-ai/app/controllers/discourse_ai/ai_bot/bot_controller.rb L99-118`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-ai/app/controllers/discourse_ai/ai_bot/bot_controller.rb#L99-L118) はエージェント選択に使う主体と、可視範囲を判定する主体を別の引数にする。

```ruby
authorization_user_id: authorization_user_id,
visibility_user_id: current_user.id,
```

[`plugins/discourse-ai/app/jobs/regular/create_ai_reply.rb L29-35`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-ai/app/jobs/regular/create_ai_reply.rb#L29-L35) では引数がある場合に再取得し、見つからなければ処理を終える。引数自体がない通常経路では `post.user` を使う。[`plugins/discourse-ai/lib/ai_bot/playground.rb L681-707`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-ai/lib/ai_bot/playground.rb#L681-L707) が `visibility_user.guardian` を履歴とプロンプト組立てに渡す。[`plugins/discourse-ai/lib/completions/prompt_messages_builder.rb L281-290`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-ai/lib/completions/prompt_messages_builder.rb#L281-L290) と [`plugins/discourse-ai/lib/completions/prompt_messages_builder.rb L679-696`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-ai/lib/completions/prompt_messages_builder.rb#L679-L696) では、投稿と添付をそれぞれ判定する。

```ruby
visible_query = guardian.filter_hidden_posts(context_query, category: post.topic.category)
guardian.can_see_upload?(upload)
```

**設計判断とトレードオフ**　エージェントの利用条件を保ちつつ、再試行者の現在の可視範囲に合わせる。利用できる文脈が減り回答は変わり得る。再認可に伴う照会コスト、外部サービスの保存期間、組立て後から送信直前までの権限変更の扱いは未確認。

**検証テスト方法**

- **上流テストあり**　[`plugins/discourse-ai/spec/requests/ai_bot/bot_controller_spec.rb L651-705`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-ai/spec/requests/ai_bot/bot_controller_spec.rb#L651-L705) は再試行者のIDと捕捉したプロンプトからの非公開添付の除外、[`plugins/discourse-ai/spec/requests/ai_bot/posts_controller_spec.rb L78-126`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-ai/spec/requests/ai_bot/posts_controller_spec.rb#L78-L126) は保存済みの添付参照を権限喪失後に送らないことを、準備したモデル応答で検査する。[`plugins/discourse-ai/spec/lib/completions/prompt_messages_builder_spec.rb L1111-1152`](https://github.com/discourse/discourse/blob/0ff6b3bb682d213489813c50d72b72f587d343aa/plugins/discourse-ai/spec/lib/completions/prompt_messages_builder_spec.rb#L1111-L1152) は非表示投稿の除外を扱う。
- **自製品向け**　合成の本文・添付に固有の検査値を付ける。依頼者と元投稿者を変え、待機中に閲覧権を外し、模擬送信先に届いた本文・添付ID・バイト列に禁止値がなく、許可した文脈が残ることを検査する。指定した再試行者が削除済みの場合は送信0回とし、ツール実行にも同じ境界を適用する。

**普遍原則**　保存した参照と現在のアクセス権を分ける。外部送信の直前に、再実行した人の権限で実際の送信内容を確かめる。

## 3. 公開判定に持ち帰る3点

1. **権限変更後の最初の応答を調べる。** 共有キー、古い派生データ、待機ジョブ、再送先の4か所で、元の対象を今も見られる人だけが内容を受け取っているか確認する。
2. **消す処理には終了条件を設ける。** 匿名化・CSV回収では残存の許容範囲を、DDLでは旧コード・復元用テーブルが必要とする依存関係を定義する。どちらも再実行後の状態を比較する。
3. **リクエスト数と1件の処理量を両方測る。** 送信元と本人のどちらに利用枠を割り当てるかを決め、期限切れ直後のDB集中や、無効入力を拒否するまでのCPU時間も試験する。

## 4. 検算・再現方法

- **集計**　Pythonで原本346行、ユニークなGHSA ID 346件、附表346行の一致を確認。欠落、余分なID、重複、日付・深刻度・公式URLの不一致は各0件。7分類×4深刻度、7分類×6公開年の各セルを再集計した。分類の妥当性は附表の根拠とリンク先で再検討できる。
- **証拠**　10個の見出しの連番、17個のGitコミットの実在（基準版と過去履歴を含む）、13件のPR番号、保存PRにあるもののマージSHA、変更ファイルの所属、基準版の行範囲と実コード抜粋19ブロックを照合。PRの全ページをオンラインで再取得してはいない。部分クローンの自動取得を無効にし、過去のファイルはコミットの変更一覧・treeで確認、実装の抜粋にはローカルにある基準版を用いた。
- **検証範囲**　PE-0093・0095のSQL部分試験に加え、PE-0094・0097・0099はソース上の判定順序をPythonでも照合。実際のAIプロバイダーへのプロンプト送信、実環境の操作、上流のテスト一式の実行は行っていない。
- **入力の識別**　以下は読取時の原本ファイルのSHA-256。GitのコミットIDとは別の値である。

- `wave3_discourse_advisories.json`　`9e0c34c270c2a24ab8d3b53901bcc23dab7e27c8e7da81655920de0e7074c534`
- `wave3_discourse_prs.json`　`23e5098b6155a70c8a615cbd3abf94f130197dbe27bf84297aac142eda4d9962`
- `wave3_discourse_commits.json`　`c308153ddf70311bfde367d1919e67b857d186e088443e386e9b8db516baa373`

次のPythonは `oss-production-lab` 直下で、元の並び・ID・URL・公開日・深刻度と主分類の一意性を検査し、深刻度別・公開年別の表を再集計する。主分類は附表に保存された判断を使う。

```python
from collections import Counter
from pathlib import Path
import json, re

data = json.loads(Path("data/candidates/wave3_discourse_advisories.json").read_text())
doc = Path("knowledge/records/discourse_security_cache_10.md").read_text()
lines = [s for s in doc.splitlines() if re.match(r"^\| \d+ \| \d{4}-\d{2}-\d{2} \|", s)]
assert len(data) == len(lines) == len({d["ghsa_id"] for d in data}) == 346
sev, year = Counter(), Counter()
for i, (d, line) in enumerate(zip(data, lines), 1):
    n, date, link, level, k, reason = [v.strip() for v in line.strip("|").split("|")]
    assert int(n) == i and date == d["published_at"][:10] and level == d["severity"]
    assert link == "[{}]({})".format(d["ghsa_id"], d["html_url"])
    assert len(k) == 1 and k in "AXPDOBU" and reason
    sev[k, level] += 1
    year[k, date[:4]] += 1
levels = ["critical", "high", "medium", "low"]
years = sorted({y for k, y in year})
for k in "AXPDOBU":
    print(k, [sev[k, s] for s in levels], [year[k, y] for y in years])
assert sum(sev.values()) == sum(year.values()) == len(data)
```

## 附表　346件の主分類と根拠

A＝認可／Guardian不備、X＝XSS／HTMLサニタイズ、P＝情報露出／Privacy、D＝DoS／Rate Limit、O＝その他、B＝認証／SSO、U＝SSRF／外部URL。各リンクは指定JSONの公式Advisoryを指す。要旨は分類の根拠に絞った。

| JSON順 | 公開日 UTC | Advisory | severity | 主分類 | 判定根拠の要旨 |
|---:|:---|:---|:---|:---:|:---|
| 1 | 2026-11-24 | [GHSA-jv6w-2gm8-vfpw](https://github.com/discourse/discourse/security/advisories/GHSA-jv6w-2gm8-vfpw) | high | A | 登録時の選択肢検証漏れで自動グループ付与 |
| 2 | 2026-11-24 | [GHSA-3r67-rvgq-ggwq](https://github.com/discourse/discourse/security/advisories/GHSA-3r67-rvgq-ggwq) | medium | B | 招待先メールの検証と変更後の権利が分離 |
| 3 | 2026-11-19 | [GHSA-q3x3-2cm7-fq79](https://github.com/discourse/discourse/security/advisories/GHSA-q3x3-2cm7-fq79) | medium | A | 引用した会員の文にシステム送信者の権限を適用 |
| 4 | 2026-11-24 | [GHSA-hqv9-j9vc-6p7h](https://github.com/discourse/discourse/security/advisories/GHSA-hqv9-j9vc-6p7h) | medium | A | 私有添付の取得・再掲時に元投稿の認可を通らない |
| 5 | 2026-11-19 | [GHSA-5gx7-f5fg-4jgw](https://github.com/discourse/discourse/security/advisories/GHSA-5gx7-f5fg-4jgw) | medium | B | 読取用キーをSSOのログイン証明に利用可能 |
| 6 | 2026-11-10 | [GHSA-c4ch-cx6c-7rf7](https://github.com/discourse/discourse/security/advisories/GHSA-c4ch-cx6c-7rf7) | medium | P | 一括カードに非アクティブ会員の詳細を出力 |
| 7 | 2026-11-10 | [GHSA-7rq2-rc3x-28g2](https://github.com/discourse/discourse/security/advisories/GHSA-7rq2-rc3x-28g2) | low | P | 一括編集の結果に不可視タグ名が混入 |
| 8 | 2026-11-10 | [GHSA-rj3x-4hxh-9859](https://github.com/discourse/discourse/security/advisories/GHSA-rj3x-4hxh-9859) | high | A | 受信箱の返信先と所属グループの照合不足 |
| 9 | 2026-11-19 | [GHSA-76mf-9xwc-vg66](https://github.com/discourse/discourse/security/advisories/GHSA-76mf-9xwc-vg66) | medium | A | メール・削除一覧・遅延配信で現在の限定投稿権限を欠落 |
| 10 | 2026-11-10 | [GHSA-gx6q-cmhc-xmrw](https://github.com/discourse/discourse/security/advisories/GHSA-gx6q-cmhc-xmrw) | medium | D | Markdown画像寸法の正規表現で処理時間が増大 |
| 11 | 2026-11-10 | [GHSA-5549-q35w-w4m6](https://github.com/discourse/discourse/security/advisories/GHSA-5549-q35w-w4m6) | high | D | 全文検索で検索語数が無制限 |
| 12 | 2026-11-10 | [GHSA-6rw5-7wfj-29mw](https://github.com/discourse/discourse/security/advisories/GHSA-6rw5-7wfj-29mw) | medium | A | トピック公開時に編集権限を確認しない |
| 13 | 2026-11-10 | [GHSA-478q-976m-pm7g](https://github.com/discourse/discourse/security/advisories/GHSA-478q-976m-pm7g) | low | A | 自動化の実行範囲と参照投稿を照合しない |
| 14 | 2026-11-10 | [GHSA-v39w-j36j-fh6q](https://github.com/discourse/discourse/security/advisories/GHSA-v39w-j36j-fh6q) | medium | A | 自由記入欄の値から参加可能グループを決定 |
| 15 | 2026-11-10 | [GHSA-v79p-9c3f-2mcm](https://github.com/discourse/discourse/security/advisories/GHSA-v79p-9c3f-2mcm) | low | A | 削除一覧で限定投稿の許可グループを無視 |
| 16 | 2026-11-10 | [GHSA-fx7j-6fh9-xwvm](https://github.com/discourse/discourse/security/advisories/GHSA-fx7j-6fh9-xwvm) | medium | D | 鍵の入力型により高負荷な処理が発生 |
| 17 | 2026-11-10 | [GHSA-g8gp-vp9x-6jqq](https://github.com/discourse/discourse/security/advisories/GHSA-g8gp-vp9x-6jqq) | medium | X | 私信通知で参加者名をマークアップとして解釈 |
| 18 | 2026-11-10 | [GHSA-7c2f-pwg6-cx2p](https://github.com/discourse/discourse/security/advisories/GHSA-7c2f-pwg6-cx2p) | medium | X | 外部サイトのメタデータを未エスケープで埋め込み |
| 19 | 2026-11-10 | [GHSA-9wqc-38mw-8j56](https://github.com/discourse/discourse/security/advisories/GHSA-9wqc-38mw-8j56) | low | X | 無害化後の引用HTMLを禁止語置換が再加工 |
| 20 | 2026-11-10 | [GHSA-vq5x-84qg-f883](https://github.com/discourse/discourse/security/advisories/GHSA-vq5x-84qg-f883) | low | X | 双方向文字の強調時にHTMLを再解釈 |
| 21 | 2026-11-10 | [GHSA-rvpj-7hfp-hq58](https://github.com/discourse/discourse/security/advisories/GHSA-rvpj-7hfp-hq58) | low | X | メール変換時にリンクや画像の属性を文字列連結 |
| 22 | 2026-11-10 | [GHSA-r488-76jc-8jp8](https://github.com/discourse/discourse/security/advisories/GHSA-r488-76jc-8jp8) | high | O | 自動化の置換値をテンプレート命令として再評価 |
| 23 | 2026-11-10 | [GHSA-c82j-5rvx-w25m](https://github.com/discourse/discourse/security/advisories/GHSA-c82j-5rvx-w25m) | medium | O | S3移行でファイル名が読取範囲を逸脱 |
| 24 | 2026-11-10 | [GHSA-fv4x-gvp6-f3mc](https://github.com/discourse/discourse/security/advisories/GHSA-fv4x-gvp6-f3mc) | high | O | アップロード収集処理でシェル命令が混入 |
| 25 | 2026-11-10 | [GHSA-883v-262p-54gj](https://github.com/discourse/discourse/security/advisories/GHSA-883v-262p-54gj) | low | U | GIF判定の外部取得でSSRF対策が抜ける |
| 26 | 2026-11-10 | [GHSA-3c87-gfmc-gqrw](https://github.com/discourse/discourse/security/advisories/GHSA-3c87-gfmc-gqrw) | high | O | 復元時の外部ファイル参照が一時領域を逸脱 |
| 27 | 2026-11-10 | [GHSA-cwhh-qp8w-6g28](https://github.com/discourse/discourse/security/advisories/GHSA-cwhh-qp8w-6g28) | medium | A | 共有バケットで署名対象のサイト境界を未確認 |
| 28 | 2026-11-10 | [GHSA-rm67-289w-c7wv](https://github.com/discourse/discourse/security/advisories/GHSA-rm67-289w-c7wv) | medium | O | テナント間でディスクキャッシュを共有し内容が混在 |
| 29 | 2026-11-10 | [GHSA-6pgf-hgqx-xhjv](https://github.com/discourse/discourse/security/advisories/GHSA-6pgf-hgqx-xhjv) | medium | O | 絵文字エクスポートの出力先が作業領域を逸脱 |
| 30 | 2026-11-10 | [GHSA-95q8-2cxf-wrjg](https://github.com/discourse/discourse/security/advisories/GHSA-95q8-2cxf-wrjg) | high | O | 復元したアップロードのパスが保存領域を逸脱 |
| 31 | 2026-11-10 | [GHSA-4xhg-3v3f-8j7x](https://github.com/discourse/discourse/security/advisories/GHSA-4xhg-3v3f-8j7x) | high | O | 復元時にシンボリックリンクを通じて領域外に到達 |
| 32 | 2026-11-10 | [GHSA-53m3-969g-r49r](https://github.com/discourse/discourse/security/advisories/GHSA-53m3-969g-r49r) | medium | B | メールコード検証とアドレス変更の競合 |
| 33 | 2026-11-10 | [GHSA-44qp-4v5j-2rv8](https://github.com/discourse/discourse/security/advisories/GHSA-44qp-4v5j-2rv8) | high | A | 限定APIキーで外部IDの更新まで許可 |
| 34 | 2026-11-10 | [GHSA-h2q4-93mj-v5xr](https://github.com/discourse/discourse/security/advisories/GHSA-h2q4-93mj-v5xr) | medium | P | 非表示の投稿がRSS・メタ情報・ダイジェストに残る |
| 35 | 2026-11-10 | [GHSA-v2gf-jchx-3239](https://github.com/discourse/discourse/security/advisories/GHSA-v2gf-jchx-3239) | medium | A | アバター設定で添付の公開範囲を越える |
| 36 | 2026-10-23 | [GHSA-jf9f-j6c5-hx4v](https://github.com/discourse/discourse/security/advisories/GHSA-jf9f-j6c5-hx4v) | high | A | MCPの私信メタデータ取得に必要なスコープが不足 |
| 37 | 2026-11-10 | [GHSA-676m-g3x6-54fr](https://github.com/discourse/discourse/security/advisories/GHSA-676m-g3x6-54fr) | medium | A | カテゴリ閲覧者とチャットの購読可能者を混同 |
| 38 | 2026-10-23 | [GHSA-77g2-5f49-ggpj](https://github.com/discourse/discourse/security/advisories/GHSA-77g2-5f49-ggpj) | medium | A | 無料会員まで有償特典グループに追加 |
| 39 | 2026-10-23 | [GHSA-6hwh-vjv8-5x8p](https://github.com/discourse/discourse/security/advisories/GHSA-6hwh-vjv8-5x8p) | medium | A | 通報の審査資格と対象チャネルの閲覧権を混同 |
| 40 | 2026-09-22 | [GHSA-f9jx-vv33-4282](https://github.com/discourse/discourse/security/advisories/GHSA-f9jx-vv33-4282) | high | X | oEmbedで許可したフレーム以外のHTMLも取り込む |
| 41 | 2026-09-22 | [GHSA-298h-xgw6-4pv3](https://github.com/discourse/discourse/security/advisories/GHSA-298h-xgw6-4pv3) | high | P | カテゴリ非公開化後も添付に従来の公開状態が残る |
| 42 | 2026-05-18 | [GHSA-x6mr-wjq6-495j](https://github.com/discourse/discourse/security/advisories/GHSA-x6mr-wjq6-495j) | medium | P | AIの監査ログに限定投稿の翻訳情報が露出 |
| 43 | 2026-06-30 | [GHSA-3mvf-q9rg-w6m7](https://github.com/discourse/discourse/security/advisories/GHSA-3mvf-q9rg-w6m7) | medium | A | 一般アップロードから管理用保存先への書込を許可 |
| 44 | 2026-05-18 | [GHSA-h3mq-9r6w-h33j](https://github.com/discourse/discourse/security/advisories/GHSA-h3mq-9r6w-h33j) | medium | P | 反応経由の氏名出力で条件メソッド名が不一致 |
| 45 | 2026-06-30 | [GHSA-mwp7-572g-6qpx](https://github.com/discourse/discourse/security/advisories/GHSA-mwp7-572g-6qpx) | medium | P | カテゴリの応答に非公開タグ名を同梱 |
| 46 | 2026-05-18 | [GHSA-98ch-mgfj-wqpw](https://github.com/discourse/discourse/security/advisories/GHSA-98ch-mgfj-wqpw) | medium | A | 返信時に限定投稿の作成資格を確認しない |
| 47 | 2026-05-18 | [GHSA-j7wq-rf5c-8783](https://github.com/discourse/discourse/security/advisories/GHSA-j7wq-rf5c-8783) | high | A | 公開チャット配信先を利用資格で絞らない |
| 48 | 2026-05-18 | [GHSA-rw8j-p2gv-q33w](https://github.com/discourse/discourse/security/advisories/GHSA-rw8j-p2gv-q33w) | medium | A | チャット作成・復元等の操作権限に複数の不整合 |
| 49 | 2026-05-18 | [GHSA-94c5-j24g-r99f](https://github.com/discourse/discourse/security/advisories/GHSA-94c5-j24g-r99f) | medium | P | グループ履歴がSMTPの秘密情報を平文で返す |
| 50 | 2026-05-18 | [GHSA-7h76-fwxc-j586](https://github.com/discourse/discourse/security/advisories/GHSA-7h76-fwxc-j586) | medium | A | AIの解説で返信元の投稿を別途認可しない |
| 51 | 2026-06-30 | [GHSA-vmwq-jvxx-jwfx](https://github.com/discourse/discourse/security/advisories/GHSA-vmwq-jvxx-jwfx) | high | A | 登録時の主グループ指定と実際の所属が不一致 |
| 52 | 2026-06-30 | [GHSA-3876-w96v-8v38](https://github.com/discourse/discourse/security/advisories/GHSA-3876-w96v-8v38) | medium | A | 画像の複製時に元の添付に対する制限を継承しない |
| 53 | 2026-06-30 | [GHSA-22v7-6wgj-g9f7](https://github.com/discourse/discourse/security/advisories/GHSA-22v7-6wgj-g9f7) | medium | P | イベントの閲覧者に非公開の招待者情報を同梱 |
| 54 | 2026-05-18 | [GHSA-5j6v-4x6g-9pg5](https://github.com/discourse/discourse/security/advisories/GHSA-5j6v-4x6g-9pg5) | medium | O | バックアップのパス処理がサイト境界を逸脱 |
| 55 | 2026-07-28 | [GHSA-j5j7-w5g3-43q8](https://github.com/discourse/discourse/security/advisories/GHSA-j5j7-w5g3-43q8) | medium | P | 公開JSON-LDに非表示の冒頭文を掲載 |
| 56 | 2026-06-30 | [GHSA-q456-4f8q-42vx](https://github.com/discourse/discourse/security/advisories/GHSA-q456-4f8q-42vx) | medium | P | 見える版との差分に非表示版の内容が残る |
| 57 | 2026-06-30 | [GHSA-8f9m-v436-wr3x](https://github.com/discourse/discourse/security/advisories/GHSA-8f9m-v436-wr3x) | medium | B | Webhookの署名元と信頼する配信元の結び付け不足 |
| 58 | 2026-07-28 | [GHSA-vhm9-85gw-x335](https://github.com/discourse/discourse/security/advisories/GHSA-vhm9-85gw-x335) | high | O | 画像処理ライブラリで任意コード実行 |
| 59 | 2026-06-30 | [GHSA-7wq5-jgww-5rw3](https://github.com/discourse/discourse/security/advisories/GHSA-7wq5-jgww-5rw3) | high | O | PDF処理の一部設定で任意コード実行 |
| 60 | 2026-06-30 | [GHSA-jmcf-3367-78vv](https://github.com/discourse/discourse/security/advisories/GHSA-jmcf-3367-78vv) | medium | X | SVGのサニタイズが不十分 |
| 61 | 2026-07-28 | [GHSA-qx4v-rg4v-pm2g](https://github.com/discourse/discourse/security/advisories/GHSA-qx4v-rg4v-pm2g) | critical | X | 色設定の属性出力が未エスケープで共有キャッシュにも波及 |
| 62 | 2026-07-28 | [GHSA-fxw4-38v9-76v8](https://github.com/discourse/discourse/security/advisories/GHSA-fxw4-38v9-76v8) | medium | P | グループ活動の出力に共有下書きが混入 |
| 63 | 2026-06-30 | [GHSA-695w-7fv8-mxg3](https://github.com/discourse/discourse/security/advisories/GHSA-695w-7fv8-mxg3) | high | X | 注目リンクの表示時に無害化が不足 |
| 64 | 2026-06-30 | [GHSA-wg5x-7f23-m3r5](https://github.com/discourse/discourse/security/advisories/GHSA-wg5x-7f23-m3r5) | high | X | 2FA設定名を削除確認画面で安全に表示できない |
| 65 | 2026-07-28 | [GHSA-x6mf-p7cg-69rw](https://github.com/discourse/discourse/security/advisories/GHSA-x6mf-p7cg-69rw) | medium | X | 操作者の表示名を信頼済みHTMLに挿入 |
| 66 | 2026-07-28 | [GHSA-wmc6-pmxp-xw5w](https://github.com/discourse/discourse/security/advisories/GHSA-wmc6-pmxp-xw5w) | medium | P | 通報の審査画面に付随する私信の抜粋が混入 |
| 67 | 2026-07-28 | [GHSA-8g98-fvfc-9w48](https://github.com/discourse/discourse/security/advisories/GHSA-8g98-fvfc-9w48) | medium | A | 認可したチャネルにスレッド検索を限定しない |
| 68 | 2026-07-28 | [GHSA-8x29-vv56-wj6v](https://github.com/discourse/discourse/security/advisories/GHSA-8x29-vv56-wj6v) | medium | X | スタッフ操作履歴の値を未エスケープで表示 |
| 69 | 2026-07-28 | [GHSA-wg48-qxjc-f459](https://github.com/discourse/discourse/security/advisories/GHSA-wg48-qxjc-f459) | high | X | リッチエディタの引用見出しで名前をHTMLとして解釈 |
| 70 | 2026-07-28 | [GHSA-pq6q-p5g3-rj54](https://github.com/discourse/discourse/security/advisories/GHSA-pq6q-p5g3-rj54) | medium | X | 審査画面でのXSS、CSP設定に依存 |
| 71 | 2026-07-28 | [GHSA-rw96-2xg7-h54g](https://github.com/discourse/discourse/security/advisories/GHSA-rw96-2xg7-h54g) | low | X | ローカル日付プラグインでのXSS、CSP設定に依存 |
| 72 | 2026-07-28 | [GHSA-3x7x-24rq-h5j6](https://github.com/discourse/discourse/security/advisories/GHSA-3x7x-24rq-h5j6) | medium | U | Oneboxの拒否ドメイン比較で大文字小文字が不一致 |
| 73 | 2026-07-28 | [GHSA-4p6q-h74v-5j7p](https://github.com/discourse/discourse/security/advisories/GHSA-4p6q-h74v-5j7p) | medium | A | ナビ用タグの選別に閲覧者権限を反映しない |
| 74 | 2026-07-28 | [GHSA-4fx9-5m29-83p4](https://github.com/discourse/discourse/security/advisories/GHSA-4fx9-5m29-83p4) | medium | A | 重複リンクの照合前に対象の可視性を未確認 |
| 75 | 2026-07-28 | [GHSA-xrgc-52m8-82hm](https://github.com/discourse/discourse/security/advisories/GHSA-xrgc-52m8-82hm) | medium | A | テンプレートのタグ出力にGuardianの絞り込みがない |
| 76 | 2026-07-28 | [GHSA-gw88-2jw8-jf2h](https://github.com/discourse/discourse/security/advisories/GHSA-gw88-2jw8-jf2h) | medium | P | AIとの非公開会話が第三者に露出 |
| 77 | 2026-07-28 | [GHSA-3rx9-fqgh-wfpc](https://github.com/discourse/discourse/security/advisories/GHSA-3rx9-fqgh-wfpc) | medium | A | AI審査で私信の参加者以外にも操作を許可 |
| 78 | 2026-07-31 | [GHSA-wm63-83xp-59r5](https://github.com/discourse/discourse/security/advisories/GHSA-wm63-83xp-59r5) | high | O | Data Explorerのパラメータ展開でSQLが混入 |
| 79 | 2026-07-31 | [GHSA-qp9j-3v7r-wrvr](https://github.com/discourse/discourse/security/advisories/GHSA-qp9j-3v7r-wrvr) | medium | U | Oneboxの許可URL判定が不十分 |
| 80 | 2026-07-31 | [GHSA-3q6f-6gm9-m35v](https://github.com/discourse/discourse/security/advisories/GHSA-3q6f-6gm9-m35v) | medium | X | メール整形で属性値をマークアップとして再解釈 |
| 81 | 2026-08-25 | [GHSA-8hxh-573g-52gx](https://github.com/discourse/discourse/security/advisories/GHSA-8hxh-573g-52gx) | medium | O | アップロードのSQLパターン照合が意図せず拡張 |
| 82 | 2026-08-25 | [GHSA-54vw-chv3-wjpv](https://github.com/discourse/discourse/security/advisories/GHSA-54vw-chv3-wjpv) | medium | U | フレームURLの許可範囲とデコード後の解釈が不一致 |
| 83 | 2026-08-25 | [GHSA-6pwj-wgg8-4rjc](https://github.com/discourse/discourse/security/advisories/GHSA-6pwj-wgg8-4rjc) | high | U | フレームのパス区切りの解釈が不一致 |
| 84 | 2026-08-25 | [GHSA-pv3p-p3m9-v8v3](https://github.com/discourse/discourse/security/advisories/GHSA-pv3p-p3m9-v8v3) | medium | X | メンションリンク属性で値のエンコード不足 |
| 85 | 2026-08-25 | [GHSA-4q3q-hph3-3rvp](https://github.com/discourse/discourse/security/advisories/GHSA-4q3q-hph3-3rvp) | medium | U | ワイルドカードで許可したフレームのオリジン照合不備 |
| 86 | 2026-08-25 | [GHSA-34rh-wjfv-65gq](https://github.com/discourse/discourse/security/advisories/GHSA-34rh-wjfv-65gq) | medium | X | チャット抜粋でファイル名をHTMLとして表示 |
| 87 | 2026-08-25 | [GHSA-8m44-f6g9-7cg7](https://github.com/discourse/discourse/security/advisories/GHSA-8m44-f6g9-7cg7) | high | X | 動画プレースホルダーの属性の無害化不足 |
| 88 | 2026-08-25 | [GHSA-h7cg-2vww-m45c](https://github.com/discourse/discourse/security/advisories/GHSA-h7cg-2vww-m45c) | medium | X | 動画通知のタイトルをHTMLとして再解釈 |
| 89 | 2026-09-22 | [GHSA-gh4f-qr62-vx8q](https://github.com/discourse/discourse/security/advisories/GHSA-gh4f-qr62-vx8q) | high | A | 閲覧制限付きチャットの配信にチャット資格を反映しない |
| 90 | 2026-10-23 | [GHSA-jf8q-52mm-v752](https://github.com/discourse/discourse/security/advisories/GHSA-jf8q-52mm-v752) | medium | D | 正規表現処理によるサーバーの可用性低下 |
| 91 | 2026-10-23 | [GHSA-hg8p-49jv-jv42](https://github.com/discourse/discourse/security/advisories/GHSA-hg8p-49jv-jv42) | low | U | Onebox接続先のURL・ポート制約が不完全 |
| 92 | 2026-11-10 | [GHSA-6xwm-rw64-6mhg](https://github.com/discourse/discourse/security/advisories/GHSA-6xwm-rw64-6mhg) | high | B | 端末キーの発行対象と認証ユーザーの結び付け不足 |
| 93 | 2026-11-10 | [GHSA-rrpc-6h6v-cq9h](https://github.com/discourse/discourse/security/advisories/GHSA-rrpc-6h6v-cq9h) | medium | B | ログイン必須サイトのMarkdown入口で認証漏れ |
| 94 | 2026-11-10 | [GHSA-vrgg-p6pm-xx4w](https://github.com/discourse/discourse/security/advisories/GHSA-vrgg-p6pm-xx4w) | high | A | 引用差分の比較で元投稿のGuardian判定がない |
| 95 | 2026-11-10 | [GHSA-w69f-7gf7-8xwj](https://github.com/discourse/discourse/security/advisories/GHSA-w69f-7gf7-8xwj) | high | O | OAuth設定値からRubyメソッドを動的に呼び出す |
| 96 | 2026-11-10 | [GHSA-5r2q-fr9x-wfxv](https://github.com/discourse/discourse/security/advisories/GHSA-5r2q-fr9x-wfxv) | medium | A | AI再試行時に元投稿者の権限でツールが動く |
| 97 | 2026-11-10 | [GHSA-65j5-56p7-h6v8](https://github.com/discourse/discourse/security/advisories/GHSA-65j5-56p7-h6v8) | high | B | 有効化経路で設定済みの二要素認証が抜ける |
| 98 | 2026-11-10 | [GHSA-5hwp-4jcj-w85x](https://github.com/discourse/discourse/security/advisories/GHSA-5hwp-4jcj-w85x) | medium | P | 移動通知から非公開の移動先情報が漏れる |
| 99 | 2026-11-10 | [GHSA-7gh5-ch39-387w](https://github.com/discourse/discourse/security/advisories/GHSA-7gh5-ch39-387w) | medium | O | CSV出力時のディレクトリ制限が不足 |
| 100 | 2026-05-18 | [GHSA-4q5q-6hh6-53x2](https://github.com/discourse/discourse/security/advisories/GHSA-4q5q-6hh6-53x2) | medium | A | タグが所属するグループを閲覧権で絞らない |
| 101 | 2026-05-18 | [GHSA-pjgj-7mjq-6j7g](https://github.com/discourse/discourse/security/advisories/GHSA-pjgj-7mjq-6j7g) | low | A | 決済完了前に有料グループの権利を付与 |
| 102 | 2026-03-31 | [GHSA-v93g-8f4f-4rgm](https://github.com/discourse/discourse/security/advisories/GHSA-v93g-8f4f-4rgm) | medium | A | Oneboxで下書きの閲覧資格とカテゴリ指定を混同 |
| 103 | 2026-03-31 | [GHSA-vj5f-gg8m-93xg](https://github.com/discourse/discourse/security/advisories/GHSA-vj5f-gg8m-93xg) | low | A | AI感情分析がカテゴリの可視性を反映しない |
| 104 | 2026-03-31 | [GHSA-f866-8fcp-fgvv](https://github.com/discourse/discourse/security/advisories/GHSA-f866-8fcp-fgvv) | low | P | マルチサイト内で決済APIキーが混在 |
| 105 | 2026-03-31 | [GHSA-9vg5-mp49-xghh](https://github.com/discourse/discourse/security/advisories/GHSA-9vg5-mp49-xghh) | medium | A | 支払ったプランと付与する特典が不一致 |
| 106 | 2026-03-31 | [GHSA-wrwm-vqx2-6x4v](https://github.com/discourse/discourse/security/advisories/GHSA-wrwm-vqx2-6x4v) | medium | A | チャット候補取得でグループの閲覧権を未確認 |
| 107 | 2026-03-31 | [GHSA-5976-77mj-m4h3](https://github.com/discourse/discourse/security/advisories/GHSA-5976-77mj-m4h3) | medium | U | SMTP試験で外部接続先の制限が不足 |
| 108 | 2026-05-18 | [GHSA-w6g7-p2p9-2m5h](https://github.com/discourse/discourse/security/advisories/GHSA-w6g7-p2p9-2m5h) | medium | A | フォームテンプレートにカテゴリ認可がない |
| 109 | 2026-05-18 | [GHSA-h2jr-whpx-6w63](https://github.com/discourse/discourse/security/advisories/GHSA-h2jr-whpx-6w63) | medium | P | 審査データに受信メール原文を常時同梱 |
| 110 | 2026-03-31 | [GHSA-4rcw-wq9x-54qw](https://github.com/discourse/discourse/security/advisories/GHSA-4rcw-wq9x-54qw) | low | P | 公開招待ページに仮ユーザーの属性を表示 |
| 111 | 2026-05-18 | [GHSA-wvrm-9v64-m96p](https://github.com/discourse/discourse/security/advisories/GHSA-wvrm-9v64-m96p) | medium | A | Webhook再送イベントに受信グループの指定がない |
| 112 | 2026-03-20 | [GHSA-fgxm-prjv-g823](https://github.com/discourse/discourse/security/advisories/GHSA-fgxm-prjv-g823) | medium | A | 投票操作で認可対象と実際の投稿が不一致 |
| 113 | 2026-03-20 | [GHSA-5f9h-vp7v-7vq5](https://github.com/discourse/discourse/security/advisories/GHSA-5f9h-vp7v-7vq5) | medium | P | 宛名候補から隠れたグループ所属を推測可能 |
| 114 | 2026-03-31 | [GHSA-xgg2-vwr6-2c65](https://github.com/discourse/discourse/security/advisories/GHSA-xgg2-vwr6-2c65) | medium | A | 既読情報の問合せに投稿単位の認可がない |
| 115 | 2026-03-31 | [GHSA-wq58-pvf6-w4p8](https://github.com/discourse/discourse/security/advisories/GHSA-wq58-pvf6-w4p8) | medium | A | 投票操作時に現在のトピック可視性を未確認 |
| 116 | 2026-03-20 | [GHSA-9vhg-2mx3-mqfr](https://github.com/discourse/discourse/security/advisories/GHSA-9vhg-2mx3-mqfr) | low | U | 認可画面に未検証のリダイレクト先を表示 |
| 117 | 2026-03-31 | [GHSA-378j-ccw4-4fwh](https://github.com/discourse/discourse/security/advisories/GHSA-378j-ccw4-4fwh) | medium | U | SSO遷移先の外部ホストを未検証 |
| 118 | 2026-03-31 | [GHSA-rhjf-mgqw-37wq](https://github.com/discourse/discourse/security/advisories/GHSA-rhjf-mgqw-37wq) | medium | A | 管理者専用レポートのCSV出力権を過大付与 |
| 119 | 2026-03-31 | [GHSA-pjc5-8x3w-rfwx](https://github.com/discourse/discourse/security/advisories/GHSA-pjc5-8x3w-rfwx) | medium | X | AI共有会話のリンクプレビューでタイトルを未処理 |
| 120 | 2026-03-31 | [GHSA-pr9m-5hpq-wc57](https://github.com/discourse/discourse/security/advisories/GHSA-pr9m-5hpq-wc57) | medium | A | カテゴリの管理資格と対象トピックの閲覧権を混同 |
| 121 | 2026-03-31 | [GHSA-xg68-q7ff-6gqm](https://github.com/discourse/discourse/security/advisories/GHSA-xg68-q7ff-6gqm) | low | X | 担当者名の出力時にエスケープが不足 |
| 122 | 2026-03-31 | [GHSA-pc8p-w2m7-hgf3](https://github.com/discourse/discourse/security/advisories/GHSA-pc8p-w2m7-hgf3) | medium | P | チャット候補の差からチャネル所属を推測可能 |
| 123 | 2026-03-19 | [GHSA-2m5j-6v2r-cq2h](https://github.com/discourse/discourse/security/advisories/GHSA-2m5j-6v2r-cq2h) | medium | A | DM作成・招待でグループ等の権限判定が不足 |
| 124 | 2026-03-19 | [GHSA-g4v5-6gfp-3hjq](https://github.com/discourse/discourse/security/advisories/GHSA-g4v5-6gfp-3hjq) | medium | A | 私信の一覧で投稿種別ごとの可視性を未適用 |
| 125 | 2026-03-19 | [GHSA-q83g-cj26-j4x5](https://github.com/discourse/discourse/security/advisories/GHSA-q83g-cj26-j4x5) | medium | P | プレビューに非公開プロフィール属性が残る |
| 126 | 2026-03-19 | [GHSA-wxvr-pm5c-829p](https://github.com/discourse/discourse/security/advisories/GHSA-wxvr-pm5c-829p) | low | P | 編集レポートに制限付き投稿の一部を出力 |
| 127 | 2026-03-19 | [GHSA-95r5-p6qr-hgw6](https://github.com/discourse/discourse/security/advisories/GHSA-95r5-p6qr-hgw6) | medium | U | スパム対策ドメイン照合で境界を未確認 |
| 128 | 2026-03-19 | [GHSA-fq69-f929-wp96](https://github.com/discourse/discourse/security/advisories/GHSA-fq69-f929-wp96) | medium | A | 版の読出しで改訂履歴の閲覧権を未確認 |
| 129 | 2026-02-26 | [GHSA-xv43-5gcp-wgw8](https://github.com/discourse/discourse/security/advisories/GHSA-xv43-5gcp-wgw8) | medium | X | 編集画面で氏名をHTMLとして評価 |
| 130 | 2026-02-26 | [GHSA-5cp2-jq8m-33mf](https://github.com/discourse/discourse/security/advisories/GHSA-5cp2-jq8m-33mf) | medium | A | チャットDMのCSV出力対象を過大に許可 |
| 131 | 2026-02-26 | [GHSA-m69h-9m2g-cfgw](https://github.com/discourse/discourse/security/advisories/GHSA-m69h-9m2g-cfgw) | medium | A | 投稿移動時に移動先の書込権を未確認 |
| 132 | 2026-02-26 | [GHSA-gffm-43j4-372w](https://github.com/discourse/discourse/security/advisories/GHSA-gffm-43j4-372w) | medium | A | 近隣投稿の抜粋で投稿種別の認可を省略 |
| 133 | 2026-02-26 | [GHSA-f8ff-pxg3-7967](https://github.com/discourse/discourse/security/advisories/GHSA-f8ff-pxg3-7967) | medium | A | DM追加時に受信側の通信制限を未適用 |
| 134 | 2026-02-26 | [GHSA-rw95-54qr-qrw8](https://github.com/discourse/discourse/security/advisories/GHSA-rw95-54qr-qrw8) | medium | A | ブックマーク作成時に対象クエリ群を未認可 |
| 135 | 2026-02-26 | [GHSA-m6qf-h49w-h38w](https://github.com/discourse/discourse/security/advisories/GHSA-m6qf-h49w-h38w) | high | O | 私信タグの絞り込みでSQLが混入 |
| 136 | 2026-02-26 | [GHSA-jr4h-w6p5-w55r](https://github.com/discourse/discourse/security/advisories/GHSA-jr4h-w6p5-w55r) | medium | A | ポリシー操作で対象投稿へのアクセスを未確認 |
| 137 | 2026-02-26 | [GHSA-crxf-p6jm-vpgw](https://github.com/discourse/discourse/security/advisories/GHSA-crxf-p6jm-vpgw) | high | A | ディレクトリで指定フィールドの参照権を未確認 |
| 138 | 2026-02-26 | [GHSA-c587-qx78-vhmx](https://github.com/discourse/discourse/security/advisories/GHSA-c587-qx78-vhmx) | medium | A | 審査メモを参照可能な審査対象に限定しない |
| 139 | 2026-03-19 | [GHSA-wf9r-386h-g29c](https://github.com/discourse/discourse/security/advisories/GHSA-wf9r-386h-g29c) | low | P | モデレーター向け編集報告に私信と制限カテゴリの冒頭が混入 |
| 140 | 2026-03-19 | [GHSA-h653-cq78-vjj2](https://github.com/discourse/discourse/security/advisories/GHSA-h653-cq78-vjj2) | medium | U | 既定の埋め込み許可先の制限不足で外部遷移 |
| 141 | 2026-03-19 | [GHSA-23c7-gq89-xm5v](https://github.com/discourse/discourse/security/advisories/GHSA-23c7-gq89-xm5v) | medium | X | GraphvizのSVGリンクでスクリプト実行 |
| 142 | 2026-03-19 | [GHSA-xq37-5fvf-4m4j](https://github.com/discourse/discourse/security/advisories/GHSA-xq37-5fvf-4m4j) | medium | A | 警告発行のスタッフ権限判定に型の不一致 |
| 143 | 2026-02-26 | [GHSA-f5m5-9hpw-7c2g](https://github.com/discourse/discourse/security/advisories/GHSA-f5m5-9hpw-7c2g) | medium | A | 投票者情報の取得で元投稿の閲覧権を未確認 |
| 144 | 2026-03-31 | [GHSA-6c9x-3vrp-682x](https://github.com/discourse/discourse/security/advisories/GHSA-6c9x-3vrp-682x) | medium | A | タグ用の経路で非表示タグのアクセス制限が不足 |
| 145 | 2026-03-19 | [GHSA-95hc-42c6-wvvr](https://github.com/discourse/discourse/security/advisories/GHSA-95hc-42c6-wvvr) | medium | X | 審査画面でLLM出力を無害化せず信頼 |
| 146 | 2026-03-19 | [GHSA-hfxw-89hw-vwmv](https://github.com/discourse/discourse/security/advisories/GHSA-hfxw-89hw-vwmv) | medium | X | AI共有会話のタイトルをHTMLに直接挿入 |
| 147 | 2026-03-19 | [GHSA-v9r3-p863-6f25](https://github.com/discourse/discourse/security/advisories/GHSA-v9r3-p863-6f25) | medium | P | 制限付き操作の集計値が露出 |
| 148 | 2026-03-19 | [GHSA-824f-66wh-xx3g](https://github.com/discourse/discourse/security/advisories/GHSA-824f-66wh-xx3g) | high | A | 活動APIに元トピックの可視性確認がない |
| 149 | 2026-03-19 | [GHSA-wxqr-r4wv-cw76](https://github.com/discourse/discourse/security/advisories/GHSA-wxqr-r4wv-cw76) | medium | P | 私的トピックのメタデータが別役割に露出 |
| 150 | 2026-03-19 | [GHSA-6cc8-x3rm-j5pf](https://github.com/discourse/discourse/security/advisories/GHSA-6cc8-x3rm-j5pf) | low | A | ポリシー編集者が管理外のグループにも所属可能 |
| 151 | 2026-03-19 | [GHSA-7ph8-vprq-4jrp](https://github.com/discourse/discourse/security/advisories/GHSA-7ph8-vprq-4jrp) | high | A | ポリシーの作成資格を未確認 |
| 152 | 2026-03-20 | [GHSA-p26h-jqr4-r6j7](https://github.com/discourse/discourse/security/advisories/GHSA-p26h-jqr4-r6j7) | medium | A | 外部チケット作成で対象トピックの閲覧権を未確認 |
| 153 | 2026-03-20 | [GHSA-3cvr-pm4c-hx96](https://github.com/discourse/discourse/security/advisories/GHSA-3cvr-pm4c-hx96) | medium | A | AIの状態検索を許可対象に限定しない |
| 154 | 2026-05-18 | [GHSA-hjmg-2mww-vfvx](https://github.com/discourse/discourse/security/advisories/GHSA-hjmg-2mww-vfvx) | medium | P | 古いAI要約に削除された原文の内容が残る |
| 155 | 2026-03-31 | [GHSA-h2h4-767x-6pc8](https://github.com/discourse/discourse/security/advisories/GHSA-h2h4-767x-6pc8) | medium | X | API経由のカテゴリ説明の無害化が不足 |
| 156 | 2026-03-20 | [GHSA-r6rh-xvf5-r5f2](https://github.com/discourse/discourse/security/advisories/GHSA-r6rh-xvf5-r5f2) | medium | P | 一覧の差から非公開グループ所属を推測可能 |
| 157 | 2026-03-20 | [GHSA-frcw-p4mc-x6mp](https://github.com/discourse/discourse/security/advisories/GHSA-frcw-p4mc-x6mp) | high | A | グループ資格による削除投稿一覧の認可が広すぎる |
| 158 | 2026-03-20 | [GHSA-ww5f-24g5-c33g](https://github.com/discourse/discourse/security/advisories/GHSA-ww5f-24g5-c33g) | medium | A | ユーザー活動APIで他人の私的活動を未認可で取得 |
| 159 | 2026-03-20 | [GHSA-5qm9-r98f-g4mq](https://github.com/discourse/discourse/security/advisories/GHSA-5qm9-r98f-g4mq) | medium | A | ユーザーノートで対象投稿の可視性確認が不足 |
| 160 | 2026-03-20 | [GHSA-j3mm-ghh2-83x2](https://github.com/discourse/discourse/security/advisories/GHSA-j3mm-ghh2-83x2) | medium | X | 解決済み一覧でトピック名の無害化が不足 |
| 161 | 2026-03-20 | [GHSA-vm2x-9h8x-7jxm](https://github.com/discourse/discourse/security/advisories/GHSA-vm2x-9h8x-7jxm) | medium | A | 不可視トピックの解決操作を許可 |
| 162 | 2026-03-20 | [GHSA-jj9p-p7m6-jq96](https://github.com/discourse/discourse/security/advisories/GHSA-jj9p-p7m6-jq96) | low | A | 制裁操作から権限外の文書を変更可能 |
| 163 | 2026-03-20 | [GHSA-hgcp-p7hq-cwxw](https://github.com/discourse/discourse/security/advisories/GHSA-hgcp-p7hq-cwxw) | medium | A | 招待による私信参加権が元の権限喪失後も有効 |
| 164 | 2026-03-20 | [GHSA-qggq-wr6h-vhrg](https://github.com/discourse/discourse/security/advisories/GHSA-qggq-wr6h-vhrg) | low | A | グループ通知の設定変更範囲が広すぎる |
| 165 | 2026-03-20 | [GHSA-2289-4m46-2hxh](https://github.com/discourse/discourse/security/advisories/GHSA-2289-4m46-2hxh) | low | A | タグ編集資格が不可視タグにも及ぶ |
| 166 | 2026-03-20 | [GHSA-x32r-45vg-vm84](https://github.com/discourse/discourse/security/advisories/GHSA-x32r-45vg-vm84) | low | P | 審査画面で通報対象者のIPを過剰開示 |
| 167 | 2026-02-26 | [GHSA-frx4-wg35-4r68](https://github.com/discourse/discourse/security/advisories/GHSA-frx4-wg35-4r68) | high | B | Patreon通知元の認証に秘密値未設定を許容 |
| 168 | 2026-01-28 | [GHSA-mrvm-rprq-jqqh](https://github.com/discourse/discourse/security/advisories/GHSA-mrvm-rprq-jqqh) | medium | A | AI会話の継続時にペルソナと代理操作の権限が不足 |
| 169 | 2026-01-28 | [GHSA-rmp6-c9rq-6q7p](https://github.com/discourse/discourse/security/advisories/GHSA-rmp6-c9rq-6q7p) | medium | D | ユーザー名変更に伴う処理で可用性が低下 |
| 170 | 2026-01-28 | [GHSA-xmvw-jjqq-25mv](https://github.com/discourse/discourse/security/advisories/GHSA-xmvw-jjqq-25mv) | medium | A | 個人アーカイブへのアクセスをモデレーターまで許可 |
| 171 | 2026-01-28 | [GHSA-79f9-j8h4-3w6w](https://github.com/discourse/discourse/security/advisories/GHSA-79f9-j8h4-3w6w) | high | A | 管理者専用アップロード報告を別役割でも閲覧可能 |
| 172 | 2026-01-28 | [GHSA-p39j-x54c-rwqq](https://github.com/discourse/discourse/security/advisories/GHSA-p39j-x54c-rwqq) | medium | A | モデレーターのメール変更権限が広すぎる |
| 173 | 2026-02-26 | [GHSA-9c7p-fqc5-c24f](https://github.com/discourse/discourse/security/advisories/GHSA-9c7p-fqc5-c24f) | low | A | 高信頼会員が不可視トピックの状態を変更可能 |
| 174 | 2026-01-28 | [GHSA-hwjv-9gqj-m7h6](https://github.com/discourse/discourse/security/advisories/GHSA-hwjv-9gqj-m7h6) | medium | P | 操作ログに管理者以外へ見せない値が混入 |
| 175 | 2026-01-28 | [GHSA-6gjr-5897-m327](https://github.com/discourse/discourse/security/advisories/GHSA-6gjr-5897-m327) | high | A | 契約変更時に所有者を未確認 |
| 176 | 2026-01-28 | [GHSA-gcfp-rjfc-925c](https://github.com/discourse/discourse/security/advisories/GHSA-gcfp-rjfc-925c) | high | U | 外部接続先ホスト名の検証が不完全 |
| 177 | 2025-12-30 | [GHSA-c59w-jwx7-34v4](https://github.com/discourse/discourse/security/advisories/GHSA-c59w-jwx7-34v4) | medium | P | 氏名非表示でも検索結果から氏名が露出 |
| 178 | 2026-01-28 | [GHSA-v5jw-rxc6-4cvv](https://github.com/discourse/discourse/security/advisories/GHSA-v5jw-rxc6-4cvv) | medium | P | 固定リンクの転送先に制限対象の識別文字列が残る |
| 179 | 2026-01-28 | [GHSA-4777-wrv5-3g39](https://github.com/discourse/discourse/security/advisories/GHSA-4777-wrv5-3g39) | medium | A | 私信の公開トピック化に必要な参加権が不足 |
| 180 | 2026-02-26 | [GHSA-jxrc-72mr-mfh5](https://github.com/discourse/discourse/security/advisories/GHSA-jxrc-72mr-mfh5) | medium | A | グループ指定なしのクエリ実行を既定で許可 |
| 181 | 2025-09-30 | [GHSA-7p47-8m82-m2vf](https://github.com/discourse/discourse/security/advisories/GHSA-7p47-8m82-m2vf) | low | X | チャット引用時に見出しを安全に描画できない |
| 182 | 2025-09-30 | [GHSA-32v2-x274-vfhr](https://github.com/discourse/discourse/security/advisories/GHSA-32v2-x274-vfhr) | medium | A | AI提案取得で元トピックの参照権を未確認 |
| 183 | 2025-10-28 | [GHSA-jp9x-wwv6-cv3j](https://github.com/discourse/discourse/security/advisories/GHSA-jp9x-wwv6-cv3j) | medium | O | エラー応答に共有キャッシュ抑止指定がない |
| 184 | 2026-02-26 | [GHSA-j67c-53j2-4hfw](https://github.com/discourse/discourse/security/advisories/GHSA-j67c-53j2-4hfw) | medium | B | トークン未設定でWebhookの送信元確認を省略 |
| 185 | 2026-02-26 | [GHSA-m49w-78mh-87jp](https://github.com/discourse/discourse/security/advisories/GHSA-m49w-78mh-87jp) | medium | A | 予約公開で移動先のカテゴリ権限を未適用 |
| 186 | 2026-02-26 | [GHSA-8v26-9f7h-jc8x](https://github.com/discourse/discourse/security/advisories/GHSA-8v26-9f7h-jc8x) | low | A | 一括属性設定で特権項目を更新可能 |
| 187 | 2026-01-28 | [GHSA-hpxv-mw7v-fqg2](https://github.com/discourse/discourse/security/advisories/GHSA-hpxv-mw7v-fqg2) | medium | A | 所有権移転で元の私信等の閲覧権を未確認 |
| 188 | 2026-01-28 | [GHSA-vwjh-vrx9-9849](https://github.com/discourse/discourse/security/advisories/GHSA-vwjh-vrx9-9849) | medium | D | 下書き作成時のデコード処理が二次的に増大 |
| 189 | 2026-01-28 | [GHSA-68jp-3934-62rx](https://github.com/discourse/discourse/security/advisories/GHSA-68jp-3934-62rx) | medium | X | S3上のHTML・XMLがスクリプトとして実行可能 |
| 190 | 2025-09-30 | [GHSA-7xjr-4f4g-9887](https://github.com/discourse/discourse/security/advisories/GHSA-7xjr-4f4g-9887) | medium | O | バックアップ復元でメタコマンドが混入 |
| 191 | 2025-08-19 | [GHSA-5mm6-j5vq-6884](https://github.com/discourse/discourse/security/advisories/GHSA-5mm6-j5vq-6884) | low | X | 歓迎バナーで名前の無害化が不足 |
| 192 | 2025-07-29 | [GHSA-hv49-93h5-4wcv](https://github.com/discourse/discourse/security/advisories/GHSA-hv49-93h5-4wcv) | high | B | 認証後にWebAuthnチャレンジを破棄しない |
| 193 | 2026-01-28 | [GHSA-955h-m28g-5379](https://github.com/discourse/discourse/security/advisories/GHSA-955h-m28g-5379) | medium | X | 数式プラグインのKaTeX表示にXSS |
| 194 | 2025-08-19 | [GHSA-48h6-hpp2-357h](https://github.com/discourse/discourse/security/advisories/GHSA-48h6-hpp2-357h) | low | X | 解決済み投稿に氏名のHTMLが混入 |
| 195 | 2025-06-25 | [GHSA-79qw-r73r-69gf](https://github.com/discourse/discourse/security/advisories/GHSA-79qw-r73r-69gf) | medium | A | 限定グループを離れた後も自身の限定投稿を参照可能 |
| 196 | 2025-06-25 | [GHSA-26p5-mjjh-wfcf](https://github.com/discourse/discourse/security/advisories/GHSA-26p5-mjjh-wfcf) | high | X | ソーシャルログイン失敗画面で入力を未処理 |
| 197 | 2025-06-09 | [GHSA-3q5q-qmrm-rvwx](https://github.com/discourse/discourse/security/advisories/GHSA-3q5q-qmrm-rvwx) | high | D | ボット宛ての大きなURLで可用性が低下 |
| 198 | 2025-06-09 | [GHSA-x8mp-chx3-6x2p](https://github.com/discourse/discourse/security/advisories/GHSA-x8mp-chx3-6x2p) | high | X | 招待メールに件名由来のHTMLが混入 |
| 199 | 2025-05-05 | [GHSA-v3h7-c287-pfg9](https://github.com/discourse/discourse/security/advisories/GHSA-v3h7-c287-pfg9) | medium | B | ログイン必須サイトのホーム表示で認証境界が欠落 |
| 200 | 2025-06-09 | [GHSA-cm93-6m2m-cjcv](https://github.com/discourse/discourse/security/advisories/GHSA-cm93-6m2m-cjcv) | low | U | 既定で許可した外部フレーム内でコードが自動実行 |
| 201 | 2025-04-29 | [GHSA-mqqq-h2x3-46fr](https://github.com/discourse/discourse/security/advisories/GHSA-mqqq-h2x3-46fr) | medium | D | グループDM参加人数の上限が不徹底 |
| 202 | 2025-03-26 | [GHSA-4p63-qw6g-4mv2](https://github.com/discourse/discourse/security/advisories/GHSA-4p63-qw6g-4mv2) | medium | A | メッセージ受信を拒んだ会員もDMに追加可能 |
| 203 | 2025-03-26 | [GHSA-hfcx-qjw6-573r](https://github.com/discourse/discourse/security/advisories/GHSA-hfcx-qjw6-573r) | medium | D | 同時追加でDM参加人数の上限を超過 |
| 204 | 2025-02-04 | [GHSA-5h4h-2f46-r3c7](https://github.com/discourse/discourse/security/advisories/GHSA-5h4h-2f46-r3c7) | high | O | ヘッダーによる応答差を匿名キャッシュが混同 |
| 205 | 2025-02-04 | [GHSA-jcjx-694p-c5m3](https://github.com/discourse/discourse/security/advisories/GHSA-jcjx-694p-c5m3) | medium | X | 動画プレースホルダーでDOMベースのXSS |
| 206 | 2025-02-04 | [GHSA-gvpp-v7mp-wxxw](https://github.com/discourse/discourse/security/advisories/GHSA-gvpp-v7mp-wxxw) | low | O | 有効化画面のクライアント側パス解釈が不適切 |
| 207 | 2025-02-04 | [GHSA-j855-mhxj-x6vg](https://github.com/discourse/discourse/security/advisories/GHSA-j855-mhxj-x6vg) | medium | X | OneboxのURLからHTMLが混入 |
| 208 | 2025-02-04 | [GHSA-mrpw-gwj7-98r6](https://github.com/discourse/discourse/security/advisories/GHSA-mrpw-gwj7-98r6) | medium | A | チャット利用を断った会員への通信制限が不徹底 |
| 209 | 2025-02-04 | [GHSA-2352-252q-qc82](https://github.com/discourse/discourse/security/advisories/GHSA-2352-252q-qc82) | high | O | XHRによる応答差を匿名キャッシュが混同 |
| 210 | 2025-02-04 | [GHSA-xmgr-g9cp-v239](https://github.com/discourse/discourse/security/advisories/GHSA-xmgr-g9cp-v239) | low | A | タグ付き私信を参加者に限定しない |
| 211 | 2024-12-19 | [GHSA-567m-82f6-56rv](https://github.com/discourse/discourse/security/advisories/GHSA-567m-82f6-56rv) | high | P | ローカル保管のバックアップがWeb経由で露出 |
| 212 | 2025-02-04 | [GHSA-49rv-574x-wgpc](https://github.com/discourse/discourse/security/advisories/GHSA-49rv-574x-wgpc) | medium | D | リンクプレビューでURL件数に上限がない |
| 213 | 2024-12-19 | [GHSA-m3v4-v2rp-hfm9](https://github.com/discourse/discourse/security/advisories/GHSA-m3v4-v2rp-hfm9) | medium | X | 画像拡大表示でXSS |
| 214 | 2024-12-19 | [GHSA-cqw6-rr3v-8fff](https://github.com/discourse/discourse/security/advisories/GHSA-cqw6-rr3v-8fff) | low | A | 閲覧を禁じた役割にも審査済みメール一覧を許可 |
| 215 | 2024-12-19 | [GHSA-v8rf-pvgm-xxf2](https://github.com/discourse/discourse/security/advisories/GHSA-v8rf-pvgm-xxf2) | medium | B | ローカルログイン経路にSSO必須条件が及ばない |
| 216 | 2025-02-04 | [GHSA-hw4j-4hg7-22h2](https://github.com/discourse/discourse/security/advisories/GHSA-hw4j-4hg7-22h2) | medium | X | 活動一覧で件名由来のXSS |
| 217 | 2024-10-08 | [GHSA-58vv-9j8h-hw2v](https://github.com/discourse/discourse/security/advisories/GHSA-58vv-9j8h-hw2v) | high | O | XHRによる応答差を匿名キャッシュが混同 |
| 218 | 2024-10-07 | [GHSA-67mh-xhmf-c56h](https://github.com/discourse/discourse/security/advisories/GHSA-67mh-xhmf-c56h) | medium | X | チャット返信の抜粋でスクリプトが実行可能 |
| 219 | 2024-10-07 | [GHSA-58xw-3qr3-53gp](https://github.com/discourse/discourse/security/advisories/GHSA-58xw-3qr3-53gp) | medium | A | 一覧絞り込みで隠しタグの利用を制限しない |
| 220 | 2024-10-07 | [GHSA-2vjv-pgh4-6rmq](https://github.com/discourse/discourse/security/advisories/GHSA-2vjv-pgh4-6rmq) | high | B | メールの符号化表現で登録ドメインの検証が不一致 |
| 221 | 2024-01-09 | [GHSA-hf2v-r5xm-8p37](https://github.com/discourse/discourse/security/advisories/GHSA-hf2v-r5xm-8p37) | high | D | メンション展開後の配列が無制限 |
| 222 | 2024-03-15 | [GHSA-3qh8-xw23-cq4x](https://github.com/discourse/discourse/security/advisories/GHSA-3qh8-xw23-cq4x) | medium | P | 非公開サブカテゴリの存在を推測可能 |
| 223 | 2024-03-15 | [GHSA-58vw-246g-fjj4](https://github.com/discourse/discourse/security/advisories/GHSA-58vw-246g-fjj4) | medium | D | アップロード処理の要求頻度を制限しない |
| 224 | 2024-03-15 | [GHSA-cvp5-h7p8-mjj6](https://github.com/discourse/discourse/security/advisories/GHSA-cvp5-h7p8-mjj6) | medium | D | 招待パラメータの容量に上限がない |
| 225 | 2024-03-15 | [GHSA-xq4v-qg27-gxgc](https://github.com/discourse/discourse/security/advisories/GHSA-xq4v-qg27-gxgc) | medium | D | スタッフ操作で入力サイズの上限が不足 |
| 226 | 2024-07-03 | [GHSA-664f-xwjw-752c](https://github.com/discourse/discourse/security/advisories/GHSA-664f-xwjw-752c) | high | D | 外部URLのプレビュー処理で可用性が低下 |
| 227 | 2024-07-03 | [GHSA-5chg-hm8c-wc58](https://github.com/discourse/discourse/security/advisories/GHSA-5chg-hm8c-wc58) | medium | X | 外部メタ情報を使ったプレビューでDOMベースのXSS |
| 228 | 2024-07-03 | [GHSA-rr93-hcw4-cv3f](https://github.com/discourse/discourse/security/advisories/GHSA-rr93-hcw4-cv3f) | low | P | 審査用応答に表示禁止のメールアドレスが混入 |
| 229 | 2024-07-03 | [GHSA-46pq-7958-fc68](https://github.com/discourse/discourse/security/advisories/GHSA-46pq-7958-fc68) | medium | U | 画像取得の転送先から内部アドレスを除外できない |
| 230 | 2024-07-30 | [GHSA-cx83-5p6x-9qh9](https://github.com/discourse/discourse/security/advisories/GHSA-cx83-5p6x-9qh9) | medium | X | Oneboxデータの無害化が不足 |
| 231 | 2024-07-30 | [GHSA-4j6h-9pjp-5476](https://github.com/discourse/discourse/security/advisories/GHSA-4j6h-9pjp-5476) | medium | D | 長いタググループ名の処理で可用性が低下 |
| 232 | 2024-07-15 | [GHSA-68pm-hm8x-pq2p](https://github.com/discourse/discourse/security/advisories/GHSA-68pm-hm8x-pq2p) | medium | D | 監視語の置換文字数が事実上無制限 |
| 233 | 2024-07-30 | [GHSA-4p82-xh38-gq4p](https://github.com/discourse/discourse/security/advisories/GHSA-4p82-xh38-gq4p) | low | U | フレームの既定許可設定がドメインを限定しない |
| 234 | 2024-10-07 | [GHSA-62cq-cpmc-hvqq](https://github.com/discourse/discourse/security/advisories/GHSA-62cq-cpmc-hvqq) | high | D | 返信の一括取得量が無制限 |
| 235 | 2024-07-03 | [GHSA-3w3f-76p7-3c4g](https://github.com/discourse/discourse/security/advisories/GHSA-3w3f-76p7-3c4g) | low | A | スタッフへの停止処分に追加認可がない |
| 236 | 2024-03-15 | [GHSA-c7q7-7f6q-2c23](https://github.com/discourse/discourse/security/advisories/GHSA-c7q7-7f6q-2c23) | medium | P | 背景設定から非公開カテゴリの存在を推測可能 |
| 237 | 2024-01-30 | [GHSA-rj3g-8q6p-63pc](https://github.com/discourse/discourse/security/advisories/GHSA-rj3g-8q6p-63pc) | medium | X | 入力の無害化不足、CSP無効時に影響 |
| 238 | 2023-11-09 | [GHSA-hp24-94qf-8cgc](https://github.com/discourse/discourse/security/advisories/GHSA-hp24-94qf-8cgc) | low | U | 埋め込み機能からの外部接続にSSRF |
| 239 | 2023-11-09 | [GHSA-77cw-xhj8-hfp3](https://github.com/discourse/discourse/security/advisories/GHSA-77cw-xhj8-hfp3) | high | D | 長いfavicon URLの保持でRedis容量を消費 |
| 240 | 2023-11-09 | [GHSA-j95w-5hvx-jp5w](https://github.com/discourse/discourse/security/advisories/GHSA-j95w-5hvx-jp5w) | medium | X | リンクプレビューで任意のHTMLが混入 |
| 241 | 2023-11-09 | [GHSA-c876-638r-vfcg](https://github.com/discourse/discourse/security/advisories/GHSA-c876-638r-vfcg) | medium | D | SVGの表示寸法が無制限で後続返信の閲覧を妨げる |
| 242 | 2023-11-09 | [GHSA-hcgf-hg2g-mw78](https://github.com/discourse/discourse/security/advisories/GHSA-hcgf-hg2g-mw78) | medium | D | 氏名の正規表現処理で引用更新時の出力が増幅 |
| 243 | 2023-11-09 | [GHSA-v9r6-92wp-f6cf](https://github.com/discourse/discourse/security/advisories/GHSA-v9r6-92wp-f6cf) | low | P | 権限変更後にリマインダー通知が残る |
| 244 | 2023-10-16 | [GHSA-84gf-hhrc-9pw6](https://github.com/discourse/discourse/security/advisories/GHSA-84gf-hhrc-9pw6) | high | A | 新着チャットの配信先を閲覧可能者に限定しない |
| 245 | 2023-10-16 | [GHSA-7px5-fqcf-7mfr](https://github.com/discourse/discourse/security/advisories/GHSA-7px5-fqcf-7mfr) | medium | A | 匿名向けのプロフィール閲覧制限が概要に及ばない |
| 246 | 2023-10-16 | [GHSA-89h3-g746-xmwq](https://github.com/discourse/discourse/security/advisories/GHSA-89h3-g746-xmwq) | high | D | ログが急増しディスクを消費 |
| 247 | 2023-10-16 | [GHSA-3x57-846g-7qcw](https://github.com/discourse/discourse/security/advisories/GHSA-3x57-846g-7qcw) | low | A | グループ別投票結果を閲覧可能者に限定しない |
| 248 | 2023-10-16 | [GHSA-g4qg-5q2h-m8ph](https://github.com/discourse/discourse/security/advisories/GHSA-g4qg-5q2h-m8ph) | high | X | メールプレビューで入力のエスケープが不足 |
| 249 | 2023-10-16 | [GHSA-wm89-m359-f9qv](https://github.com/discourse/discourse/security/advisories/GHSA-wm89-m359-f9qv) | medium | A | トピック作成で書込可能なカスタム項目が広すぎる |
| 250 | 2024-01-09 | [GHSA-m5fc-94mm-38fx](https://github.com/discourse/discourse/security/advisories/GHSA-m5fc-94mm-38fx) | medium | D | 編集可能なカスタム項目の容量制限が不足 |
| 251 | 2024-01-09 | [GHSA-j67x-x6mq-pwv4](https://github.com/discourse/discourse/security/advisories/GHSA-j67x-x6mq-pwv4) | low | A | ゲストに保護された添付へのアクセスを許可 |
| 252 | 2023-09-12 | [GHSA-2fq5-x3mm-v254](https://github.com/discourse/discourse/security/advisories/GHSA-2fq5-x3mm-v254) | medium | D | テーマ取込時にファイル数・容量を制限しない |
| 253 | 2023-09-12 | [GHSA-28hh-h5xw-xgvx](https://github.com/discourse/discourse/security/advisories/GHSA-28hh-h5xw-xgvx) | medium | D | SVGの集約とキャッシュで資源を消費 |
| 254 | 2023-09-12 | [GHSA-2hg5-3xm3-9vvx](https://github.com/discourse/discourse/security/advisories/GHSA-2hg5-3xm3-9vvx) | medium | D | 認証用キーの名前の処理で可用性が低下 |
| 255 | 2023-09-12 | [GHSA-7wpp-4pqg-gvp8](https://github.com/discourse/discourse/security/advisories/GHSA-7wpp-4pqg-gvp8) | medium | D | 下書きの件数とキー長が無制限 |
| 256 | 2023-07-11 | [GHSA-4hjh-wg43-p932](https://github.com/discourse/discourse/security/advisories/GHSA-4hjh-wg43-p932) | medium | O | カテゴリ変更時にタイトルの検証が抜ける |
| 257 | 2023-07-11 | [GHSA-9f52-624j-8ppq](https://github.com/discourse/discourse/security/advisories/GHSA-9f52-624j-8ppq) | medium | X | CSPのnonce再利用によりXSS防御が低下 |
| 258 | 2023-07-11 | [GHSA-gxqx-3q2p-37gm](https://github.com/discourse/discourse/security/advisories/GHSA-gxqx-3q2p-37gm) | medium | D | サイドバーのリンク作成量を制限しない |
| 259 | 2023-07-28 | [GHSA-wv29-rm3f-4g2j](https://github.com/discourse/discourse/security/advisories/GHSA-wv29-rm3f-4g2j) | medium | D | 共有の遅延実行キューを長時間占有 |
| 260 | 2023-07-28 | [GHSA-pjv6-47x6-mx7c](https://github.com/discourse/discourse/security/advisories/GHSA-pjv6-47x6-mx7c) | medium | D | 投稿編集理由の処理で可用性が低下 |
| 261 | 2023-07-28 | [GHSA-6wj5-4ph2-c7qg](https://github.com/discourse/discourse/security/advisories/GHSA-6wj5-4ph2-c7qg) | low | B | 招待の同時受理で許可した登録数を超過 |
| 262 | 2023-07-28 | [GHSA-ff7g-xv79-hgmf](https://github.com/discourse/discourse/security/advisories/GHSA-ff7g-xv79-hgmf) | medium | D | 取得件数を利用者が上限なく指定可能 |
| 263 | 2023-07-28 | [GHSA-gr5h-hm62-jr3j](https://github.com/discourse/discourse/security/advisories/GHSA-gr5h-hm62-jr3j) | medium | X | 匿名向けCSPのnonce再利用でXSS防御が低下 |
| 264 | 2023-06-13 | [GHSA-p2jx-m2j5-hqh4](https://github.com/discourse/discourse/security/advisories/GHSA-p2jx-m2j5-hqh4) | low | O | 埋め込みURLの正規化漏れでトピックを重複作成 |
| 265 | 2023-06-13 | [GHSA-prx4-49m8-874g](https://github.com/discourse/discourse/security/advisories/GHSA-prx4-49m8-874g) | low | X | トピック作成画面でフレーム要素の制限が不足 |
| 266 | 2023-06-13 | [GHSA-q8m5-wmjr-3ppg](https://github.com/discourse/discourse/security/advisories/GHSA-q8m5-wmjr-3ppg) | medium | P | 既読操作から非公開領域の新規件数を推測可能 |
| 267 | 2023-06-13 | [GHSA-286w-97m2-78x2](https://github.com/discourse/discourse/security/advisories/GHSA-286w-97m2-78x2) | low | A | カテゴリの権限設定が既定値に戻る |
| 268 | 2023-04-18 | [GHSA-vm65-pv5h-6g3w](https://github.com/discourse/discourse/security/advisories/GHSA-vm65-pv5h-6g3w) | low | D | テーマ取込の処理が長時間化 |
| 269 | 2023-04-18 | [GHSA-h96p-fjq6-7jmg](https://github.com/discourse/discourse/security/advisories/GHSA-h96p-fjq6-7jmg) | low | D | URIライブラリの正規表現でReDoS |
| 270 | 2023-04-18 | [GHSA-w5mv-4pjf-xj43](https://github.com/discourse/discourse/security/advisories/GHSA-w5mv-4pjf-xj43) | low | X | SVG添付の無害化が不足 |
| 271 | 2023-04-18 | [GHSA-986p-4x8q-8f48](https://github.com/discourse/discourse/security/advisories/GHSA-986p-4x8q-8f48) | medium | X | トピック埋め込みにHTMLが混入 |
| 272 | 2023-03-16 | [GHSA-cp7c-fm4c-6xxx](https://github.com/discourse/discourse/security/advisories/GHSA-cp7c-fm4c-6xxx) | medium | D | バックアップの多重実行で共有DB接続を消費 |
| 273 | 2023-03-17 | [GHSA-5rh9-vx7q-2437](https://github.com/discourse/discourse/security/advisories/GHSA-5rh9-vx7q-2437) | medium | U | WebPushのHTTP接続にSSRF対策がない |
| 274 | 2023-03-17 | [GHSA-26h3-8ww8-v5fc](https://github.com/discourse/discourse/security/advisories/GHSA-26h3-8ww8-v5fc) | medium | U | 同一IPの異なる表現で接続先検証が不一致 |
| 275 | 2023-03-17 | [GHSA-ccfc-qpmp-gq87](https://github.com/discourse/discourse/security/advisories/GHSA-ccfc-qpmp-gq87) | medium | X | チャット抜粋の編集・返信でXSS |
| 276 | 2023-03-17 | [GHSA-9897-x229-55gh](https://github.com/discourse/discourse/security/advisories/GHSA-9897-x229-55gh) | medium | U | 一部の画像取得にSSRF保護がない |
| 277 | 2023-03-01 | [GHSA-xx2h-mwm7-hq6q](https://github.com/discourse/discourse/security/advisories/GHSA-xx2h-mwm7-hq6q) | medium | P | 非公開タグが共有用メタ情報に混入 |
| 278 | 2023-03-17 | [GHSA-7pm2-prxw-wrvp](https://github.com/discourse/discourse/security/advisories/GHSA-7pm2-prxw-wrvp) | high | X | 氏名の表示でURL由来のXSS |
| 279 | 2023-02-08 | [GHSA-4w55-w26q-r35w](https://github.com/discourse/discourse/security/advisories/GHSA-4w55-w26q-r35w) | medium | D | テーマ取得用URLの正規表現でReDoS |
| 280 | 2023-01-27 | [GHSA-6xff-p329-9pgf](https://github.com/discourse/discourse/security/advisories/GHSA-6xff-p329-9pgf) | low | D | グループ申請理由に文字数制限がない |
| 281 | 2023-01-27 | [GHSA-mrfp-54hf-jrcv](https://github.com/discourse/discourse/security/advisories/GHSA-mrfp-54hf-jrcv) | high | D | ユーザーエージェント解析でReDoS |
| 282 | 2023-04-18 | [GHSA-jj93-w3mv-3jvv](https://github.com/discourse/discourse/security/advisories/GHSA-jj93-w3mv-3jvv) | medium | D | 設定変更の動的呼出しによる負荷が共有環境に波及 |
| 283 | 2023-07-28 | [GHSA-wx6x-q4gp-mgv5](https://github.com/discourse/discourse/security/advisories/GHSA-wx6x-q4gp-mgv5) | medium | P | 非公開タグ情報が露出 |
| 284 | 2023-03-16 | [GHSA-rf8j-mf8c-82v7](https://github.com/discourse/discourse/security/advisories/GHSA-rf8j-mf8c-82v7) | low | P | タグごとの私信総数から存在を推測可能 |
| 285 | 2023-01-26 | [GHSA-qgj5-g5vf-fm7q](https://github.com/discourse/discourse/security/advisories/GHSA-qgj5-g5vf-fm7q) | low | P | 除外フィルタの差から隠しタグの利用を推測可能 |
| 286 | 2023-03-17 | [GHSA-2wvr-4x7w-v795](https://github.com/discourse/discourse/security/advisories/GHSA-2wvr-4x7w-v795) | medium | P | タグの総件数に非公開トピックが混入 |
| 287 | 2023-01-26 | [GHSA-hvj9-g84x-5prx](https://github.com/discourse/discourse/security/advisories/GHSA-hvj9-g84x-5prx) | medium | A | 非公開タグ専用の一覧経路に閲覧制限がない |
| 288 | 2023-01-30 | [GHSA-7mf3-5v84-wxq8](https://github.com/discourse/discourse/security/advisories/GHSA-7mf3-5v84-wxq8) | medium | A | 埋め込み経由の投稿で代理する作成者を制限しない |
| 289 | 2023-01-25 | [GHSA-rqgr-g6v7-jcfc](https://github.com/discourse/discourse/security/advisories/GHSA-rqgr-g6v7-jcfc) | medium | D | トピック下書きのデータ量が無制限 |
| 290 | 2023-01-25 | [GHSA-pwj4-rf62-p224](https://github.com/discourse/discourse/security/advisories/GHSA-pwj4-rf62-p224) | low | D | チャット下書きの文字数と読込件数が無制限 |
| 291 | 2023-01-25 | [GHSA-8mr2-xf8r-wr8m](https://github.com/discourse/discourse/security/advisories/GHSA-8mr2-xf8r-wr8m) | high | X | 内部リンクのプレビューでXSS |
| 292 | 2023-01-05 | [GHSA-q9jp-xv4g-328f](https://github.com/discourse/discourse/security/advisories/GHSA-q9jp-xv4g-328f) | medium | P | メール要約に私的トピックが露出 |
| 293 | 2023-01-05 | [GHSA-7rw2-f4x7-7pxf](https://github.com/discourse/discourse/security/advisories/GHSA-7rw2-f4x7-7pxf) | medium | D | 投稿解析の正規表現でReDoS |
| 294 | 2023-01-05 | [GHSA-5www-jxvf-vrc3](https://github.com/discourse/discourse/security/advisories/GHSA-5www-jxvf-vrc3) | medium | B | メール変更後も古いパスワード再設定リンクが有効 |
| 295 | 2023-01-05 | [GHSA-p47g-v5wr-p4xp](https://github.com/discourse/discourse/security/advisories/GHSA-p47g-v5wr-p4xp) | medium | D | 投稿の文字数計算から一部の保存データが漏れる |
| 296 | 2023-01-05 | [GHSA-5rq6-466r-6mr9](https://github.com/discourse/discourse/security/advisories/GHSA-5rq6-466r-6mr9) | medium | X | タグ説明の表示でXSS |
| 297 | 2023-01-05 | [GHSA-xx97-6494-p2rv](https://github.com/discourse/discourse/security/advisories/GHSA-xx97-6494-p2rv) | medium | P | トピック別のユーザー投稿数を過剰開示 |
| 298 | 2023-01-05 | [GHSA-ggq4-4qxc-c462](https://github.com/discourse/discourse/security/advisories/GHSA-ggq4-4qxc-c462) | high | X | 審査待ち投稿のタイトルからXSS |
| 299 | 2023-01-05 | [GHSA-8p7g-3wm6-p3rm](https://github.com/discourse/discourse/security/advisories/GHSA-8p7g-3wm6-p3rm) | low | P | グループメールの宛先欄で他の受信者を開示 |
| 300 | 2022-12-02 | [GHSA-qf99-xpx6-hgxp](https://github.com/discourse/discourse/security/advisories/GHSA-qf99-xpx6-hgxp) | low | A | 非掲載トピックを作成できる役割が広すぎる |
| 301 | 2022-11-28 | [GHSA-mfh7-6cv6-qccc](https://github.com/discourse/discourse/security/advisories/GHSA-mfh7-6cv6-qccc) | low | D | チャット本文が無制限 |
| 302 | 2022-11-29 | [GHSA-rqvq-94h8-p5wv](https://github.com/discourse/discourse/security/advisories/GHSA-rqvq-94h8-p5wv) | medium | P | 通知の件名に非公開タグが混入 |
| 303 | 2022-11-28 | [GHSA-354r-jpj5-53c2](https://github.com/discourse/discourse/security/advisories/GHSA-354r-jpj5-53c2) | low | P | 権限喪失後も通知にトピック情報が残る |
| 304 | 2022-11-29 | [GHSA-c5h6-6gg5-84fh](https://github.com/discourse/discourse/security/advisories/GHSA-c5h6-6gg5-84fh) | high | X | 下書き表示時に自己XSS |
| 305 | 2022-11-14 | [GHSA-gh5r-j595-qx48](https://github.com/discourse/discourse/security/advisories/GHSA-gh5r-j595-qx48) | high | A | 招待受理時に別の私信へ参加者を誤追加 |
| 306 | 2022-11-01 | [GHSA-x8w7-rwmr-w278](https://github.com/discourse/discourse/security/advisories/GHSA-x8w7-rwmr-w278) | high | B | 招待リンクと既存アカウントの結び付け不足 |
| 307 | 2022-11-01 | [GHSA-2gvq-27h6-4h5f](https://github.com/discourse/discourse/security/advisories/GHSA-2gvq-27h6-4h5f) | medium | P | バッジ表示に制限付きトピック名が混入 |
| 308 | 2022-09-29 | [GHSA-cv64-v73f-7wq5](https://github.com/discourse/discourse/security/advisories/GHSA-cv64-v73f-7wq5) | low | D | 不完全な引用でクライアントの表示が停止 |
| 309 | 2022-09-29 | [GHSA-jw3q-xg5g-qjrw](https://github.com/discourse/discourse/security/advisories/GHSA-jw3q-xg5g-qjrw) | low | D | プロフィールの所在地・サイト欄の長さ制限が不足 |
| 310 | 2022-11-01 | [GHSA-rcc5-28r3-23rr](https://github.com/discourse/discourse/security/advisories/GHSA-rcc5-28r3-23rr) | high | U | 内部IPへの外部取得制限が不十分 |
| 311 | 2022-09-29 | [GHSA-6crr-3662-263q](https://github.com/discourse/discourse/security/advisories/GHSA-6crr-3662-263q) | high | A | テーマ編集APIの役割制限が不足 |
| 312 | 2022-09-29 | [GHSA-grvh-qcpg-hfmv](https://github.com/discourse/discourse/security/advisories/GHSA-grvh-qcpg-hfmv) | critical | O | 圧縮ファイルの展開先が逸脱しコード実行に波及 |
| 313 | 2022-08-10 | [GHSA-q2rg-m477-8wg7](https://github.com/discourse/discourse/security/advisories/GHSA-q2rg-m477-8wg7) | low | D | 招待メールの送信頻度制限が不徹底 |
| 314 | 2022-07-27 | [GHSA-m5w9-8gp8-2hrf](https://github.com/discourse/discourse/security/advisories/GHSA-m5w9-8gp8-2hrf) | medium | D | 有効化メールの送信頻度制限が不徹底 |
| 315 | 2022-07-27 | [GHSA-4ff8-3j78-w6pp](https://github.com/discourse/discourse/security/advisories/GHSA-4ff8-3j78-w6pp) | medium | O | 静的ファイルのエラー応答をプロキシが共有 |
| 316 | 2022-07-13 | [GHSA-5v84-cg7p-ghvx](https://github.com/discourse/discourse/security/advisories/GHSA-5v84-cg7p-ghvx) | medium | O | シリアライズ列の復元がコード実行に波及 |
| 317 | 2022-06-21 | [GHSA-rvp8-459h-282r](https://github.com/discourse/discourse/security/advisories/GHSA-rvp8-459h-282r) | high | B | 招待の対象メール・ドメインを受理時に未確認 |
| 318 | 2022-06-14 | [GHSA-5f4f-35fx-gqhq](https://github.com/discourse/discourse/security/advisories/GHSA-5f4f-35fx-gqhq) | low | P | ログイン必須サイトのバナー情報が露出 |
| 319 | 2022-06-03 | [GHSA-x7jh-mx5q-6f9q](https://github.com/discourse/discourse/security/advisories/GHSA-x7jh-mx5q-6f9q) | low | B | SSOサイトで招待時に承認を省略 |
| 320 | 2022-04-14 | [GHSA-8xx7-27hw-w44g](https://github.com/discourse/discourse/security/advisories/GHSA-8xx7-27hw-w44g) | high | O | Nokogiriが同梱するzlibのメモリ安全性 |
| 321 | 2022-04-14 | [GHSA-34xr-ff4w-mcpf](https://github.com/discourse/discourse/security/advisories/GHSA-34xr-ff4w-mcpf) | medium | P | カテゴリの権限構成を通常の閲覧者にも開示 |
| 322 | 2022-04-14 | [GHSA-46v9-3jc4-f53w](https://github.com/discourse/discourse/security/advisories/GHSA-46v9-3jc4-f53w) | high | O | クローラー向け応答を通常の匿名応答と混同 |
| 323 | 2022-04-07 | [GHSA-v4c9-6m9g-37ff](https://github.com/discourse/discourse/security/advisories/GHSA-v4c9-6m9g-37ff) | medium | P | カテゴリ表示時に非公開グループ名が混入 |
| 324 | 2022-03-24 | [GHSA-c3cq-w899-f343](https://github.com/discourse/discourse/security/advisories/GHSA-c3cq-w899-f343) | low | P | 活動エクスポートに制限付きカテゴリ名が残る |
| 325 | 2022-02-15 | [GHSA-22xw-f62v-cfxv](https://github.com/discourse/discourse/security/advisories/GHSA-22xw-f62v-cfxv) | medium | D | 外部ストリーム処理が終了せずメモリを消費 |
| 326 | 2022-01-13 | [GHSA-p63q-jp48-h8xh](https://github.com/discourse/discourse/security/advisories/GHSA-p63q-jp48-h8xh) | medium | B | メール招待で承認前のログインを許可 |
| 327 | 2022-01-14 | [GHSA-768r-ppv4-5r27](https://github.com/discourse/discourse/security/advisories/GHSA-768r-ppv4-5r27) | medium | P | グループ検索から非公開の所属情報が露出 |
| 328 | 2022-01-13 | [GHSA-jwww-46gv-564m](https://github.com/discourse/discourse/security/advisories/GHSA-jwww-46gv-564m) | low | P | 非公開プロフィールの自己紹介がメタ情報に残る |
| 329 | 2022-01-05 | [GHSA-mx3h-vc7w-r9c6](https://github.com/discourse/discourse/security/advisories/GHSA-mx3h-vc7w-r9c6) | low | P | 宛名候補に限定投稿の参加者が混入 |
| 330 | 2022-01-04 | [GHSA-59jr-pj65-qmvr](https://github.com/discourse/discourse/security/advisories/GHSA-59jr-pj65-qmvr) | high | D | 診断処理の負荷が共有環境に波及 |
| 331 | 2021-12-01 | [GHSA-pq2x-vq37-8522](https://github.com/discourse/discourse/security/advisories/GHSA-pq2x-vq37-8522) | low | A | 閲覧権喪失後も過去のタグ購読を許可 |
| 332 | 2021-12-01 | [GHSA-jq7h-44vc-h6qx](https://github.com/discourse/discourse/security/advisories/GHSA-jq7h-44vc-h6qx) | low | O | 単一選択の投票で重複投票を制約できない |
| 333 | 2021-12-01 | [GHSA-249g-pc77-65hp](https://github.com/discourse/discourse/security/advisories/GHSA-249g-pc77-65hp) | medium | O | 匿名キャッシュでJSONとHTMLの表現が混在 |
| 334 | 2021-11-22 | [GHSA-93jf-4c34-q2q3](https://github.com/discourse/discourse/security/advisories/GHSA-93jf-4c34-q2q3) | high | O | 双方向制御文字でソースの表示順と評価順が乖離 |
| 335 | 2021-11-15 | [GHSA-hf6r-mc9j-hf4p](https://github.com/discourse/discourse/security/advisories/GHSA-hf6r-mc9j-hf4p) | low | O | エラー応答が中継キャッシュに残る |
| 336 | 2021-11-15 | [GHSA-g9xm-f6q8-f2qw](https://github.com/discourse/discourse/security/advisories/GHSA-g9xm-f6q8-f2qw) | medium | B | 同一基盤内の別サイトでセッションを再利用可能 |
| 337 | 2021-10-20 | [GHSA-jcjx-pvpc-qgwq](https://github.com/discourse/discourse/security/advisories/GHSA-jcjx-pvpc-qgwq) | critical | O | SNS連携ライブラリの検証不備でコード実行 |
| 338 | 2021-09-27 | [GHSA-qvqx-2h7w-m479](https://github.com/discourse/discourse/security/advisories/GHSA-qvqx-2h7w-m479) | low | X | エラー表示で監視語からHTMLが混入 |
| 339 | 2021-09-20 | [GHSA-vm3x-w6jm-j9vv](https://github.com/discourse/discourse/security/advisories/GHSA-vm3x-w6jm-j9vv) | high | P | グループ私信の件名と参加者が受信箱に露出 |
| 340 | 2021-08-26 | [GHSA-xhmc-9jwm-wqph](https://github.com/discourse/discourse/security/advisories/GHSA-xhmc-9jwm-wqph) | low | X | カテゴリ名の描画でXSS |
| 341 | 2021-08-13 | [GHSA-gq2h-qhg2-phf9](https://github.com/discourse/discourse/security/advisories/GHSA-gq2h-qhg2-phf9) | medium | P | 配信メッセージに個人の既読状態が混入 |
| 342 | 2021-08-13 | [GHSA-9377-96f4-cww4](https://github.com/discourse/discourse/security/advisories/GHSA-9377-96f4-cww4) | low | B | メールアドレス削除後も確認トークンを再利用可能 |
| 343 | 2021-08-07 | [GHSA-v3v8-3m5w-pjp9](https://github.com/discourse/discourse/security/advisories/GHSA-v3v8-3m5w-pjp9) | high | X | ポップオーバーのツールチップ描画でXSS |
| 344 | 2021-07-27 | [GHSA-v6xg-q577-vc92](https://github.com/discourse/discourse/security/advisories/GHSA-v6xg-q577-vc92) | medium | P | 限定投稿の作成者情報が露出 |
| 345 | 2021-07-23 | [GHSA-4274-qrr7-mqm6](https://github.com/discourse/discourse/security/advisories/GHSA-4274-qrr7-mqm6) | high | O | 人気トピックRSSのクエリにSQLが混入 |
| 346 | 2021-07-15 | [GHSA-9x4c-29xg-56hw](https://github.com/discourse/discourse/security/advisories/GHSA-9x4c-29xg-56hw) | high | X | 動画プレビューの解析・表示でXSS |
