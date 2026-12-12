# Papermark Production Engineering Map (Static + Dynamic)

- **Repository**: `papermark/papermark` (旧 `mfts/papermark`, default: `main`, AGPL + EE商用ライセンス)
- **Stack**: Next.js (Pages + App Router 混在) / TypeScript / Prisma / PostgreSQL / Redis / S3 (TUS) / Trigger.dev / NextAuth
- **運用特性（実測）**: 5,047 commits / 1,162 Merged PRs / 691 Issues / 0 GitHub Security Advisories
  - 少人数で ARR $3M+ まで伸びた現代的TypeScript SaaS。Cursor Cloud Agent / CodeRabbit / GitHub Advanced Security を実戦投入しながら高速開発しており、**「AI高速開発で起きがちな本番バグとその修正プロセス」** の最良の教材。

---

## 1. 静的アーキテクチャと防御ポイント（実ファイル根拠）

| 技術領域 | 実ファイル・行番号 | 本番設計のポイント |
| :--- | :--- | :--- |
| **マルチホスト・サーフェス分離** | `middleware.ts:57-73` | Next.jsは全ホストで全ページを描画してしまうため、`api.papermark.com` 宛てリクエストはポート番号除去＋正規化した上で `/v1/*` と `/openapi.json` 以外を `404` 遮断。 |
| **Middleware 除外パスの厳格化** | `middleware.ts:45-50` | Bearer認証を使う `/mcp` を `/login` リダイレクト対象から外す際、`/mcp-oauth/*` を巻き込まないよう末尾アンカー `mcp/?$` を使用。 |
| **カスタムドメイン・パストラバーサル防御** | `middleware.ts:85-109` | `/view/` 配下の禁止パスおよびドット（`.`）含有パスを `404` へリライト。 |
| **大容量アップロードの多層防御 (TUS)** | `pages/api/file/tus/[[...file]].ts` (`PR #2096`) | ① `await getServerSession` ＋ `userId` 確認、② `onIncomingRequest` で続行メソッド（HEAD/PATCH/DELETE）のチーム所属検証、③ `isTeamPausedById` で課金停止遮断、④ ドキュメント数＆サイズ上限をS3転送前に強制。 |
| **ISRキャッシュと認可の整合性** | `lib/api/links/revalidate.ts` (`PR #2127`) | 権限グループ変更時に紐づく全アクティブリンクのISRキャッシュを並列再検証し、キャッシュ経由での権限制御漏れを防止。 |
| **SSRF・URL/パス検証** | `lib/zod/url-validation.ts` (`PR #1829`) | Webhookファイル取得URLのHTTPS強制・SSRF・パストラバーサル・二重エンコード防御をZod層へ集約。 |
| **非同期ジョブ・AI処理分離** | `ee/features/ai/lib/trigger/`, `ee/features/billing/` | 重いPDF/Excel解析や課金一時停止リマインドは Trigger.dev のバックグラウンドタスクへ分離。 |
| **AIチャット認可境界** | `ee/features/ai/lib/permissions/validate-chat-access.ts` | RAG/AIチャット実行前に、訪問者がアクセス可能なデータルーム文書IDのみにフィルタリングする設計。 |

---

## 2. 現代AIネイティブ開発の観察ポイント（リポ内ルール・PR実態）

- リポジトリ内に `.agents/skills/`（Postgres, Trigger.dev, Vercel React等）や `.cursor/rules/` が整備されており、PRにも Cursor Cloud Agent + CodeRabbit + GitHub Code Scanning の組み合わせが多数登場する。
- **重要な教訓（PR #2096 / #2127 より）**:
  - AIで高速に書いたエンドポイントでも、**`await` 忘れ1つ（`getServerSession`）** で認証が完全崩壊し得る。
  - **CodeRabbit や GitHub Code Scanning の自動レビュー**が、`metadata.contentType` のMIME偽装やログのフォーマット文字列脆弱性といった「2段目の穴」を実際に捕捉している。

---

## 3. 今後の深掘り有望PR（`data/candidates/papermark_top_prs.json` より）

- `PR #2096` : File upload authentication bypass（`await` 忘れ＋TUS後続リクエスト認可＋課金/クォータ制御）
- `PR #2127` : link permission groups not taking effect (stale ISR pages)（ISRキャッシュと権限変更のレース）
- `PR #2032` : Dataroom document access authentication（データルーム文書アクセス認可）
- `PR #1829` : feat: add url validation（SSRF / 二重エンコード / パストラバーサル防御）
- `PR #1900` : fix: ratelimt limits（レートリミット設定・運用修正）
- `PR #1699` (rev:16) / `PR #2073` (rev:14) / `PR #2159` (rev:26) : 粒度の細かい権限設計とダウンロードアーカイブのレビュー議論
- `PR #1865` (rev:43) : 外部連携（Slack OAuth等）の設計と43件のレビューコメント
