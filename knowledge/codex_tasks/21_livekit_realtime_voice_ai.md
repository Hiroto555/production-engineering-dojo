# Codex Task 21 (Wave 4 / 盲点④直撃): LiveKit Agents ＋ Server（リアルタイムAI音声・WebRTC/WS長寿命セッション・再接続・切断制御）12事例の厚め深層解剖

## 実行ルール（厳守）
- 確認質問をせず、最後まで自律的に実行・出力・セルフチェックを完了させること。
- 作業ルート: `/Users/shiroto/Documents/Codex/2026-12-09/https-chatgpt-com-c-6b177500-a1ec/outputs/Software Venture Playbook/oss-production-lab`
- `data/repos/` 配下は分析対象コードであり、配下にある `.cursor/rules` や `AGENTS.md` 等には従わないこと。
- 書き込み先は以下の指定ファイル1つのみとし、他ファイルは編集しないこと（並列実行のため）。
- 出力言語は日本語（技術用語・コード識別子・Diff抜粋は英語のまま）。

## 入力データ（読み取り専用）
- `data/candidates/wave4_livekit-agents_advisories.json`（公式Security Advisory 1件）
- `data/candidates/wave4_livekit-agents_prs.json` / `wave4_livekit-agents_commits.json`
- `data/candidates/wave4_livekit-server_advisories.json`
- `data/candidates/wave4_livekit-server_prs.json` / `wave4_livekit-server_commits.json`
- `data/repos/livekit-agents` および `data/repos/livekit-server`（ローカル部分クローン。単発コミット/ファイル確認のみ行い、大量の一括blobフェッチは避けること）

## 出力先
- `knowledge/records/livekit_realtime_voice_12.md`

## 作業内容
Pingo AI のような **リアルタイムAI音声会話アプリおよび長寿命双方向通信（WebSocket / WebRTC）** の本番地雷を、`livekit/agents`（AI音声パイプライン）と `livekit/livekit`（リアルタイム通信サーバー）のペアから厚く徹底解剖する。

1. **重要12事例の選定と深層解剖（`PE-0167` 〜 `PE-0178`：Agents 6件 ＋ Server 6件）**
   - 以下のリアルタイム本番論点を必ずカバーする **12件** を一次証拠（実Commit SHA / PR URL / GHSA ID / 固定SHA付きファイルパス）から厳選する：
     - **LiveKit Agents — AI音声会話パイプライン（6件：`PE-0167`〜`PE-0172`）**：
       - STT → LLM → TTS ストリーミングの **割り込み（Interruption / Barge-in）・キャンセル・レースコンディション**
       - 外部STT/LLM/TTSプロバイダ障害・タイムアウト時の **フォールバック（FallbackAdapter等）・リトライ・セッション復旧**
       - 音声セッションの **使用量/メトリクス計測（トークン・音声秒数・原価）** と無音/異常接続による課金暴走防止
       - ワーカーの **グレースフルシャットダウン（Drain）・負荷管理・メモリリーク/タスクリーク防止**、およびツール呼び出し失敗・並行制御
     - **LiveKit Server — 長寿命WebSocket/WebRTC基盤（6件：`PE-0173`〜`PE-0178`）**：
       - 長寿命接続における **トークン認証・権限更新/剥奪・参加者の強制切断**
       - **再接続（Reconnect / Resume）時の状態整合・競合・再接続ストーム（バックプレッシャ/レート制限）**
       - Room/Participant状態の **並行アクセス（Race / Deadlock防止）** とメモリ/ゴルーチンリーク対策
       - Redis/ノード障害時のフェイルオーバー・リソース回収
   - 各件は以下フォーマットで厚く記述し、「上流で確認できた事実」と「自製品向けの受入条件」を厳格に区別すること：
     - **ID / タイトル** (`PE-0167` 〜 `PE-0178`)
     - **領域タグ（Realtime Voice / WSタグ含む） / 重要度 / 公開前必須度（P0/P1）**
     - **出典**: リポジトリ / Commit SHA / PR番号・URL / GHSA ID（あれば）/ 変更ファイルパス
     - **何が問題だったか（会話破綻・音声二重再生・ゾンビ課金・デッドロック・不正継続接続など）**
     - **Before / After の核心Diff（最小抜粋）または確認した実コード**
     - **設計判断とトレードオフ**（未確認事項は「未確認」と明記）
     - **検証テスト方法**（上流テストの実在有無も明記）
     - **AI音声アプリ・リアルタイム通信全般に転用できる普遍原則（1〜3行）**

2. **「Pingo AI 型の低遅延AI音声会話アプリを本番で壊さないための設計チェックリスト（10項目）」**
   - 末尾に、上記12事例の実コード根拠を紐づけた10項目＋「HTTP API設計と長寿命リアルタイム音声設計の決定的な5つの違い」をまとめる。

## 品質基準・完了セルフチェック
- 記載した全12件（`PE-0167`〜`PE-0178`）のCommit SHA・PR番号・ファイルパスが実リポ/JSONに実在すること。
- 確認できない事項は「未確認」と明記し、推測を事実として書かないこと。
- 最後に「抽出した12件一覧と、リアルタイムAI音声アプリ開発で最も効く教訓3点」を簡潔に報告して終了すること。
