# Production Engineering Knowledge Records — Wave 1 Gold Standard (PE-0001 〜 PE-0010)

一次証拠（実リポジトリ・Commit SHA・PR URL・GHSA ID・実Diff・Reviewコメント）に基づく厳選10事例。
後続の **Jev / OpenAI Decisions API パイロット評価の正解基準（Gold Standard）** としても使用する。

---

## PE-0001：認証関数の `await` 忘れによる全面認証バイパス＋TUS後続リクエスト認可漏れ
- **領域**: `Authentication` / `Authorization` / `Multi-tenancy` / `Billing・Quota`
- **重要度 / 必須度**: Critical / **P0（公開前必須）**
- **出典**: `papermark/papermark` [PR #2096](https://github.com/papermark/papermark/pull/2096) / Merge SHA `c322c1a178536c3b0348524b0e8865812891e819` / `pages/api/file/tus/[[...file]].ts`
- **何が問題だったか**:
  - `const session = getServerSession(req, res, authOptions);` に `await` が抜けており、`session` は常に `Promise`（truthy）になっていた。結果 `if (!session)` が絶対に発火せず、未認証ユーザーがS3へファイルアップロード可能だった。
  - 加えて、TUSアップロードの後続リクエスト（`HEAD`/`PATCH`/`DELETE`）に対するチーム所属認可、課金停止チェック、ドキュメント数・サイズ上限チェックが欠落していた。
- **Vibe Coderがやりがちな実装（Before）**:
  ```ts
  export default function handler(req, res) {
    const session = getServerSession(req, res, authOptions); // await漏れ → Promiseはtruthy
    if (!session) return res.status(401).end();
    return tusServer.handle(req, res);
  }
  ```
- **本番レベルの解決設計（After）**:
  1. `await getServerSession(...)` し、`session?.user?.id` という **プリミティブ値** の存在を明示チェック。
  2. `onUploadCreate` で `teamId` のメンバーシップ、`isTeamPausedById`、ドキュメント数上限、サイズ上限を検証。
  3. `onIncomingRequest` で後続 `HEAD`/`PATCH`/`DELETE` の `uploadId` から `teamId` を復元し、チーム所属を再検証。
- **Reviewer（CodeRabbit）の2段目指摘**:
  - `metadata.contentType` はクライアント制御値のため、MIME偽装でサイズ上限バケットをすり抜けられる。サーバー側での拡張子許可リストまたはマジックバイト検査が必要。
- **検証テスト**: 未認証・別チームユーザー・課金停止チーム・クォータ超過・`PATCH`/`DELETE` 直接呼び出しがすべて `401`/`403`/`413` になる結合テスト。
- **普遍原則**: **認証・認可判定にオブジェクトの truthiness（`if (session)`）を使わず、解決済みの非空 `userId` を検証する。また、マルチステッププロトコル（TUS/分割アップロード等）は作成時だけでなく全HTTPメソッドで認可を再検証する。**

---

## PE-0002：OIDC `email_verified` の文字列 `"false"` を truthy 誤認する認証バイパス
- **領域**: `Authentication` / `Input Validation` / `Third-Party Integration`
- **重要度 / 必須度**: High〜Medium / **P0（外部SSO/OIDC導入時必須）**
- **出典**: `zulip/zulip` [GHSA-gfjf-c5f3-846x](https://github.com/zulip/zulip/security/advisories/GHSA-gfjf-c5f3-846x) (2026-12-08) / `zproject/backends.py`
- **何が問題だったか**:
  - OIDC仕様では `email_verified` は boolean のはずだが、Amazon Cognito 等の非準拠IdPは文字列 `"false"` を返す。
  - Pythonで `if not email_verified:` 等と評価すると、空でない文字列 `"false"` は **truthy** となり、未検証メールアドレスでアカウント乗っ取りログインが成立した。
- **普遍原則**: **外部プロバイダ（IdP/Webhook/API）は仕様通りに型を返すと信用してはならない。セキュリティ判定の真偽値は必ず厳格比較（`value is True` / `value === true`）または厳格スキーマ検証でパースする。**（PE-0001 と言語を超えて同根）

---

## PE-0003：ISRキャッシュと権限変更の非同期レースによる機密ファイル一覧の露出
- **領域**: `Caching` / `Authorization` / `Concurrency`
- **重要度 / 必須度**: High / **P0（キャッシュ導入時必須）**
- **出典**: `papermark/papermark` [PR #2127](https://github.com/papermark/papermark/pull/2127) / Merge SHA `f145ef9643b3db6d3ac11ef152024b345f628d6d` / `lib/api/links/revalidate.ts`
- **何が問題だったか**:
  1. `POST /api/links` で `permissionGroupId` 未設定のままリンク作成 → ISRキャッシュが「全ファイル表示」で生成。
  2. 直後の `POST .../permission-groups` で権限制限を設定したが **ISR再検証が呼ばれず**、アクセス権を絞ったはずの共有リンクで全ファイル一覧が見え続けた。
- **本番レベルの解決設計（After）**:
  - 権限グループの作成・更新・削除・適用時すべてから `revalidateLinksForPermissionGroup(permissionGroupId)` を呼び、紐づく全アクティブリンクのキャッシュを並列パージ。
- **Reviewer（GitHub Code Scanning）の追加指摘**:
  - ログ出力のフォーマット文字列にユーザー由来IDを直接渡さないよう注意。
- **普遍原則**: **「権限・アクセス制御が絡む画面」にキャッシュ（ISR/CDN/Redis）を載せる場合、権限変更の全ミューテーション経路にキャッシュ無効化を強制組み込みするか、そもそも認可フィルタ後のデータだけを非キャッシュ経路で取得する。**

---

## PE-0004：外部HTTP I/O 前にDBコネクションを解放しないことによるプール枯渇
- **領域**: `Database` / `Performance` / `Reliability`
- **重要度 / 必須度**: High / **P0（ワーカー/外部API連携があるSaaS）**
- **出典**: `healthchecks/healthchecks` Commit `a463daa77584fd29e2667f1d3781ca9313616910` (2024-08-31) / `hc/api/transports.py`
- **何が問題だったか**:
  - 外部Webhook呼び出しは20秒以上かかることがある。その間ワーカーがDBコネクションを握り続けると、ワーカー数を増やしてもDB接続プールが即座に枯渇してサービス全体が詰まる。
- **本番レベルの解決設計（After）**:
  - 必要なDB読み取り・テンプレート展開をすべて終えた直後、HTTPリクエスト直前に `close_old_connections()` を呼んでDB接続をプールに返却する。
  - テスト実行時はトランザクションが壊れるため `if not connection.in_atomic_block:` またはテストでのパッチで保護。
- **普遍原則**: **外部ネットワークI/O（LLM API・Webhook・S3・決済API）を叩く間は、DBトランザクションもDBコネクションも保持しない。DB操作 → 接続解放 → 外部I/O → 必要なら再接続して結果保存、の順序を徹底する。**

---

## PE-0005：外部ストレージ（S3）障害時のサーキットブレーカーによるカスケード障害防止
- **領域**: `Reliability` / `Fault Tolerance` / `Timeout`
- **重要度 / 必須度**: High / **P1（外部依存を持つ全サービスで重要）**
- **出典**: `healthchecks/healthchecks` Commit `b5d4f2aa74a50afefe3807354d07e97978a96eea` (2025-01-13) / `hc/api/models.py`, `hc/lib/s3.py`
- **何が問題だったか**:
  - S3が10分間障害になると、ログ本文取得APIを叩くたびに各Webワーカーが `S3_TIMEOUT` 秒間ハングし、リクエストバックログが溢れて **S3と無関係なメイン機能まで全滅（5xx）** する。
- **本番レベルの解決設計（After）**:
  - 既存の `TokenBucket` テーブルを転用し、直近1分間にS3エラーが3回超発生したら `s3_is_healthy()` を `False` にして `GetObject` 自体を呼ばず即 `503` を返す（Fail Fast）。
  - 他の機能（Ping受信・アラート送信）を完全に生かし続ける。
- **普遍原則**: **外部依存（S3/LLM/外部API）のタイムアウト設定だけでは不十分。連続障害時に「即失敗して他機能を守る（Circuit Breaker / Fail Fast）」仕組みがないと、1つの副次機能の障害でワーカー全体が共倒れする。**

---

## PE-0006：RDBの原子的UPDATE（CAS）による分散重複実行防止＋Poison Pill隔離
- **領域**: `Concurrency` / `Idempotency` / `Reliability`
- **重要度 / 必須度**: High / **P0（非同期ジョブ・通知・定期処理）**
- **出典**: `healthchecks/healthchecks` `hc/api/management/commands/sendalerts.py:105-177`
- **何が問題だったか**:
  1. 複数ワーカーが同じ未処理イベントを `SELECT` すると、通知が二重送信される。
  2. 壊れたデータ1件で例外が出るたびに先頭から再取得すると、全ワーカーが同じ1件で無限クラッシュループ（Poison Pill）に陥る。
- **本番レベルの解決設計（After）**:
  ```python
  # 1) CASによる原子的クレーム（別ワーカーが先に更新していれば 0 になる）
  num_updated = Flip.objects.filter(id=flip.id, processed=None).update(processed=now())
  if num_updated != 1:
      return True

  # 2) 例外時のPoison Pill退避
  try:
      status = check.get_status()
  except Exception:
      q.update(alert_after=now() + td(hours=1))
      raise
  ```
- **普遍原則**: **「読んでから書く（SELECT → UPDATE）」は並行実行で壊れる。`WHERE 期待状態` 付きの原子的 `UPDATE` の影響行数（`== 1`）で所有権を確定させ、失敗したジョブは即再試行せずバックオフ/退避させてクラッシュループを断つ。**

---

## PE-0007：Webhookヘッダ展開時の CRLF（HTTP Header Injection）防御
- **領域**: `Security` / `Input Validation`
- **重要度 / 必須度**: Medium〜High / **P0（ユーザー定義Webhook/外部HTTP送信機能）**
- **出典**: `healthchecks/healthchecks` Commit `ff4fba48c035d799de9bc843084eddb418bbb37f` (2026-10-28) / `hc/integrations/webhook/transport.py`
- **何が問題だったか**:
  - ユーザーが入力したチェック名に `Hello\r\nX-Injected-Header: Evil` を含めると、`X-Foo: $NAME` の展開結果が改行ごと `libcurl` に渡され、任意のHTTPヘッダを注入できた。
- **本番レベルの解決設計（After）**:
  - ヘッダ値展開時に `result.replace("\r", " ").replace("\n", " ")` を強制し、回帰テスト `test_webhooks_replace_cr_lf_in_headers` を追加。
- **普遍原則**: **ユーザー入力をHTTPヘッダ・メールヘッダ・ログ・URL・コマンドへ展開する際は、下位ライブラリが自動無害化してくれると仮定せず、改行文字（`\r`, `\n`）や制御文字を明示的に除去・拒否する。**

---

## PE-0008：アップロード物とシステム内部メタデータのストレージ境界混在によるRCE級脆弱性
- **領域**: `Security` / `File Upload` / `Architecture`
- **重要度 / 必須度**: Critical / **P0（ファイルアップロード実装時必須）**
- **出典**: `zulip/zulip` [GHSA-f7qf-999g-f6h9](https://github.com/zulip/zulip/security/advisories/GHSA-f7qf-999g-f6h9) (2026-11-19) / [GHSA-m6r3-3498-4vwm](https://github.com/zulip/zulip/security/advisories/GHSA-m6r3-3498-4vwm) (2026-12-08)
- **何が問題だったか**:
  - ローカルストレージ利用時、ユーザーアップロードデータとアップロードサーバー（`tusd`）の信頼された内部メタデータファイルが同一ディレクトリに配置されていたため、ユーザーが内部メタデータを偽装アップロードし、サーバー上の任意ファイル読取・追記・削除が可能だった。
- **普遍原則**: **「信頼できないユーザーデータ」と「システムが信頼して読み込む制御/メタデータファイル」は、物理ディレクトリ・バケット・プレフィックスレベルで完全に分離し、ユーザー制御のファイル名・パスをそのまま保存キーに使わない。**

---

## PE-0009：マルチテナント作成レースの対処と「層分離」レビュー判断
- **領域**: `Concurrency` / `Database` / `Architecture` / `Error Handling`
- **重要度 / 必須度**: Medium〜High / **P0（一意キーを持つ登録・作成処理）**
- **出典**: `zulip/zulip` [PR #40398](https://github.com/zulip/zulip/pull/40398) (2026-11-09) / Reviewer: `benprew` (`CHANGES_REQUESTED`)
- **何が問題だったか**:
  - 2つの同時リクエストが同じサブドメインで組織作成すると、両方とも事前存在チェックを通過し、2つ目が PostgreSQL の `IntegrityError` で500エラークラッシュした。
- **Reviewer（`benprew`）の神指摘**:
  - 初案は View 層で PostgreSQL 制約名を文字列判定していたが、**「View層がDB固有のエラー詳細を覗き込むべきではない。`do_create_realm` 内で `transaction.atomic(durable=True)` を使って `IntegrityError` を捕捉し、ドメイン例外 `RealmSubdomainUnavailableError` へ変換して投げよ。事前チェックの `AssertionError` はクエリが無駄な上に競合も防げないので削除せよ」** と修正要求。
- **普遍原則**: **事前 `SELECT` チェックだけで一意性は守れない。必ずDBの `UNIQUE` 制約を最終防衛線にし、ドメイン層で一意制約違反を業務例外へ翻訳して上位（View/API）へ返す。**（Healthchecks `438c94efb` のChange Email競合とも同根）

---

## PE-0010：高レイテンシジョブのキュー分離＋DBマイグレーションのSemgrep機械強制
- **領域**: `Queue` / `Migration` / `CI/CD` / `Observability`
- **重要度 / 必須度**: High / **P1（成長期・運用自動化に必須）**
- **出典**: `zulip/zulip` [PR #39985](https://github.com/zulip/zulip/pull/39985) & [PR #39642](https://github.com/zulip/zulip/pull/39642) (2026-10)
- **何が問題だったか**:
  1. 数分〜数時間かかるデータエクスポート/Slackインポートと、即時性が必要な既読処理・プッシュトークン削除が同一ワーカーキューを共有し、**Head-of-Line Blocking** で軽量処理が遅延した。
  2. インデックス作成マイグレーションを標準 `AddIndex` で行うとテーブルロックで本番停止する。またバッチ更新マイグレーションを `atomic=True` にすると分割の意味が消える。
- **本番レベルの解決設計（After）**:
  1. 高レイテンシ専用キューを分離し、RabbitMQ監視スクリプト（`check_rabbitmq_queue.py`）のWarning/Critical閾値も同時に設定。
  2. 環境設定に応じた安全なラッパー `add_index` / `remove_index` を用意し、**`tools/semgrep-py.yml` に生呼び出し禁止ルールを追加してCIで機械強制**。
- **普遍原則**: **①「重い非同期処理」と「即時性が要る非同期処理」はキューを分ける。② 本番障害を生む禁止パターンはドキュメントに書くだけでなく、Semgrep/Linter等のCIルールとして機械的にブロックする。**
