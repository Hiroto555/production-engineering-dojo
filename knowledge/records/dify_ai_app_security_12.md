# DifyのAIアプリ層を本番で守るための12事例

**Wave 4・Task 19 ｜ PE-0143〜PE-0154 ｜ 2026-12-12**

公開前にまず確認したいのは、**モデルが選んだ宛先・データ・操作を、誰のどの権限で実行するか**である。指定の22件中、認可が10件、注入が5件を占める。検索ルーターが選ぶDataset、チャットの図表、出力再試行時のツール枠には、それぞれ実行直前の検査が必要になる。

## 1. 集計範囲と証拠の読み方

- 母集団は [Advisory JSON](../../data/candidates/wave4_dify_advisories.json) の22 ID。公開日はUTCで2025-04-17〜2026-11-14。CVE記載は16件。[公式一覧](https://github.com/langgenius/dify/security/advisories)のうち、指定JSONに収録された範囲に集計を限定した。
- [PR JSON](../../data/candidates/wave4_dify_prs.json) は指示書の250件に対して実データがマージ済み295件、番号重複なし。全件を選定対象とした。`review_comments_count` の合計418件に対し、`reviews[].comments[]` の収録本文は395件。レビューの判断には読めた本文だけを用いた。[重要コミット JSON](../../data/candidates/wave4_dify_commits.json) は150 SHA。
- ローカル部分クローンの比較基準 **S** は [`6370002fa435abe25d579a299216bb33f7968d54`](https://github.com/langgenius/dify/commit/6370002fa435abe25d579a299216bb33f7968d54)。各ファイルのリンクは調査した版に固定した。追加の履歴は該当コミットの変更パスと個別差分を照合した。Sでの補足観察には、変更当時と異なる箇所がある。
- **明示** はAdvisory本文が修正PRを名指しした場合、**対応候補** は対象と処理が一致する場合、**関連** は防御論点が共通する場合を表す。後二者で修正版を確定しない。個別GHSAとの紐付けがない改善・テストも含むため、12例を脆弱性12件として加算しない。
- **重要度・P0/P1** は自製品向けの判断。P0は該当機能の公開を止める条件、P1は負荷拡大や対象機能の利用範囲を広げる前の必須条件。上流の深刻度とは独立。各例の「想定」は防御設計のための仮説であり、実際の侵害を示さない。

### 主因別の件数と深刻度

一つの事象に複数の入口があっても、最初に破られた保護目的で一つに分類した。A03は所有範囲の確認、A09は配信時の能動的解釈、A14はサーバー側通信の制約を主因とした。A01は制限キーの真正性、A22は画面の埋め込み制御として「その他」に含めた。深刻度はJSONの `severity` をそのまま集計した。

| 主カテゴリ | 略称 | Critical | High | Medium | Low | 合計 |
|---|---|---:|---:|---:|---:|---:|
| コード実行・Sandbox | 実行 | 0 | 0 | 0 | 0 | 0 |
| SSRF・外部ツール | 外部通信 | 0 | 1 | 0 | 1 | 2 |
| 認可・マルチテナント・RAG境界 | 認可 | 0 | 4 | 6 | 0 | 10 |
| テンプレート・プロンプト・XSS注入 | 注入 | 0 | 2 | 3 | 0 | 5 |
| ファイル・パストラバーサル | ファイル | 0 | 0 | 0 | 0 | 0 |
| 認証・秘密露出 | 認証・秘密 | 0 | 1 | 1 | 1 | 3 |
| その他 | その他 | 0 | 0 | 1 | 1 | 2 |
| **合計** | | **0** | **8** | **11** | **3** | **22** |

認可は **45.5%**、注入は **22.7%**。両者で **15/22件（68.2%）**、Highも **6/8件** を占める。注入5件はいずれもXSS。SSTI・プロンプト注入・Sandbox脱出・XXE・ZIP爆弾が公表されたという集計にはしていない。ゼロ件の領域は変更履歴と試験で補う。

### 全22件の台帳

A番号はJSONの並び順で固定した。GHSAは公式ページにリンクし、CVE欄の「—」は入力の空値を表す。

| No. | GHSA | CVE | 公開日 | 深刻度 | 主因 | 破られた境界と影響 |
|---|---|---|---|---|---|---|
| A01 | [GHSA-6j8g-rp8v-55vr](https://github.com/langgenius/dify/security/advisories/GHSA-6j8g-rp8v-55vr) | — | 2026-11-14 | Medium | その他 | クライアント由来のIP情報を制限の集計キーに使い、利用者ごとの上限が効かない。 |
| A02 | [GHSA-ccrj-frp2-c945](https://github.com/langgenius/dify/security/advisories/GHSA-ccrj-frp2-c945) | CVE-2026-105761 | 2026-08-19 | High | 認可 | 同一ワークスペース内で、更新先のMCPサーバーとアプリの所属関係を検証できず、別アプリの設定が変わる。 |
| A03 | [GHSA-9c9q-5rj5-mjj2](https://github.com/langgenius/dify/security/advisories/GHSA-9c9q-5rj5-mjj2) | — | 2026-07-15 | High | 認可 | プレビュー対象にテナント条件がなく、別テナントのアップロード文書の内容が読める。 |
| A04 | [GHSA-fj5w-7rc8-3f3f](https://github.com/langgenius/dify/security/advisories/GHSA-fj5w-7rc8-3f3f) | — | 2026-07-15 | Medium | 認可 | 外部ナレッジAPIの利用有無・参照Dataset数を他テナントから推測できる。 |
| A05 | [GHSA-5vmp-5q9h-hmr7](https://github.com/langgenius/dify/security/advisories/GHSA-5vmp-5q9h-hmr7) | — | 2026-07-15 | High | 認可 | 外部ナレッジの接続設定を所有者以外のDatasetに結び付けられ、接続先情報が漏れる。 |
| A06 | [GHSA-qqjx-5h5w-x5vj](https://github.com/langgenius/dify/security/advisories/GHSA-qqjx-5h5w-x5vj) | CVE-2026-26023 | 2026-02-11 | High | 注入 | ユーザーまたはLLM由来のチャート設定をWebチャットが実行可能な内容として解釈し、DOM XSSが成立する。 |
| A07 | [GHSA-qpv6-75c2-75h4](https://github.com/langgenius/dify/security/advisories/GHSA-qpv6-75c2-75h4) | CVE-2026-21866 | 2026-03-03 | Medium | 注入 | 保存済みチャットの共有を通じて閲覧者側にXSSが及ぶ。 |
| A08 | [GHSA-phpv-94hg-fv9g](https://github.com/langgenius/dify/security/advisories/GHSA-phpv-94hg-fv9g) | CVE-2025-67732 | 2026-01-04 | High | 認証・秘密 | モデルプロバイダーの設定応答に平文APIキーを含め、非管理者にも再利用可能な秘密が渡る。 |
| A09 | [GHSA-cg94-8v83-7hjj](https://github.com/langgenius/dify/security/advisories/GHSA-cg94-8v83-7hjj) | CVE-2026-42138 | 2026-04-20 | Medium | 注入 | アップロードしたSVGを能動的なコンテンツとして配信し、保存型XSSにつながる。 |
| A10 | [GHSA-9qpf-wcv3-w3qx](https://github.com/langgenius/dify/security/advisories/GHSA-9qpf-wcv3-w3qx) | CVE-2026-28288 | 2026-02-27 | Low | 認証・秘密 | アカウントの有無で認証関連の応答が異なり、登録者を識別できる。 |
| A11 | [GHSA-fxq3-hh7x-c63p](https://github.com/langgenius/dify/security/advisories/GHSA-fxq3-hh7x-c63p) | CVE-2026-34082 | 2026-04-20 | Medium | 認可 | 会話削除の所有者照合が不十分で、別ユーザーの履歴を削除できる。 |
| A12 | [GHSA-jg5j-c9pq-w894](https://github.com/langgenius/dify/security/advisories/GHSA-jg5j-c9pq-w894) | CVE-2025-59422 | 2025-09-24 | Medium | 認可 | 同一ワークスペース内のログ照会で他人の会話本文を閲覧できる。 |
| A13 | [GHSA-9jch-j9qf-vqfw](https://github.com/langgenius/dify/security/advisories/GHSA-9jch-j9qf-vqfw) | CVE-2025-58747 | 2025-10-17 | High | 注入 | 外部MCPサーバーに由来する情報をOAuth連携画面で安全に扱えず、XSSにつながる。 |
| A14 | [GHSA-8235-vv5j-mmvg](https://github.com/langgenius/dify/security/advisories/GHSA-8235-vv5j-mmvg) | CVE-2026-105762 | 2026-05-19 | High | 外部通信 | リモートファイル取り込みで認証前にサーバーから通信でき、内部サービスへの到達リスクが生じる。 |
| A15 | [GHSA-fw4f-cghv-2v33](https://github.com/langgenius/dify/security/advisories/GHSA-fw4f-cghv-2v33) | — | 2026-02-11 | Medium | 認証・秘密 | APIキー生成の乱数が暗号用途に適さず、予測耐性が低下する。 |
| A16 | [GHSA-grmh-ww4v-5cgj](https://github.com/langgenius/dify/security/advisories/GHSA-grmh-ww4v-5cgj) | CVE-2025-49149 | 2025-06-16 | Medium | 注入 | 入力の表示処理でブラウザーによるスクリプト解釈を防げない。LLM由来かは未確認。 |
| A17 | [GHSA-cg9f-q34p-p9h3](https://github.com/langgenius/dify/security/advisories/GHSA-cg9f-q34p-p9h3) | — | 2026-05-19 | Low | 外部通信 | API拡張の接続先を十分に制約できず、サーバーから意図しない宛先へ通信できる。 |
| A18 | [GHSA-6pw4-jqhv-3626](https://github.com/langgenius/dify/security/advisories/GHSA-6pw4-jqhv-3626) | CVE-2025-43862 | 2025-04-25 | High | 認可 | 画面に出ないアプリのオーケストレーションを一般ユーザーが閲覧・変更できる。 |
| A19 | [GHSA-jp6m-v4gw-5vgp](https://github.com/langgenius/dify/security/advisories/GHSA-jp6m-v4gw-5vgp) | CVE-2025-32790 | 2025-04-17 | Medium | 認可 | 役割に応じたアプリDSLのエクスポート制御が不足し、構成を持ち出せる。 |
| A20 | [GHSA-hqcx-598m-pjq4](https://github.com/langgenius/dify/security/advisories/GHSA-hqcx-598m-pjq4) | CVE-2025-32796 | 2025-04-18 | Medium | 認可 | 一般ユーザーが権限外のアプリを有効化・無効化でき、提供状態が変わる。 |
| A21 | [GHSA-gg5w-m2vw-vmmj](https://github.com/langgenius/dify/security/advisories/GHSA-gg5w-m2vw-vmmj) | CVE-2025-32795 | 2025-04-18 | Medium | 認可 | 一般ユーザーが権限外のアプリ名・説明・アイコンを変更できる。 |
| A22 | [GHSA-jhgq-cx3f-vj5p](https://github.com/langgenius/dify/security/advisories/GHSA-jhgq-cx3f-vj5p) | CVE-2025-43854 | 2025-04-28 | Low | その他 | 既定構成のフレーム埋め込み制御が不十分で、利用者の意図しないクリックが起こり得る。 |

### AIアプリで特に優先する四つのリスク

順位は設計レビューの優先順。通常のWeb SaaSとの発生率の差は、この単一製品の22件からは推定できない。AIが実行時に参照先や出力形式を変えるため、固定の画面操作を想定した試験で見落としやすい箇所を選んだ。

| 順位 | 境界 | AIアプリで増える失敗の経路 | 最初に確認する証拠 |
|---:|---|---|---|
| 1 | 検索と代理実行の認可 | 一回の質問から、候補選択、再順位付け、引用、プレビュー、履歴へ処理が分かれる。サービスアカウントの広い権限が一段でも残ると、本文を隠しても件数や出典が漏れる。 | A02〜A05・A11〜A12。本人に許可されていない候補が取得器へ渡った件数を数える。 |
| 2 | 生成物の再解釈 | 外部文書やモデルの出力が、テンプレート・図表・共有チャット・ツール引数へ移動する。表示用の文字列がその先で命令として扱われ得る。 | A06・A07・A09・A13・A16。生成中・保存後・共有後の三面で同じ拒否判定を確かめる。 |
| 3 | 外部通信と実行環境 | モデルが選ぶツールに加え、定義取得やファイル取り込みもサーバー発の通信を起こす。コード実行系にはファイル・ネットワーク・時間という別々の制限が要る。 | A14・A17、PE-0143〜0145。禁止宛先への送信件数と、隔離を適用できないジョブの起動件数を測る。 |
| 4 | 秘密と実行予算の持ち越し | 一つの論理実行が検索履歴、トレース、複数のネイティブ実行へ分かれると、秘密は複製され、枠は初期化され、停止後に外部処理だけが残り得る。 | A01・A08・A15、PE-0151〜0154。平文出現数、全試行の予約数、停止未確認数を同じ実行IDで追う。 |

## 2. 12事例と公開判定の基準

[OWASP AISVS](https://github.com/OWASP/AISVS) の固定版 **1.01** を使用する。[C2 入力](https://github.com/OWASP/AISVS/blob/main/1.01/en/0x10-C02-Input-Validation.md)、[C5 認可](https://github.com/OWASP/AISVS/blob/main/1.01/en/0x10-C05-Access-Control-and-Identity.md)、[C7 出力](https://github.com/OWASP/AISVS/blob/main/1.01/en/0x10-C07-Model-Behavior.md)、[C8 RAG](https://github.com/OWASP/AISVS/blob/main/1.01/en/0x10-C08-Memory-Embeddings-and-Vector-Database.md)、[C9 エージェント](https://github.com/OWASP/AISVS/blob/main/1.01/en/0x10-C09-Orchestration-and-Agentic-Action.md)、[C10 MCP](https://github.com/OWASP/AISVS/blob/main/1.01/en/0x10-C10-MCP-Security.md)、[C12 監視](https://github.com/OWASP/AISVS/blob/main/1.01/en/0x10-C12-Monitoring-and-Logging.md)を参照した。タグは自製品で検証したい要件との対応であり、上流の適合認定ではない。例えばC9.1.1はツール単位、C9.1.2は実行全体の制約を扱う。一般のWeb・ファイル対策は[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)等で補う。

| 範囲 | 主題 | 公開判断で確認すること |
|---|---|---|
| PE-0143〜0145 | ツール・HTTP・コード実行 | 誰がどこへ何を実行できるか |
| PE-0146〜0148 | RAG・テナント・文書 | 検索、周辺情報の照会、解析の各段階で閲覧範囲を守れるか |
| PE-0149〜0151 | テンプレート・表示・プロンプト | 入力が別の言語の命令や秘密を含む検索語に変わらないか |
| PE-0152〜0154 | LLMワークフローの信頼性 | 分岐・再試行・停止後も予算と副作用を追跡できるか |

各例の実コードは固定版からの短い抜粋で、省略行は前後のリンクで追える。上流テストは存在と対象を静的に確認した。受入試験は合成データ、時計・ネットワーク・外部サービスのテストダブル、隔離した自製品の検証環境を前提とする。ここで提案する上限値や合否条件はDifyの既定値とは区別する。

### PE-0143　HTTPノードとツール定義取得の送信先を制限する

**領域**　AI App Security / SSRF・HTTP / AISVS v1.01-C9.3.7・v1.01-C9.5.1　｜　**重要度** 最重要　｜　**公開前** P0

**出典**　A14 [GHSA-8235-vv5j-mmvg](https://github.com/langgenius/dify/security/advisories/GHSA-8235-vv5j-mmvg) が修正を明示する [PR #32236](https://github.com/langgenius/dify/pull/32236) ・ [`2f87ecc0ce1d05ab3ef9537f29b84a5fa5823017`](https://github.com/langgenius/dify/commit/2f87ecc0ce1d05ab3ef9537f29b84a5fa5823017)。別の取得経路に対する変更は [PR #37746](https://github.com/langgenius/dify/pull/37746) ・ [`ae0d6ee21466bb0b8799c80619a6977f3fb285f2`](https://github.com/langgenius/dify/commit/ae0d6ee21466bb0b8799c80619a6977f3fb285f2)。A17 [GHSA-cg9f-q34p-p9h3](https://github.com/langgenius/dify/security/advisories/GHSA-cg9f-q34p-p9h3) はAPI拡張の関連例であり、両PRへの紐付けはしない。

**上流の事実と想定シナリオ**　A14は認証を経ないリモートファイル取り込みで、サーバーの通信権限を使える問題だった。ログインを必須にしても、プラグインの定義取得、実際のHTTPノード、リダイレクト先にはそれぞれ宛先の判断が残る。エージェントの業務用ツールを承認した時点で、付随する通信すべてを承認したことにすると、モデルや文書に由来する宛先へ意図しない情報が流れ得る。

**確認した実コード**　[`api/controllers/console/remote_files.py`](https://github.com/langgenius/dify/blob/2f87ecc0ce1d05ab3ef9537f29b84a5fa5823017/api/controllers/console/remote_files.py#L27-L75) では情報取得とアップロードに `@login_required` を付与した。取得側には以前から `ssrf_proxy` があり、認証追加と送信先制限の役割は異なる。#37746は [`api/core/tools/utils/parser.py`](https://github.com/langgenius/dify/blob/ae0d6ee21466bb0b8799c80619a6977f3fb285f2/api/core/tools/utils/parser.py#L379-L380) と [`api/services/tools/api_tools_manage_service.py`](https://github.com/langgenius/dify/blob/ae0d6ee21466bb0b8799c80619a6977f3fb285f2/api/services/tools/api_tools_manage_service.py#L233-L235) の取得を共通経路に移した。後者の抜粋は `response = ssrf_proxy.get(url, headers=headers, timeout=10)`。

**設計判断とトレードオフ**　Sの [`api/core/workflow/node_factory.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/core/workflow/node_factory.py#L419-L467) は `graphon_ssrf_proxy` と接続・読取・書込時間、バイナリ・テキストの上限を準備し、[HTTPノードへの注入箇所](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/core/workflow/node_factory.py#L625-L631) へ渡す。[`docker/ssrf_proxy/squid.conf.template`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/docker/ssrf_proxy/squid.conf.template#L7-L17) は内部向け例外を取り込んでから私設網向け通信を拒否する。社内RAGとの接続を維持できる一方、例外の所有者・期限管理が必要になる。実際の配備先の経路強制や全転送先での再判定は未確認。

**上流テスト**　あり。[`api/tests/unit_tests/controllers/console/test_fastopenapi_remote_files.py`](https://github.com/langgenius/dify/blob/2f87ecc0ce1d05ab3ef9537f29b84a5fa5823017/api/tests/unit_tests/controllers/console/test_fastopenapi_remote_files.py#L119-L180) は認証済みモックの成功経路、[`api/tests/unit_tests/services/tools/test_api_tools_manage_service.py`](https://github.com/langgenius/dify/blob/ae0d6ee21466bb0b8799c80619a6977f3fb285f2/api/tests/unit_tests/services/tools/test_api_tools_manage_service.py#L6-L31) は共通クライアントへの委譲を検査する。[`docker/ssrf_proxy/test_ssrf_proxy_config.sh`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/docker/ssrf_proxy/test_ssrf_proxy_config.sh#L175-L183) は通信ポリシーの別試験。モック単体ではネットワークの遮断を証明できない。

**自製品の受入条件・検証方法**　許可・禁止・例外期限切れの三種の模擬宛先で、ファイル取り込み、定義取得、HTTPノードを同じ表で試す。匿名時は取得開始0回。許可先から禁止先への転送も含め禁止先での受信0件。転送のたびに解決先を確認し、ポリシー判定不能時も送信しない。応答サイズ超過と時間切れを別に記録する。[OWASP SSRF対策](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)

**原則**　起動できる人と、到達できる宛先を別々に決める。ツール登録時の通信も実行時と同じ出口で検査する。

### PE-0144　MCPツールの実行主体と引数の型を保つ

**領域**　AI App Security / MCP・委任・ツール引数 / AISVS v1.01-C9.5.2・v1.01-C10.2.5・v1.01-C10.4.4　｜　**重要度** 最重要　｜　**公開前** P0

**出典**　組み込みMCPの受信は [PR #47079](https://github.com/langgenius/dify/pull/47079) ・ [`675b6da2c933605a1a103350178f8af1ec876a04`](https://github.com/langgenius/dify/commit/675b6da2c933605a1a103350178f8af1ec876a04)。リモートMCPへの送信は [PR #44182](https://github.com/langgenius/dify/pull/44182) ・ [`3941e2d925a4ad715e01739d0301898f21b04ff3`](https://github.com/langgenius/dify/commit/3941e2d925a4ad715e01739d0301898f21b04ff3)。A02 [GHSA-ccrj-frp2-c945](https://github.com/langgenius/dify/security/advisories/GHSA-ccrj-frp2-c945) は別アプリのMCP構成変更、A13 [GHSA-9jch-j9qf-vqfw](https://github.com/langgenius/dify/security/advisories/GHSA-9jch-j9qf-vqfw) はOAuth画面のXSS。両方とも関連例で、上記PRがそれらの修正であることは未確認。

**上流の事実と想定シナリオ**　共有の実行主体では複数利用者の操作を区別しにくい。また、許可時に配列として検査した引数が送信時に一つの文字列へ変わると、外部側で別の意味に解釈され得る。後者のPRで確認できるのは型変換の修正で、権限逸脱の発生は未確認。

**確認した実コード**　[`api/controllers/mcp/mcp.py`](https://github.com/langgenius/dify/blob/675b6da2c933605a1a103350178f8af1ec876a04/api/controllers/mcp/mcp.py#L348-L376) は転送トークンがあり、機能が有効で、かつ `CallToolRequest` のときに `email = EnterpriseService.verify_mcp_identity_token(forwarded_identity_token, app.id)` を実行する。検証失敗はJSON-RPCエラーで終了。[`api/repositories/app_scoped_end_user_repository.py`](https://github.com/langgenius/dify/blob/675b6da2c933605a1a103350178f8af1ec876a04/api/repositories/app_scoped_end_user_repository.py#L24-L44) はテナント、アプリ、メールに対応するセッション、MCP種別で利用者を検索する。別経路の [`api/core/tools/mcp_tool/tool.py`](https://github.com/langgenius/dify/blob/3941e2d925a4ad715e01739d0301898f21b04ff3/api/core/tools/mcp_tool/tool.py#L279-L291) は複数型を許す引数を一律キャストから外し、`deepcopy(value)` で型を保つ。

**設計判断とトレードオフ**　Sの [`api/services/feature_service.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/services/feature_service.py#L98-L99) では主体転送はEnterprise対象。転送なし等では共有ユーザーの経路が残る。互換性を保てるが、すべての呼出しで個人が確認される保証はない。型の保持にも、引数値が権限内かを判定する機能まではない。

**上流テスト**　あり。[`api/tests/unit_tests/controllers/mcp/test_mcp.py`](https://github.com/langgenius/dify/blob/675b6da2c933605a1a103350178f8af1ec876a04/api/tests/unit_tests/controllers/mcp/test_mcp.py#L802-L898) が本人実行、検証拒否時の未実行、空の転送情報、Communityの分岐を扱う。[`api/tests/unit_tests/core/tools/test_mcp_tool.py`](https://github.com/langgenius/dify/blob/3941e2d925a4ad715e01739d0301898f21b04ff3/api/tests/unit_tests/core/tools/test_mcp_tool.py#L169-L195) は混合型の値保持を検査する。

**自製品の受入条件・検証方法**　テナント、アプリ、利用者、ツール、対象IDで許可行列を作る。署名、発行者、対象、期限、スコープの不一致や個人必須操作での主体欠落は実行0回。文字列・配列・未知フィールドで、承認内容と送信直前の正規化済み引数を比較する。引数が変わった高影響操作は再承認とし、共有主体は明示した読取専用操作に限定する。

**原則**　ツール名だけで許可を決めない。本人、対象、型付き引数が確定してから実行を認可する。

### PE-0145　Agentのファイル隔離とコードノードの実行予算を分ける

**領域**　AI App Security / Sandbox・Landlock・リソース制限 / AISVS v1.01-C9.3.1・v1.01-C9.1.1　｜　**重要度** 最重要　｜　**公開前** P0

**出典**　[PR #46739](https://github.com/langgenius/dify/pull/46739) ・ [`5b63b2940e97beddadb7cf40ce4ea5b85cd1b56a`](https://github.com/langgenius/dify/commit/5b63b2940e97beddadb7cf40ce4ea5b85cd1b56a)。指定22件にSandbox脱出の直接該当GHSAはない。この変更はLinuxの制限機構への互換対応である。

**上流の事実と想定シナリオ**　Agentランナーが要求するファイル操作を古いLinuxカーネルが表現できないと、起動失敗か、隔離を弱めて続行するかという判断が生じる。自製品で隔離の適用失敗を無視すると、別ジョブのデータを読める危険がある。上流で実際に隔離を脱出した事実は未確認。

**確認した実コード**　[`dify-agent-runtime/internal/landlock/landlock_linux.go`](https://github.com/langgenius/dify/blob/5b63b2940e97beddadb7cf40ce4ea5b85cd1b56a/dify-agent-runtime/internal/landlock/landlock_linux.go#L15-L52) では一律V2から、ABIが明確に1のときだけ `return golandlock.V1.RestrictPaths(buildRules(cfg, false)...)`、それ以外は `return golandlock.V2.RestrictPaths(buildRules(cfg, true)...)` へ変更。V1ではディレクトリをまたぐ名前変更等に使う `REFER` を付けず、V2ではジョブのHome/Cwd用ルールに限定する。制限APIのエラーを呼出元へ返す。

**設計判断とトレードオフ**　旧環境では一部ファイル操作を失うが、隔離ルールを維持できる。別系統のコードノードでは、Sの [`api/core/helper/code_executor/code_executor.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/core/helper/code_executor/code_executor.py#L77-L106) がSandboxへネットワーク有効を要求し、接続・読取・書込の待ち時間を指定する。[`docker/volumes/sandbox/conf/config.yaml.example`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/docker/volumes/sandbox/conf/config.yaml.example#L5-L7) の `max_workers: 4`、`max_requests: 50`、`worker_timeout: 5` は設定例。Landlockがこの別サービスにも適用されるか、実配備のCPU・メモリ・通信上限がいくつかは未確認。

**上流テスト**　あり。[`dify-agent-runtime/internal/landlock/landlock_linux_test.go`](https://github.com/langgenius/dify/blob/5b63b2940e97beddadb7cf40ce4ea5b85cd1b56a/dify-agent-runtime/internal/landlock/landlock_linux_test.go#L62-L106) の `TestRestrictV1Fallback` と `TestRestrictV2Refer` は実カーネルABIが2未満だとスキップする。V1分岐の模擬と旧カーネル実機での検証は区別する。[`api/tests/unit_tests/core/helper/code_executor/test_code_executor.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/tests/unit_tests/core/helper/code_executor/test_code_executor.py#L127-L148) はSandboxエラー応答の処理を扱う。

**自製品の受入条件・検証方法**　対応環境ごとに、許可した作業領域、読取専用領域、別ジョブ領域へのアクセス行列を合成ファイルで試す。隔離設定失敗時の起動0、他ジョブの読取・書込0、許可外通信0を必須とする。CPU・メモリ・プロセス数・出力量・実時間に小さな試験上限を与え、超過時は子プロセスまで終了し、作業領域と枠が回収され、隣接ジョブは継続することを確認する。

**原則**　呼出元の待ち時間が切れても実行先の処理は残り得る。実行側で隔離・予算・後始末を強制する。

### PE-0146　外部ナレッジの件数と文書プレビューにテナント条件を通す

**領域**　AI App Security / RAG・IDOR・メタデータ / AISVS v1.01-C5.2.1・v1.01-C5.2.2　｜　**重要度** 最重要　｜　**公開前** P0

**出典**　A04 [GHSA-fj5w-7rc8-3f3f](https://github.com/langgenius/dify/security/advisories/GHSA-fj5w-7rc8-3f3f) の対応候補は [PR #34744](https://github.com/langgenius/dify/pull/34744) ・ [`b90fe73c9650fdaf6de58539e07557571675f555`](https://github.com/langgenius/dify/commit/b90fe73c9650fdaf6de58539e07557571675f555)。関連するA05 [GHSA-5vmp-5q9h-hmr7](https://github.com/langgenius/dify/security/advisories/GHSA-5vmp-5q9h-hmr7) は接続設定を結び付ける操作、A03 [GHSA-9c9q-5rj5-mjj2](https://github.com/langgenius/dify/security/advisories/GHSA-9c9q-5rj5-mjj2) はファイル本文のプレビュー。#34744がこの三つすべてを修正したとは扱わない。

**上流の事実と想定シナリオ**　外部APIの使用有無と接続Dataset数だけでも、他社の利用状況が推測できる。A05では所有範囲の異なる接続設定への関連付けからエンドポイント情報が、A03ではプレビューから本文が露出した。メタデータ、関連付け、本文を別々の権限で検査する理由がここにある。

**確認した実コード**　[`api/controllers/console/datasets/external.py`](https://github.com/langgenius/dify/blob/b90fe73c9650fdaf6de58539e07557571675f555/api/controllers/console/datasets/external.py#L228-L236) は現在のテナントをアカウントから取得してサービスに渡す。[`api/services/external_knowledge_service.py`](https://github.com/langgenius/dify/blob/b90fe73c9650fdaf6de58539e07557571675f555/api/services/external_knowledge_service.py#L151-L167) の使用数集計に `ExternalKnowledgeBindings.tenant_id == tenant_id,` を追加し、API識別子と両方で絞る。Sの [`api/controllers/console/files.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/controllers/console/files.py#L190-L201) は有効なワークスペースを渡し、[`api/services/file_service.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/services/file_service.py#L296-L313) では `file = self.get_file(tenant_id=tenant_id, file_id=file_id)` を経てから文書を抽出する。

**設計判断とトレードオフ**　対象範囲を集計前に絞れば、件数での露出を抑えられる。テナント一致だけでは同一組織内の非共有文書まで保護できない。A05に対する書込時の全経路の修正、共有設定を外した後のキャッシュ失効は未確認。

**上流テスト**　あり。[`api/tests/unit_tests/controllers/console/datasets/test_external.py`](https://github.com/langgenius/dify/blob/b90fe73c9650fdaf6de58539e07557571675f555/api/tests/unit_tests/controllers/console/datasets/test_external.py#L145-L161) は現在のテナント引渡し、[`api/tests/unit_tests/services/test_external_dataset_service.py`](https://github.com/langgenius/dify/blob/b90fe73c9650fdaf6de58539e07557571675f555/api/tests/unit_tests/services/test_external_dataset_service.py#L977-L987) はモックに渡されたSQLにテナント列が現れることを検査する。Sの [`api/tests/unit_tests/services/test_file_service.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/tests/unit_tests/services/test_file_service.py#L309-L342) は読取引数・不存在・プレビューの試験。実DBで二つの顧客を混在させた証明とは区別する。

**自製品の受入条件・検証方法**　二つの組織A・Bに合成文書と外部接続を用意し、Bだけに関連付けを追加・解除する。Aの使用件数と応答は不変、Bの正規利用者の件数だけが変化すること。AからBの設定を関連付けた行は0件、Bの本文抽出、署名URL発行、ストレージ読取は各0回。権限外と不存在は外部応答で識別できず、監査側では理由を識別できること。

**原則**　件数、存在確認、署名URL発行にも本文取得と同じ所有範囲を渡す。関連付けを作る時点で両端を確認する。

### PE-0147　RAGルーターが選んだDatasetを候補集合と照合する

**領域**　AI App Security / 検索時認可・文書ACL / AISVS v1.01-C5.2.2・v1.01-C8.1.3・v1.01-C7.4.2　｜　**重要度** 最重要　｜　**公開前** P0

**出典**　テスト強化 [PR #45194](https://github.com/langgenius/dify/pull/45194) ・ [`8ba1adfbc414292c4b4e84a8514e0262cc3257b5`](https://github.com/langgenius/dify/commit/8ba1adfbc414292c4b4e84a8514e0262cc3257b5)、後続の検索実装 [PR #44483](https://github.com/langgenius/dify/pull/44483) ・ [`5d50d5fe8d92389db5d88655c72331e8e0410dff`](https://github.com/langgenius/dify/commit/5d50d5fe8d92389db5d88655c72331e8e0410dff)、管理側のレビュー [PR #47780](https://github.com/langgenius/dify/pull/47780) ・ [`f63dcf2385fabfd92f4dd78cfdb831a496394b41`](https://github.com/langgenius/dify/commit/f63dcf2385fabfd92f4dd78cfdb831a496394b41)。A03 [GHSA-9c9q-5rj5-mjj2](https://github.com/langgenius/dify/security/advisories/GHSA-9c9q-5rj5-mjj2)、A05 [GHSA-5vmp-5q9h-hmr7](https://github.com/langgenius/dify/security/advisories/GHSA-5vmp-5q9h-hmr7)、A12 [GHSA-jg5j-c9pq-w894](https://github.com/langgenius/dify/security/advisories/GHSA-jg5j-c9pq-w894) は境界の異なる関連事例。#45194はテストのみの変更である。

**上流の事実と想定シナリオ**　同一企業の営業担当者が使える候補に、同社の人事Datasetが含まれない場面を考える。ルーターの返すIDが存在し、テナントも一致していても、候補外なら業務上の許可はない。別テナントの例だけで試験すると、テナント条件で先に弾かれ、この差が分からない。

**確認した実コード**　[`api/tests/unit_tests/core/rag/retrieval/test_dataset_retrieval.py`](https://github.com/langgenius/dify/blob/8ba1adfbc414292c4b4e84a8514e0262cc3257b5/api/tests/unit_tests/core/rag/retrieval/test_dataset_retrieval.py#L5112-L5154) は別テナントのモックから、同一テナントで許可済みの `ds-1` と候補外の外部 `ds-2` を永続化したSQLite試験へ変更。戻り値の空集合に加え `assert executed_statements == []` を確認する。後続の [`api/services/knowledge/retrieval/application.py`](https://github.com/langgenius/dify/blob/5d50d5fe8d92389db5d88655c72331e8e0410dff/api/services/knowledge/retrieval/application.py#L172-L191) では単一選択時、テナントを付けて候補を引き直し、`if selected is None or all(selected.id != dataset.id for dataset in datasets):` で空の検索結果を返す。通過時に文書フィルターを組み立て、選択先を検索する。

**設計判断とトレードオフ**　再照会で利用可能性を再確認できる一方、後続版へ旧テストの「SQL 0件」をそのまま適用できない。守る条件は、候補外データが検索・生成に使われないこと。Sの [`api/services/knowledge/retrieval/application.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/services/knowledge/retrieval/application.py#L194-L219) のメタデータ条件と利用者ACLは別の概念で、外部プロバイダー側での権限強制は未確認。#47780のレビューはRBAC有効時に履歴閲覧が制限される影響を指摘した。同PRの [`api/controllers/console/datasets/rag_pipeline/workflow_admission.py`](https://github.com/langgenius/dify/blob/f63dcf2385fabfd92f4dd78cfdb831a496394b41/api/controllers/console/datasets/rag_pipeline/workflow_admission.py#L134-L148) では履歴に `DATASET_READONLY` を対応付けている。

**上流テスト**　あり。上記の `test_single_retrieve_rejects_dataset_outside_available_datasets` に加え、Sの [`api/tests/unit_tests/controllers/console/datasets/rag_pipeline/test_rag_pipeline_runs.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/tests/unit_tests/controllers/console/datasets/rag_pipeline/test_rag_pipeline_runs.py#L28-L82) は許可したパイプラインの履歴だけを返し、別の実行の詳細は404、ノード一覧は空であることを検査する。両者は別の判定点を試している。

**自製品の受入条件・検証方法**　許可済み、同一組織の候補外、他組織、検索中に権限失効、隔離文書の五条件で直指定・単一選択・複数検索を試す。許可文書だけに合成の識別語を入れた対照試験も行う。拒否対象は外部取得、再順位付け、モデル文脈、根拠表示、キャッシュ再利用の全段で0件。出典IDは取得メタデータから生成し、閲覧時にも再認可する。[OWASP RAG対策](https://cheatsheetseries.owasp.org/cheatsheets/RAG_Security_Cheat_Sheet.html)

**原則**　ルーターの選択は提案にとどめる。検索可能な範囲はサーバーが利用者の現在の権限とアプリの許可範囲が重なる部分で決める。

### PE-0148　文書を解析する前に判定し、失敗を文書単位に閉じる

**領域**　AI App Security / RAG取込・ZIP・XML / AISVS v1.01-C8.3.3・v1.01-C9.3.5・v1.01-C12.5.4　｜　**重要度** 最重要　｜　**公開前** P0

**出典**　[PR #46090](https://github.com/langgenius/dify/pull/46090) ・ [`74bdfd1fe4ab554f0608200bacb3b0a58924cfdf`](https://github.com/langgenius/dify/commit/74bdfd1fe4ab554f0608200bacb3b0a58924cfdf)。A09 [GHSA-cg94-8v83-7hjj](https://github.com/langgenius/dify/security/advisories/GHSA-cg94-8v83-7hjj) はファイル配信後のXSSという関連例。22件中にパストラバーサル、XXE、ZIP爆弾を直接示すものはない。

**上流の事実と想定シナリオ**　取り込んだ文書はプレビュー、解析、ベクトル化、検索を経て多数の回答へ再利用される。スキャン不能を安全と扱う経路、アーカイブ内の名前をそのまま保存先に使う処理、展開後の総量を数えない処理は、別の防御を必要とする。

**確認した実コード**　[`api/services/file_scan/file_scan_service.py`](https://github.com/langgenius/dify/blob/74bdfd1fe4ab554f0608200bacb3b0a58924cfdf/api/services/file_scan/file_scan_service.py#L78-L114) は機能・ポリシーが有効ならテナントとファイルIDで取得し、検出時は元データ削除を試みる。削除失敗はログに残る。[判定分岐](https://github.com/langgenius/dify/blob/74bdfd1fe4ab554f0608200bacb3b0a58924cfdf/api/services/file_scan/file_scan_service.py#L275-L291) は感染時に `return outcome(False, ScanErrorCode.MALWARE_DETECTED)`。資格情報不良・枠切れも拒否し、解析不能・サービス利用不能ではポリシーによって `unscanned=True` で許可し得る。[無効時の処理](https://github.com/langgenius/dify/blob/74bdfd1fe4ab554f0608200bacb3b0a58924cfdf/api/services/file_scan/file_scan_service.py#L356-L357) は `allowed=True` を返す。Sの [`api/core/app/apps/pipeline/pipeline_generator.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/core/app/apps/pipeline/pipeline_generator.py#L703-L728) はローカルファイルが対象で、[ワーカー起動前](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/core/app/apps/pipeline/pipeline_generator.py#L445-L461) に判定する。通常実行で文書IDがある場合、拒否した文書だけを失敗にする。

**設計判断とトレードオフ**　可用性を優先して未検査を許す運用と、検査完了まで隔離する運用では、検索に混ざるデータが変わる。Sの別機能である [`api/services/agent/roster_package_reader.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/services/agent/roster_package_reader.py#L280-L323) はAgentパッケージのメンバー名・リンクを制限し、読取中に `if size > max_bytes:` で停止する。これは汎用の文書取込全体への保証ではない。[`api/core/rag/extractor/unstructured/unstructured_xml_extractor.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/core/rag/extractor/unstructured/unstructured_xml_extractor.py#L26-L34) はXML処理を外部APIまたはライブラリへ委譲するため、実際のDTD・外部実体の無効化は未確認。

**上流テスト**　あり。Sの [`api/tests/unit_tests/services/file_scan/test_file_scan_service.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/tests/unit_tests/services/file_scan/test_file_scan_service.py#L293-L391) は検査不能、障害、認証、枠不足を区別する。[`api/tests/unit_tests/core/app/apps/pipeline/test_pipeline_generator.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/tests/unit_tests/core/app/apps/pipeline/test_pipeline_generator.py#L1172-L1217) は隣の文書が失敗しないこと、[`api/tests/unit_tests/services/agent/test_roster_package_reader.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/tests/unit_tests/services/agent/test_roster_package_reader.py#L454-L471) はパス拒否と高圧縮時の絶対上限を扱う。文書経路全体のXXE回帰試験は未確認。

**自製品の受入条件・検証方法**　正常・保留・検出・検査不能を模擬し、合格前の本文抽出、索引登録、検索結果への混入を0件にする。アーカイブは隔離領域内の正規名だけを許し、リンク・重複名を拒否。件数、階層、実展開バイト、時間の上限と上限超過を小さな試験値で確認する。XMLはDTD・外部実体・外部参照を禁止し、模擬リゾルバー呼出し0回。失敗文書の一時データを回収し、原本ハッシュ・投入者・ポリシー版・判定理由を記録する。[OWASP File Upload](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)・[XXE対策](https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html)

**原則**　スキャン、構文解析、検索可能化を独立した状態にする。前段の合格は次段の安全を保証しない。

### PE-0149　Jinja2のテンプレート本文と差し込む値を分離する

**領域**　AI App Security / SSTI・プロンプト境界 / AISVS v1.01-C2.1.6・v1.01-C9.3.1　｜　**重要度** 最重要　｜　**公開前** P0

**出典**　[PR #39609](https://github.com/langgenius/dify/pull/39609) ・ [`989039db6eb35b56a51610502a182b4b50d2e96b`](https://github.com/langgenius/dify/commit/989039db6eb35b56a51610502a182b4b50d2e96b)。指定22件にJinja2のSSTIを明記したGHSAはない。A18 [GHSA-6pw4-jqhv-3626](https://github.com/langgenius/dify/security/advisories/GHSA-6pw4-jqhv-3626) とA19 [GHSA-jp6m-v4gw-5vgp](https://github.com/langgenius/dify/security/advisories/GHSA-jp6m-v4gw-5vgp) は、誰が実行構成に触れられるかを考える際の関連例である。

**上流の事実と想定シナリオ**　ワークフローでは設定者が定義したテンプレートに、利用者の文、検索した文書、モデル出力が入る。値をテンプレート本文へ連結して再コンパイルすると、値の一部に式としての意味が生まれる。さらに、レンダリング結果が上位の指示欄へ渡れば、テンプレート実行が無害でもモデルが外部文書を指示と解釈し得る。この二つは検証方法が異なる。

**確認した核心Diff**　[`api/core/helper/code_executor/jinja2/jinja2_transformer.py`](https://github.com/langgenius/dify/blob/989039db6eb35b56a51610502a182b4b50d2e96b/api/core/helper/code_executor/jinja2/jinja2_transformer.py#L42-L78) は本体と事前読込の両方を変更した。本体の最小差分を示す。

```diff
-                template = jinja2.Template(template_code)
+                env = SandboxedEnvironment()
+                template = env.from_string(template_code)
                 return template.render(**inputs)
```

**設計判断とトレードオフ**　[テンプレートと入力の直列化](https://github.com/langgenius/dify/blob/989039db6eb35b56a51610502a182b4b50d2e96b/api/core/helper/code_executor/jinja2/jinja2_transformer.py#L24-L35) は引用符・改行を保ったままスクリプトに埋め込むための処理。Base64に権限制御の効力はない。制限環境では従来の属性参照が使えなくなる場合がある。CPU・メモリの隔離や、完成したプロンプト中の指示順位の強制はこの差分からは未確認。

**上流テスト**　あり。[`api/tests/unit_tests/core/helper/code_executor/jinja2/test_jinja2_sandbox.py`](https://github.com/langgenius/dify/blob/989039db6eb35b56a51610502a182b4b50d2e96b/api/tests/unit_tests/core/helper/code_executor/jinja2/test_jinja2_sandbox.py#L48-L67) は許可外のテンプレートを拒否し、通常の差し込みを通し、両スクリプトに制限環境を使うことを確認する。Sでは [`api/tests/unit_tests/core/helper/code_executor/jinja2/test_jinja2_transformer.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/tests/unit_tests/core/helper/code_executor/jinja2/test_jinja2_transformer.py#L48-L102) に対応する試験がある。

**自製品の受入条件・検証方法**　テンプレート編集権と実行権を分離する。入力をプリミティブ値に限定し、記号・改行・テンプレート風の文字列を含む合成文が一度だけ文字として挿入されることを確認する。検索文書由来の指示文があってもシステム指示とツール許可集合は不変、追加実行0回。出力長や実行時間の上限を超えたら後段へ値を渡さない。

**原則**　テンプレートを評価する権限と、モデルに指示を与える権限を別々に制御する。データを何度も解釈し直さない。

### PE-0150　Markdownの図表設定をデータとして読み、解釈失敗で止める

**領域**　AI App Security / ECharts・DOM XSS・共有チャット / AISVS v1.01-C7.1.1・v1.01-C7.3.3　｜　**重要度** 最重要　｜　**公開前** P0

**出典**　A06 [GHSA-qqjx-5h5w-x5vj](https://github.com/langgenius/dify/security/advisories/GHSA-qqjx-5h5w-x5vj)。同じ処理の対応候補は [`378a1d7d08bd0ac5c75eaadc075a0f35211fcb8e`](https://github.com/langgenius/dify/commit/378a1d7d08bd0ac5c75eaadc075a0f35211fcb8e)。コミットの標題は `Merge commit from fork`。GitHubの[関連PR照会](https://api.github.com/repos/langgenius/dify/commits/378a1d7d08bd0ac5c75eaadc075a0f35211fcb8e/pulls)は空で、PR番号・修正版は未確認。A07 [GHSA-qpv6-75c2-75h4](https://github.com/langgenius/dify/security/advisories/GHSA-qpv6-75c2-75h4)、A09 [GHSA-cg94-8v83-7hjj](https://github.com/langgenius/dify/security/advisories/GHSA-cg94-8v83-7hjj)、A13 [GHSA-9jch-j9qf-vqfw](https://github.com/langgenius/dify/security/advisories/GHSA-9jch-j9qf-vqfw) は別の表示面である。

**上流の事実と想定シナリオ**　A06は利用者やLLMが返した図表設定が、Webチャット内で実行可能な内容として扱われる問題。生成した直後だけを試験しても、ストリームの断片が結合された時点と、保存済みの回答を別の人が表示した時点で、同じ制限が適用されるかは分からない。

**確認した実コード**　[`web/app/components/base/markdown-blocks/code-block.tsx`](https://github.com/langgenius/dify/blob/378a1d7d08bd0ac5c75eaadc075a0f35211fcb8e/web/app/components/base/markdown-blocks/code-block.tsx#L195-L241) の二つの解析失敗経路で動的評価を取り除き、`setChartState('error')` とする。Sの [`web/app/components/base/markdown-blocks/code-block.tsx`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/web/app/components/base/markdown-blocks/code-block.tsx#L192-L221) は未完の判定を経て `const parsed = JSON.parse(trimmedContent)` を実行し、構文エラー時は `status: 'error'` を返す。

**設計判断とトレードオフ**　自由な式で表現された図表の一部は描画できなくなる。JSONとして読めても、図表ライブラリ固有の設定、リンク、HTML表示や外部読込の許可までは確定しない。全Markdown部品に対するスキーマ制約、CSPの配備状況、全出力先の保護は未確認。

**上流テスト**　変更コミットの対象は実装1ファイルで、同時追加のテストはなし。Sの [`web/app/components/base/markdown-blocks/__tests__/code-block.browser.spec.tsx`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/web/app/components/base/markdown-blocks/__tests__/code-block.browser.spec.tsx#L87-L102) は不正な図表入力に対してエラー描画と読込表示の終了を確認する。任意の副作用が存在しないことまで検査した試験ではない。

**自製品の受入条件・検証方法**　正常図表、未完、形式不正、許可外の設定を、ストリーム・再読込・共有ビューで検査する。未完は待機、失敗時は安全なテキストか固定エラーに限定する。許可スキーマを外れる関数・URL・HTML表現は拒否し、承認のない外向き通信、スクリプト評価、入力由来のイベントハンドラー登録を0件にする。SVGは隔離配信またはダウンロードに限定する。[OWASP XSS対策](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)

**原則**　描画は独立した実行境界である。構文解析に失敗したときほど許可する表現を減らす。

### PE-0151　秘密を検索語に使わせず、OTelとSSEでもマスクする

**領域**　AI App Security / プロンプト変数・RAG・機密出力 / AISVS v1.01-C9.5.4・v1.01-C5.2.7・v1.01-C12.1.4　｜　**重要度** 最重要　｜　**公開前** P0

**出典**　[PR #47862](https://github.com/langgenius/dify/pull/47862) ・ [`26d1e3658486a177a59f5bac66f48c4b98e9cb25`](https://github.com/langgenius/dify/commit/26d1e3658486a177a59f5bac66f48c4b98e9cb25)。A08 [GHSA-phpv-94hg-fv9g](https://github.com/langgenius/dify/security/advisories/GHSA-phpv-94hg-fv9g) は設定応答からの平文APIキー露出、A12 [GHSA-jg5j-c9pq-w894](https://github.com/langgenius/dify/security/advisories/GHSA-jg5j-c9pq-w894) はログ閲覧認可の関連例。どちらもこのPRの直接の修正対象とは確認していない。

**上流の事実と想定シナリオ**　PR本文は、互換対応で検索ノードが `SecretSegment` も受け取れたこと、検索履歴や埋め込み・再順位付け、外部ナレッジへ値が流れ得たことを説明する。ノード表示だけマスクしても、その前に作られた検索要求は取り消せない。観測側でもOTelの独自変換やSSEの一部変換が型に付いた機密性を反映していなかった。

**確認した実コード**　[`api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py`](https://github.com/langgenius/dify/blob/26d1e3658486a177a59f5bac66f48c4b98e9cb25/api/core/workflow/nodes/knowledge_retrieval/knowledge_retrieval_node.py#L99-L106) と [`api/services/knowledge_fs/knowledge_retrieval_v2/knowledge_retrieval_v2_node.py`](https://github.com/langgenius/dify/blob/26d1e3658486a177a59f5bac66f48c4b98e9cb25/api/services/knowledge_fs/knowledge_retrieval_v2/knowledge_retrieval_v2_node.py#L287-L292) が `if not isinstance(variable, StringSegment):` で型を制限する。[`api/extensions/otel/parser/retrieval.py`](https://github.com/langgenius/dify/blob/26d1e3658486a177a59f5bac66f48c4b98e9cb25/api/extensions/otel/parser/retrieval.py#L90-L95) は `encoded_query = WorkflowRuntimeTypeConverter().value_to_json_encodable_recursive(raw_query)` を先に行い、その後文字列化する。Sの [`api/core/app/apps/common/workflow_response_converter.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/core/app/apps/common/workflow_response_converter.py#L265-L282) はSSE用の値もランタイム変換器へ渡す。

**設計判断とトレードオフ**　検索入口で拒否すれば外部提供先への送信も止められるが、過去に秘密を検索変数に割り当てたフローは移行が要る。監査では秘密を残さず、判断理由、文書ID、検索元と実行IDを残す。既に通常文字列へ変換済みの秘密の検出と、既存ログの消去は未確認。

**上流テスト**　あり。[`api/tests/unit_tests/core/workflow/nodes/knowledge_retrieval/test_knowledge_retrieval_node.py`](https://github.com/langgenius/dify/blob/26d1e3658486a177a59f5bac66f48c4b98e9cb25/api/tests/unit_tests/core/workflow/nodes/knowledge_retrieval/test_knowledge_retrieval_node.py#L37-L61) と [`api/tests/unit_tests/services/knowledge_fs/knowledge_retrieval_v2/test_knowledge_retrieval_v2_node.py`](https://github.com/langgenius/dify/blob/26d1e3658486a177a59f5bac66f48c4b98e9cb25/api/tests/unit_tests/services/knowledge_fs/knowledge_retrieval_v2/test_knowledge_retrieval_v2_node.py#L514-L541) は検索0回、後者は失敗記録の投入0回も検査する。[`api/tests/unit_tests/core/app/workflow/layers/test_observability.py`](https://github.com/langgenius/dify/blob/26d1e3658486a177a59f5bac66f48c4b98e9cb25/api/tests/unit_tests/core/app/workflow/layers/test_observability.py#L526-L586) とSの [`api/tests/unit_tests/core/app/apps/common/test_workflow_response_converter.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/tests/unit_tests/core/app/apps/common/test_workflow_response_converter.py#L1982-L2031) がOTelとSSEの機密値変換を扱う。

**自製品の受入条件・検証方法**　実鍵を使わず試験専用の識別語を秘密型、入れ子、連結値、失敗時のデータに入れる。検索入口の拒否、埋め込み・外部取得・失敗保存の各0回を計測する。開始、再試行、反復、終了、例外に対し、プロンプト、トレース、SSE、プロンプトキャッシュ内の平文一致0件を確認する。通常の検索と監査イベントは残ることも確認する。

**原則**　秘密の型を保ったまま利用先を制限する。入力拒否と、保存・配信の各出口でのマスクを重ねる。

### PE-0152　LLMの出力再試行でツール枠と会話状態を引き継ぐ

**領域**　AI App Security / Agent・並列予約・クォータ / AISVS v1.01-C9.1.1・v1.01-C9.1.2・v1.01-C7.1.3　｜　**重要度** 最重要　｜　**公開前** P0

**出典**　[PR #48107](https://github.com/langgenius/dify/pull/48107) ・ [`53304bf6e8736ba3b7056b50a28a19c054a42d82`](https://github.com/langgenius/dify/commit/53304bf6e8736ba3b7056b50a28a19c054a42d82)。A01 [GHSA-6j8g-rp8v-55vr](https://github.com/langgenius/dify/security/advisories/GHSA-6j8g-rp8v-55vr) は制限の集計単位が壊れる別事例。再試行によるクォータ初期化に直接該当するGHSAは指定22件中にない。

**上流の事実と想定シナリオ**　PR本文によると、出力の型検査に失敗すると試行ごとに新しいAgent実行を作り、ツール使用量を初期化していた。会話もノード開始前の状態からやり直すため、外部ツールの既存結果と修正すべき出力項目を見失う。例えば1試行あたり上限3回を毎回使い、再試行2回で計3試行となれば、理論上9回に膨らむ。これは説明用の試算である。

**確認した実コード**　[`api/core/workflow/nodes/agent_v2/agent_node.py`](https://github.com/langgenius/dify/blob/53304bf6e8736ba3b7056b50a28a19c054a42d82/api/core/workflow/nodes/agent_v2/agent_node.py#L380-L401) は `initial_tool_call_limits=accumulated_tool_call_limits.copy(),` と最新の会話状態・失敗情報を渡す。[終端イベント処理](https://github.com/langgenius/dify/blob/53304bf6e8736ba3b7056b50a28a19c054a42d82/api/core/workflow/nodes/agent_v2/agent_node.py#L470-L478) で使用量を更新し、新しいスナップショットがあれば採用する。[`dify-agent/src/dify_agent/runtime/tool_call_limits.py`](https://github.com/langgenius/dify/blob/53304bf6e8736ba3b7056b50a28a19c054a42d82/dify-agent/src/dify_agent/runtime/tool_call_limits.py#L69-L134) は引継ぎのキーとツールの整合性を確認し、呼出しIDの重複と `used >= state.limit` を分けて拒否する。

**設計判断とトレードオフ**　失敗しても予約を残すと過大請求や二重実行を避けやすいが、実際には届かなかった呼出しで枠を失うことがある。[型検査後の分岐](https://github.com/langgenius/dify/blob/53304bf6e8736ba3b7056b50a28a19c054a42d82/api/core/workflow/nodes/agent_v2/agent_node.py#L524-L554) は再試行・既定値・失敗分岐を区別する。メモリ上の予約が複数プロセス、再起動、全ブランチをまたいで厳密に守られるか、外部の副作用まで一回にできるかは未確認。

**上流テスト**　あり。[`dify-agent/tests/local/dify_agent/runtime/test_tool_call_limits.py`](https://github.com/langgenius/dify/blob/53304bf6e8736ba3b7056b50a28a19c054a42d82/dify-agent/tests/local/dify_agent/runtime/test_tool_call_limits.py#L17-L107) は引継ぎ、重複、最後の1枠の並列競合を扱う。Sの [`api/tests/unit_tests/core/workflow/nodes/agent_v2/test_agent_node.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/tests/unit_tests/core/workflow/nodes/agent_v2/test_agent_node.py#L827-L932) は後続試行に最新状態と累積枠を渡し、別のノード実行には持ち越さないことも確認する。

**自製品の受入条件・検証方法**　模擬LLMを「形式不正→形式不正→成功」に設定し、全試行でツール上限3、初回消費2、残り1枠に並列2要求を与える。新規許可は1件、通算3件以下、重複IDの再課金0。試行IDと業務上の冪等キーを分ける。実行全体で入力・出力トークン、費用、時限、分岐数を共有し、残予算を超える要求は送信前に止める。例えば累積1,000トークンの上限で900消費済みなら、新たに120を要する試行は許可しない。模擬LLMの一時障害では待機時間を含めた残り時間を確認し、期限内に限って再試行する。認可拒否や結果不明の更新を自動再送しない。

**原則**　予算の所有者は一連の業務実行である。試行を作り直しても、既に使った枠と外部の副作用を忘れない。

### PE-0153　長時間のSSE配信と内部HTTP接続の枯渇を切り分ける

**領域**　AI App Security / SSE・接続プール・可用性 / AISVS v1.01-C9.1.1・v1.01-C12.2.2（関連）　｜　**重要度** 高　｜　**公開前** P1

**出典**　[PR #47420](https://github.com/langgenius/dify/pull/47420) ・ [`566f12c72bfb3669edb023e9d1debdbccfb05e4b`](https://github.com/langgenius/dify/commit/566f12c72bfb3669edb023e9d1debdbccfb05e4b)。性能・可用性の修正で直接のGHSAは未確認。A01 [GHSA-6j8g-rp8v-55vr](https://github.com/langgenius/dify/security/advisories/GHSA-6j8g-rp8v-55vr) は入口側の流量制限であり、内部接続管理とは別の防御である。

**上流の事実と想定シナリオ**　PR本文の再現構成では、API側が1ワーカー・10接続で、Agent側のアイドル接続の既定上限は20、保持期限は30秒だった。待機接続が受付枠を使う現象と、外側のプロキシがイベントをまとめて送る現象が重なり、進捗が見えなくなった。待ち切れずにユーザーが再送すれば、新しい実行も接続を必要とする。

**確認した実コード**　[`dify-agent/src/dify_agent/server/settings.py`](https://github.com/langgenius/dify/blob/566f12c72bfb3669edb023e9d1debdbccfb05e4b/dify-agent/src/dify_agent/server/settings.py#L148-L154) は既定のアイドル保持上限を20から4、保持期限を30秒から5秒へ変更。総接続上限100とは異なる値である。[`dify-agent/src/dify_agent/runtime/application_trace_exporter.py`](https://github.com/langgenius/dify/blob/566f12c72bfb3669edb023e9d1debdbccfb05e4b/dify-agent/src/dify_agent/runtime/application_trace_exporter.py#L84-L91) はトレース送信側にも2本・5秒の制約を付けた。[`api/libs/helper.py`](https://github.com/langgenius/dify/blob/566f12c72bfb3669edb023e9d1debdbccfb05e4b/api/libs/helper.py#L382-L393) はSSE応答に `headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},` を設定する。

**設計判断とトレードオフ**　短い保持でアイドル占有を減らすと接続確立のコストが増える。ヘッダーの効果は経路上のプロキシ次第。各プロセスの保持上限を足しても、実行中のストリームに必要な枠は別に残す必要がある。実配備での遅延改善、同時実行数の安全上限、切断時にLLM側の生成が止まるかは未確認。

**上流テスト**　あり。[`api/tests/unit_tests/libs/test_helper.py`](https://github.com/langgenius/dify/blob/566f12c72bfb3669edb023e9d1debdbccfb05e4b/api/tests/unit_tests/libs/test_helper.py#L585-L596) はMIMEと二つのヘッダー、Sの [`dify-agent/tests/local/dify_agent/server/test_app.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/dify-agent/tests/local/dify_agent/server/test_app.py#L666-L669) は4本・5秒の既定値を検査する。これらのテストは、多段プロキシ経由の到達時間を測定していない。

**自製品の受入条件・検証方法**　模擬LLMが1秒ごとに進捗を出す状態で、遅い受信者、同時接続、トレース送信、切断、再接続を重ねる。例として60秒の配信で進捗間隔p95を2秒以内、ヘルスチェック失敗0件、切断後は設定した回収期限内に使用中の枠が開始前の水準へ戻ることを合格とする。直接接続と本番相当プロキシ経由を比較し、接続待ち・初回表示時間・イベント間隔・再送率を分けて計測する。

**原則**　配信が止まったように見えたとき、モデルの処理、サーバーの受付、利用者への到達を別々の時計で測る。

### PE-0154　外部Agentの停止要求と停止確認を区別する

**領域**　AI App Security / A2A・絶対期限・取消・再試行 / AISVS v1.01-C9.1.2・v1.01-C9.6.1・v1.01-C12.4.3　｜　**重要度** 最重要　｜　**公開前** P0

**出典**　[PR #48012](https://github.com/langgenius/dify/pull/48012) ・ [`2f0923470bc50e92dcd7cd298ee345cb9c2b273c`](https://github.com/langgenius/dify/commit/2f0923470bc50e92dcd7cd298ee345cb9c2b273c)。対象はワークフローから呼ぶExternal Agent。指定22件に同じ障害を扱うGHSAはない。個別の停止機能はシステム全体の緊急停止要件の一部である。

**上流の事実と想定シナリオ**　ユーザーが停止した瞬間に、外部サービスからタスクIDがまだ届いていない場合がある。ローカルの待機だけを終了すれば外部処理は残り得る。取消のHTTP応答を受けた時点で停止済みと扱って再実行すると、二重に処理される危険がある。

**確認した実コード**　[`api/services/external_agents/invocation_agg.py`](https://github.com/langgenius/dify/blob/2f0923470bc50e92dcd7cd298ee345cb9c2b273c/api/services/external_agents/invocation_agg.py#L365-L419) は停止意図を `cancel_trigger=CancelTrigger.WORKFLOW_STOP,` として保持する。[遅れて届いた応答の処理](https://github.com/langgenius/dify/blob/2f0923470bc50e92dcd7cd298ee345cb9c2b273c/api/services/external_agents/invocation_agg.py#L173-L189) でも、追跡期限内に未完了タスクのIDが判明すると取消をキューへ載せられる。[`api/services/workflow_run_service.py`](https://github.com/langgenius/dify/blob/2f0923470bc50e92dcd7cd298ee345cb9c2b273c/api/services/workflow_run_service.py#L223-L241) は送信証跡と取消状態を履歴に分けて載せる。期限切れ時は[絶対期限の処理](https://github.com/langgenius/dify/blob/2f0923470bc50e92dcd7cd298ee345cb9c2b273c/api/services/external_agents/invocation_agg.py#L98-L135) で未確認を残せる。

**設計判断とトレードオフ**　[再試行の判定](https://github.com/langgenius/dify/blob/2f0923470bc50e92dcd7cd298ee345cb9c2b273c/api/services/external_agents/invocation_agg.py#L242-L271) では取消済みの応答、タイムアウト起因、許可された方針、残回数、次回実行時刻が論理期限より前という条件を併用する。ユーザー停止を障害再試行に変えない。確認待ちには追跡コストがかかる。外部側で既に完了した操作の巻き戻し、通信断中も含めた遠隔停止の保証は未確認。

**上流テスト**　あり。[`api/tests/unit_tests/services/test_app_task_service.py`](https://github.com/langgenius/dify/blob/2f0923470bc50e92dcd7cd298ee345cb9c2b273c/api/tests/unit_tests/services/test_app_task_service.py#L1344-L1427) は取消の手配とエラー処理、Sの [`api/tests/unit_tests/repositories/external_agents/test_runtime_repository.py`](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/tests/unit_tests/repositories/external_agents/test_runtime_repository.py#L1051-L1158) は取消確認後の再試行と不確実な取消を扱う。[応答喪失の試験](https://github.com/langgenius/dify/blob/6370002fa435abe25d579a299216bb33f7968d54/api/tests/unit_tests/repositories/external_agents/test_runtime_repository.py#L2866-L2890) もある。PR本文にあるブラウザーE2Eの成功は上流報告である。

**自製品の受入条件・検証方法**　所有者の一致・不一致に加え、ID到着前後の停止、重複配信、応答喪失、完了との競合、並列の一枝だけの失敗を模擬する。自分の未完了タスクへの論理取消は最大1件、他人のタスクへの送信は0件。取消未確認中は同じ操作の再実行0件。停止済みの枝の遅延結果は採用せず、独立した枝の結果を保護する。期限を過ぎた未確認は照合待ちとして通知し、再送・補償の判断を監査に残す。

**原則**　ローカル停止、取消の送信、相手側の終了は別の状態である。副作用のある処理は、前回の帰結を確認してから次を許可する。

## 3. 検算と検証範囲

**資料照合**　Pythonで22行のGHSA、URL、CVE、公開日、深刻度をJSON順に照合し、主因別に再集計した。22 ID、重複0、漏れ0、追加0。12見出しはPE-0143〜PE-0154の連番。比較基準Sを含む17コミット、15本のPRと対応するコミット標題、実装・テストへの固定リンク76本（SHAとパスの組は65通り）をローカルGitの履歴・ツリーと照合した。A06の関連コミットにはPR番号を補っていない。

**再検算用のPython**　`oss-production-lab` 直下で実行できる。入力のAdvisory JSONのSHA-256は `f8c98d4c9e3a9b6eae3402fa1bb9143305cc4523fee1c137624d31d2115e6a92`。

```python
import json, re
from collections import Counter
from pathlib import Path

data = json.loads(Path("data/candidates/wave4_dify_advisories.json").read_text())
doc = Path("knowledge/records/dify_ai_app_security_12.md").read_text()
rows = [s.strip("| ").split(" | ") for s in doc.splitlines() if re.match(r"^\| A\d{2} \|", s)]
assert len(rows) == len(data) == len({v["ghsa_id"] for v in data}) == 22
for n, (row, v) in enumerate(zip(rows, data), 1):
    assert row[0] == f"A{n:02d}" and row[1] == f"[{v['ghsa_id']}]({v['html_url']})"
    assert row[4].lower() == v["severity"]
assert Counter(r[4] for r in rows) == {"High": 8, "Medium": 11, "Low": 3}
assert Counter(r[5] for r in rows) == {"認可": 10, "注入": 5, "認証・秘密": 3, "外部通信": 2, "その他": 2}
print(Counter((r[5], r[4]) for r in rows))
```

**今回実行した限定試験**　PE-0146はメモリ内SQLiteで作った独立モデル。残り3件はSの該当条件と試験用の式が同じ構文木になることをPythonの `ast` で確認し、合成値で条件式だけを評価した。判定式の前後にある認証、永続化、同時実行は含まない。

| 対象 | 試験条件 | 観測した結果 |
|---|---|---|
| PE-0146 | 同じ外部API識別子について組織Aが1件、Bが2件。Bだけに1件追加 | Aは1→1、Bは2→3。テナント条件を除いた比較用集計は3→4。 |
| PE-0147 | 空集合を含む候補4組と、選択なしを含む選択値4種 | 16通りすべてで、候補に含まれない選択だけを拒否。 |
| PE-0152 | 上限3、呼出しIDを a、b、b、c、d の順に予約判定 | 許可、許可、重複、許可、上限。通算3件。並列処理は未実行。 |
| PE-0154 | 相手が取消済みと回答した後の、要求状態・起因・方針・残回数・期限の全組み合わせ | 32通り中、全条件を満たす1通りのみ再試行を許可。次回時刻が期限と等しい場合も拒否。 |

**検証の限界**　Difyの上流テストスイート、Linux隔離実機、稼働中プロキシ、実LLM・外部ツールとの連携、負荷試験は今回実行していない。以下のチェック欄は自製品で証跡を得たときに埋める。AISVS番号はすべて1.01版。通常のWeb認証、フレーム制御、XMLやZIPの扱いは併記した補完対策である。

## 4. AIアプリ・RAG・エージェントの本番防御チェックリスト（10項目）

- [ ] **01　管理操作をサーバーで認可する。** アプリと対象IDの所属、所有者、操作権限を照合する。編集・公開切替・DSL持出し・会話削除・履歴閲覧を役割別に試し、権限外の変更と読取を0件にする。高影響操作では本人を再確認する。〔P0 ｜ v1.01-C5.2.1・v1.01-C5.1.1 ｜ PE-0144・PE-0146 ｜ A02・A11・A12・A18・A19・A20・A21〕
- [ ] **02　RAGの許可範囲を検索から引用まで保つ。** 実行者の現在権限とアプリの候補を掛け合わせ、他組織・同一組織内の非共有・失効済みの文書を除外する。件数、プレビュー、再順位付け、引用、キャッシュにも影響が出ないことを確認する。〔P0 ｜ v1.01-C5.2.2・v1.01-C8.1.3・v1.01-C7.4.2 ｜ PE-0146・PE-0147 ｜ A03・A04・A05〕
- [ ] **03　すべての送信経路で宛先を検査する。** HTTPノード、外部API、定義取得、ファイル取り込みで同じ出口を使う。転送後も含め、許可外の通信と判定不能時の送信を0件にする。例外は所有者と失効日を記録する。〔P0 ｜ v1.01-C9.3.7・v1.01-C9.5.1 ｜ PE-0143 ｜ A14・A17〕
- [ ] **04　ツールの委任と引数を実行直前に検証する。** 許可したMCP接続先に限定し、トークンの発行者・対象・期限・範囲、ツールと引数の許可を毎回確認する。返り値もスキーマと間接指示の検査を通す。高影響操作は承認時の対象・値と一致した場合だけ実行する。〔P0 ｜ v1.01-C10.2.2・v1.01-C10.2.5・v1.01-C10.4.2・v1.01-C9.2.1 ｜ PE-0144・PE-0149 ｜ A02・A13〕
- [ ] **05　コードとプラグインをジョブ単位で隔離する。** ファイル、通信、CPU、メモリ、実時間、出力長を制限する。隔離できない環境での起動、別ジョブの読取、終了後の残存プロセスを0件にする。〔P0 ｜ v1.01-C9.3.1・v1.01-C9.1.1 ｜ PE-0145・PE-0149 ｜ 実行構成の変更権限はA18〕
- [ ] **06　合格した文書だけを索引に入れる。** 検査不能は隔離し、パス逸脱・リンク・過大展開・XML外部参照を拒否する。文書の出所と判定履歴を残し、拒否対象の検索ヒット0件と、隣の正常文書の処理継続を確認する。〔P0 ｜ v1.01-C8.3.3・v1.01-C12.5.4 ｜ PE-0148 ｜ A03・A09〕
- [ ] **07　プロンプト、テンプレート、描画の解釈を分ける。** 外部文書の指示への昇格と二重評価を禁止する。図表は許可したJSON構造に限定し、Markdown・SVG・OAuth画面・保存後の共有表示も検査する。埋め込み元は[フレーム制御](https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html)で制限する。〔P0 ｜ v1.01-C2.1.6・v1.01-C7.1.1・v1.01-C7.3.3 ｜ PE-0149・PE-0150 ｜ A06・A07・A09・A13・A16・A22〕
- [ ] **08　秘密を生成・保管・観測の各段で守る。** APIキーを暗号学的乱数で発行し、設定応答に平文を返さない。登録有無の外部応答を揃える。検索、プロンプト、ツール引数、ログ、OTel、SSEで合成秘密の平文出現0件を確認する。〔P0 ｜ v1.01-C9.5.4・v1.01-C5.2.7 ｜ PE-0151 ｜ A08・A10・A15〕
- [ ] **09　試行と並列分岐の予算を合算する。** 信頼できる接続元と利用者・組織で制限を集計し、実行IDごとにトークン、金額、時間、ツール枠を予約する。最終1枠の競合で許可は1件だけとし、再試行後も上限を超えないことを計測する。〔P0 ｜ v1.01-C9.1.1・v1.01-C9.1.2・v1.01-C12.2.5 ｜ PE-0152 ｜ A01・A08〕
- [ ] **10　長時間実行を観測し、停止の帰結を照合する。** 初回表示時間、進捗間隔、接続待ち、枠回収を測る。送信・確認・未確認を分けて記録し、未確認の更新は再実行しない。停止後に遅着した結果の採用0件を確認する。〔停止と二重実行防止はP0、負荷検証はP1 ｜ v1.01-C9.6.1・v1.01-C12.4.3・v1.01-C12.2.2 ｜ PE-0153・PE-0154〕
