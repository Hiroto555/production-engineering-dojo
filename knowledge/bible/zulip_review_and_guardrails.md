# Zulipの本番レビューとCIガードレール

対象はローカルの `data/repos/zulip` の `f27ba4341658559ebe7e79c4fb66a2eb324ec0ae` と、`data/lab.sqlite` に収録されたZulipのマージ済みPR 300件。設定とドキュメントはこのコミット、レビューで示すファイルは各PRの差分を参照する。PE番号は [Wave 1 Gold Standard](</Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab/knowledge/records/PE-0001_to_PE-0010_wave1_gold.md>) に対応する。

## CIで失敗になる条件

- `Zulip CI` はプルリクエストで起動する。バックエンドの `./tools/lint --groups=backend --skip=gitlint,mypy` が、Python用の `semgrep-py` を実行する。`semgrep scan --error` により、対象ファイルでルールに一致するとLintステップが失敗する。固定版の設定はPythonの `ERROR` ルール30件で、ロックされたSemgrepは1.79.0。 [起動条件](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/.github/workflows/zulip-ci.yml#L5-L16) · [バックエンドLint](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/.github/workflows/zulip-ci.yml#L184-L188) · [Semgrepの起動](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/lint#L196-L210) · [固定バージョン](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/uv.lock#L5727-L5730)
- `custom_py` と `custom_nonpy` は、拡張子グループごとに `RuleList` を実行し、違反があれば `1` を返す。フロントエンドLintは `matrix.include_frontend_tests` の構成で動く。`web/third` の共通除外に加え、個別のパス・行・正規表現の除外がある。 [フロントエンドLint](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/.github/workflows/zulip-ci.yml#L148-L152) · [対象ファイルの選択](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/lint#L41-L74) · [カスタムチェックの戻り値](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/lint#L231-L245) · [共通除外](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/exclude.py#L1-L5)
- この調査は固定版の設定・起動コードの静的照合で、機械強制の範囲はLintステップの失敗まで。マージ時に必須となるチェックはGitHub側のルールセット・ブランチ保護に依存する。

### Semgrep

「Python」はLint対象の `.py` を指す。適用先と例外はYAMLの `paths` とマッチ条件に従う。

| 領域 | ルールID | 適用先・主な例外 | 検出条件と防ぐ問題 | 定義 |
| --- | --- | --- | --- | --- |
| DB移行 | `dont-import-models-in-migrations` | `**/migrations`。指定のヘルパー・既存ファイルを除外 | `zerver`、`analytics`、`confirmation` 系のimportを制限する。現行モデルへの依存で古い移行が壊れるのを防ぎ、履歴モデルは `apps.get_model()` で取得する。 | [90–121行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L90-L121) |
| DB移行 | `use-add_index` | `**/migrations`。列挙された既存移行を除外 | `AddIndex` と `AddIndexConcurrently` の直接呼び出しを検出し、環境に応じて並行作成を選べる `add_index` に寄せる。大規模テーブルの書き込み停止を抑える。 | [123–155行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L123-L155) |
| DB移行 | `use-remove_index` | `**/migrations`。指定の既存移行1ファイルを除外 | `RemoveIndex` と `RemoveIndexConcurrently` の直接呼び出しを検出する。`remove_index` に寄せ、ロックの強い削除を避けられるようにする。 | [157–168行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L157-L168) |
| DB移行 | `set-atomic-for-add_index-remove_index` | `**/migrations` | 上記ヘルパーの使用に対し、クラスの `atomic = False` または `atomic = not settings.MIGRATIONS_ADD_REMOVE_INDEXES_CONCURRENTLY` を要求する。並行索引操作をトランザクション内で実行して失敗するのを防ぐ。 | [170–190行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L170-L190) |
| DB移行 | `dont-make-batched-migration-atomic` | `**/migrations`。`BATCH_SIZE` があるパターン | `Migration` に `atomic = False` を要求する。索引用の設定値にかかわらず、バッチ更新が一つの長いトランザクションになるのを防ぐ。 | [300–317行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L300-L317) |
| DB・性能 | `limit-message-filter` | Python。`**/migrations/` を除外 | 指定された `realm`、`realm_id` 系または `id` 系の条件がない `Message.objects.filter()` を検出し、巨大なメッセージ表を無制限に走査しやすいクエリを抑える。 | [29–44行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L29-L44) |
| DB・性能 | `index-ordering-unusable-nulls-placement` | Python。`**/migrations/` を除外 | `Index` 内の `DESC NULLS LAST` 相当と `ASC NULLS FIRST` 相当を検出し、PostgreSQL既定の `ORDER BY` に索引の順序を使えない定義を抑える。 | [46–66行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L46-L66) |
| DB・性能 | `dont-use-empty-select_related` | Python | 引数なしの `select_related()`／`prefetch_related()` を検出する。参照先を明記させ、想定外の結合・関連取得を抑える。 | [68–75行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L68-L75) |
| DB・性能 | `exists-instead-of-count`、`exists-instead-of-count-not-zero` | Python | `count() == 0` や `count() > 0` など定義にある真偽判定を検出する。存在確認に `exists()` を使わせ、件数集計を省く。 | [363–385行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L363-L385) |
| DB・性能 | `iterator-all` | Python | `for … in Model.objects.all()` 形式を検出し、`.iterator()` を提案する。一回だけ走査する大きな結果集合のメモリ消費を抑える。 | [441–450行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L441-L450) |
| 並行処理 | `select-for-update-require-no-key` | Python | `select_for_update()` で `no_key=` の明示を要求する。必要なロック強度を判断させ、不要な外部キー参照側の待機を抑える。 | [452–460行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L452-L460) |
| 認可 | `dont-use-stream-objects-filter` | `zerver/views/` | `Stream.objects.filter()` の直呼び出しを検出し、`access_stream_by_*()` に寄せる。ビューでチャンネルのアクセス検査を飛ばす経路を抑える。 | [11–18行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L11-L18) |
| 認証・状態 | `confirmation-object-get` | Python。`get_object_from_key` 内と `zerver/tests/` を除外 | 確認キーを使う `Confirmation.objects.get()`／`.filter()` の直呼び出しを検出する。種別・期限・失効や使用済み状態の検査を共通経路に集約する。 | [285–298行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L285-L298) |
| データ整合性 | `change-user-is-active` | Python。ヘルパー本体と指定の既存移行1ファイルを除外 | `.is_active` の代入と `setattr` を検出する。所定の処理を通じ、購読側フラグとチャンネル購読者数を同じトランザクションで更新する。 | [268–283行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L268-L283) |
| SQL注入 | `sql-format` | Python。指定の既存移行1ファイルを除外 | `execute()`、`psycopg2.sql.SQL()`、`RunSQL` の対象引数で、f-string・`.format()`・連結によるSQL組み立てを検出する。 | [204–235行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L204-L235) |
| HTML・XSS | `html-format` | Python | f-string・`.format()`・連結の結果を `markupsafe.Markup()` に渡す定義済みパターンを検出する。データをHTMLとして誤って信頼する経路を抑える。 | [192–202行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L192-L202) |
| API入力 | `typed_endpoint_without_keyword_only_param` | Python。定義に一致する `@typed_endpoint` | キーワード専用引数がある形を要求し、入力なしには `@typed_endpoint_without_parameters` を案内する。HTTP入力としてパースする引数を明確にする。 | [319–338行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L319-L338) |
| API入力 | `dont-nest-annotated-types-with-param-config` | Python。`ApiParamConfig` を含む関数引数型 | パラメータ設定を含む注釈の誤った入れ子を検出する。`Optional` の外側に `Annotated` を置き、リクエストパーサーが設定を読める位置に保つ。 | [340–361行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L340-L361) |
| API・ファイル | `use-wrapped-mimetypes` | Python。`zerver/lib/mime_types.py` を除外 | 指定の `mimetypes.guess_*` 呼び出しを共通モジュールに寄せ、`EXTRA_MIME_TYPES` の適用漏れを防ぐ。 | [77–88行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L77-L88) |
| API・URL | `urlparse` | Python | `urlparse`、`urlunparse`、`ParseResult` を検出する。URLを分解・再構成するAPIを `urlsplit` 系にそろえる。 | [420–427行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L420-L427) |
| 実行時互換性 | `deprecated-render-usage` | Python | `render_to_response()` を検出し、`render()` に寄せる。廃止されたDjango APIへの依存を抑える。 | [5–9行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L5-L9) |
| 国際化 | `translated-format-lazy`、`translated-positional-field` | Python | `gettext_lazy()` の即時書式化と翻訳文字列の位置プレースホルダーを検出する。翻訳の遅延評価と、翻訳側の引数順の自由を保つ。 | [237–255行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L237-L255) |
| 時間・テスト | `timedelta-positional-argument` | Python。`timedelta(0)` など定義済みの例外 | 単位を表すキーワードがない呼び出しを検出する。日・秒・分などの意図の読み違いを抑える。 | [393–407行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L393-L407) |
| 時間・テスト | `time-machine-travel-specify-tick`、`time-machine` | Python | `time_machine.travel()` の `tick` 省略と、特定の `timezone_now` モックを検出する。時計が進むかどうかを明示し、テストで時間の扱いをそろえる。 | [20–27行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L20-L27) · [409–418行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L409-L418) |
| 保守補助 | `functools-partial`、`percent-formatting`、`argparse-redundant-str` | Python | 型安全な `partial` ラッパーへの誘導、対象の `%` 書式の統一、`argparse` の冗長な `type=str` の検出。 | [387–391行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L387-L391) · [257–266行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L257-L266) · [429–439行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/semgrep-py.yml#L429-L439) |

ロック強度の選択、索引ヘルパーの設定分岐、確認キーやユーザー状態の整合性は、それぞれの実装・設計文書で確認できる。Zulip Cloudの移行ガイドは、段階リリース中に古いコードと新しいコードが同じスキーマで動くことも求める。 [ロールアウト時の互換性](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/docs/subsystems/schema-migrations.md#L33-L60) [行ロック](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/docs/subsystems/database-concurrency.md#L56-L99) · [索引ヘルパー](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/zerver/lib/migrate.py#L146-L165) · [履歴モデル](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/docs/subsystems/schema-migrations.md#L417-L435) · [確認キー](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/confirmation/models.py#L85-L136) · [ユーザー状態](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/zerver/actions/users.py#L261-L274)

### カスタムLinter

定義は `tools/linter_lib/custom_check.py` の `RuleList`。各チェックはパターンと説明文で定義されているため、表では実際のルール群名と検出対象で特定する。

| 領域 | ルール群・検出対象 | 適用先・主な例外 | 防ぐ問題 | 定義 |
| --- | --- | --- | --- | --- |
| 認証 | `python_rules` の `@login_required` | `.py` | Zulipで非対応のデコレータを検出し、`@zulip_login_required` に誘導する。 | [275–280行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L275-L280) |
| 認可 | `python_rules` の `Message.objects.get` | `.py`。`zerver/tests` と指定の管理コマンドを除外 | メッセージ取得を `access_message()` に誘導し、取得時のアクセス検査の迂回を抑える。 | [377–386行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L377-L386) |
| 認可 | `python_rules` の `Stream.objects.get`／`get_stream(` | 前者は `zerver/views/`、後者は `zerver/views/` と `zerver/actions/` | チャンネル取得を `access_stream_by_*()` に誘導し、経路ごとの認可漏れを抑える。 | [387–396行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L387-L396) |
| 権限状態 | `python_rules` の `.is_realm_admin`／`.is_guest` への直接代入 | `.py`。指定の移行・テストを除外 | 権限属性の更新を `do_change_user_role` に集約する。 | [459–474行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L459-L474) |
| 並行処理 | `python_rules` の `user_profile.save()` | `.py`。テストと指定の既存箇所を除外 | `update_fields` を明示し、別処理が更新した属性を古いインスタンスの値で上書きするリスクを下げる。 | [281–297行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L281-L297) |
| 並行処理 | `python_rules` の引数なし `transaction.atomic()` など | `.py`。指定の移行ディレクトリ・行を除外 | 引数なし呼び出し、行末の `transaction.atomic`、`savepoint=True` を拾い、`durable=True`／`savepoint=False` の明示に誘導する。意図しないsavepointを抑える。 | [479–517行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L479-L517) |
| HTML・XSS | `js_rules` のjQuery `.html()` | `.cjs`、`.js`、`.ts`。指定パスと引数の書き方を除外 | HTML挿入箇所を絞り、テキスト用途の `.text()` と、テンプレートで処理済みのHTMLを使い分けさせる。 | [117–119行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L117-L119) · [146–157行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L146-L157) |
| HTML・XSS | `js_rules`／`html_rules` のTippy `allowHTML` | 上記JS系と `.hbs`／`.html`。HTMLの指定ファイルを除外 | HTML文字列をツールチップへ直接渡す指定を検出し、`DocumentFragment` やテンプレート経由に寄せる。 | [229–232行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L229-L232) · [765–777行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L765-L777) · [822–825行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L822-L825) |
| HTML・XSS | `html_rules` の未引用属性 | `.hbs`／`.html`。URLテンプレートなどの指定パターンを除外 | テンプレート変数を属性に入れる際の引用漏れを拾い、属性境界の崩れを抑える。 | [616–627行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L616-L627) |
| HTML・依存 | `html_rules` の外部URLを指す `<script src>` | `.hbs`／`.html` | 外部CDNからのスクリプト直読みを検出し、外部配信への暗黙の依存を抑える。 | [661–668行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L661-L668) |
| HTML・実行境界 | `html_rules` のインラインイベント、`handlebars_rules` の `<script` | 前者は `.html`／`.hbs` の指定例外付き、後者は `.hbs` | イベント処理やスクリプトをテンプレートへ埋め込む書き方を検出し、実行コードをJSモジュールに置かせる。 | [711–725行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L711-L725) · [774–781行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L774-L781) |
| API・通信 | `js_rules` の `$.get`／`$.post`／`$.patch`／`$.delete`／`$.ajax` | `.cjs`、`.js`、`.ts`。`web/src/channel.ts` など指定の通信モジュールを除外 | アプリ内AJAXを `channel` モジュールに集約し、共通の通信処理を経由させる。 | [195–209行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L195-L209) |
| API・エラー | `python_rules` の `JsonableError` の引数 | `.py`。テスト・開発用ビューを除外 | 動的文字列や未翻訳のリテラルを使う特定の形を拾い、翻訳可能な利用者向けエラーへ誘導する。 | [360–370行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L360-L370) |
| デプロイ境界 | `jinja2_rules` の `dev-` エントリーポイント | `.html`。`templates/zerver/development/` を除外 | 開発用のエントリーポイントが通常のテンプレートに混入するのを防ぐ。 | [822–839行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L822-L839) |
| デプロイ境界 | `puppet_rules` の `zulip::profile`／`zulip::base` と `kandra` の同種参照 | `.pp`。プロファイルなど指定のマニフェストを除外 | Puppetマニフェストの抽象化の依存方向を守らせる。 | [939–961行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L939-L961) |
| テスト | `python_rules` の `self.client.get()` などと、mockの `.called*()` など | `.py` | 共通のHTTPテストラッパーを使わせ、`assert_` が欠けて検証しない呼び出しを拾う。 | [371–376行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L371-L376) · [475–478行](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/linter_lib/custom_check.py#L475-L478) |

カスタムルールには `good_lines`／`bad_lines` として許容例と違反例を添えられる。Zulipの自動テストはそれらを実際の `RuleList` で照合し、除外ファイルの存在も確認する。 [カスタムルールのテスト](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/tests/test_zulint_custom_rules.py#L15-L68)

## レビューガイドが求める判断

- 元のIssueと合意した仕様に照らし、要求の取りこぼし、仕様が変わった理由、別の変更に回す範囲をレビューできるようにする。 [code-reviewing.md](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/docs/contributing/code-reviewing.md#L59-L88)
- ビューなど機密性の高い経路ではセキュリティを重点的に確認する。移行・後方互換性・既存機能との組み合わせ・依存追加のコスト・性能・API差分を追い、入力エラーは利用者が対処できる形にする。 [設計](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/docs/contributing/code-reviewing.md#L117-L126) · [エラー処理](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/docs/contributing/code-reviewing.md#L158-L179)
- CI通過に加え、誤入力・エラー条件・競合など変更で生じ得る失敗をテストする。UIは権限の有無や既存機能との組み合わせを手動で検証し、実施内容をPRに残す。 [自動テスト](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/docs/contributing/code-reviewing.md#L128-L146) · [テスト設計](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/docs/contributing/code-reviewing.md#L181-L217) · [手動テストの観点](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/docs/contributing/code-reviewing.md#L269-L304)
- 各コミットは検証できる一つの変更に絞り、機能を支えるリファクタリングは先に置く。変更理由と影響範囲が追える順番にし、レビュー前に変更全体を自己点検する。 [コミット構成](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/docs/contributing/code-reviewing.md#L98-L108) · [reviewable-prs.md](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/docs/contributing/reviewable-prs.md#L48-L94) · [セルフレビューとCI](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/docs/contributing/reviewable-prs.md#L126-L149)

## 実PRの差し戻し判断10選

上位25件のレビューから、人間のレビュアーが本番リスクや設計・テストの妥当性を問い直した指摘を選んだ。括弧内はSQLiteに保存されたレビューの状態。`COMMENTED` は通常コメント、`CHANGES_REQUESTED` はGitHub上の正式な変更要求を示す。

### 1. バッチ移行のトランザクション境界を保つ

**#39642**　`mateuszmandera`（`COMMENTED`）　`zerver/migrations/0244_message_copy_pub_date_to_date_sent.py`、`tools/semgrep-py.yml`

索引操作の `atomic` を一律に設定連動にすると、`copy_pub_date_to_date_sent` のバッチが移行全体の一つのトランザクションに入ると指摘した。独立した理由で非atomicの移行には `atomic = False` を残すよう求めた。また、二種の禁止呼び出しのORに `patterns` を使った暫定ルールが片方だけのケースを拾わず、`pattern-either` が必要だと指摘した。 [移行の指摘](https://github.com/zulip/zulip/pull/39642#discussion_r3546121965) · [検出条件の指摘](https://github.com/zulip/zulip/pull/39642#discussion_r3552641514) · [バッチルールの例外への指摘](https://github.com/zulip/zulip/pull/39642#discussion_r3564625366)

**普遍教訓**　移行ごとにコミット境界が必要な理由を確認する。禁止形式が複数あるCIルールは、それぞれ単独で検出できることを検証する。

### 2. 冪等性をテナント境界と競合の順序で設計する

**#40238**　`abdelrahman725`（`CHANGES_REQUESTED`）　`zerver/models/idempotent_requests.py`、`zerver/lib/idempotency.py`

冪等性レコードと索引に `realm` を加えるよう要求した。さらに、ビューで行を取得したあとに先行要求がコミット済みになる場合や、清掃ジョブが行を消す場合を挙げ、行の存在と要求の完了を区別した説明を求めた。取得後の競合で既存結果を返す分岐と、通常の再送経路は別々のテストで扱われている。 [テナント境界の指摘](https://github.com/zulip/zulip/pull/40238#discussion_r4148766822) · [競合経路の指摘](https://github.com/zulip/zulip/pull/40238#discussion_r4150896966)

**普遍教訓**　冪等性キーをテナントと操作主体にひも付ける。処理中・完了・期限切れを定義し、初回と再送の実行順が交差するテストを持つ。

### 3. 外部ID連携の衝突をログイン境界で扱う

**#38579**　`sahil839`（`COMMENTED`）　`zproject/backends.py`、`zerver/tests/test_auth_backends.py`

IdPでアカウントを作り直すと、同じメールアドレスでも異なる `sub` になり、既存の連携と衝突して `IntegrityError` が起きる可能性を指摘した。発行者 `iss` を変えても同じ外部IDと誤認しないテストも求めた。著者は衝突処理を追加し、ログインと明示的なLDAP同期では再ひも付けの扱いを分ける理由を説明した。 [ID衝突](https://github.com/zulip/zulip/pull/38579#discussion_r4344176216) · [発行者のテスト](https://github.com/zulip/zulip/pull/38579#discussion_r4344211711) · [LDAP同期の判断](https://github.com/zulip/zulip/pull/38579#discussion_r4370023172)

**普遍教訓**　外部IDは発行者と主体の組で扱う。既存の連携と衝突した場合は通常のログインを安全側で止め、利用者・運用者が対応できるエラーに変換する。

### 4. PATCHの検証を最初の副作用より前に置く

**#40495**　`sahil839`（`COMMENTED`）　`zerver/views/users.py`、`zerver/tests/test_bots.py`

Bot種別と複数の設定値の検証を、最初の更新より前に呼ぶ関数へ移すよう求めた。`service_interface` もそこで検証し、その項目だけが不正なリクエストをテストする。作成時は更新時と受理条件が異なるため、関数は更新APIの範囲で使うと確認した。 [更新前の検証](https://github.com/zulip/zulip/pull/40495#discussion_r4477693651) · [異常系テスト](https://github.com/zulip/zulip/pull/40495#discussion_r4521988524)

**普遍教訓**　入力の型・項目間依存を境界で確定させてから保存する。作成と部分更新では、それぞれの受理条件と未指定項目の扱いを明示する。

### 5. 繰り返す要求が外部I/Oとキュー負荷を増幅するかを見る

**#38630**　`abhigyank`、`amanagr`（ともに `COMMENTED`）　`zerver/actions/message_send.py`、`api_docs/unmerged.d/ZF-4c56a7.md`

入力中の下書きプレビューで同じURLを繰り返し取得しないよう、キュー投入前に短いTTLの処理中マーカーを確認する案が出た。レビュー中の著者回答では、60秒のマーカーと、二度目のプレビューで新たにキュー投入しないことを確かめるテストを追加した。別の指摘では、既存API制限の下で利用者が毎分何件のイベントを積めるかの確認と、イベント発行に `send_event_on_commit` を使う理由の検討が求められた。 [重複投入](https://github.com/zulip/zulip/pull/38630#discussion_r3528669078) · [著者の対応](https://github.com/zulip/zulip/pull/38630#discussion_r3540145692) · [イベント量](https://github.com/zulip/zulip/pull/38630#discussion_r3829591126) · [コミット後の発行](https://github.com/zulip/zulip/pull/38630#discussion_r3829572643)

**普遍教訓**　リクエスト数から生まれるバックグラウンド処理量を見積もる。重複実行を抑え、失敗後に再試行できる期限と、イベントを出すタイミングを決める。

### 6. クエリ最適化でDBドライバと比較の意味を変えない

**#39619**　`benprew`（`CHANGES_REQUESTED`）　`zerver/actions/message_edit.py`

複数SQL文を一度に発行した場合の動作がpsycopg 2と3で異なるとして、一つのトランザクション内でクエリを分けるよう要求した。また、Pythonの大文字変換とPostgreSQLの変換にはUnicodeで差が出ると指摘した。著者は後者をDB側の式に寄せ、既存の大文字小文字を区別しない照合を維持したと報告した。 [ドライバ互換性](https://github.com/zulip/zulip/pull/39619#discussion_r4146927973) · [文字比較](https://github.com/zulip/zulip/pull/39619#discussion_r4146825120)

**普遍教訓**　クエリ件数の削減は、対応ドライバでの動作・トランザクション境界・照合結果の等価性を確認して評価する。

### 7. 回帰テストを修正前のコードに当てる

**#39982**　`evykassirer`（`COMMENTED`）　`web/e2e-tests/copy-messages.test.ts`

E2Eテストが `main` でも通ることを確認した。選択範囲の開始点を対象のヘッダ内へ変更すると、修正前は失敗し、変更ブランチで成功した。また、ChromiumではFirefox向けの複数選択範囲の処理を通れない可能性を挙げ、対象処理を外しても通るテストは削除するよう求めた。 [修正前後の実行結果](https://github.com/zulip/zulip/pull/39982#discussion_r3836709607) · [ブラウザ別の検証](https://github.com/zulip/zulip/pull/39982#discussion_r4181684668)

**普遍教訓**　回帰テストの入力は実際の不具合経路を通し、修正前に失敗することを確認する。実行環境の機能がテストの前提を満たすか確かめる。

### 8. APIの成功フラグを実際の副作用に結び付ける

**#38601**　`prakhar1144`、`Yogesh-Shivaji365`（ともに `COMMENTED`）　`zerver/views/streams.py`

権限者による一括購読解除で、上限を超えると通知が省略される挙動をAPI仕様に書くよう求めた。次に、通知しない本人やBotを上限計算に含めると送信対象が抑止される点と、本人の解除だけで `messages_sent_to_removed_subscribers: true` が返る点を指摘した。著者は対象を絞った後に上限を評価し、送信関数の戻り値をレスポンスに使った。 [API上の上限](https://github.com/zulip/zulip/pull/38601#discussion_r3272008328) · [上限の母数](https://github.com/zulip/zulip/pull/38601#discussion_r3597551812) · [成功フラグ](https://github.com/zulip/zulip/pull/38601#discussion_r3597532513)

**普遍教訓**　上限は実際の副作用の対象で数える。レスポンスとAPI仕様には、副作用の実績や省略条件を同じ意味で示す。

### 9. 正常な回復が閾値を超える場合を試す

**#39683**　`evykassirer`（`COMMENTED`）　`web/src/list_widget.ts`

再描画へのフォールバックで `meta.offset > 0` なら `blueslip.error` で報告する案を出した。著者は、並べ替え直後に隣接行がまだ挿入されていない正常なケースでも正のoffsetで再描画が起きると、テストで確認した。このコードベースの `blueslip.error` はSentryに例外を送るため、その条件では正常動作までエラー報告の対象になる。 [閾値案](https://github.com/zulip/zulip/pull/39683#discussion_r4191195400) · [テストで確認した反例](https://github.com/zulip/zulip/pull/39683#discussion_r4192065708) · [エラー報告の実装](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/web/src/blueslip.ts#L93-L108)

**普遍教訓**　発報条件は利用者影響や本来の不変条件の違反に結び付ける。正常に回復する入力でも閾値を横切るか、導入前に検証する。

### 10. 認可を担う層とキャッシュの責務を分ける

**#40895**　`sahil839`（`COMMENTED`）　`zerver/actions/message_edit.py`、`zerver/lib/mention.py`

クエリ削減案が閲覧権限のないメッセージIDを含み、IDだけでも過去のメッセージの存在が伝わると指摘した。権限を検査しないメンション取得補助では呼び出し元が検査を担うことを明記させ、利用者向けの最新メッセージ取得は呼び出し元に置き、`MentionBackend` の役割をトピックキャッシュの更新に絞るよう求めた。著者はIDを含む変更案をこのPRから外し、追加したヘルパーも削除した。 [IDの公開範囲](https://github.com/zulip/zulip/pull/40895#discussion_r4822025257) · [認可の責任](https://github.com/zulip/zulip/pull/40895#discussion_r4821803520) · [層分離の指摘](https://github.com/zulip/zulip/pull/40895#discussion_r4823827447)

**普遍教訓**　取得結果を公開する層に認可の責任を明示する。キャッシュや最適化でも、IDを含む返却データすべてに同じ可視性を適用する。

### 監視閾値の補助事例（PE-0010）

**#39985**（集計値10件、上位25件のカットライン14件）で、`mateuszmandera` は `scripts/lib/check_rabbitmq_queue.py` の高遅延キュー向け閾値を、警告6時間・重大12時間から警告3時間・重大6時間へ見直し、ノイズが多ければ観測して調整するよう提案した。固定版は「現在のキュー件数 × 直近の平均処理時間」で消化時間を見積もり、3時間超で `WARNING`、6時間超で `CRITICAL` とする。30分ジョブ1件を通常、同条件の25件を重大とするテストもある。 [閾値のレビュー](https://github.com/zulip/zulip/pull/39985#discussion_r4284287362) · [閾値の実装](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/scripts/lib/check_rabbitmq_queue.py#L60-L86) · [判定式](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/scripts/lib/check_rabbitmq_queue.py#L118-L140) · [テスト](https://github.com/zulip/zulip/blob/f27ba4341658559ebe7e79c4fb66a2eb324ec0ae/tools/tests/test_check_rabbitmq_queue.py#L34-L48)

### 上位25件の抽出記録

```sql
SELECT number, title, review_comments_count, reviews_json
FROM pull_requests
WHERE repo_id = 'zulip'
ORDER BY review_comments_count DESC, number DESC
LIMIT 25
```

同数の場合はPR番号の降順。25位と同じ14件のPRは #39735 と #38850 で、この順序では #39735 が入る。収集コードは各PRのレビューを先頭15件、各レビューのインラインコメントを先頭10件まで取得し、レビュー本文とコメント本文は各1,200文字まで保存する。`review_comments_count` は取得したレビュー内の `totalCount` の合計。上位25件では保存済みの空欄でないレビュー本文50件、インラインコメント497件を読み、#39683の保存上限による差分3件を、同じレビューに属する公開コメントで照合して補った。件数の順位はSQLiteの保存値を使用した。 [収集クエリ](</Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab/src/ingest_github.py:19>) · [保存処理](</Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab/src/ingest_github.py:135>) · [#39683のレビュー](https://github.com/zulip/zulip/pull/39683)

| 順位 | PR | 集計値 | 保存本文 | 保存インライン |
| ---: | ---: | ---: | ---: | ---: |
| 1 | #39683 | 32 | 3 | 29 |
| 2 | #40499 | 25 | 1 | 25 |
| 3 | #40386 | 24 | 1 | 24 |
| 4 | #38601 | 24 | 4 | 24 |
| 5 | #40495 | 23 | 1 | 23 |
| 6 | #39982 | 23 | 2 | 23 |
| 7 | #37972 | 22 | 3 | 22 |
| 8 | #39642 | 21 | 1 | 21 |
| 9 | #38630 | 21 | 3 | 21 |
| 10 | #40400 | 20 | 3 | 20 |
| 11 | #40311 | 20 | 3 | 20 |
| 12 | #39316 | 20 | 2 | 20 |
| 13 | #39307 | 20 | 3 | 20 |
| 14 | #38579 | 20 | 2 | 20 |
| 15 | #37607 | 19 | 1 | 19 |
| 16 | #37301 | 19 | 3 | 19 |
| 17 | #40238 | 18 | 0 | 18 |
| 18 | #39619 | 18 | 1 | 18 |
| 19 | #35281 | 18 | 2 | 18 |
| 20 | #39986 | 17 | 1 | 17 |
| 21 | #40895 | 16 | 2 | 16 |
| 22 | #40142 | 16 | 1 | 16 |
| 23 | #40098 | 15 | 0 | 15 |
| 24 | #39835 | 15 | 4 | 15 |
| 25 | #39735 | 14 | 3 | 14 |
| 合計 | 25件 | 500 | 50 | 497 |
