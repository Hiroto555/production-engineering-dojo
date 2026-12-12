# AGENTS.md — Production Engineering Dojo 運用・並列展開ガイド

このリポジトリは、16社の商用OSS（18リポジトリ）から一次証拠付きで抽出した **178件の本番エンジニアリング事例（`PE-0001`〜`PE-0178`）・681件の公式Security Advisory・52問のコードレビュー演習・3層本番開発標準（v3.0）** と、それをオフラインで学ぶ Web アプリ **Production Engineering Dojo (`app/`)** を格納しています。

---

## 現在のミッション（Dojo v2.0 への77並列アップグレード）

現状の `app/` と `knowledge/` は正確ですが文章が硬派（仕様書・論文調）です。
そこで、**マージコンフリクト率 0% のシャード分割（1タスク＝1専用ファイルまたは専用ディレクトリ）** により、最大 **77並列** でコンテンツ拡充・再現ラボ・運用プレイブック・実動CI武器を生成し、最後に1本で **Dojo v2.0** へ統合します。

### 司令塔（Devin Cloud / 専用オーケストレーターBot）の方へ
- まず **`knowledge/parallel_v2/ORCHESTRATOR_PLAYBOOK.md`** を必ず読んでください。
- タスク定義の正本は **`knowledge/parallel_v2/tasks_manifest.json`**（全77タスク：`A01`〜`G06`）です。
- 77タスクを1セッションで直列処理しないでください。必ず子セッション／並列PRとして展開してください。
- 推奨は **2段ロケット** です：
  1. まず `A01`, `B01`, `C01` の3本を先行実行し、CI PASS と「過保護なわかりやすさ・SVG見た目」を確認
  2. 問題なければ残り74本を一斉並列投入（環境の上限に応じて20〜50並列バッチでも可）
  3. GitHub Actions（`.github/workflows/validate-shards.yml`）が緑のPRを順次マージ
  4. 全マージ後に **`knowledge/parallel_v2/FINAL_MERGE_DOJO_V2.md`** を1本だけ実行して Dojo v2.0 を完成

### 子ワーカー（個別タスク担当エージェント）の方へ
1. まず **`knowledge/parallel_v2/SCHEMA_AND_RULES.md`** を熟読すること。
2. **「マジで過保護なくらい分かりやすい日本語」** を厳守すること（論文調禁止・専門用語は必ず「（＝〇〇のこと）」で噛み砕く・ミニ用語集必須）。
3. **担当の `output_path` 以外は一切編集・作成しないこと**（他ファイルを触ると CI が落とします）。
4. JSON/JSONL系タスク（Group A / B / C / G）は、PR作成前に必ず以下を実行してエラー0件を確認すること：
   ```sh
   python3 app/validate_shards.py <自分のoutput_path>
   ```
5. 外部パッケージ（npm/pip/CDN）を追加しないこと。`data/repos/` や `data/lab.sqlite` は `.gitignore` 対象のため存在しません（必要な一次データはすべて `app/data/kb_data.json` と `knowledge/` に同梱済みです）。

---

## 主要ファイル案内
- `app/data/kb_data.json` — 全178事例・52問・29領域・681 Advisory・3層標準の完全構造化データ（**全ワーカーの一次入力**）
- `app/validate_shards.py` — 全シャードJSON/JSONL・SVG安全性・必須フィールドの機械バリデータ
- `knowledge/parallel_v2/ORCHESTRATOR_PLAYBOOK.md` — 司令塔Bot向けの完全展開・監視・マージ手順書
- `knowledge/parallel_v2/SCHEMA_AND_RULES.md` — Group A〜G の厳格スキーマと超過保護トーン規約
- `knowledge/parallel_v2/tasks_manifest.json` — 77タスクの機械処理用マニフェスト
- `knowledge/parallel_v2/DISPATCH_PROMPTS.md` — 77タスクの人間可読プロンプト一覧
- `knowledge/parallel_v2/FINAL_MERGE_DOJO_V2.md` — 全シャードマージ後の最終統合仕様書
- `.github/workflows/validate-shards.yml` — PR自動検算＋他ファイル誤編集ガードCI
