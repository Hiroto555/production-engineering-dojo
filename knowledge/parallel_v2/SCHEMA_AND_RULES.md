# Dojo v2.0 — 61並列シャード生成 共通スキーマ ＆ 厳守ルール

このリポジトリは最大61並列の自律エージェント（Devin bot / Codex 等）で同時作業する前提で設計されています。
**マージコンフリクトを 0% にするため、各タスクは「指定された自分の出力ファイルのみ」を新規作成し、既存ファイルは一切変更しないでください。**

---

## 全タスク共通ルール（厳守）
1. **確認質問せず最後まで自律実行し、バリデーションを通して完了すること。**
2. **担当ファイル以外は一切編集・作成しないこと。**
3. **一次出典への忠実さ（ハルシネーション禁止）**：
   - 元データ（`app/data/kb_data.json` や `knowledge/` 配下）に書かれている事実と矛盾する誇張・架空の仕様を混ぜないこと。
   - たとえ話は「たとえ話である」と明確に分かる形で書き、技術的因果関係は元事例と100%整合させること。
4. **人間が楽しくスッと読めるトーン（最重要！）**：
   - 従来の硬派な論文・RFC調を避け、**「実務経験が豊富な気さくなシニアエンジニアの先輩が、ホワイトボードで図を書きながら教えてくれる口調」** で書くこと。
   - 専門用語が出たら、カッコや短い言い換えで直感的にイメージできるようにすること。
5. **SVG図解の安全・品質規約**：
   - `<svg viewBox="0 0 640 240" ...>` 形式の純粋SVG文字列として格納すること（幅640×高さ220〜280目安）。
   - **禁止タグ・属性**：`<script>`, `<foreignObject>`, `onload`, `onclick`, `javascript:`, 外部URL画像（`http://`, `https://`）は一切禁止（バリデータが拒否します）。
   - ライトモードでもダークモードでも読めるよう、背景に淡いカード色（例：`#f8fafc`）と濃い文字色（`#0f172a`）を明示し、危険＝赤系（`#dc2626`/`#fee2e2`）、安全＝緑系（`#059669`/`#d1fae5`）、強調＝青/ティール系（`#0f766e`/`#ccfbf1`）で統一すること。
   - テキストが箱からはみ出さないよう、1行は日本語18〜22文字以内に収めること。
6. **完了前必須チェック**：
   - Group A / B / C のJSONタスクは、必ず `python3 app/validate_shards.py <自分の出力ファイルパス>` を実行し、`OK` を確認してから終了（PR作成）すること。

---

## Group A：`cases_friendly`（178事例のやさしい解説＋SVG図解 / 36並列）
出力先：`app/data/shards/cases_friendly/batch_XX.json`

```json
{
  "schema_version": 1,
  "batch_id": "A01",
  "kind": "cases_friendly",
  "items": [
    {
      "id": "PE-0001",
      "tldr_one_liner": "要するに何がヤバいかを日常の言葉で1文（40〜80文字）",
      "analogy": "日常のたとえ話（例：ホテルの鍵・レジの二重決済など、2〜3文）",
      "vibe_coder_thought": "AI開発でついやりがちな心の声（「〇〇したから大丈夫っしょ」1文）",
      "crash_story_3steps": [
        "1. きっかけ（通常操作・同時アクセス・攻撃の入口）",
        "2. 壊れる瞬間（システム内部で起きる致命的なズレ）",
        "3. 本番での被害（情報漏洩・二重課金・全サービス停止など）"
      ],
      "fix_in_plain_japanese": "本番でどう直したかを噛み砕いて解説（2〜4文）",
      "senior_check_phrase": "次に似たコードを見たら頭の中で唱える確認フレーズ（1文）",
      "diagram_caption": "図解の見どころ（1文）",
      "svg_diagram": "<svg viewBox=\"0 0 640 240\" xmlns=\"http://www.w3.org/2000/svg\">...</svg>"
    }
  ]
}
```

---

## Group B：`questions_friendly`（52問演習のやさしいヒント・解説・SVG図解 / 13並列）
出力先：`app/data/shards/questions_friendly/batch_XX.json`

```json
{
  "schema_version": 1,
  "batch_id": "B01",
  "kind": "questions_friendly",
  "items": [
    {
      "id": "Q01",
      "warm_intro": "設問の状況を噛み砕いた導入（1〜2文）",
      "hints": [
        "ヒント1（視線を向ける場所だけそっと教える）",
        "ヒント2（何がズレる・何がすり抜けるか核心に迫る）",
        "ヒント3（ほぼ答え直前の具体的チェック観点）"
      ],
      "plain_explanation": "解答を先輩エンジニア口調で超わかりやすく解説（3〜5文）",
      "common_trap": "初見の人が引っかかりやすい誤答・見落とし（1〜2文）",
      "memory_hook": "一発で覚える合言葉（20〜45文字）",
      "svg_diagram": "<svg viewBox=\"0 0 640 240\" xmlns=\"http://www.w3.org/2000/svg\">...</svg>"
    }
  ]
}
```

---

## Group C-1：`pr_review`（クリック式「危険行当て PR Diffレビュー」20問 / 4並列）
出力先：`app/data/shards/pr_review/batch_XX.json`

```json
{
  "schema_version": 1,
  "batch_id": "C01",
  "kind": "pr_review",
  "items": [
    {
      "id": "PRR-01",
      "title": "PRタイトル（日本語）",
      "difficulty": "初級 | 中級 | 上級",
      "domain": "対象領域名",
      "source_pe": "PE-0001",
      "language": "ts | python | sql | go | swift | yaml",
      "context": "どんな機能のPRか（2〜3文）",
      "filename": "pages/api/example.ts",
      "lines": [
        { "no": 1, "text": "export async function handler(req, res) {" },
        { "no": 2, "text": "  const session = getServerSession(req, res);" }
      ],
      "bug_lines": [2],
      "choices": [
        { "id": "a", "label": "指摘A（もっともらしい誤答）" },
        { "id": "b", "label": "指摘B（正解の本質指摘）" },
        { "id": "c", "label": "指摘C（別の誤答）" },
        { "id": "d", "label": "指摘D（別の誤答）" }
      ],
      "correct_choice": "b",
      "explanation": "なぜその行が本番で死ぬのか、どう直すのがベストか（3〜5文・やさしい口調）",
      "fixed_snippet": "修正後の最小コード（2〜6行）"
    }
  ]
}
```

---

## Group C-2：`incidents`（本番インシデント障害対応シミュレーション 10本 / 2並列）
出力先：`app/data/shards/incidents/batch_XX.json`

```json
{
  "schema_version": 1,
  "batch_id": "C05",
  "kind": "incidents",
  "items": [
    {
      "id": "INC-01",
      "title": "深夜2時：S3の遅延とともにログインまで500になり始めた",
      "severity": "SEV-1 | SEV-2",
      "related_pes": ["PE-0005", "PE-0004"],
      "alert_banner": "PagerDuty / Sentry に届いたリアルなアラート文面",
      "steps": [
        {
          "step_no": 1,
          "phase": "初動・影響切り分け | 応急処置 | 恒久対策",
          "situation": "今のメトリクス・ログ・ユーザー報告の状況説明（2〜4文）",
          "options": [
            { "id": "a", "text": "対応案A", "outcome": "選んだ結果どうなったか（2〜3文）", "score": 0 },
            { "id": "b", "text": "対応案B", "outcome": "選んだ結果どうなったか（2〜3文）", "score": 2 },
            { "id": "c", "text": "対応案C", "outcome": "選んだ結果どうなったか（2〜3文）", "score": 1 }
          ]
        }
      ],
      "postmortem_takeaway": "この障害から学ぶ本番運用の教訓（2〜3文）"
    }
  ]
}
```
