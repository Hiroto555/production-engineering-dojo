# Argo CDで確かめる切り戻し、供給網、災害復旧の10事例

2026年12月12日調査 · Wave 3 / Task 15 · PE-0111〜PE-0120

**切り戻しの成否は、配備履歴、Gitが指定する版、稼働中のイメージ、DBの互換性を照合して判断する。** 例えば、履歴から旧版を適用しても、Gitが新版を指したまま自動同期を再開すれば再び新版に進み得る。さらに、設定の復元で同期履歴を持ち込むと、過去の成功表示が新環境の確認を紛らわせる。以下では、運用担当者がどの証拠を見て続行・停止を決めるかを整理した。

| 主領域 | 件数 | 読みどころ |
|---|---:|---|
| 21 Rollback | 3 | 0111 履歴の再適用、0112 自動同期の停止と再開、0113 削除の順序と承認 |
| 24 Supply Chain Security | 3 | 0114 GitとHelmの署名、0115 イメージの署名、0116 来歴証明とSBOM |
| 22 Disaster Recovery | 2 | 0117 設定の復元、0118 Redis消失と担当変更時の再同期 |
| 02 Authorization | 1 | 0119 同名アプリのnamespaceを含めた認可 |
| 15 Caching | 1 | 0120 共有キャッシュの書き手の制限 |

**根拠の読み方**　出典のコミットは変更の来歴を示す。変更対象のパスはそのコミットのツリーで確認した。本文の行番号はすべて [Argo CD 固定版 1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37](https://github.com/argoproj/argo-cd/commit/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37) に固定した。別時点の変更を同一PRの実装として扱わない。公開アドバイザリに直接対応するのは最後の2件。ほかの8件は機能・運用上の事例であり、脆弱性の認定を意味しない。

**評価の読み方**　PEの重要度は本稿で見積もった顧客・運用への影響。P0は該当機能の公開前に満たす条件、P1は該当する配布・HA運用を採用するまでに整える条件。主領域で1件ずつ数える。「上流」は実装・テスト定義・PRの記録、「今回の実測」は手元で実行した確認、「自製品」は隔離した検証環境での合格条件。設計判断と原則は本稿の解釈である。

## Security Advisory 76件の内訳

指定JSONの `summary`・`description` と、ある場合はCWEを読み、不備があった制御に基づいて各IDに主カテゴリを一つ割り当てた。深刻度はJSONの `severity` をそのまま使った。公開日はUTCで2021年3月2日〜2026年11月24日。集計の母数はこのスナップショットの76件であり、特定バージョンの未修正件数や障害発生率を示さない。

| 主カテゴリ | Critical | High | Medium | Low | 合計 |
|---|---:|---:|---:|---:|---:|
| RBAC/マルチテナント認可 | 3 | 4 | 6 | 0 | 13 |
| 認証/SSO/JWT | 3 | 4 | 4 | 0 | 11 |
| パストラバーサル/リポ境界 | 1 | 3 | 5 | 0 | 9 |
| 秘密露出 | 3 | 1 | 9 | 0 | 13 |
| DoS/リソース枯渇 | 0 | 7 | 7 | 0 | 14 |
| XSS/注入 | 5 | 3 | 2 | 3 | 13 |
| その他 | 1 | 1 | 1 | 0 | 3 |
| **合計** | 16 | 23 | 34 | 3 | 76 |

- **件数ではDoSが14件で最多。** うちHighが7件。入力処理の停止に加え、共有するHelm設定の不備が全プロジェクトの依存解決を止める例も含む。入力の上限と、失敗が及ぶテナント数の両方を検査したい。
- **CriticalとHighは39件（51.3%）。** XSS/注入はCriticalが5件で最多。RBACと認証は合計24件で、うち14件がHigh以上。通常のAPIと拡張経路で認可対象を揃える必要がある（PE-0119）。
- **秘密露出13件には同じデータの別表現が繰り返し現れる。** 付表16→12→06はSecret本体、適用履歴の注釈、不正なJSONの場合へと修正対象が広がった。再発防止には過去の入力例を残し、差分・エラー・ログも検査する。関連する修正でもGHSA IDが違えば別件とした。

**複合事例の判定**　権限の範囲・取消しは認可、本人確認・期限・試行数は認証。ファイル越境は内容が機密でもリポ境界、URL・テンプレート・コマンド等を実行または表示の指示として扱うものは注入に寄せた。公開応答の過剰なフィールドやマスク漏れを秘密露出に含め、診断機能そのものの無認証公開は認証に置いた。その他は送信先の信頼、キャッシュの真正性、CSRFの3件。末尾に全IDの判断根拠を示す。

## PE-0111　履歴IDからソースとリビジョンの組を再適用する

- **領域タグ / 重要度 / 公開前必須度**　21 Rollback ／ Critical ／ **P0**
- **出典**　複数ソース対応 [PR #14124](https://github.com/argoproj/argo-cd/pull/14124) · [0e531c956e9c2c5c9933198a47221665fb8f2858](https://github.com/argoproj/argo-cd/commit/0e531c956e9c2c5c9933198a47221665fb8f2858) · [server/application/application.go](https://github.com/argoproj/argo-cd/blob/0e531c956e9c2c5c9933198a47221665fb8f2858/server/application/application.go)  
  再試行時の版選択 [PR #23038](https://github.com/argoproj/argo-cd/pull/23038) · [5a8b427322179e30f5e42a2ef92afa4a964184be](https://github.com/argoproj/argo-cd/commit/5a8b427322179e30f5e42a2ef92afa4a964184be) · [server/application/application_test.go](https://github.com/argoproj/argo-cd/blob/5a8b427322179e30f5e42a2ef92afa4a964184be/server/application/application_test.go)
- **何が問題だったか**　複数ソースのアプリでは、チャートだけを旧版に戻しても、値ファイルが新版のままなら動作が変わる。再試行中に追跡先が更新された場合も、選んだ履歴と実際の配備が食い違い得る。
- **上流で確認した実装**　履歴は単一・複数ソースを分けて保存し、保持上限で切り詰める（[履歴の記録 L1370–1395](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/controller/state.go#L1370-L1395)）。`Rollback` は削除中を拒み、`Status.History` からIDを検索する。未登録IDは `InvalidArgument`、単一・複数の両ソースが空なら `FailedPrecondition`。履歴の `Source/Revision` と `Sources/Revisions`、現行の `SyncOptions`、要求の `Prune/DryRun` を組み合わせて `SyncOperation` を作る。CLIの `--prune` は既定で無効。通常の手動同期に設定した `manualDefaults` は適用されない。[履歴選択と操作生成 L2394–2447](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/server/application/application.go#L2394-L2447) · [ソースの優先順位 L129–149](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/controller/sync.go#L129-L149) · [CLI引数 L2832–2852](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/app.go#L2832-L2852) · [手動既定値との違い L123–125](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/user-guide/auto_sync.md#L123-L125)
- **設計判断とトレードオフ**　現行の同期設定を活かせる反面、当時の環境全体を再現する保証はない。特にこの経路は `Apply` 戦略を指定し、コントローラが `skipHooks` を有効にする。通常配備時のDB移行フックが逆向きに動く前提は置けない。CloudNativePG側で扱うデータ形式やWALの復元可否は別に判定する。[戦略の受け渡し L380–386](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/controller/sync.go#L380-L386) · [第4引数の意味 L149–156](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context.go#L149-L156) · [フックの組み立て L1021–1028](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context.go#L1021-L1028)
- **検証方法（上流）**　単体テストは履歴の4フィールドの一致と、通常の再試行に `Refresh=true` があっても切り戻しではfalseになることを検査。E2Eは履歴を設定してID 1を指定し、成功・結果2リソース・履歴3件を検査する。複数の実リポジトリの組合せまでを保証するテストではない。[再試行と履歴の転記 L3624–3676](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/server/application/application_test.go#L3624-L3676) · [履歴指定E2E L698–739](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/test/e2e/app_management_test.go#L698-L739)
- **検証方法（自製品）**　旧版を（チャートA、値X）、新版を（B、Y）とする。旧IDを選び、再試行中に値Zを追加しても、解決済みの版は（A、X）、稼働イメージは旧ダイジェスト、追加済み注文は旧APIから読めることを照合する。不明IDでは新規操作0件。旧APIが現在のスキーマを読めなければ切り戻しを停止する。
- **少人数SaaSへの原則**　リリースごとに全入力の版、イメージのダイジェスト、読めるDBスキーマの範囲を同じ台帳に残す。

## PE-0112　自動同期を止め、Gitの望ましい状態を直してから再開する

- **領域タグ / 重要度 / 公開前必須度**　21 Rollback ／ High ／ **P0**
- **出典**　UIの停止操作 [PR #25719](https://github.com/argoproj/argo-cd/pull/25719) · [f3d0c1233e1f6b6f322e61b53b67a09e5a73cf4f](https://github.com/argoproj/argo-cd/commit/f3d0c1233e1f6b6f322e61b53b67a09e5a73cf4f) · [ui/src/app/applications/components/application-details/application-details.tsx](https://github.com/argoproj/argo-cd/blob/f3d0c1233e1f6b6f322e61b53b67a09e5a73cf4f/ui/src/app/applications/components/application-details/application-details.tsx)  
  権限分離 [PR #28924](https://github.com/argoproj/argo-cd/pull/28924) · [7d05a395eb4149c9c8d41cad3f27a20c3d6367fd](https://github.com/argoproj/argo-cd/commit/7d05a395eb4149c9c8d41cad3f27a20c3d6367fd) · [server/application/application.go](https://github.com/argoproj/argo-cd/blob/7d05a395eb4149c9c8d41cad3f27a20c3d6367fd/server/application/application.go)
- **何が問題だったか**　手動で旧版を適用する担当者と、Gitの新版へ収束させるコントローラが同時に動くと、復旧結果が維持されない。自動同期設定の有無だけで有効・無効を区別するのも危うい。
- **上流で確認した実装**　`automated` が存在すれば `enabled` の省略・null・trueは有効で、明示的なfalseで停止する。UIは確認後に `automated.enabled = false` を更新し、その完了を待って履歴IDを送る。サーバーも自動同期が有効なら `FailedPrecondition` を返す。別操作が残っていれば `SetAppOperation` が受付を拒む。[有効判定 L1572–1577](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/pkg/apis/application/v1alpha1/types.go#L1572-L1577) · [UIの二段階処理 L295–318](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/ui/src/app/applications/components/application-details/application-details.tsx#L295-L318) · [APIの認可と停止条件 L2380–2401](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/server/application/application.go#L2380-L2401) · [操作の競合 L1049–1072](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/argo/argo.go#L1049-L1072)
- **設計判断とトレードオフ**　停止と切り戻しは別リクエストで、途中で失敗すると停止だけが残り得る。`server.rbac.rollback.enforce.enable` の未設定時は `sync`、有効時は `rollback` 権限を検査する。自動同期設定の変更権限も別に考える。ApplicationSet管理下では親が子の設定を再生成するため、親の制御方針にも停止を反映する。[既定値 L1000–1010](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/settings/settings.go#L1000-L1010) · [移行時の権限 L241–252](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/operator-manual/rbac.md#L241-L252) · [親管理時の注意 L29–35](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/user-guide/auto_sync.md#L29-L35) · [実行中と同期状態の判定 L3030–3048](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/controller/appcontroller.go#L3030-L3048)
- **検証方法（上流）**　明示的なfalseで `OutOfSync` でも操作が生成されない試験と、機能フラグによって `sync` 単独の可否が切り替わる試験がある。[無効時の操作数 L1069–1083](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/controller/appcontroller_test.go#L1069-L1083) · [権限の組合せ L6399–6465](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/server/application/application_test.go#L6399-L6465)
- **検証方法（自製品）**　有効中は権限のある利用者でも切り戻しが拒否され、履歴が増えないことを確認する。停止後に切り戻しだけを失敗させ、停止継続を担当者に通知できるかを見る。再試行成功後はGitを旧版相当へ戻し、親からの再生成を含む2回の再照合で旧ダイジェストが保たれ、同期再開後も新版への再配備が0件なら合格とする。
- **少人数SaaSへの原則**　自動化の停止担当、停止期限、再開条件を障害記録に残す。再開前にGitの差分まで解消する。

## PE-0113　同期ウェーブで配備を進め、削除の時点と許可を分ける

- **領域タグ / 重要度 / 公開前必須度**　21 Rollback ／ Critical ／ **P0**
- **出典**　削除順の明文化 [PR #27352](https://github.com/argoproj/argo-cd/pull/27352) · [bfc332d871c1c1fde98aea123c57ae276b302b46](https://github.com/argoproj/argo-cd/commit/bfc332d871c1c1fde98aea123c57ae276b302b46) · [docs/user-guide/sync-waves.md](https://github.com/argoproj/argo-cd/blob/bfc332d871c1c1fde98aea123c57ae276b302b46/docs/user-guide/sync-waves.md)  
  ヘルス判定の例外 [PR #29623](https://github.com/argoproj/argo-cd/pull/29623) · [5f6569ec51bdb7c88a7402f9ea1395a21fe7f540](https://github.com/argoproj/argo-cd/commit/5f6569ec51bdb7c88a7402f9ea1395a21fe7f540) · [gitops-engine/pkg/sync/sync_context.go](https://github.com/argoproj/argo-cd/blob/5f6569ec51bdb7c88a7402f9ea1395a21fe7f540/gitops-engine/pkg/sync/sync_context.go)  
  確認待ちの表示 [PR #23326](https://github.com/argoproj/argo-cd/pull/23326) · [79b0981b050beb9ab747b422499481feef6abab1](https://github.com/argoproj/argo-cd/commit/79b0981b050beb9ab747b422499481feef6abab1) · [controller/state.go](https://github.com/argoproj/argo-cd/blob/79b0981b050beb9ab747b422499481feef6abab1/controller/state.go)
- **何が問題だったか**　新しいサービスが利用可能になる前に旧構成を削除すると、切り戻し先まで失う。さらに、同期に成功したという表示だけでは、後続処理に必要な依存先の準備が終わったかを判定できない。
- **上流で確認した実装**　適用順はphase、waveの昇順、kind、名前。複数段の同期で実行中の通常リソースはヘルス判定を待つが、判定が存在しないリソースや `SkipHealthCheck=true` は先に進める。削除タスクは元のwaveが高い順になるよう番号を入れ替え、その後 `PruneLast=true` 対象をSyncフェーズの末尾に移す。全対象に付けると同一waveに集まり、元の逆順による段階分けは失われる。[適用順 L126–141](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/user-guide/sync-waves.md#L126-L141) · [ヘルス判定 L558–600](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context.go#L558-L600) · [削除順の変換 L1140–1188](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context.go#L1140-L1188)
- **上流で確認した削除条件**　`Prune=false` は削除をスキップする。`Prune=confirm` はリソース指定をアプリ既定値より優先し、未承認なら `pending`。承認時刻が今回の操作開始時刻以上であることを確認する。`Delete=confirm` と `Prune=confirm` は表示用の確認要否にどちらも反映される。[設定の優先順位 L337–345](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context.go#L337-L345) · [承認待ち L1682–1691](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context.go#L1682-L1691) · [削除前の分岐 L1511–1527](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context.go#L1511-L1527) · [開始時刻の引き渡し L395–407](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/controller/sync.go#L395-L407) · [時刻比較 L4694–4704](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/pkg/apis/application/v1alpha1/types.go#L4694-L4704) · [表示の判定 L1337–1357](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/controller/state.go#L1337-L1357)
- **設計判断とトレードオフ**　最後に削除すると一時的に新旧両方の容量が要る。依存関係を保って順に廃棄する必要がある場合は、全件を同じ最終waveへ移す設定を避ける。DB移行の完了は業務データを読めるところまで検査する。
- **検証方法（上流）**　テストは通常のwave 0〜4の反転と、全体でPruneLastを有効にしたときのPod 4個のwave 5への集約を区別する。別のテストで承認前は実行中・結果0件、承認後は削除済み1件を確認する。[通常の逆順 L2870–2883](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context_test.go#L2870-L2883) · [全体指定と個別指定 L2912–2948](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context_test.go#L2912-L2948) · [確認の前後 L1242–1274](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context_test.go#L1242-L1274) · [ヘルス待ちの有無 L436–466](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/gitops-engine/pkg/sync/sync_context_test.go#L436-L466)
- **検証方法（自製品）**　順序と承認は別々に試す。新APIをwave 0で準備中に保ち、wave 1の経路更新と最終waveの旧設定削除が0件であることを観測する。次に削除対象を使い捨ての設定1個と保護対象1個に限定し、古い承認では削除0件、今回の承認後は前者だけ1件、後者は同じUIDで残ることを確認する。
- **少人数SaaSへの原則**　旧版を残す期間と削除を許す人を決める。ヘルスチェックの省略、削除の後送り、削除の承認を別々にレビューする。

## PE-0114　Gitの参照を解決し、署名者と配備する内容を照合する

- **領域タグ / 重要度 / 公開前必須度**　24 Supply Chain Security ／ Critical ／ **P0**
- **出典**　HEAD解決 [PR #29719](https://github.com/argoproj/argo-cd/pull/29719) · [3e21420481ea4dd6b62fade4250c2a3bedbd1c1e](https://github.com/argoproj/argo-cd/commit/3e21420481ea4dd6b62fade4250c2a3bedbd1c1e) · [util/git/client.go](https://github.com/argoproj/argo-cd/blob/3e21420481ea4dd6b62fade4250c2a3bedbd1c1e/util/git/client.go)  
  Git署名方針 [PR #25371](https://github.com/argoproj/argo-cd/pull/25371) · [a6c12987593d5ca7fef2b1e4d3d0bb8549750740](https://github.com/argoproj/argo-cd/commit/a6c12987593d5ca7fef2b1e4d3d0bb8549750740) · [util/sourceintegrity/source_integrity.go](https://github.com/argoproj/argo-cd/blob/a6c12987593d5ca7fef2b1e4d3d0bb8549750740/util/sourceintegrity/source_integrity.go)  
  Helmの来歴照合 [PR #30964](https://github.com/argoproj/argo-cd/pull/30964) · [f42195cc9446c597f4f4358f977ab255093019a1](https://github.com/argoproj/argo-cd/commit/f42195cc9446c597f4f4358f977ab255093019a1) · [util/sourceintegrity/source_integrity_helm.go](https://github.com/argoproj/argo-cd/blob/f42195cc9446c597f4f4358f977ab255093019a1/util/sourceintegrity/source_integrity_helm.go)
- **何が問題だったか**　同名の短い参照を先に採用すると、意図と異なるコミットを検証する可能性がある。署名が有効でも、許可したリポジトリ・署名者・版の組合せかは別途確認が必要になる。
- **上流で確認した実装**　`HEAD` の短縮名一致を保留し、解決できるシンボリック参照を優先する。解決できなければ短縮名へのフォールバックが残る。repo-serverはタグ名を保持するため元の指定があればそれを `VerifyGit` に渡す。URLに一致する方針が0件なら検査なし、複数ならエラー。`none` も検査なし。`head` は注釈付きタグならタグ自体、それ以外は先端コミットを検査し、`strict` は祖先も遡る。署名済みの承認コミット（seal）があれば各系統でそこが検査の境界になる。[同名参照の優先順位 L1560–1607](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/git/client.go#L1560-L1607) · [検証に渡す参照 L640–653](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/reposerver/repository/repository.go#L640-L653) · [方針の選択 L43–95](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/sourceintegrity/source_integrity.go#L43-L95) · [検証の深さ L130–169](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/sourceintegrity/source_integrity.go#L130-L169) · [タグと履歴の境界 L189–208](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/user-guide/source-integrity-git-gpg.md#L189-L208)
- **上流で確認した判定**　Gitでは署名結果がGoodで、許可鍵または許可主鍵に対応する署名用サブキーであることを求める。検証結果の問題は `ComparisonError` となり同期処理が終了する。Helmでは `.prov` の署名と許可鍵に加え、アーカイブのSHA-256、チャート名、要求版がある場合は版とビルドメタデータまで確認する。依存チャートは対象外。[署名鍵の照合 L240–269](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/sourceintegrity/source_integrity.go#L240-L269) · [比較エラーへの変換 L1141–1149](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/controller/state.go#L1141-L1149) · [同期中止 L226–234](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/controller/sync.go#L226-L234) · [Helmの照合 L144–189](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/sourceintegrity/source_integrity_helm.go#L144-L189) · [対象と取得失敗 L1–19](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/user-guide/source-integrity-helm-provenance.md#L1-L19)
- **設計判断とトレードオフ**　履歴を広く検査するほど過去の鍵の失効・移行が運用に響く。事前に署名を必須にするURLを列挙し、適用方針が一意かを点検する。PR #30964のレビューでは末尾の `/*` が裸のURLに一致しない点を指摘し、例に両方が入った。検証機能の無効化や方針の未適用を署名成功に数えない。[GPG無効時 L23–24](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/user-guide/source-integrity-helm-provenance.md#L23-L24) · [URLの一致条件 L48–61](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/user-guide/source-integrity-helm-provenance.md#L48-L61)
- **検証方法（上流）**　同名ブランチとシンボリック参照の選択、サブキーの主鍵が許可内・外の場合を検査する。HelmのGnuPG試験は鍵なし、未信頼、信頼付与後を区別している。[HEADの回帰試験 L880–934](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/git/client_test.go#L880-L934) · [主鍵の許否 L331–373](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/sourceintegrity/source_integrity_test.go#L331-L373) · [信頼状態の試験 L375–397](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/sourceintegrity/source_integrity_helm_test.go#L375-L397)
- **検証方法（今回の実測・Git）**　PE-0115のPR #11151、PE-0116のPR #14507、PE-0119の導入PR #11694の3コミットでGitオブジェクトIDを再計算し、署名ヘッダーを外した原文を[同梱のGitHubテスト公開鍵](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/sourceintegrity/testdata/github.asc)と照合した。OpenPGP v4の署名対象をPythonで再構成し、Ruby OpenSSLでRSA/SHA-256を検証。原文は3件とも成功し、メモリ上で先頭の `tree` を `TREE` に変えた対照は3件とも失敗した。テスト鍵と各コミットの対応だけを確かめたもので、現在の鍵の信頼性や別のコミットには一般化できない。
- **検証方法（今回の実測・Helm）**　同梱の[テスト公開鍵](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/test/fixture/gpg/D56C4FCA57A46444)と[署名付き本文 L1–11](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/sourceintegrity/testdata/helm-provenance-1.0.0.tgz.prov#L1-L11)を使用。PythonでOpenPGP v4の署名対象を組み直し、Ruby OpenSSLでRSA/SHA-512を照合した。原文は成功、メモリ上で版を1.0.1に変えると失敗した。[334バイトのチャート](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/sourceintegrity/testdata/helm-provenance-1.0.0.tgz)のSHA-256は `a7299904d85a05ce9e5ea07ec6118721a53cbca4b4bf784b0ed1dcbe3f7643bf` で、署名本文の値と一致。内部の名前・版も一致し、末尾1ビット変更後のハッシュは不一致。直接の `gpgv` はパイプ経由の鍵を読み込めず、独立した暗号照合に切り替えた。Argo CD自体の鍵信頼判定や同期可否の実行試験は含まない。
- **検証方法（自製品）**　対象URLごとに一致する有効な方針が1件とCIで検査する。`head` では許可鍵で署名した先端が通り、未署名・許可外鍵・重複方針・署名済みでも別版のチャートでは適用0件とする。sealなしの未署名の祖先を含む履歴で `head` と `strict` の差も記録する。
- **少人数SaaSへの原則**　「何を取得したか」「誰が承認したか」「検査が実行されたか」を別々に残す。署名のある旧版にも、その版を選ぶ承認を求める。

## PE-0115　ビルドの入力を固定し、出力ダイジェストにCosignで署名する

- **領域タグ / 重要度 / 公開前必須度**　24 Supply Chain Security ／ Critical ／ **P0**
- **出典**　ダイジェスト署名 [PR #11151](https://github.com/argoproj/argo-cd/pull/11151) · [1d885b7eea8c0e9d2bc8dc1e9e0e6a08e32d0363](https://github.com/argoproj/argo-cd/commit/1d885b7eea8c0e9d2bc8dc1e9e0e6a08e32d0363) · [.github/workflows/image.yaml](https://github.com/argoproj/argo-cd/blob/1d885b7eea8c0e9d2bc8dc1e9e0e6a08e32d0363/.github/workflows/image.yaml)  
  ビルド用イメージ固定 [PR #27060](https://github.com/argoproj/argo-cd/pull/27060) · [5aa83735f252824a4c364e82fabeb366039e8ae6](https://github.com/argoproj/argo-cd/commit/5aa83735f252824a4c364e82fabeb366039e8ae6) · [.github/workflows/image-reuse.yaml](https://github.com/argoproj/argo-cd/blob/5aa83735f252824a4c364e82fabeb366039e8ae6/.github/workflows/image-reuse.yaml)
- **何が問題だったか**　同じタグでも、ビルド時と配備時に異なる内容を指し得る。また、ビルド用Actionの版を固定しても、そのActionが取得する補助イメージは独立した入力である。
- **上流で確認したワークフロー**　リリースの `argocd-image` は4プラットフォームを指定し `push: true` で共通ワークフローを呼ぶ。ビルドと署名を行うジョブにOIDC用の `id-token: write` を与え、Checkoutは資格情報を永続化しない。Cosignのインストーラー、QEMU、BuildxはActionの完全SHAを指定し、さらに `tonistiigi/binfmt` と `moby/buildkit` にそれぞれ `@sha256` を指定する。DockerfileのUbuntu、Go、Nodeの参照にもダイジェストがある。[リリースからの呼出し L19–35](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L19-L35) · [権限とビルド入力 L46–102](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/image-reuse.yaml#L46-L102) · [UbuntuとGo L1–7](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/Dockerfile#L1-L7) · [Nodeとビルダー L104–124](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/Dockerfile#L104-L124)
- **上流で確認した署名対象**　配布先のタグを除いた名前を用意し、`inputs.push` が真のとき、ビルドが返した `steps.image.outputs.digest` を各配布先名に付けて `cosign sign` に渡す。リポジトリ・ワークフロー・Git SHAを注記する。このループが扱うのは出力ダイジェストであり、各CPU向け子イメージに個別署名する処理まではここから確認できない。[署名先 L120–135](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/image-reuse.yaml#L120-L135) · [ビルドと署名 L175–204](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/image-reuse.yaml#L175-L204)
- **設計判断とトレードオフ**　固定すると更新のたびに差分レビューが必要になる。署名の検証側では許可するOIDC発行者、リポジトリ、ワークフロー、リリースタグを限定する。CloudNativePGのPE-0069と同様に、配備側が照合する対象がマルチアーキテクチャ索引か子イメージかを決めておく。
- **検証方法（上流）**　検証手順には `cosign verify` で証明書の発行者・ワークフロー・リポジトリを指定する例と、イメージのダイジェストを解決して来歴の元タグを照合する例がある。[署名検証例 L29–36](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/operator-manual/signed-release-assets.md#L29-L36) · [不変参照の検証例 L73–81](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/operator-manual/signed-release-assets.md#L73-L81)
- **検証方法（今回の実測）**　3ファイルをRubyのYAMLパーサーで読み、ジョブとステップの `uses` を出現ごとに数えた。共通ワークフローは完全SHA 12件。リリースは完全SHA 10件・タグ3件・ローカル1件。通常イメージ用は完全SHA 3件・タグ1件・ローカル2件。外部29件のうちタグの4件はすべてSLSA生成器の `v2.1.0`。タグ指定の理由は当該ワークフローのコメントに記載されている。推移的な依存先や外部リポジトリ側の実体までは調べていない。[通常イメージの例外 L135–149](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/image.yaml#L135-L149) · [リリースの例外 L108–119](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L108-L119)
- **検証方法（自製品）**　候補イメージのダイジェストを1回解決し、その値で署名を検証して配備宣言も固定する。署名なし・別のワークフロー・未承認の過去タグは公開0件。検証後に検証用タグを動かしても稼働対象が変わらず、各CPUで得た子ダイジェストが承認済み索引に含まれることを確かめる。
- **少人数SaaSへの原則**　CIが何を使って作ったかと、何に署名したかを両方残す。配備時は検証したダイジェストをそのまま使う。

## PE-0116　イメージ、CLI、SBOMの来歴証明を別々に検証する

- **領域タグ / 重要度 / 公開前必須度**　24 Supply Chain Security ／ High ／ **P1**
- **出典**　SBOMの来歴証明 [PR #14507](https://github.com/argoproj/argo-cd/pull/14507) · [657df211a08c5cc8fd2bfa1c77c751efbc19b0ad](https://github.com/argoproj/argo-cd/commit/657df211a08c5cc8fd2bfa1c77c751efbc19b0ad) · [.github/workflows/release.yaml](https://github.com/argoproj/argo-cd/blob/657df211a08c5cc8fd2bfa1c77c751efbc19b0ad/.github/workflows/release.yaml)  
  pnpm対応 [PR #27339](https://github.com/argoproj/argo-cd/pull/27339) · [25b30374852bb71f0a2bdadbf8f37f604c2c7980](https://github.com/argoproj/argo-cd/commit/25b30374852bb71f0a2bdadbf8f37f604c2c7980) · [.github/workflows/release.yaml](https://github.com/argoproj/argo-cd/blob/25b30374852bb71f0a2bdadbf8f37f604c2c7980/.github/workflows/release.yaml)
- **何が問題だったか**　イメージの署名が有効でも、同じ公開ページにあるCLIやソフトウェア部品表（SBOM）がそのリリースのものかは判断できない。来歴証明（provenance）の対象ファイルと生成元を取り違えると、依存ライブラリの調査結果を誤った版に結び付けてしまう。
- **上流で確認したワークフロー**　Buildxの `provenance` と `sbom` は両方false。別ジョブが、イメージには共通ワークフローの出力ダイジェスト、CLIにはGoReleaserの成果物名とハッシュ、SBOMには `sbom.tar.gz` のSHA-256を渡す。CLIとSBOMはそれぞれ `argocd-cli.intoto.jsonl` と `argocd-sbom.intoto.jsonl` をアップロードする構成。通常のイメージ用ジョブは条件を満たすpushでGHCRを指定し、タグリリース用はQuayの名前を使う。[Buildxの出力設定 L175–185](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/image-reuse.yaml#L175-L185) · [ダイジェストの引渡し L41–44](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/image-reuse.yaml#L41-L44) · [GHCR向け L135–149](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/image.yaml#L135-L149) · [Quay向け L93–119](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L93-L119) · [CLIの対象一覧 L195–221](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L195-L221) · [SBOMのハッシュと証明 L287–313](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L287-L313)
- **上流で確認したSBOMの範囲**　ソースのSPDX、pnpmの本番依存、イメージ指定がある場合の `bom generate` 出力をまとめる。イメージの解析にはタグ付き `quay_image_name` を渡し、来歴生成のようにイメージの出力ダイジェストを直接渡してはいない。アーカイブのハッシュが正しくても、解析時にタグが指した実体や部品の網羅性は別の確認対象になる。[タグの生成 L86–96](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L86-L96) · [SPDXの入力と梱包 L254–285](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L254-L285)
- **設計判断とトレードオフ**　独立した証明はファイルごとの検証を可能にする一方、完了時刻がずれる。`goreleaser` はイメージ来歴を待つ。`post-release` はSBOM生成を待つが、CLI・SBOMの証明ジョブを直接の前提に含めていない。利用者側の公開判断には3対象の検証完了を要求する。ジョブ名だけからSLSAの達成レベルは判定しない。[CLI生成の前提 L124–132](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L124-L132) · [後処理の依存先 L315–325](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/.github/workflows/release.yaml#L315-L325)
- **検証方法（上流）**　公式手順には `slsa-verifier verify-image` と `verify-artifact` の使用例があり、ソースURIとタグを指定する。[イメージ L75–81](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/operator-manual/signed-release-assets.md#L75-L81) · [CLI L109–117](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/operator-manual/signed-release-assets.md#L109-L117) · [SBOM L141–148](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/operator-manual/signed-release-assets.md#L141-L148)
- **検証方法（今回の実測）**　YAMLの3種類の入力参照、出力ファイル名、後処理の `needs` を照合した。公開レジストリ上での署名の成立や公開順、実際のSBOMの収録内容は未確認。
- **検証方法（自製品）**　承認タグ・ソース・ビルダーを固定し、イメージ、選択したOS用CLI、SBOMそれぞれの実体と証明の対象ハッシュを照合する。SBOM生成もダイジェスト指定にし、既知の依存1件を版まで突き合わせる。別版のSBOMへの差し替え、CLIの1バイト差、証明1件の遅延では昇格を保留し、全件一致したときだけ許す。
- **少人数SaaSへの原則**　配布物ごとにハッシュと証明を対にする。部品表には、調べたイメージのダイジェストも記録する。

## PE-0117　設定の復元で、引き継ぐ履歴と再計算する状態を決める

- **領域タグ / 重要度 / 公開前必須度**　22 Disaster Recovery ／ Critical ／ **P0**
- **出典**　status除外 [PR #29219](https://github.com/argoproj/argo-cd/pull/29219) · [ec10f2e627042e29044b6de5f550f6bacf19708e](https://github.com/argoproj/argo-cd/commit/ec10f2e627042e29044b6de5f550f6bacf19708e) · [cmd/argocd/commands/admin/backup.go](https://github.com/argoproj/argo-cd/blob/ec10f2e627042e29044b6de5f550f6bacf19708e/cmd/argocd/commands/admin/backup.go)  
  削除確認 [PR #20546](https://github.com/argoproj/argo-cd/pull/20546) · [9b6d3a9a95fa77a556e68ff2c49da3f2ee6896f2](https://github.com/argoproj/argo-cd/commit/9b6d3a9a95fa77a556e68ff2c49da3f2ee6896f2) · [cmd/argocd/commands/admin/backup.go](https://github.com/argoproj/argo-cd/blob/9b6d3a9a95fa77a556e68ff2c49da3f2ee6896f2/cmd/argocd/commands/admin/backup.go)  
  復元E2E [PR #19564](https://github.com/argoproj/argo-cd/pull/19564) · [47bcb09c4a95d2187d1a2d0078dd025021f6e27a](https://github.com/argoproj/argo-cd/commit/47bcb09c4a95d2187d1a2d0078dd025021f6e27a) · [test/e2e/admin_test.go](https://github.com/argoproj/argo-cd/blob/47bcb09c4a95d2187d1a2d0078dd025021f6e27a/test/e2e/admin_test.go)
- **何が問題だったか**　制御プレーンを作り直す際に、設定だけを引き継ぐのか、過去の同期履歴も持ち込むのかで復元後の判断が変わる。対象namespaceを誤れば、コマンドが終了しても必要なApplicationが足りない場合がある。
- **上流で確認した実装**　`argocd admin export` は所定のConfigMap、名前・ラベル・注釈で選ぶSecret、AppProject、対象namespaceのApplicationとApplicationSetを出力する。制御プレーンと同じnamespaceならそのフィールドを省き、それ以外なら保持する。既定では `status` を残し、`--strip-status` で最上位の `status` を除く。Secretの中身は残る。また、ApplicationSetの一覧取得が権限不足でも警告で続行する経路がある。[手順とnamespaceの注意 L15–43](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/operator-manual/disaster_recovery.md#L15-L43) · [対象の列挙 L73–143](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/admin/backup.go#L73-L143) · [Secretの選定 L105–121](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/admin/admin.go#L105-L121) · [出力時の変換 L485–512](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/admin/backup.go#L485-L512)
- **上流で確認した復元条件**　`argocd admin import` は空のnamespaceを復元先で補い、種類・グループ・名前・namespaceで既存物と突き合わせる。新規は作成、既存で更新が必要なら現行オブジェクトのコピーを変更する。Applicationの更新で `status` を上書きするのはバックアップに当該フィールドがある場合だけ。除外版を既存環境に入れても過去の表示を消す効果はない。[照合と許可範囲 L280–317](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/admin/backup.go#L280-L317) · [作成・更新と競合 L324–363](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/admin/backup.go#L324-L363) · [種類別の更新 L515–536](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/admin/backup.go#L515-L536)
- **設計判断とトレードオフ**　履歴があればPE-0111の戻し先を探せるが、バックアップ時のHealthyは復旧先の稼働証明にならない。さらに実行時に `--prune` を指定すると、余剰Applicationのfinalizerを外す更新が削除確認よりも前にある。取消しでも完全に無変更とは限らない。復元と余剰物整理は別工程にする。[確認と更新の順序 L379–425](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/admin/backup.go#L379-L425) · [既定値 L430–439](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/admin/backup.go#L430-L439)
- **検証方法（上流）**　E2Eは制御プレーン内外のアプリをエクスポートし、インポート後に双方を取得する。単体テストは状態の除外、別namespaceの保持、Secretが変化しないことを検査する。[往復の検査 L55–82](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/test/e2e/admin_test.go#L55-L82) · [状態除外の試験 L385–479](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/admin/backup_test.go#L385-L479)
- **検証方法（自製品）**　① 取得時にクラスタID・版・namespaceを記録し、種類別の期待一覧と照合して暗号化保管する。② 本番宛て通信と自動同期を止めた隔離先で `import --dry-run` の差分を確認し、削除なしで復元する。③ 新規・既存の両方で、状態の有無、権限の許否、Secret参照、欠落・想定外削除0件を照合する。④ 検証先だけの再同期で新しい照合時刻と期待する版を確認し、代表注文を読む。設定変更の最終復元点と、障害宣言から疎通回復までの時間を記録し、事前目標と比べる。
- **少人数SaaSへの原則**　配備設定、秘密、業務DBで復元点を分ける。CloudNativePGのPITRで残す取引と、復元したアプリで読める取引を同じIDで確認する。

## PE-0118　Redis消失と担当変更の後に、変化のないアプリも再同期する

- **領域タグ / 重要度 / 公開前必須度**　22 Disaster Recovery ／ High ／ **P1**（副領域 15 Caching）
- **出典**　Redis消失 [PR #30303](https://github.com/argoproj/argo-cd/pull/30303) · [15d212e9de3a86c75705d02659d4e4725b06b244](https://github.com/argoproj/argo-cd/commit/15d212e9de3a86c75705d02659d4e4725b06b244) · [util/cache/twolevelclient.go](https://github.com/argoproj/argo-cd/blob/15d212e9de3a86c75705d02659d4e4725b06b244/util/cache/twolevelclient.go)  
  TTL更新 [PR #31376](https://github.com/argoproj/argo-cd/pull/31376) · [85d100dca46216d7c0142147d816943d59b0003a](https://github.com/argoproj/argo-cd/commit/85d100dca46216d7c0142147d816943d59b0003a) · [util/cache/twolevelclient.go](https://github.com/argoproj/argo-cd/blob/85d100dca46216d7c0142147d816943d59b0003a/util/cache/twolevelclient.go)  
  担当の再移動 [PR #30313](https://github.com/argoproj/argo-cd/pull/30313) · [f2241c3de83dbbc722a4ed07ed0cd7ccc4c52d9a](https://github.com/argoproj/argo-cd/commit/f2241c3de83dbbc722a4ed07ed0cd7ccc4c52d9a) · [controller/appcontroller.go](https://github.com/argoproj/argo-cd/blob/f2241c3de83dbbc722a4ed07ed0cd7ccc4c52d9a/controller/appcontroller.go)
- **何が問題だったか**　HA構成でも、各コントローラのメモリには値が残り、共有Redisだけが空になることがある。旧実装はローカルと同値の書き込みを省いたため、変化のないアプリほど管理リソースやツリーが復元されにくかった。PR #30303の報告ではv3.5.5で33アプリを再照合しても管理リソースのキーが15件しか戻らず、コントローラ再起動後に33件に戻った。これは投稿者の観測値である。[永続状態とRedisの位置付け L1–11](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/docs/operator-manual/high_availability.md#L1-L11)
- **上流で確認した実装**　クライアントごとに有効期間24時間の目印のキーを作る。`Set` が同値で新鮮な書き込みを省く際、既定で最大30秒に1回、目印を確認する。`ErrCacheMiss` ならメモリを破棄して目印を作り直し、今回の値を書き込む。通信エラーは消失と決めつけない。外部書き込みに失敗した場合はローカルの当該値を削除し、同値の再試行を通す。最後の点はPR #30303のレビューで検討され、実装と回帰試験に残った。[目印の生成 L14–34](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/cache/twolevelclient.go#L14-L34) · [省略条件と書込失敗 L61–99](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/cache/twolevelclient.go#L61-L99) · [消失と通信エラー L101–135](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/cache/twolevelclient.go#L101-L135)
- **上流で確認したHA時の差分**　期限付きの値は残存TTLが設定の半分以下なら再書き込みする。外部から読み込んだ値は残存TTLが分からないため、次の同値書き込みを通す。別の担当を経てアプリが戻る経路では、ツリー・管理リソース・照合時刻のローカル状態を無効にする。[外部読込の記録 L154–167](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/cache/twolevelclient.go#L154-L167) · [担当変更後の再登録 L3422–3444](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/controller/appcontroller.go#L3422-L3444) · [処理対象に戻る場合 L3477–3486](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/controller/appcontroller.go#L3477-L3486)
- **設計判断とトレードオフ**　外部I/Oを抑える代わりに、検知は書き込みの機会に依存する。目印だけ残って個別キーが消えた場合や、全アプリの次回照合までは待ち時間が残る。30秒は検査間隔であり、復旧時間の上限には使えない。DBの確定取引と異なり、再構成可能な表示状態では、古いコピーの破棄と再計算が有効になる。
- **検証方法（上流）**　消失試験は検査間隔を0にして、再度書いた3キーがすべて戻るかを調べる。別の試験で外部書込失敗後の同値再試行、担当B→A→Bでの上書き、TTLの半減後と外部読込後の書き込みを検査する。[消失後の3キー L96–119](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/cache/twolevelclient_test.go#L96-L119) · [失敗と再移動 L224–263](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/cache/twolevelclient_test.go#L224-L263) · [期限の更新 L274–292](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/cache/twolevelclient_test.go#L274-L292) · [外部読込後のTTL L311–325](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/cache/twolevelclient_test.go#L311-L325)
- **検証方法（自製品）**　専用環境で変更あり・なしのアプリを半数ずつ用意する。空の共有キャッシュへの切替、担当の往復、一時的書込失敗を別々に試す。最後の再照合後に全アプリのツリー、管理対象UID、解決済みリビジョンをKubernetesとGitに照らし、欠落・旧担当の値・重複配備が0件になるまでの時間を測る。Podの起動時刻とAPIが全件を返せる時刻を分けて記録する。
- **少人数SaaSへの原則**　復旧試験には変更のない顧客も含める。全件が再計算されるまでを復旧時間に入れる。

## PE-0119　拡張プロキシでも同名アプリをnamespaceごとに認可する

- **領域タグ / 重要度 / 公開前必須度**　02 Authorization（Multi-tenant RBAC） ／ High ／ **P0**
- **出典**　[GHSA-g3ff-q88g-chrj](https://github.com/argoproj/argo-cd/security/advisories/GHSA-g3ff-q88g-chrj)（Medium）  
  修正 （番号は参照した修正履歴に記載なし） · [ba80c9664880306b5c17404ea71af877e9190f94](https://github.com/argoproj/argo-cd/commit/ba80c9664880306b5c17404ea71af877e9190f94) · [server/extension/extension.go](https://github.com/argoproj/argo-cd/blob/ba80c9664880306b5c17404ea71af877e9190f94/server/extension/extension.go)  
  認可機能の導入 [PR #11694](https://github.com/argoproj/argo-cd/pull/11694) · [974c2de1686521437fa755a180b8d0593e9c0533](https://github.com/argoproj/argo-cd/commit/974c2de1686521437fa755a180b8d0593e9c0533) · [server/extension/extension.go](https://github.com/argoproj/argo-cd/blob/974c2de1686521437fa755a180b8d0593e9c0533/server/extension/extension.go)
- **何が問題だったか**　プロキシ拡張と複数namespaceのApplication管理を併用する場合、通常APIは `project/namespace/name` を検査する一方、拡張では `project/name` に縮んでいた。同じプロジェクトで同名のアプリを持つテナントを識別できない。Advisory記載の修正版は3.3.15、3.4.10、3.5.4、3.6.0-rc2。公式深刻度はMedium。共有環境で別顧客への転送が起きる影響を本稿ではHighとした。
- **上流で確認した差分**　従来は `RBACName` の既定namespaceと対象namespaceに同じ値を渡していた。修正後は第1引数を制御プレーンの `m.namespace` にし、対象がその外なら3要素で認可する。`applications/get` と `extensions/invoke` を検査後、取得したアプリのプロジェクトと申告値を照合し、配備先の許可も確認する。[識別子の生成規則 L7–13](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/util/security/rbac.go#L7-L13) · [拡張への転送前の検査 L680–722](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/server/extension/extension.go#L680-L722)
- **設計判断とトレードオフ**　制御プレーン内では既存の2要素の規則を維持できる。一方で、広いワイルドカードは2要素と3要素の両方に一致し得る。通常APIが対象を区別していても、拡張の認可対象が同じとは限らない。
- **検証方法（上流）**　E2Eは対象を完全一致で指定し、拡張呼出しは両方に許す。2要素の読取権限ではHTTP 401かつバックエンド到達0回、3要素を許すと200かつ到達あり。応答コードだけで済ませていない。[権限と到達回数の対照 L55–102](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/test/e2e/extension_proxy_rbac_test.go#L55-L102)
- **検証方法（自製品）**　テナントAとBに同じ表示名のアプリを用意し、Aだけ許可する。通常API、拡張、非同期処理の経路でAは成功、Bは拒否、B向けの転送・ジョブ・キャッシュ書込は各0件を確認する。権限を入れ替え、同じ試験で結果が反転することも見る。
- **少人数SaaSへの原則**　対象の識別子を作る関数を全経路で共有する。拒否時は外部サービスに何も届かなかったことまで検査する。

## PE-0120　再構成できる共有キャッシュでも書き手を制限する

- **領域タグ / 重要度 / 公開前必須度**　15 Caching（状態分離） ／ Critical ／ **P0**
- **出典**　[GHSA-9766-5277-j5hr](https://github.com/argoproj/argo-cd/security/advisories/GHSA-9766-5277-j5hr)（Critical）  
  標準構成の修正 （番号は参照した修正履歴に記載なし） · [13d5803e7587f59db85862a368f03383447a1953](https://github.com/argoproj/argo-cd/commit/13d5803e7587f59db85862a368f03383447a1953) · [manifests/base/redis/argocd-redis-deployment.yaml](https://github.com/argoproj/argo-cd/blob/13d5803e7587f59db85862a368f03383447a1953/manifests/base/redis/argocd-redis-deployment.yaml)  
  後続のCLI対応 [PR #19599](https://github.com/argoproj/argo-cd/pull/19599) · [fcc186bdd56b38ff08a75d37046d5d98c4c6359b](https://github.com/argoproj/argo-cd/commit/fcc186bdd56b38ff08a75d37046d5d98c4c6359b) · [cmd/argocd/commands/headless/headless.go](https://github.com/argoproj/argo-cd/blob/fcc186bdd56b38ff08a75d37046d5d98c4c6359b/cmd/argocd/commands/headless/headless.go)
- **何が問題だったか**　Advisoryは、Redisへの書き込みが可能な主体がマニフェストやリソースツリーの内容を変えられること、鍵なしのハッシュだけでは発行元を確認できないことを報告した。配備や閲覧に使う共有状態が、別の権限で動く処理への入力になる。PE-0118で扱った再構成可能性と、誰の値を信じるかは独立した問題である。
- **上流で確認した差分**　GHSAに結び付く修正は標準インストールでRedis認証を有効にするもの。固定版の非HA構成では初期化コンテナが `redis-initial-password` を実行し、Secret作成時に `AlreadyExists` を許容し、必要なキーの存在を確認する。Redisの `requirepass` とrepo-serverが同じSecret `argocd-redis` の `auth` を使う。後続PRでヘッドレスCLIの転送クライアントにもパスワードを渡す。[Secret作成と確認 L61–85](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/admin/redis_initial_password.go#L61-L85) · [初期化と認証設定 L18–58](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/manifests/base/redis/argocd-redis-deployment.yaml#L18-L58) · [利用側の参照 L26–32](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/manifests/base/repo-server/argocd-repo-server-deployment.yaml#L26-L32) · [CLIの接続設定 L56–71](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/headless/headless.go#L56-L71) · [認証情報の受け渡し L269–273](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/cmd/argocd/commands/headless/headless.go#L269-L273)
- **設計判断とトレードオフ**　標準のNetworkPolicyも受信元をAPIサーバー、repo-server、application-controllerのPodラベルに絞る。実効性は導入先のネットワーク構成に依存する。共有パスワードは接続者を限定できるが、認証済みの各書き手を個別に区別するものではない。この修正から全エントリへの署名、テナント単位の隔離、外部RedisやHA構成での同じ設定は断定できない。[標準の受信規則 L9–28](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/manifests/base/redis/argocd-redis-network-policy.yaml#L9-L28)
- **検証方法（上流）**　偽のKubernetesクライアントを使う単体テストは正しいSecret、Secret欠落、キー欠落で、接続設定に入る値とエラーを区別する。実際の通信制御までは対象にしていない。[パスワード読込の3条件 L53–108](https://github.com/argoproj/argo-cd/blob/1266aba1f0539bfcb5eb5ec587cd1bfa1a6bab37/common/common_test.go#L53-L108)
- **検証方法（自製品）**　検証専用環境で通常のアプリ用IDと配備用IDを分ける。前者に配備キャッシュの読書き権限がなく、後者だけが正しい認証で更新できることを確認する。テナント・環境・版を含むキーで同名データを保存し、相互参照0件、鍵更新後も承認済みの版と一致、取得不能時は信頼できるソースからの再計算まで配備保留を合格条件とする。
- **少人数SaaSへの原則**　キャッシュの権限は、その値を使って何ができるかで決める。配備判断に使う値は通常のアプリから分離する。

## 復旧演習で突き合わせる証拠

次は自製品向けの演習案。CloudNativePGの既存記録（PE-0061〜PE-0070）と今回の境界を一つのシナリオで確認する。

| 判断 | DB層で残す証拠 | アプリ配備層で残す証拠 | 続行を止める条件 |
|---|---|---|---|
| 旧版に戻す | 旧版が読めるスキーマと移行後の取引ID | 履歴の全入力、適用中のダイジェスト、同期の停止記録 | 旧版で確定済み取引を読めない |
| 復旧先へ切り替える | 最終確定取引、復元対象時点、書き手の切替 | 設定一覧、再照合した時刻と版、全テナントの疎通 | 古い状態表示しかない、または旧環境も配備を続ける |
| 配布物を承認する | DB側イメージの索引と対象CPUのダイジェスト | 署名済みソース、イメージ、CLI、SBOMの証明 | 同じ版への対応を一つでも確認できない |

## 付表　Advisory全76件の分類台帳

行番号は入力配列の先頭を01とした順番。各リンクはJSONの `html_url`。理由は分類用に要約した。PE-0119・PE-0120の出典と台帳は同じ2件を参照しており、集計は台帳の行だけを使う。

| No. | GitHub Security Advisory | 深刻度 | 主カテゴリ | 分類の根拠 |
|---:|---|---|---|---|
| 01 | [GHSA-fw5c-w8rc-j7fx](https://github.com/argoproj/argo-cd/security/advisories/GHSA-fw5c-w8rc-j7fx) | Critical | XSS/注入 | Helmのプラグイン探索先をリポジトリ内の設定が決め、外部コードを実行 |
| 02 | [GHSA-9v9p-x54c-58gc](https://github.com/argoproj/argo-cd/security/advisories/GHSA-9v9p-x54c-58gc) | Critical | XSS/注入 | Kustomizeのリモート参照をGitの引数として解釈 |
| 03 | [GHSA-m3vr-7329-44ww](https://github.com/argoproj/argo-cd/security/advisories/GHSA-m3vr-7329-44ww) | Critical | パストラバーサル/リポ境界 | Jsonnetのimportが読取先をリポジトリ内に限定しない |
| 04 | [GHSA-v2hj-322q-6cg4](https://github.com/argoproj/argo-cd/security/advisories/GHSA-v2hj-322q-6cg4) | Medium | XSS/注入 | Helmリリース名をテンプレートとして評価 |
| 05 | [GHSA-w7rw-fg89-2cjf](https://github.com/argoproj/argo-cd/security/advisories/GHSA-w7rw-fg89-2cjf) | High | DoS/リソース枯渇 | 認証前のリポジトリURL書き換えでnil参照 |
| 06 | [GHSA-jj8j-82j2-7ph7](https://github.com/argoproj/argo-cd/security/advisories/GHSA-jj8j-82j2-7ph7) | Medium | 秘密露出 | last-applied注釈が不正JSONのときマスクを省略 |
| 07 | [GHSA-rxm8-qc6h-3c8h](https://github.com/argoproj/argo-cd/security/advisories/GHSA-rxm8-qc6h-3c8h) | High | XSS/注入 | HelmチャートのhomeリンクでURLスキームを未検査 |
| 08 | [GHSA-fmxq-cgp8-87wp](https://github.com/argoproj/argo-cd/security/advisories/GHSA-fmxq-cgp8-87wp) | Critical | RBAC/マルチテナント認可 | 削除フックがAppProjectの配備制約を通らない |
| 09 | [GHSA-w996-f2wq-x9c6](https://github.com/argoproj/argo-cd/security/advisories/GHSA-w996-f2wq-x9c6) | Medium | DoS/リソース枯渇 | OCIマニフェストの読取サイズに上限なし |
| 10 | [GHSA-mfgm-4p7x-3ccr](https://github.com/argoproj/argo-cd/security/advisories/GHSA-mfgm-4p7x-3ccr) | High | RBAC/マルチテナント認可 | 既存リポジトリへのupsertで更新権限を未確認 |
| 11 | [GHSA-j6cw-g6p4-7hch](https://github.com/argoproj/argo-cd/security/advisories/GHSA-j6cw-g6p4-7hch) | High | XSS/注入 | SSHプロキシの値をコマンドとして解釈 |
| 12 | [GHSA-rg3g-4rw9-gqrp](https://github.com/argoproj/argo-cd/security/advisories/GHSA-rg3g-4rw9-gqrp) | Medium | 秘密露出 | ServerSideDiffでSecretの注釈を隠し切れない |
| 13 | [GHSA-h98r-wv3h-fr38](https://github.com/argoproj/argo-cd/security/advisories/GHSA-h98r-wv3h-fr38) | High | XSS/注入 | Applicationのリンク注釈から危険なURLを表示 |
| 14 | [GHSA-rq7v-q562-vwcq](https://github.com/argoproj/argo-cd/security/advisories/GHSA-rq7v-q562-vwcq) | High | パストラバーサル/リポ境界 | tar展開先の検査で先行するシンボリックリンクを考慮せず |
| 15 | [GHSA-g3ff-q88g-chrj](https://github.com/argoproj/argo-cd/security/advisories/GHSA-g3ff-q88g-chrj) | Medium | RBAC/マルチテナント認可 | 拡張プロキシの認可名からnamespaceが欠落（PE-0119） |
| 16 | [GHSA-3v3m-wc6v-x4x3](https://github.com/argoproj/argo-cd/security/advisories/GHSA-3v3m-wc6v-x4x3) | Critical | 秘密露出 | ServerSideDiffがSecret本体を平文で返す |
| 17 | [GHSA-q4f6-wc8m-r246](https://github.com/argoproj/argo-cd/security/advisories/GHSA-q4f6-wc8m-r246) | Medium | その他 | Webhookの入力から資格情報を送るホストを決定（SSRF） |
| 18 | [GHSA-8cfq-7w4v-ggm3](https://github.com/argoproj/argo-cd/security/advisories/GHSA-8cfq-7w4v-ggm3) | Medium | 秘密露出 | 秘密を展開済みのDex設定が他ユーザーにも読める |
| 19 | [GHSA-rvmf-gjc9-wjgq](https://github.com/argoproj/argo-cd/security/advisories/GHSA-rvmf-gjc9-wjgq) | High | RBAC/マルチテナント認可 | ApplicationSetの削除時に許可namespaceを未確認 |
| 20 | [GHSA-786q-9hcg-v9ff](https://github.com/argoproj/argo-cd/security/advisories/GHSA-786q-9hcg-v9ff) | Critical | 秘密露出 | プロジェクト詳細の応答からリポジトリ資格情報を除外せず |
| 21 | [GHSA-gpx4-37g2-c8pv](https://github.com/argoproj/argo-cd/security/advisories/GHSA-gpx4-37g2-c8pv) | High | DoS/リソース枯渇 | Azure DevOpsの通知処理で例外がプロセスに波及 |
| 22 | [GHSA-f9gq-prrc-hrhc](https://github.com/argoproj/argo-cd/security/advisories/GHSA-f9gq-prrc-hrhc) | High | DoS/リソース枯渇 | Bitbucket Serverの通知処理でpanic |
| 23 | [GHSA-4439-h7jw-5cjj](https://github.com/argoproj/argo-cd/security/advisories/GHSA-4439-h7jw-5cjj) | High | 認証/SSO/JWT | 同時ログインの失敗回数を正しく制限できない |
| 24 | [GHSA-h67h-99w8-xf8r](https://github.com/argoproj/argo-cd/security/advisories/GHSA-h67h-99w8-xf8r) | High | DoS/リソース枯渇 | 空のリポジトリパス処理で範囲外参照 |
| 25 | [GHSA-wp4p-9pxh-cgx2](https://github.com/argoproj/argo-cd/security/advisories/GHSA-wp4p-9pxh-cgx2) | High | DoS/リソース枯渇 | Gogsの通知処理で不正な入力を処理できず停止 |
| 26 | [GHSA-g88p-r42r-ppp9](https://github.com/argoproj/argo-cd/security/advisories/GHSA-g88p-r42r-ppp9) | Medium | DoS/リソース枯渇 | 資格情報の並行更新で競合しサーバー停止 |
| 27 | [GHSA-v8wx-v5jq-qhhw](https://github.com/argoproj/argo-cd/security/advisories/GHSA-v8wx-v5jq-qhhw) | Medium | RBAC/マルチテナント認可 | 端末セッションに実行権限の取消しが反映されない |
| 28 | [GHSA-9m6p-x4h2-6frq](https://github.com/argoproj/argo-cd/security/advisories/GHSA-9m6p-x4h2-6frq) | Medium | DoS/リソース枯渇 | 差分除外のjq評価でメモリを使い切る |
| 29 | [GHSA-jmvp-698c-4x3w](https://github.com/argoproj/argo-cd/security/advisories/GHSA-jmvp-698c-4x3w) | High | DoS/リソース枯渇 | Webhookの大きなJSONが過剰なメモリ確保を招く |
| 30 | [GHSA-jhwx-mhww-rgc3](https://github.com/argoproj/argo-cd/security/advisories/GHSA-jhwx-mhww-rgc3) | Medium | DoS/リソース枯渇 | Helm索引取得時のサイズ・時間を制限せずメモリ枯渇 |
| 31 | [GHSA-9mrf-wvv5-62p9](https://github.com/argoproj/argo-cd/security/advisories/GHSA-9mrf-wvv5-62p9) | Medium | 認証/SSO/JWT | メトリクス用ポートに認証のないプロファイラを公開 |
| 32 | [GHSA-9766-5277-j5hr](https://github.com/argoproj/argo-cd/security/advisories/GHSA-9766-5277-j5hr) | Critical | その他 | Redisの共有データに対する真正性の検証不足（PE-0120） |
| 33 | [GHSA-92mw-q256-5vwg](https://github.com/argoproj/argo-cd/security/advisories/GHSA-92mw-q256-5vwg) | High | その他 | ブラウザからの要求の正当性を確認できない（CSRF） |
| 34 | [GHSA-87p9-x75h-p4j2](https://github.com/argoproj/argo-cd/security/advisories/GHSA-87p9-x75h-p4j2) | Medium | 秘密露出 | 公開設定の応答からパスワード規則を除外せず |
| 35 | [GHSA-g623-jcgg-mhmm](https://github.com/argoproj/argo-cd/security/advisories/GHSA-g623-jcgg-mhmm) | Medium | RBAC/マルチテナント認可 | 作成経路のローカル同期で上書き権限を未確認 |
| 36 | [GHSA-hr74-g9pw-j38m](https://github.com/argoproj/argo-cd/security/advisories/GHSA-hr74-g9pw-j38m) | High | 秘密露出 | クラスタ生成時に適用履歴の注釈から資格情報が流出 |
| 37 | [GHSA-2vgg-9h6w-m454](https://github.com/argoproj/argo-cd/security/advisories/GHSA-2vgg-9h6w-m454) | Medium | 認証/SSO/JWT | キャッシュから失敗履歴が追い出されログイン制限が失効 |
| 38 | [GHSA-6v85-wr92-q4p7](https://github.com/argoproj/argo-cd/security/advisories/GHSA-6v85-wr92-q4p7) | High | DoS/リソース枯渇 | 共有配列の並行変更でサービス停止 |
| 39 | [GHSA-x32m-mvfj-52xv](https://github.com/argoproj/argo-cd/security/advisories/GHSA-x32m-mvfj-52xv) | Medium | 認証/SSO/JWT | 再起動でメモリ上の失敗履歴が消えログイン制限が失効 |
| 40 | [GHSA-8f76-vwjj-hxgq](https://github.com/argoproj/argo-cd/security/advisories/GHSA-8f76-vwjj-hxgq) | High | RBAC/マルチテナント認可 | 一部のPR生成処理でSCM接続許可リストが未適用 |
| 41 | [GHSA-2gvw-w6fj-7m3c](https://github.com/argoproj/argo-cd/security/advisories/GHSA-2gvw-w6fj-7m3c) | Medium | RBAC/マルチテナント認可 | APIがプロジェクトのsourceNamespacesを強制しない |
| 42 | [GHSA-jwv5-8mqv-g387](https://github.com/argoproj/argo-cd/security/advisories/GHSA-jwv5-8mqv-g387) | Critical | XSS/注入 | アプリ概要のリンクでプロトコル検査が不十分 |
| 43 | [GHSA-2hj5-g64g-fp6p](https://github.com/argoproj/argo-cd/security/advisories/GHSA-2hj5-g64g-fp6p) | Critical | XSS/注入 | リポジトリ画面のリンクでプロトコル検査が不十分 |
| 44 | [GHSA-47g2-qmh2-749v](https://github.com/argoproj/argo-cd/security/advisories/GHSA-47g2-qmh2-749v) | Medium | 秘密露出 | パッチ適用エラーにSecret値が残る |
| 45 | [GHSA-fwr2-64vr-xv9m](https://github.com/argoproj/argo-cd/security/advisories/GHSA-fwr2-64vr-xv9m) | Critical | 秘密露出 | クラスタ詳細に適用履歴の注釈経由で秘密が残る |
| 46 | [GHSA-94mc-2ch7-r5r5](https://github.com/argoproj/argo-cd/security/advisories/GHSA-94mc-2ch7-r5r5) | Medium | DoS/リソース枯渇 | 全プロジェクトのHelm設定を混在させ、一つの不備で依存解決が停止 |
| 47 | [GHSA-mv6w-j4xc-qpfw](https://github.com/argoproj/argo-cd/security/advisories/GHSA-mv6w-j4xc-qpfw) | Medium | 秘密露出 | リポジトリのエラーとログから資格情報を除外せず |
| 48 | [GHSA-g687-f2gx-6wm8](https://github.com/argoproj/argo-cd/security/advisories/GHSA-g687-f2gx-6wm8) | Medium | DoS/リソース枯渇 | 圧縮ファイルの展開量を制限せずrepo-serverが停止 |
| 49 | [GHSA-3jfq-742w-xg8j](https://github.com/argoproj/argo-cd/security/advisories/GHSA-3jfq-742w-xg8j) | Critical | RBAC/マルチテナント認可 | 一つのクラスタの更新権限が別クラスタに及ぶ |
| 50 | [GHSA-3cqf-953p-h5cp](https://github.com/argoproj/argo-cd/security/advisories/GHSA-3cqf-953p-h5cp) | Medium | RBAC/マルチテナント認可 | エラーの違いで権限外クラスタの存在が判明 |
| 51 | [GHSA-6p4m-hw2h-6gmw](https://github.com/argoproj/argo-cd/security/advisories/GHSA-6p4m-hw2h-6gmw) | High | RBAC/マルチテナント認可 | シャーディング時に管理対象外namespaceのアプリを処理 |
| 52 | [GHSA-c8xw-vjgf-94hr](https://github.com/argoproj/argo-cd/security/advisories/GHSA-c8xw-vjgf-94hr) | Medium | 認証/SSO/JWT | トークン期限切れ後も端末セッションが継続 |
| 53 | [GHSA-2q5c-qw9c-fmvq](https://github.com/argoproj/argo-cd/security/advisories/GHSA-2q5c-qw9c-fmvq) | Medium | RBAC/マルチテナント認可 | エラーの違いで権限外アプリの存在が判明 |
| 54 | [GHSA-6jqw-jwf5-rp8h](https://github.com/argoproj/argo-cd/security/advisories/GHSA-6jqw-jwf5-rp8h) | Medium | パストラバーサル/リポ境界 | Helmチャートの参照が別の作業領域に到達 |
| 55 | [GHSA-q9hr-j4rf-8fjc](https://github.com/argoproj/argo-cd/security/advisories/GHSA-q9hr-j4rf-8fjc) | Critical | 認証/SSO/JWT | JWTの宛先audを未検証 |
| 56 | [GHSA-v9xr-fwqf-mgq4](https://github.com/argoproj/argo-cd/security/advisories/GHSA-v9xr-fwqf-mgq4) | Medium | パストラバーサル/リポ境界 | パラメータ上書きファイルのリンク先を未検証 |
| 57 | [GHSA-2m7h-86qq-fp4v](https://github.com/argoproj/argo-cd/security/advisories/GHSA-2m7h-86qq-fp4v) | High | 認証/SSO/JWT | PKCE・OAuth2・OIDC用の乱数が不十分 |
| 58 | [GHSA-jhqp-vf4w-rpwq](https://github.com/argoproj/argo-cd/security/advisories/GHSA-jhqp-vf4w-rpwq) | Medium | DoS/リソース枯渇 | ディレクトリ型アプリの巨大なマニフェストを読み込む |
| 59 | [GHSA-q4w5-4gq2-98vm](https://github.com/argoproj/argo-cd/security/advisories/GHSA-q4w5-4gq2-98vm) | Medium | パストラバーサル/リポ境界 | YAML読込時に境界外のリンク先を参照 |
| 60 | [GHSA-pmjg-52h9-72qv](https://github.com/argoproj/argo-cd/security/advisories/GHSA-pmjg-52h9-72qv) | Low | XSS/注入 | SSOコールバックで鍵漏えいを前提とするスクリプト注入 |
| 61 | [GHSA-h4w9-6x78-8vrj](https://github.com/argoproj/argo-cd/security/advisories/GHSA-h4w9-6x78-8vrj) | Critical | XSS/注入 | Deploymentの外部リンクで危険なスキームを許可 |
| 62 | [GHSA-r642-gv9p-2wjj](https://github.com/argoproj/argo-cd/security/advisories/GHSA-r642-gv9p-2wjj) | Critical | 認証/SSO/JWT | 匿名アクセス時に無効なJWTの主張を信頼 |
| 63 | [GHSA-xmg8-99r8-jc2j](https://github.com/argoproj/argo-cd/security/advisories/GHSA-xmg8-99r8-jc2j) | Low | XSS/注入 | SSOエラー表示に任意の文言を挿入（テキストのみ） |
| 64 | [GHSA-7943-82jg-wmw5](https://github.com/argoproj/argo-cd/security/advisories/GHSA-7943-82jg-wmw5) | High | 認証/SSO/JWT | OIDCプロバイダーのTLS証明書検証を省略 |
| 65 | [GHSA-6gcg-hp2x-q54h](https://github.com/argoproj/argo-cd/security/advisories/GHSA-6gcg-hp2x-q54h) | Medium | パストラバーサル/リポ境界 | マニフェスト・JSONのリンク先が作業領域外 |
| 66 | [GHSA-2f5v-8r3f-8pww](https://github.com/argoproj/argo-cd/security/advisories/GHSA-2f5v-8r3f-8pww) | Critical | RBAC/マルチテナント認可 | リソースのアクセス制御不足による管理者権限への昇格 |
| 67 | [GHSA-r9cr-hvjj-496v](https://github.com/argoproj/argo-cd/security/advisories/GHSA-r9cr-hvjj-496v) | High | パストラバーサル/リポ境界 | リポジトリ読取経路で境界外パスを参照 |
| 68 | [GHSA-h6h5-6fmq-rh28](https://github.com/argoproj/argo-cd/security/advisories/GHSA-h6h5-6fmq-rh28) | Medium | パストラバーサル/リポ境界 | リポジトリ内に限定すべきパスが上位へ遡れる |
| 69 | [GHSA-63qx-x74g-jcr7](https://github.com/argoproj/argo-cd/security/advisories/GHSA-63qx-x74g-jcr7) | High | パストラバーサル/リポ境界 | Helm値ファイルの相対パスとリンク先が境界外 |
| 70 | [GHSA-fp89-h8pj-8894](https://github.com/argoproj/argo-cd/security/advisories/GHSA-fp89-h8pj-8894) | Medium | 秘密露出 | UI編集時のエラーとログにSecret値が残る |
| 71 | [GHSA-qq5v-f4c3-395c](https://github.com/argoproj/argo-cd/security/advisories/GHSA-qq5v-f4c3-395c) | Medium | XSS/注入 | CLIのSSOエラー表示にスクリプトを注入 |
| 72 | [GHSA-6w87-g839-9wv7](https://github.com/argoproj/argo-cd/security/advisories/GHSA-6w87-g839-9wv7) | Medium | 秘密露出 | Helm OCIの認証情報をログに記録 |
| 73 | [GHSA-9h6w-j7w4-jr52](https://github.com/argoproj/argo-cd/security/advisories/GHSA-9h6w-j7w4-jr52) | Critical | 認証/SSO/JWT | 対話ログインのJWTに有効期限がなく無効化後も有効 |
| 74 | [GHSA-pfgj-mh5m-2p48](https://github.com/argoproj/argo-cd/security/advisories/GHSA-pfgj-mh5m-2p48) | Medium | 秘密露出 | 公開バージョン応答に内部ツールの詳細が残る |
| 75 | [GHSA-pg99-h5gc-446r](https://github.com/argoproj/argo-cd/security/advisories/GHSA-pg99-h5gc-446r) | Low | XSS/注入 | 旧ブラウザ向けのXSS防御ヘッダーが欠落 |
| 76 | [GHSA-86m4-q4hw-93p2](https://github.com/argoproj/argo-cd/security/advisories/GHSA-86m4-q4hw-93p2) | High | 認証/SSO/JWT | ログアウトで無期限のローカルトークンを失効させない |

## 照合記録

- **入力**　`data/candidates/wave3_argo-cd_advisories.json` 76件、`data/candidates/wave3_argo-cd_prs.json` はタスク説明の200件に対し実測224件（全件マージ済み、PR番号の重複なし）、`data/candidates/wave3_argo-cd_commits.json` 120件。PRとコミットはSHAで37件重なる。PR #30964、#30303、#31376は候補JSONのマージSHA・URLと照合し、採用したレビューの指摘は実装と照合した。ほかは同リポジトリの履歴で補った。
- **Python検算**　台帳を再読込し、ID・深刻度・URLをJSONと順番まで照合。76行、固有ID 76、未分類・重複・余分なIDは各0件。主カテゴリごとに `Counter` で再集計し7行×4列と行・列合計を検査した。Critical 16、High 23、Medium 34、Low 3。PEは0111〜0120の連番10件で主領域は3＋3＋2＋1＋1件。
- **固定した証拠**　変更24件と本文参照版のコミットが存在すること、変更対象が親との差分に入ること、固定版の参照ファイル52個と行範囲104か所を照合した。部分クローンの遅延取得を無効化し、過去のファイルはGitのツリー情報、本文で使うコードは固定版の内容を確認した。出典の公開PR番号が分からないセキュリティ修正はGHSAとコミットを使った。
- **実行範囲**　今回実行したのは上記の照合、3コミットとテスト用チャートの署名・ハッシュ照合、ワークフローの静的解析。上流Goテスト・E2E、実クラスタの切り戻し・復元・HA切替、実配布物のCosign・SLSA検証、RPO/RTOの実測は行っていない。
