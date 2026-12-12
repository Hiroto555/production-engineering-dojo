# Zulip Production Engineering & Security Map

- **Repository**: `zulip/zulip` (default: `main`, Apache-2.0)
- **Stack**: Python / Django / TypeScript / PostgreSQL / RabbitMQ / Tornado / tusd
- **運用特性（実測）**: 72,587 commits / 17,413 Merged PRs / 10,668 Issues / **55 GitHub Security Advisories**
  - 成熟した大規模商用OSS。最大の特徴は **「人間の注意力に頼らず、厳格な層分離レビュー＋Semgrep静的解析ルールで再発を機械的に潰すエンジニアリング文化」**。

---

## 1. Security Advisories 55件の全体プロファイル（実測）

- **深刻度分布**: Critical `1` / High `10` / Medium `36` / Low `8`（計55件）
- **頻出CWE（上位）**:
  - `CWE-863` (Incorrect Authorization) / `CWE-284` (Improper Access Control) / `CWE-285` (Improper Authorization) / `CWE-862` (Missing Authorization) → **認可・アクセス制御の不備が圧倒的多数**
  - `CWE-566` (Authorization Bypass Through User-Controlled SQL Primary Key = IDOR系)
  - `CWE-79` (XSS) / `CWE-436` (Interpretation Conflict) / `CWE-22` (Path Traversal)

### 2026年11〜12月の実Advisoryに見る「現代SaaSの典型的落とし穴」
1. **外部アップロードサーバー (`tusd`) との境界事故（3連発）**
   - `GHSA-f7qf-999g-f6h9` (Critical): ローカルディスク上でユーザーアップロード物と `tusd` 内部メタデータを同一ディレクトリに置いたため、内部レコード偽装→サーバー任意ファイル読取・追記・削除（RCE級）。
   - `GHSA-m6r3-3498-4vwm` (High): `tusd` のアップロードキャンセル（＝ファイル削除）認可フックで、未ログイン時の拒否処理にバグがあり、URLを知る誰でもファイル削除可能に。
   - `GHSA-2fx7-3vcm-hg62` (High): Slackインポート用アップロードURLが推測可能で、メタデータに組織作成確認キーが含まれていたため組織乗っ取りが可能に。
2. **認証・SSO・仕様非準拠プロバイダの罠**
   - `GHSA-gfjf-c5f3-846x` (Low): OIDCの `email_verified` を Amazon Cognito 等の非準拠プロバイダが文字列 `"false"` で返し、Pythonの truthiness 評価で `True`（検証済み）扱いになった。
   - `GHSA-xgvh-hg6v-gwjm` (Medium): UIではパスワード登録フォームを隠していたが、再利用可能招待リンク `/join/<key>/` のサーバー側検証がスキップされ、SSO強制をバイパスできた。
3. **権限変更・脱退・譲渡後の「残存アクセス権」**
   - `GHSA-fm99-v63h-q6wv`: メッセージを見られなくなったユーザーが添付ファイルのダウンロード権を保持し続ける。
   - `GHSA-fphq-r53h-f8qj`: Bot所有者を別ユーザーに譲渡することで他人の非公開チャンネルへアクセス。
   - `GHSA-m9rx-7c4r-chrc`: 脱退済み非公開チャンネルの履歴が同意付きエクスポートに含まれる。

---

## 2. シニアレビューから学ぶ「Zulip流 Production Engineering 規律」

直近300 PRのレビューコメント分析から見えた明確な原則：

1. **DBエラーの翻訳はドメイン層で行い、View層に漏らさない** (`PR #40398`, Reviewer: `benprew`)
   - ViewでPostgreSQL固有の制約名を判定せず、アクション関数 `do_create_realm` 内で `transaction.atomic(durable=True)`＋`IntegrityError` 捕捉 → ドメイン例外 `RealmSubdomainUnavailableError` へ変換。
2. **危険なパターンを直したら、同時に Semgrep ルールで二度と書けないようにする** (`PR #39642`, Reviewer: `mateuszmandera`)
   - `AddIndexConcurrently` の生利用をラッパー `add_index` へ統一する際、`tools/semgrep-py.yml` の禁止ルールも同時に更新。
3. **バッチマイグレーションを単一トランザクションに閉じ込めない** (`PR #39642`)
   - 大量データ更新をバッチ分割しているマイグレーションを `atomic=True` にすると、ロック長時間化・WAL肥大化でバッチ化の意味が消滅する。
4. **キューの Head-of-Line Blocking 対策と監視閾値の同時設計** (`PR #39985`)
   - 数分〜数時間かかるExport/Importと、即時性が必要な既読/トークン削除を同一キューに置かず、高レイテンシ専用キューへ分離＋ `check_rabbitmq_queue.py` のアラート閾値も同時設計。
5. **テナント設定は全エンドポイントでサーバー側強制する** (`PR #40311`)
   - 組織設定で無効化されているビデオ通話プロバイダの作成エンドポイントを直接叩かれても拒否し、API変更時はAPI Changelogとfeature levelも同時更新。
