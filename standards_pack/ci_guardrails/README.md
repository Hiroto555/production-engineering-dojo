# はじめての本番向け CI ガードレール

「保存が終わる前に、画面に『完了』と出ちゃった」。こんなミスを、変更を取り込む前に見つけたいですよね。
このセットでは、PR（＝変更を取り込んでもらうための提案）を出すたびに、GitHub Actions で次の3つを自動確認します。このように変更のたびに検査する仕組みを CI と呼びます。

| 検査名 | 何を確かめる？ | 合格の目印 |
| --- | --- | --- |
| `semgrep` | 決めた書き方のルールが見本どおりに働くか。製品のコードも守っているか | 4規則のテストが通り、対象が1件以上、検査漏れ・違反が0件 |
| `ts-strict` | TypeScript の型（＝値の種類）の間違いや、処理の待ち忘れがないか | 厳しい型検査が有効で、対象が1件以上、型エラー・警告が0件 |
| `rls` | 架空の A 社・B 社と未ログインの人に、決めたとおりの行だけ見せているか | 3者とも `rls=t` が出て、最後に `ROLLBACK` |

## 1. 新しいリポジトリで試そう

ここでは GitHub に置く TypeScript のプロジェクトを例にします。Python も一緒に置けます。
手元には Node.js 22.24.0 と npm（＝開発道具をそろえるコマンド）を用意しましょう。以下は導入先の一番上のフォルダで実行します。

まず、このフォルダを丸ごと導入先の `standards_pack/ci_guardrails/` にコピーします。GitHub が自動で読める場所に、次の1枚を置きましょう。

```sh
mkdir -p .github/workflows
cp standards_pack/ci_guardrails/github_actions/production-gate.yml .github/workflows/
```

**空のプロジェクトなら**、小さな合格例も作れます。すでにコードや設定がある人は下の作成手順を飛ばして、既存の `tsconfig.json` で `strict` を有効にし、`src` を検査対象に含めてください。

```sh
npm init -y
mkdir -p src
echo 'node_modules/' >> .gitignore
cat > tsconfig.json <<'JSON'
{
  "compilerOptions": { "strict": true, "target": "ES2022" },
  "include": ["src"]
}
JSON
cat > src/example.ts <<'TS'
async function save(): Promise<void> {
  await Promise.resolve();
}

export async function finish() {
  await save();
  return "完了";
}
TS
```

次に、導入先で検査用の道具をそろえます。Promise（＝あとで成功か失敗が分かる処理の結果）は、`await` で完了を待てます。上の例では保存が成功してから「完了」を返します。

```sh
npm install --save-dev --save-exact eslint@10.15.0 typescript-eslint@8.75.0 typescript@5.9.3
./node_modules/.bin/tsc --noEmit -p tsconfig.json
./node_modules/.bin/eslint --config standards_pack/ci_guardrails/eslint/eslint.production.config.mjs --no-ignore --max-warnings=0 'src/**/*.{ts,tsx,mts,cts}'
```

最後の2行でエラーが出なければ、手元の型検査と ESLint（＝コードの書き方を確認する道具）は合格です。
`package.json` と `package-lock.json` も一緒に Git に記録しましょう。CI は `npm ci --ignore-scripts` で記録した版をそろえます。

## 2. PR で緑のチェックを確認しよう

1. コピーした一式と設定、`src` のコードを含む PR を出します。GitHub の **Checks** を開きます。
2. `semgrep`、`ts-strict`、`rls` の結果を見ます。どれかが失敗、取消、未実行なら、最後の `production-gate` が取り込みを止める判定を出します。
3. 初回の成功後、次の手順で「検査する側のルール」も保護します。PR の中で検査内容も変わると、緑の印だけでは承認済みの検査を通ったか分かりません。

### 取り込み先のブランチで先に設定すること

1. `.github/CODEOWNERS`（＝変更を確認する担当者の一覧）の末尾に以下を追加します。`@your-org/ci-owners` は書き込み権限を持つ実際の担当チームに置き換えます。

   ```text
   /.github/                      @your-org/ci-owners
   /standards_pack/ci_guardrails/ @your-org/ci-owners
   /tsconfig*.json                @your-org/ci-owners
   /package*.json                 @your-org/ci-owners
   ```

2. GitHub の **Settings → Rules → Rulesets** で取り込み先に **Require a pull request before merging** を設定します。担当者の承認を必須にし、追加の変更が入ったら以前の承認を取り消す設定も有効にします。
3. **Require status checks to pass** で `production-gate` を選びます。検査定義を変える PR は、担当者が取り込み先の承認済みの検査定義でも同じ変更を隔離環境で試します。対象の SHA と両方の結果を照合してから承認します。組織の必須ワークフローを使える場合は、承認済みの検査一式を管理する別の保護済みリポジトリからも検査を必須にします。

検査は `src/` 配下の Git に記録した `.ts`、`.tsx`、`.py` を想定しています。Semgrep 1.189.0 では `.mts` と `.cts` は自動判定の対象から漏れるため、この雛形では検査漏れとして止まります。
別の場所に API や移行処理がある場合は、ワークフローの検索先、ESLint の `files`、型検査の `include` を一緒に合わせましょう。
Python だけの製品なら、コピー先で `ts-strict` のジョブ（＝検査ひとつ分の作業）を削り、最後の `needs` と `required` の両方から同じ名前を外します。

## 3. 赤いチェックが出たら

### Semgrep で書き方を見直す

Semgrep は、決めたコードの形を探す道具です。Docker（＝道具を隔離した環境で動かす仕組み）があれば、手元でも見本を確認できます。

```sh
docker run --rm --network none -v "$PWD:/src:ro" semgrep/semgrep:1.189.0 semgrep --test standards_pack/ci_guardrails/semgrep
```

`4/4` が合格です。見本の `ruleid:` は「次の行で指摘してね」、`ok:` は「次の行は通してね」という印です。ルールを変えたら、同じ名前の見本も更新しましょう。

- `project-reader-required-ts` と `project-reader-required-py` は、プロジェクトの直接の全件取得を扱います。組織と閲覧者を確かめる関数を使いましょう。製品の関数名に合わせてください。別名や関数の中の判断は、利用者ごとの試験で確かめます。
- `await-each-task` は `forEach` に渡した非同期処理（＝あとで終わる作業）の待ち忘れを扱います。順番が大事なら、`for...of` の中で1件ずつ待ちます。
- `concurrent-index-operation` は Django で PostgreSQL の索引（＝行を早く探すための目次）を作ったり消したりする操作を扱います。大きな表で書き込みを長く待たせないため、同時に更新できる操作と `atomic = False` を組み合わせます。移行中に中断した場合の再開手順も製品で確認しましょう。

### ESLint で待ち方を見直す

- `no-misused-promises` が出たら、「確認中」をそのまま条件に使っていないか見ます。たとえば `if (await isReady())` で答えを待ちます。
- `no-floating-promises` が出たら、処理の完了や失敗を誰が受け取るか決めます。ここでは `void` で結果を捨てても指摘します。
- `await-thenable` が出たら、待とうとしている値が本当にあとで結果を返すものか確認します。

### PostgreSQL で会社ごとの見え方を確かめる

テナント（＝同じサービスを利用する会社などの単位）を分ける例です。RLS（＝データベースが1行ずつ読み書きの可否を決める仕組み）を試します。

**空の使い捨て PostgreSQL 16** を用意し、管理者で接続できる手元の環境で実行します。次の `pe_test` は用意した試験用データベース名に置き換えてください。

```sh
psql -X -v ON_ERROR_STOP=1 -U postgres -d pe_test -f standards_pack/ci_guardrails/postgres/rls_test_template.sql
```

- A 社は行1だけ、B 社は行2だけ読めます。どちらも自社の行を作成・編集・削除できます。他社の行の編集・削除は0件です。他社への新規作成と所属変更は権限エラーを期待します。
- 匿名ロール（＝未ログインの人として試す権限）では、読める行も編集・削除できる行も0件です。新規作成は権限エラーを期待します。
- 結果が違えばその場で止まります。成功すると最後の `ROLLBACK` で表とロールをまとめて片付けます。

この SQL は自分で見本の表とルールを作ります。`fixture.org` は試験専用の所属ラベルです。実際の製品では確認済みの利用者と会員記録で所属を決めます。製品の移行履歴から作った試験用の表とルールに差し替え、同じ期待値を確かめましょう。

## ミニ用語集と次の一歩

- **strict** は、空かもしれない値などを厳しく調べる設定です。個別の設定で一部だけ緩めた場合も CI が止まります。
- **fixture** は、検査が期待どおりに働くかを確かめるための見本です。
- **SHA** は、どの版を検査したかを見分けるための識別子です。最終ジョブに対象の SHA、実行番号、試行回数を記録します。

この雛形が自動で試す範囲は上の3つです。元の基準は Dojo の `knowledge/standards/PRODUCTION_STANDARDS_3LAYER_v3.0.md` の Layer 3 です。製品に合わせて業務の再発防止テスト、CodeQL（＝コードを詳しく調べる道具）、配布物の署名と部品表の確認、旧版と新版でのデータ移行テストを組み合わせます。
