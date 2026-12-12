# Healthchecks Production Engineering Map (Static + Dynamic)

- **Repository**: `healthchecks/healthchecks` (default: `master`, BSD-3-Clause)
- **Stack**: Python / Django / PostgreSQL (SQLite dev) / Gunicorn
- **運用特性（実測）**: 4,034 commits / 0 PRs / 908 Issues / 1 Security Advisory (`CVE-2023-0440`)
  - 少人数・11年運用・1日1.7億リクエスト規模を、CeleryやRedisに頼らず **Django + RDB（PostgreSQL）＋厳格な設計規律** で支えている。

---

## 1. 静的アーキテクチャと防御ポイント（実ファイル根拠）

| 技術領域 | 実ファイル・行番号 | 本番設計のポイント |
| :--- | :--- | :--- |
| **秘密情報管理 (Fail Loudly)** | `hc/settings.py:49-66` | `envsecret()` は `*_FILE` が指定されているのにファイル不在/読取不可なら黙って `None` にせず `ImproperlyConfigured` で即起動失敗させる。 |
| **入力検証・NULLバイト防御** | `hc/api/views.py:61-158` | Pydantic の `model_validator` で `null` 混入を意図的に型エラー化し、`check_nul` で PostgreSQL が壊れる `\x00`（NUL文字）をAPI入口で拒否。 |
| **SQLite/DBロック耐性** | `hc/settings.py:208-217`, `fd0c428e2` | `PRAGMA busy_timeout = 5000;` ＋ `transaction_mode: IMMEDIATE` でロックエラーを回避。 |
| **分散ワーカー重複防止 (CAS)** | `hc/api/management/commands/sendalerts.py:110-116, 164-168` | `Flip.objects.filter(id=..., processed=None).update(processed=now())` で `num_updated != 1` なら別ワーカー取得済みとしてスキップ。外部分散ロックなしで重複通知を防ぐ。 |
| **Poison Pill 隔離** | `hc/api/management/commands/sendalerts.py:144-151` | 状態計算で例外が出たCheckをそのままにせず `alert_after = now() + 1h` へ退避してから再送出し、ワーカー全体のクラッシュループを防止。 |
| **バックプレッシャ＆優雅な停止** | `hc/api/management/commands/sendalerts.py:63-65, 102-108, 179-199` | `BoundedSemaphore` でキュー溢れを防ぎ、`SIGTERM`/`SIGINT` ハンドラで処理中ジョブを完遂させてから終了。 |
| **接続プール保護 (IO前解放)** | `hc/api/transports.py` (`a463daa77`), `sendalerts.py:29-30` | 長時間ブロックし得る外部HTTP呼び出し（Webhook等）の前に `close_old_connections()` を呼び、DBコネクションを解放（テスト時のトランザクション破壊を防ぐため `in_atomic_block` でガード）。 |
| **カスケード障害防止 (Circuit Breaker)** | `hc/api/models.py:686-700, 1214-1230` (`b5d4f2aa7`) | レート制限用の `TokenBucket` を転用し、S3障害（直近1分に3回超エラー）を検知したら `GetObject` を即遮断して `503` を返し、Webワーカー全滅を防ぐ。 |
| **外部Webhook安全化** | `hc/integrations/webhook/transport.py:44-60` (`ff4fba48c`) | ユーザー入力由来のヘッダ値から `\r` / `\n` をスペース置換し、libcurl 経由の HTTP Header Injection (CRLF) を防止。 |

---

## 2. 動的履歴（4,034 commits → Stage 1 Fast-Track 382件）の傾向

- **PRが0件** のため、コミットメッセージ本文が非常に丁寧で「障害シナリオ → 原因 → 採用解 → 残存トレードオフ」が直接書かれている（例：`438c94efb` では「トランザクション未導入のため理論上レースは残るが実務上大幅に低減」と限界まで明記）。
- **今後の深掘り有望コミット（`data/candidates/healthchecks_top_commits.json` より）**:
  - `a463daa77` : Webhook送信前のDBコネクション解放
  - `b5d4f2aa7` : S3障害サーキットブレーカー実装
  - `ff4fba48c` : WebhookヘッダのCRLFインジェクション修正
  - `438c94efb` : メール変更フローのTOCTOU競合修正
  - `13217af30` : `sendalerts --pool` の接続プール設計（なお現行 `sendalerts.py:189-192` ではその後 `--pool` が非推奨化されており、変遷自体も学びになる）
  - `e2e289da2` : WebAuthn登録時の二重送信防止
  - `6158f9c53` / `28af3720f` / `0b685e8b5` : Webhookタイムアウトとリトライ設計（テスト通知時はリトライ無効化など）
  - `CVE-2023-0440` (`GHSA-frxj-v529-jv6w`) : サインアップ/ログインでのメールアドレス列挙脆弱性
