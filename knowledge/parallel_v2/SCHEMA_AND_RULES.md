# Dojo v2.0 — 77並列シャード生成 共通スキーマ ＆ 「超・過保護解説」厳守ルール

このリポジトリは最大77並列の自律エージェント（Devin bot / Codex 等）で同時作業する前提で設計されています。
**マージコンフリクトを 0% にするため、各タスクは「指定された自分の出力ファイル（または専用サブディレクトリ）のみ」を新規作成し、既存ファイルは一切変更しないでください。**

---

## 全タスク共通ルール（厳守）
1. **確認質問せず最後まで自律実行し、バリデーションを通してPRを作成すること。**
2. **担当ファイル以外は一切編集・作成しないこと**（CIが自動で弾きます）。
3. **一次出典への忠実さ（ハルシネーション禁止）**：
   - 元データ（`app/data/kb_data.json` や `knowledge/` 配下）の事実と矛盾する誇張・架空の仕様を混ぜないこと。
   - たとえ話は「たとえ話である」と明確に分かる形で書き、技術的因果関係は元事例と100%整合させること。
4. **【最重要】マジで過保護なくらい分かりやすい日本語トーン**：
   - 従来の硬派な論文・RFC・仕様書口調を**完全禁止**します。
   - **「ものすごく面倒見が良くて優しいシニアの先輩が、隣でホワイトボードに図を書きながら『まず前提からいくね！』と手取り足取り教えてくれる口調」** で書いてください。
   - **専門用語の言いっぱなし厳禁**：`RLS`, `ISR`, `CAS`, `IDOR`, `TOCTOU`, `CRLF`, `SSRF`, `TUS`, `WAL`, `PITR`, `OIDC`, `Promise`, `Truthiness`, `Deadlock`, `Circuit Breaker` などの専門用語を出すときは、必ず本文中で **「〇〇（＝△△のこと）」** と噛み砕いて言い換え、さらに `glossary` 配列にもミニ解説を入れること。
   - 1文を短く区切り、「だから何がヤバいの？」が中学生〜プログラミング初学者でもイメージできるレベルまで噛み砕くこと。
5. **SVG図解の安全・品質規約**：
   - `<svg viewBox="0 0 640 260" xmlns="http://www.w3.org/2000/svg">...</svg>` 形式の純粋SVG文字列（幅640×高さ230〜280目安）。
   - **禁止タグ・属性**：`<script>`, `<foreignObject>`, `onload`, `onclick`, `javascript:`, 外部URL（`http://`, `https://`、ただし `http://www.w3.org/2000/svg` のxmlnsのみ許可）。
   - ライト／ダーク両モードでくっきり読めるよう、白〜淡グレーの背景カード（`#f8fafc`）に濃い文字（`#0f172a`）を明示し、危険＝赤系（`#dc2626`/`#fee2e2`）、安全＝緑系（`#059669`/`#d1fae5`）、登場人物・箱＝青/ティール系（`#0f766e`/`#ccfbf1`）で統一すること。
   - **左半分「ダメな流れ（事故る瞬間）」→ 右半分または下段「安全な流れ（修正後）」** の対比構成にすると一目で理解しやすい。
   - テキストが枠からはみ出さないよう、1行は日本語16〜20文字以内・フォントサイズ12〜14pxを厳守すること。
6. **完了前必須チェック**：
   - Group A / B / C / G のデータタスクは、必ず `python3 app/validate_shards.py <自分の出力ファイルパス>` を実行し、`OK`（エラー0件）を確認してからPR作成すること。

---

## Group A：`cases_friendly`（全178事例の「超・過保護」解説＋SVG図解 / 36並列）
出力先：`app/data/shards/cases_friendly/batch_XX.json`

```json
{
  "schema_version": 1,
  "batch_id": "A01",
  "kind": "cases_friendly",
  "items": [
    {
      "id": "PE-0001",
      "tldr_one_liner": "要するに何がヤバいかを専門用語なしで1文（35〜80文字）",
      "background_for_beginners": "そもそもこれは何をする機能で、普通はどう動く仕組みなのかの超やさしい前提説明（2〜4文）",
      "analogy": "日常の超わかりやすい例え話（例：ホテルの鍵、コンビニのレジ、テーマパークの入場ゲートなど、2〜4文）",
      "vibe_coder_thought": "AI開発でつい言いがちな思い込みの一言（「〇〇書いたし動くから大丈夫っしょ！」）",
      "crash_story_3steps": [
        "ステップ1（きっかけ）：誰がどんな操作・リクエストを送るか",
        "ステップ2（壊れる瞬間）：裏側で何が起きて、なぜすり抜ける／詰まるのか",
        "ステップ3（本番の悲劇）：そのまま放置するとユーザー・会社にどんな被害が出るか"
      ],
      "fix_in_plain_japanese": "本番でどう直したのか、なぜそれで防げるのかを手取り足取り解説（3〜5文）",
      "senior_check_phrase": "次に似たコードを見たら頭の中で唱える確認フレーズ（1文）",
      "glossary": [
        { "term": "登場する専門用語1", "meaning": "専門用語をさらに使わずに1〜2文で超やさしく説明" },
        { "term": "登場する専門用語2", "meaning": "同じく超やさしく説明" }
      ],
      "diagram_caption": "SVG図解のどこに注目すれば分かるかのガイド（1〜2文）",
      "svg_diagram": "<svg viewBox=\"0 0 640 260\" xmlns=\"http://www.w3.org/2000/svg\">...</svg>"
    }
  ]
}
```

---

## Group B：`questions_friendly`（全52問演習の「超・過保護」3段階ヒント＋解説＋SVG図解 / 13並列）
出力先：`app/data/shards/questions_friendly/batch_XX.json`

```json
{
  "schema_version": 1,
  "batch_id": "B01",
  "kind": "questions_friendly",
  "items": [
    {
      "id": "Q01",
      "warm_intro": "設問のシチュエーションを優しく噛み砕いた導入（2〜3文。「まず落ち着いてここを見てみよう！」）",
      "hints": [
        "ヒント1（やさしめ）：まずコードのどの辺りに視線を向けるべきかそっと教える",
        "ヒント2（中くらい）：何がズレているか・何がすり抜けるかの核心を匂わせる",
        "ヒント3（ほぼ答え）：具体的に何を確認・修正すべきか直前まで導く"
      ],
      "plain_explanation": "なぜそれが危なくて、どう直せば安全かを先輩エンジニア口調で過保護に解説（4〜6文）",
      "common_trap": "初見の人が9割引っかかる勘違い・見落としポイント（2文）",
      "memory_hook": "一発で忘れない合言葉（20〜50文字）",
      "glossary": [
        { "term": "設問内の専門用語", "meaning": "超やさしい一言説明" }
      ],
      "svg_diagram": "<svg viewBox=\"0 0 640 260\" xmlns=\"http://www.w3.org/2000/svg\">...</svg>"
    }
  ]
}
```

---

## Group C-1：`pr_review`（クリック式「バグ行当て」PRレビュー間違い探し 20問 / 4並列）
出力先：`app/data/shards/pr_review/batch_XX.json`

```json
{
  "schema_version": 1,
  "batch_id": "C01",
  "kind": "pr_review",
  "items": [
    {
      "id": "PRR-01",
      "title": "PRタイトル（日本語・親しみやすく）",
      "difficulty": "初級",
      "domain": "対象領域名",
      "source_pe": "PE-0001",
      "language": "ts",
      "context": "どんな機能のPRか・前提をやさしく説明（2〜3文）",
      "filename": "pages/api/example.ts",
      "lines": [
        { "no": 1, "text": "export async function handler(req, res) {" },
        { "no": 2, "text": "  const session = getServerSession(req, res);" }
      ],
      "bug_lines": [2],
      "choices": [
        { "id": "a", "label": "もっともらしい誤答A" },
        { "id": "b", "label": "正解の本質指摘B" },
        { "id": "c", "label": "もっともらしい誤答C" },
        { "id": "d", "label": "もっともらしい誤答D" }
      ],
      "correct_choice": "b",
      "explanation": "なぜその行が本番で死ぬのか、どう直すのかを過保護にやさしく解説（4〜6文）",
      "fixed_snippet": "修正後の最小コード（2〜8行）"
    }
  ]
}
```

---

## Group C-2：`incidents`（深夜2時の障害対応シミュレーションRPG 10本 / 2並列）
出力先：`app/data/shards/incidents/batch_XX.json`

```json
{
  "schema_version": 1,
  "batch_id": "C05",
  "kind": "incidents",
  "items": [
    {
      "id": "INC-01",
      "title": "深夜2時：画像ストレージが遅くなっただけでログインまで全滅！",
      "severity": "SEV-1",
      "related_pes": ["PE-0005", "PE-0004"],
      "alert_banner": "Sentry / PagerDuty に届いたリアルなアラート文面",
      "steps": [
        {
          "step_no": 1,
          "phase": "初動・影響切り分け",
          "situation": "今のメトリクス・ログ・ユーザー報告の状況を噛み砕いて説明（3〜4文）",
          "options": [
            { "id": "a", "text": "対応案A", "outcome": "選んだ結果どうなったか・なぜダメ／良いかを過保護に説明（2〜3文）", "score": 0 },
            { "id": "b", "text": "対応案B（ベスト）", "outcome": "選んだ結果どうなったかを過保護に説明（2〜3文）", "score": 2 },
            { "id": "c", "text": "対応案C（次点）", "outcome": "選んだ結果どうなったかを過保護に説明（2〜3文）", "score": 1 }
          ]
        }
      ],
      "postmortem_takeaway": "この障害から体に刻む本番運用の教訓（2〜3文）"
    }
  ]
}
```

---

## Group F：`labs`（実際に壊して直すハンズオン再現ラボ 10本 / 10並列）
出力先：`labs/<lab_slug>/` 配下のみ（他ファイル編集禁止）
- 外部パッケージ不要（Python 3標準ライブラリ または Node.js標準モジュールのみ）でローカル即実行できる最小再現キット。
- 必須ファイル：
  - `README.md`（超やさしい日本語ガイド：①まず `buggy` 版を動かして本当に壊れる瞬間を見る手順 ②なぜ壊れたかの図解的説明 ③`fixed` 版または自分の修正でテストが Green になる手順）
  - `buggy.*`（意図的に地雷が入った動くコード）
  - `fixed.*`（本番レベルに直した正解コード）
  - `test_repro.*`（`buggy` に対しては失敗／脆弱性を再現し、`fixed` に対しては全件 PASS する自動テスト）

---

## Group G：`pilot_gold`（300件パイロット独立Goldラベリング / 6並列×50件）
出力先：`data/pilot/shards/gold_XX.jsonl`（1行1JSON・ちょうど50行）
各行の必須キー：
```json
{"pilot_id":"PILOT-0001","repo_id":"papermark","item_type":"pr","item_id":"2096","is_production_gold":true,"confidence":"high","primary_domain":"01 Authentication","vibe_coder_risk":5,"educational_value":5,"reason":"1〜2文の明確な判定根拠（一次データに基づく）"}
```
