# Production Engineering Dojo & Knowledge Lab

16社の商用OSS（18リポジトリ）から抽出した **178件の本番エンジニアリング事例（`PE-0001`〜`PE-0178`）**、**681件の公式Security Advisory統計**、**全29領域の3層本番開発標準（v3.0）**、およびオフライン動作の学習Webアプリ **Production Engineering Dojo** を収録したリポジトリです。

## Dojo アプリの起動（依存ゼロ・オフライン動作）

```sh
open app/index.html
# または
python3 -m http.server 8000 --bind 127.0.0.1 --directory app
```

## テスト

```sh
python3 -m unittest app/test_build_data.py -v
python3 -m unittest discover -s tests -v
python3 app/validate_shards.py
```

## 61並列アップグレード（Dojo v2.0 計画）

`knowledge/parallel_v2/` に、マージコンフリクト率 0% のシャード分割（1タスク＝1専用ファイル）で並列実行できる61タスク分の仕様書とディスパッチ用プロンプトを格納しています。
- `knowledge/parallel_v2/SCHEMA_AND_RULES.md` — 厳格なスキーマ・SVG安全規約・トーン規約
- `knowledge/parallel_v2/tasks_manifest.json` — 61タスクの構造化マニフェスト（bot自動投入用）
- `knowledge/parallel_v2/DISPATCH_PROMPTS.md` — そのまま使える61本分の指示文一覧
- `knowledge/parallel_v2/FINAL_MERGE_DOJO_V2.md` — 全シャードマージ後の Dojo v2.0 統合指示書
