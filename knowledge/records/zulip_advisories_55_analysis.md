# Zulip Security Advisories 55件の分類と重要10件の深掘り

`data/candidates/zulip_advisories.json` の55件を、各アドバイザリにつき主カテゴリ1つで分類した。公開日は `published_at` のUTC日付、深刻度は同JSONの `severity` を採用した。本文の形容とメタデータの深刻度が異なる場合もこの基準を適用した。各行のリンクは公式の個別アドバイザリを指す。 [Zulip公式アドバイザリ一覧](https://github.com/zulip/zulip/security/advisories)

## 1. 分類集計

| 主カテゴリ | Critical | High | Medium | Low | 計 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1. 認可漏れ / IDOR / アクセス制御不備 | 0 | 1 | 12 | 3 | 16 |
| 2. 権限変更・脱退・譲渡後の残存アクセス権 | 0 | 1 | 6 | 2 | 9 |
| 3. ファイルアップロード / ストレージ境界（tusd等） | 1 | 2 | 3 | 0 | 6 |
| 4. 認証 / SSO / OIDC / 招待フロー迂回 | 0 | 3 | 5 | 2 | 10 |
| 5. SSRF / プロキシ迂回 / 外部URL処理 | 0 | 1 | 3 | 0 | 4 |
| 6. XSS / 注入 / 入力サニタイズ不備 | 0 | 1 | 3 | 1 | 5 |
| 7. その他（DoS / 情報露出 / 設定ミス等） | 0 | 1 | 4 | 0 | 5 |
| **合計** | **1** | **10** | **36** | **8** | **55** |

原因の分類には、被害に至る主要な制御境界を使った。添付の事例でも、ダウンロードの閲覧資格の不足はカテゴリ1、公開設定変更後に残るアクセスはカテゴリ2、アップロードサービスの拡張や保存・配信境界の不備はカテゴリ3とした。招待から生じる過剰な権限付与は、登録経路の制御不備としてカテゴリ4に含めた。カテゴリ7の情報露出には、出力データの過剰収集や応答からのアカウント存在判別を含む。初回の表示と権限喪失後の両方で誤るイベント配信は、根底にある購読者チェックの不備を主因とした。

認可・アクセス制御と残存アクセス権は合わせて **25件（45.5%）**。アップロード・ストレージ境界は6件のうち **Critical 1件、High 2件** だった。

## 2. 全55件の一覧

| GHSA ID | 公開日（UTC） | 深刻度 | 主カテゴリ | 1行要約 |
| --- | --- | --- | --- | --- |
| [GHSA-gfjf-c5f3-846x](https://github.com/zulip/zulip/security/advisories/GHSA-gfjf-c5f3-846x) | 2026-12-08 | Low | 4. 認証・招待 | 一部OIDCプロバイダーが未検証と報告したメールアドレスを検証済みとして扱い、別人のアカウントにログインできる場合があった。 |
| [GHSA-fm99-v63h-q6wv](https://github.com/zulip/zulip/security/advisories/GHSA-fm99-v63h-q6wv) | 2026-12-08 | Low | 2. 残存アクセス権 | 添付の公開フラグが残存または誤設定され、現在アクセスできる共有メッセージがなくてもファイルを取得できた。 |
| [GHSA-63wh-292r-p77f](https://github.com/zulip/zulip/security/advisories/GHSA-63wh-292r-p77f) | 2026-12-08 | Medium | 5. 外部URL・プロキシ | 画像ビューアが外部画像を直接読み込み、閲覧者のIPアドレスとブラウザー情報が画像配信元に伝わった。 |
| [GHSA-rx59-fqm2-mv9x](https://github.com/zulip/zulip/security/advisories/GHSA-rx59-fqm2-mv9x) | 2026-12-08 | Medium | 5. 外部URL・プロキシ | URL解釈の差で外部メディアのプレビューがCamoを経由せず、閲覧者のネットワーク情報が外部に伝わった。 |
| [GHSA-m6r3-3498-4vwm](https://github.com/zulip/zulip/security/advisories/GHSA-m6r3-3498-4vwm) | 2026-12-08 | High | 3. アップロード・ストレージ | 完了済みアップロードの取消拒否が匿名リクエストで効かず、リンクを知る第三者がファイルを削除できた。 |
| [GHSA-f7qf-999g-f6h9](https://github.com/zulip/zulip/security/advisories/GHSA-f7qf-999g-f6h9) | 2026-11-19 | Critical | 3. アップロード・ストレージ | ローカル保管でユーザーファイルとtusdの内部記録の境界が崩れ、サーバーファイルへの不正アクセスとコード実行を許した。 |
| [GHSA-6c7c-7xjc-qm48](https://github.com/zulip/zulip/security/advisories/GHSA-6c7c-7xjc-qm48) | 2026-11-19 | Medium | 3. アップロード・ストレージ | 再開可能アップロードの未使用機能に参照元ファイルの認可がなく、他組織を含む第三者のファイルを取得できた。 |
| [GHSA-2fx7-3vcm-hg62](https://github.com/zulip/zulip/security/advisories/GHSA-2fx7-3vcm-hg62) | 2026-11-19 | High | 3. アップロード・ストレージ | Slack取り込み時にアップロードの状態情報から組織作成の確認資格情報が漏れ、作成中の組織が乗っ取られ得た。 |
| [GHSA-m9rx-7c4r-chrc](https://github.com/zulip/zulip/security/advisories/GHSA-m9rx-7c4r-chrc) | 2026-11-06 | Medium | 2. 残存アクセス権 | 同意ベースのエクスポートが脱退・除名済みの購読を含め、現在閲覧できない非公開メッセージと添付が出力された。 |
| [GHSA-m2g9-5v7r-xqcg](https://github.com/zulip/zulip/security/advisories/GHSA-m2g9-5v7r-xqcg) | 2026-11-06 | Medium | 1. 認可・アクセス制御 | 削除済みユーザーを同意済みとみなし、同意していない参加者のDMまで同意ベースの出力に含めた。 |
| [GHSA-v36w-q3m9-2xm2](https://github.com/zulip/zulip/security/advisories/GHSA-v36w-q3m9-2xm2) | 2026-11-06 | Medium | 1. 認可・アクセス制御 | 購読に関する権限の解釈を誤り、権限グループに含まれる未購読ゲストがチャンネル添付を取得できた。 |
| [GHSA-xgvh-hg6v-gwjm](https://github.com/zulip/zulip/security/advisories/GHSA-xgvh-hg6v-gwjm) | 2026-11-06 | Medium | 4. 認証・招待 | 外部認証のみを許す組織でも、再利用可能な招待の登録経路でSSOを経ずにアカウントを作成できた。 |
| [GHSA-fphq-r53h-f8qj](https://github.com/zulip/zulip/security/advisories/GHSA-fphq-r53h-f8qj) | 2026-11-06 | Medium | 2. 残存アクセス権 | Botの旧APIキーで新所有者に紐づく非公開チャンネルへの投稿と一覧取得ができた。 |
| [GHSA-c9j8-628c-f7rm](https://github.com/zulip/zulip/security/advisories/GHSA-c9j8-628c-f7rm) | 2026-11-06 | High | 5. 外部URL・プロキシ | Dropboxプレビューが想定外のホストを取得し、取得ページの解析でサーバープロセスのメモリ破壊が起こり得た。 |
| [GHSA-3x2r-gh27-7h4f](https://github.com/zulip/zulip/security/advisories/GHSA-3x2r-gh27-7h4f) | 2026-09-21 | Medium | 6. XSS・注入 | 認証不要のCSP違反報告を適切に無害化せず、サーバーログに任意の内容を混入させられた。 |
| [GHSA-wj5v-8mqg-gvqw](https://github.com/zulip/zulip/security/advisories/GHSA-wj5v-8mqg-gvqw) | 2026-09-21 | Medium | 1. 認可・アクセス制御 | 入力中通知の宛先認可が欠け、ゲストに閲覧制限対象者のユーザーIDとZulip API用メールアドレスが見えた。 |
| [GHSA-7w3h-65w5-m522](https://github.com/zulip/zulip/security/advisories/GHSA-7w3h-65w5-m522) | 2026-09-21 | Medium | 2. 残存アクセス権 | 公開から非公開に移したメッセージの後続編集とトピック情報が移動先の非購読者に漏れた。 |
| [GHSA-42mq-rxcr-wj72](https://github.com/zulip/zulip/security/advisories/GHSA-42mq-rxcr-wj72) | 2026-09-21 | Medium | 1. 認可・アクセス制御 | 一部設定の組織で、一般メンバーが参加するグループDMに別人名義の投稿を届けられた。 |
| [GHSA-m257-w4r5-5rmf](https://github.com/zulip/zulip/security/advisories/GHSA-m257-w4r5-5rmf) | 2026-08-10 | Medium | 7. その他 | 認証済みユーザー向けのMarkdown描画に本文長上限がなく、CPU負荷によりサービスが低下し得た。 |
| [GHSA-xw9h-9rcm-hx4m](https://github.com/zulip/zulip/security/advisories/GHSA-xw9h-9rcm-hx4m) | 2026-08-10 | Low | 4. 認証・招待 | OIDCのメール検証済みクレームを確認せず、未検証のメールアドレスで既存アカウントに紐づけられた。 |
| [GHSA-3m37-hwq6-jrj8](https://github.com/zulip/zulip/security/advisories/GHSA-3m37-hwq6-jrj8) | 2026-08-10 | Medium | 1. 認可・アクセス制御 | Web公開チャンネルのある組織で、未ログインの訪問者がユーザーのカスタムプロファイル項目を閲覧できた。 |
| [GHSA-vwqp-7j32-xfg5](https://github.com/zulip/zulip/security/advisories/GHSA-vwqp-7j32-xfg5) | 2026-08-10 | Medium | 1. 認可・アクセス制御 | DM下書きの宛先認可漏れで、ゲストに閲覧制限対象ユーザーのプロフィールが公開された。 |
| [GHSA-5r8f-gq2h-fcgp](https://github.com/zulip/zulip/security/advisories/GHSA-5r8f-gq2h-fcgp) | 2026-08-10 | Medium | 1. 認可・アクセス制御 | ゲストのイベントキューに、購読していない公開チャンネルの新着メッセージが配信された。 |
| [GHSA-jp8f-mvv6-89cr](https://github.com/zulip/zulip/security/advisories/GHSA-jp8f-mvv6-89cr) | 2026-04-27 | Medium | 1. 認可・アクセス制御 | 移動履歴だけを許可するポリシーで、編集履歴APIが編集前のメッセージ本文も返した。 |
| [GHSA-xm5c-c6mp-3956](https://github.com/zulip/zulip/security/advisories/GHSA-xm5c-c6mp-3956) | 2026-03-31 | Medium | 3. アップロード・ストレージ | インポート書庫のファイル参照が保存境界を越え、サーバー上のファイルがアップロード領域に取り込まれ得た。 |
| [GHSA-f47p-xjqq-g28w](https://github.com/zulip/zulip/security/advisories/GHSA-f47p-xjqq-g28w) | 2026-03-31 | Medium | 2. 残存アクセス権 | 匿名閲覧機能を無効にした後も、Web公開チャンネル由来の添付とトピック一覧を匿名で取得できた。 |
| [GHSA-vhhx-84f7-rc8j](https://github.com/zulip/zulip/security/advisories/GHSA-vhhx-84f7-rc8j) | 2026-02-26 | High | 1. 認可・アクセス制御 | 請求権限のない一般メンバーが、Zulip Cloudの組織の既定の支払方法を変更できた。 |
| [GHSA-56qv-8823-6fq9](https://github.com/zulip/zulip/security/advisories/GHSA-56qv-8823-6fq9) | 2026-02-05 | Low | 6. XSS・注入 | ユーザープロフィールの一部管理操作で、保存済みグループ名やチャンネル名を通じたXSSが起こり得た。 |
| [GHSA-vgf2-vw4r-m663](https://github.com/zulip/zulip/security/advisories/GHSA-vgf2-vw4r-m663) | 2025-07-02 | Medium | 6. XSS・注入 | ダイジェストのWebプレビューで、トピック名とチャンネル名を通じたXSSが起こり得た。 |
| [GHSA-rqg7-xfqg-v7q5](https://github.com/zulip/zulip/security/advisories/GHSA-rqg7-xfqg-v7q5) | 2025-05-15 | Medium | 1. 認可・アクセス制御 | チャンネルの公開範囲を変更する操作で、変更先の種別を作成できるユーザーの制限を回避できた。 |
| [GHSA-qxfv-j6vg-5rqc](https://github.com/zulip/zulip/security/advisories/GHSA-qxfv-j6vg-5rqc) | 2025-04-16 | High | 4. 認証・招待 | 許可済みの外部認証を必須にする構成でも、別の登録経路からアカウントを作成できた。 |
| [GHSA-358p-x39m-99mm](https://github.com/zulip/zulip/security/advisories/GHSA-358p-x39m-99mm) | 2025-03-29 | Medium | 7. その他 | 対象外メッセージのメタデータや他組織由来のクライアント識別情報が、エクスポートに混入した。 |
| [GHSA-fcgx-q63f-7gw4](https://github.com/zulip/zulip/security/advisories/GHSA-fcgx-q63f-7gw4) | 2025-03-29 | Low | 1. 認可・アクセス制御 | 組織管理者が別組織のカスタムプロファイル項目を削除できた。 |
| [GHSA-rmhr-5ffq-qcrc](https://github.com/zulip/zulip/security/advisories/GHSA-rmhr-5ffq-qcrc) | 2025-03-29 | Low | 1. 認可・アクセス制御 | 組織管理者が別組織のエクスポートを削除できた。 |
| [GHSA-x8cx-3hq5-4wj9](https://github.com/zulip/zulip/security/advisories/GHSA-x8cx-3hq5-4wj9) | 2025-02-13 | Medium | 1. 認可・アクセス制御 | チャンネルの状態を変更するイベントの配信範囲が広すぎて、非公開チャンネル名が漏れた。 |
| [GHSA-5xg8-xhfj-4hm6](https://github.com/zulip/zulip/security/advisories/GHSA-5xg8-xhfj-4hm6) | 2025-01-16 | Medium | 7. その他 | 複数組織をホストする環境で、未認証の応答からメールアドレスの登録有無を判別できた。 |
| [GHSA-478x-rfqr-w4jf](https://github.com/zulip/zulip/security/advisories/GHSA-478x-rfqr-w4jf) | 2024-03-19 | High | 2. 残存アクセス権 | 公開チャンネルから閲覧権限のないチャンネルへ移動したメッセージを、移動前の閲覧者が引き続き読める場合があった。 |
| [GHSA-87p9-wprh-7rm6](https://github.com/zulip/zulip/security/advisories/GHSA-87p9-wprh-7rm6) | 2024-01-25 | Medium | 4. 認証・招待 | 再利用可能な招待で、招待者が他のユーザーを追加する権限のないチャンネルに新規ユーザーを加入させられた。 |
| [GHSA-c9wc-65fh-9x8p](https://github.com/zulip/zulip/security/advisories/GHSA-c9wc-65fh-9x8p) | 2023-11-16 | Medium | 2. 残存アクセス権 | 元購読者が、脱退後の変更を含むチャンネル名や設定などのメタデータを引き続き閲覧できた。 |
| [GHSA-q3wg-jm9p-35fj](https://github.com/zulip/zulip/security/advisories/GHSA-q3wg-jm9p-35fj) | 2023-08-25 | Medium | 2. 残存アクセス権 | 非公開チャンネルから除かれたあとも、他の組織権限の条件次第で以前のメッセージやトピックを編集・削除できた。 |
| [GHSA-4r83-8f94-hrph](https://github.com/zulip/zulip/security/advisories/GHSA-4r83-8f94-hrph) | 2023-05-29 | High | 6. XSS・注入 | 開発版と一部ベータ版のメッセージフィードで、トピックのツールチップを通じたXSSが起こり得た。 |
| [GHSA-mrvp-96q6-jpvc](https://github.com/zulip/zulip/security/advisories/GHSA-mrvp-96q6-jpvc) | 2023-05-19 | Medium | 4. 認証・招待 | 一回限りの招待で、招待者が他のユーザーを追加する権限のないチャンネルに新規ユーザーを加入させられた。 |
| [GHSA-7p62-pjwg-56rv](https://github.com/zulip/zulip/security/advisories/GHSA-7p62-pjwg-56rv) | 2023-05-19 | High | 4. 認証・招待 | LDAPと外部認証を併用する特定構成で、LDAPディレクトリ外のメールアドレスから登録できた。 |
| [GHSA-wm83-3764-5wqh](https://github.com/zulip/zulip/security/advisories/GHSA-wm83-3764-5wqh) | 2023-02-07 | Medium | 3. アップロード・ストレージ | S3由来のユーザーアップロードに配信時の保護ヘッダーがなく、アプリのオリジンでスクリプトが実行され得た。 |
| [GHSA-q5gx-377v-w76f](https://github.com/zulip/zulip/security/advisories/GHSA-q5gx-377v-w76f) | 2022-11-16 | Medium | 4. 認証・招待 | SCIMトークンの照合に要する時間の差から、トークンの情報が漏れる可能性があった。 |
| [GHSA-vg5m-mf9x-j452](https://github.com/zulip/zulip/security/advisories/GHSA-vg5m-mf9x-j452) | 2022-08-24 | Medium | 5. 外部URL・プロキシ | 外部画像をプロキシ経由にする制御に漏れがあり、閲覧者のIPアドレスなどが外部に伝わった。 |
| [GHSA-c3cp-ggg5-9xw5](https://github.com/zulip/zulip/security/advisories/GHSA-c3cp-ggg5-9xw5) | 2022-07-22 | Medium | 1. 認可・アクセス制御 | Botの権限変更の認可漏れで、一般メンバーが所有Botに組織管理者権限を与えられた。 |
| [GHSA-58pm-88xp-7x9m](https://github.com/zulip/zulip/security/advisories/GHSA-58pm-88xp-7x9m) | 2022-07-12 | Medium | 1. 認可・アクセス制御 | 公開データのエクスポートに、出力範囲外のDMや非公開チャンネルで共有された添付が含まれた。 |
| [GHSA-m5j3-jp59-6f3q](https://github.com/zulip/zulip/security/advisories/GHSA-m5j3-jp59-6f3q) | 2022-06-21 | Low | 1. 認可・アクセス制御 | 履歴保護された非公開チャンネルで、新規購読者が購読前のメッセージの編集内容をイベントから受け取れた。 |
| [GHSA-6v98-m5x5-phqj](https://github.com/zulip/zulip/security/advisories/GHSA-6v98-m5x5-phqj) | 2022-03-15 | Low | 2. 残存アクセス権 | ユーザー無効化と同時アクセスが競合し、無効化後もAPIアクセスが継続する場合があった。 |
| [GHSA-fc77-h3jc-6mfv](https://github.com/zulip/zulip/security/advisories/GHSA-fc77-h3jc-6mfv) | 2022-03-01 | Medium | 6. XSS・注入 | 開発版の最近のトピック画面で、参加者名のツールチップを通じたXSSが起こり得た。 |
| [GHSA-6xmj-2wcm-p2jc](https://github.com/zulip/zulip/security/advisories/GHSA-6xmj-2wcm-p2jc) | 2022-02-25 | High | 4. 認証・招待 | 複数組織がある環境で、ある組織の再利用可能な招待が別組織への加入を許した。 |
| [GHSA-p663-wxvv-2fjp](https://github.com/zulip/zulip/security/advisories/GHSA-p663-wxvv-2fjp) | 2022-01-25 | High | 7. その他 | RabbitMQの初期設定で待ち受けが意図せず露出し、弱い共有秘密と重なると不正アクセスやコード実行が起こり得た。 |
| [GHSA-wj76-pcqr-mf9f](https://github.com/zulip/zulip/security/advisories/GHSA-wj76-pcqr-mf9f) | 2021-12-02 | Medium | 4. 認証・招待 | アカウント登録時にメール招待の有効期限が正しく適用されなかった。 |
| [GHSA-4h36-mqfq-42jg](https://github.com/zulip/zulip/security/advisories/GHSA-4h36-mqfq-42jg) | 2021-10-04 | Medium | 7. その他 | リンク付け用の正規表現の検証や実行に計算量の問題があり、サービス拒否が起こり得た。 |

## 3. Vibe Codingで踏みやすい5つの脆弱性パターン

公開55件の観測件数が多い順に並べた。同数の場合はCriticalとHighの合計が多い方、それも同じ場合はカテゴリ番号順とした。Vibe Codingに限った発生頻度は未確認。

1. **通常画面と補助経路で認可がずれる（16件）**。投稿は保護していても、入力中通知・下書き・編集履歴・イベントは別の処理を通る。管理者ロールを持つだけでは対象が同じテナントに属することも保証できない。各入口から共通のリソース認可を呼び、レスポンスの項目と副作用も権限別に検証する。代表例は `GHSA-wj5v-8mqg-gvqw` と `GHSA-fcgx-q63f-7gw4`。
2. **招待や登録の別経路で認証ポリシーが外れる（10件）**。招待は加入資格を表し、本人確認や加入先・付与権限は別に検証する必要がある。入口を追加するたびに独自の確認処理を足すと、組織の設定変更も反映漏れを起こす。アカウント確定時に認証方式・組織・招待条件を再評価する。代表例は `GHSA-xgvh-hg6v-gwjm` と `GHSA-6xmj-2wcm-p2jc`。
3. **権限状態を変えても古い認可結果が残る（9件）**。脱退・譲渡・非公開化は、購読行、トークン、キャッシュ、イベントキュー、エクスポートに波及する。状態遷移の完了条件に実効権限の更新と失効を含め、変更前の資格情報や参照を持つ主体を回帰テストのケースに加える。代表例は `GHSA-fphq-r53h-f8qj` と `GHSA-m9rx-7c4r-chrc`。
4. **ストレージやアップロード基盤の契約を暗黙に信頼する（6件）**。再開、取消、サーバーサイドコピー、内部メタデータ、ダウンロード時の応答ヘッダーまでが公開境界になる。利用する機能だけを許可し、参照元のオブジェクト・テナント・操作を検証する。利用者のファイルを制御データと異なる保管領域として扱う。代表例は `GHSA-6c7c-7xjc-qm48` と `GHSA-f7qf-999g-f6h9`。
5. **出力先ごとのエスケープや無害化を省く（5件）**。本文のテンプレートがエスケープしていても、ツールチップ、別のプレビュー、監視ログでは文字列の解釈が異なる。HTMLではデータをテキストとして描画し、ログでは構造化したフィールドに格納する。代表例は `GHSA-4r83-8f94-hrph` と `GHSA-3x2r-gh27-7h4f`。

## 4. 重要10件の深層解剖

High 4件とMedium 6件を、全7カテゴリの境界と対策を比較できるように選んだ。既出の `GHSA-f7qf-999g-f6h9`、`GHSA-m6r3-3498-4vwm`、`GHSA-gfjf-c5f3-846x` は選定から除外した。

**P0** は該当機能の公開可否を決める境界の検証、**P1** は公開前に優先して確認する項目とした。今回は認証済み描画の負荷制御をP1とした。影響と修正は公表資料とコミット履歴を根拠とし、防御設計とテストは同種の機能を作る際の実装・CI向けの設計例として記載した。SHAとファイルパスをローカル部分クローンのコミット履歴と変更ファイル一覧で確認し、記載したタグにSHAが含まれることを照合した。 [Zulip Server公式変更履歴](https://zulip.readthedocs.io/en/latest/overview/changelog.html)

### PE-0011 組織作成の資格情報がSlack取り込みのアップロード境界から漏れる

- **領域タグ / 深刻度 / 公開前必須度** `Uploads` / `Tenant Provisioning` / `Capability`。主カテゴリ 3。**High / P0**
- **出典** CVE記載なし（入力JSON）。組織作成時のSlack取り込みを有効にした構成が対象。Zulip Server 13.3と12.5で修正。 [GHSA-2fx7-3vcm-hg62](https://github.com/zulip/zulip/security/advisories/GHSA-2fx7-3vcm-hg62)
- **確認した修正コミットとファイル**
  - `481d0fc3e3bb1a74b59c2b638bce389d6bcd14ee`（`13.3`） アップロード識別子と作成フロー。`zerver/views/tusd.py`、`zerver/views/registration.py`
- **攻撃シナリオ・何が起きたか** 作成途中の組織を対象に、アップロードの状態情報から組織作成用の確認資格情報が第三者に漏れた。組織の所有権と移行データが危険にさらされ、取り込み用に登録されたSlack Botトークンも取得され得た。
- **なぜ素朴な実装（Vibe Coding）だと踏み抜くか** 登録画面の手続きとアップロードサービスの状態確認を別々に実装すると、内部用の識別子と確認資格情報を補助サービスの公開インターフェースに流しやすい。完了処理がその資格情報だけで進むと、補助サービスでの漏えいが所有権の侵害に直結する。
- **本番レベルの防御設計原則** アップロード権限を試行ID・対象オブジェクト・操作・期限に束縛し、状態応答は進捗に必要な項目だけを返す。組織作成の確認資格情報は登録フローで管理し、確定処理では確認済みの主体と対象の取り込みを照合する。
- **再発防止の検証テスト方法** 独立した作成試行A・Bの合成データを用意する。Aの正規主体はAの進捗を取得でき、匿名・期限切れ・別試行の主体は拒否されることを確認する。状態応答に確認資格情報が含まれないことと、拒否時のストレージ操作・組織所有者更新がともに0件であることを検証する。

### PE-0012 再利用可能な招待の登録経路でSSO要件が抜ける

- **領域タグ / 深刻度 / 公開前必須度** `Authentication` / `SSO` / `Invitation`。主カテゴリ 4。**Medium / P0**
- **出典** CVE記載なし（入力JSON）。外部認証のみが有効で、有効な再利用可能招待がある組織が対象。Zulip Server 12.4で修正。 [GHSA-xgvh-hg6v-gwjm](https://github.com/zulip/zulip/security/advisories/GHSA-xgvh-hg6v-gwjm)
- **確認した修正コミットとファイル**
  - `31d716655ac3082a7419cf3df6c6cc2fd9d47c96`（`12.4`） 再利用可能な招待への外部認証要件の適用。`zerver/forms.py`、`zerver/views/registration.py`、`zerver/tests/test_invite.py`
  - `d2f0f1087e8f87bb2e2d33300717c83b7c8ead61`（`12.4`） パスワード認証の無効化後に通常の登録リンクを拒否する関連修正。`zerver/views/registration.py`、`zerver/tests/test_signup.py`
- **攻撃シナリオ・何が起きたか** 有効な招待と許可されたメールアドレスを持つ人が、組織が要求する外部認証を通さずにアカウントを作成できた。登録後には招待が指定した役割とチャンネル購読が適用された。
- **なぜ素朴な実装（Vibe Coding）だと踏み抜くか** 招待画面のフォーム表示だけを認証設定に合わせたり、既存の登録チェックに招待用の例外を足したりすると、入口ごとに本人確認の条件がずれる。招待の有効性と認証方式の許可は別の要件なので、片方の検証だけで登録を確定できると抜け道になる。
- **本番レベルの防御設計原則** サーバーの登録確定処理で、テナントの現行ポリシー、有効な認証結果、招待の対象と有効性を一緒に検証する。認証方法が途中で変わった場合も、確定時点の設定を使う。
- **再発防止の検証テスト方法** 外部IdPをスタブ化し、通常・一回限り・再利用可能の各登録経路を許可方式ごとに検証する。SSO必須の組織では有効な外部認証と適用可能な招待を満たした登録だけが成立し、満たさない場合のユーザー作成とセッション発行は0件になることを確認する。

### PE-0013 Botの譲渡・再有効化で旧キーが新所有者の権限に届く

- **領域タグ / 深刻度 / 公開前必須度** `Delegation` / `Credentials` / `Lifecycle`。主カテゴリ 2。**Medium / P0**
- **出典** CVE記載なし（入力JSON）。Zulip Server 12.4で修正。移管は組織管理者に限定され、通常の移管時は旧所有者がキーを知り得る旨を新所有者に通知する。無効化済みユーザーのBotを再有効化して所有者が変わる場合はキーを再発行する。 [GHSA-fphq-r53h-f8qj](https://github.com/zulip/zulip/security/advisories/GHSA-fphq-r53h-f8qj)
- **確認した修正コミットとファイル**
  - `972b79eecfdc45874ebdbdc4086144fda77779e4`（`12.4`） 管理者への移管操作の限定。`zerver/views/users.py`、`zerver/tests/test_bots.py`
  - `0007581d877c2880bea51a388c4c25aa1e613f58`（`12.4`） 新所有者への通知。`zerver/actions/bots.py`
  - `0c99ae12efc6a048568d235a03fc1f6e372d3079`（`12.4`） 再有効化に伴うキー再発行。`zerver/actions/create_user.py`、`zerver/actions/user_settings.py`
- **攻撃シナリオ・何が起きたか** 旧所有者が知っているBotキーで、新所有者がアクセスできる非公開チャンネルへのBot名義の投稿と、名前・説明・購読者数の一覧取得が可能だった。無効化された旧所有者のBotを管理者が再有効化し、管理者が新所有者になった場合にも起きた。アドバイザリが示す影響は投稿とメタデータの閲覧まで。
- **なぜ素朴な実装（Vibe Coding）だと踏み抜くか** 所有者IDの更新をプロフィール編集として扱うと、既発行キーと新しい実効権限の組み合わせを見落とす。Botが所有者の権限を動的に継承する設計では、資格情報を知っている主体に付与される範囲も同時に変わる。
- **本番レベルの防御設計原則** 移管・再有効化を権限変更として扱い、権限管理者の承認、Bot自身の明示的な権限、旧資格情報の失効と再発行、監査記録を一体で設計する。所有者の更新とキー世代の更新を整合させ、認可キャッシュにも失効を反映する。
- **再発防止の検証テスト方法** 所有者二人と互いに見えない非公開リソースを表す合成データで、移管の許可者と拒否対象を検証する。キー失効を含む設計では、移管または所有者変更付き再有効化後に旧キーでの一覧・書き込みが拒否され、新キーは明示的に許可された範囲で通ることを確認する。

### PE-0014 リンクプレビューのURL検証と外部HTML解析の境界が崩れる

- **領域タグ / 深刻度 / 公開前必須度** `SSRF` / `URL Parsing` / `Worker Isolation`。主カテゴリ 5。**High / P0**
- **出典** CVE記載なし（入力JSON）。外部通信が可能で該当プレビューを有効にした環境が対象。Zulip Server 12.4は取得を共通のバックグラウンドプレビュー処理に移し、従来の脆弱なパーサー処理を取り除いた。 [GHSA-c9j8-628c-f7rm](https://github.com/zulip/zulip/security/advisories/GHSA-c9j8-628c-f7rm)
- **確認した修正コミットとファイル**
  - `8b75095096eb18de878b4d6c0d6b5ed6ad16441f`（`12.4`） Dropbox取得を描画から共通の非同期プレビュー処理へ移行。`zerver/lib/markdown/__init__.py`、`zerver/tests/test_markdown.py`
- **攻撃シナリオ・何が起きたか** 投稿者が共有したリンクのプレビューで、サーバーが想定外のホストからページを取得し、解析時のメモリ破壊でアプリケーションプロセスが異常終了し得た。共有基盤のため他組織のサービスにも影響し得た。任意コード実行の可能性も公表されているが、成立は公表資料で未確認。
- **なぜ素朴な実装（Vibe Coding）だと踏み抜くか** URLを検証するコードと実際に通信するクライアントが別の解釈をすると、許可判定と接続先がずれる。プレビューのネットワーク取得と外部HTML解析を投稿処理と同居させると、通信やパーサーの障害が投稿と他のリクエストへ波及する。
- **本番レベルの防御設計原則** 外向き通信の入口でURL・解決済み宛先・リダイレクト先のポリシーを適用し、許可した宛先に接続を固定する。取得・解析は外向き通信を制限したワーカーに分離し、合計時間・応答サイズ・解析資源を制限する。プレビューの失敗を投稿の失敗から分離する。
- **再発防止の検証テスト方法** ネットワーククライアントを偽物に置き換え、未許可の宛先判定・未許可の転送先・検証不能なURLで外向き呼び出しが0件になることを確かめる。許可された合成応答ではプレビューが生成され、解析器のエラースタブでは投稿が完了しプレビューだけが失敗することを確認する。

### PE-0015 未使用のtusd拡張が参照元ファイルの認可をすり抜ける

- **領域タグ / 深刻度 / 公開前必須度** `Uploads` / `Storage` / `Tenant Isolation`。主カテゴリ 3。**Medium / P0**
- **出典** CVE記載なし（入力JSON）。Zulip Server 10.0以降の該当する再開可能アップロードが対象。13.3と12.5で未使用の連結拡張を無効化。 [GHSA-6c7c-7xjc-qm48](https://github.com/zulip/zulip/security/advisories/GHSA-6c7c-7xjc-qm48) / [13.3の修正コミット](https://github.com/zulip/zulip/commit/f5f19979da14a14f5dcabad4593237f18f83c307)
- **確認した修正コミットとファイル**
  - `f5f19979da14a14f5dcabad4593237f18f83c307`（`13.3`） tusdの起動時に連結拡張を無効化。`zerver/management/commands/runtusd.py`
- **攻撃シナリオ・何が起きたか** 同じサーバー上にアカウントがあり、対象ファイルのURLを既に知っている利用者が、別組織を含む第三者のファイル内容を取得できた。製品からは利用していないアップロード機能に、既存ファイルを参照するときの認可がなかった。
- **なぜ素朴な実装（Vibe Coding）だと踏み抜くか** アプリが使うアップロード作成・取得だけをレビューしても、ミドルウェアが持つ追加操作を外部から利用できる場合がある。新規ファイルの所有者を設定するだけだと、その操作が参照する既存オブジェクトの読み取り権限を評価できない。
- **本番レベルの防御設計原則** 利用するプロトコル操作だけを有効にし、起動設定をリリース対象としてバージョン管理する。既存オブジェクトを使う処理を導入する場合は、参照元ごとにテナント・主体・操作を照合し、許可が確定してからファイルを生成する。
- **再発防止の検証テスト方法** 本番相当の設定を読む契約テストで連結拡張が無効であることと、通常の再開・完了が通ることを確認する。再利用を許可する別設計では、合成オブジェクトを用いた認可テストで同一テナント内の他人と別テナントの参照を拒否し、失敗時のファイル生成・書き込みを0件とする。

### PE-0016 同意付きエクスポートが脱退済み購読を有効扱いする

- **領域タグ / 深刻度 / 公開前必須度** `Data Export` / `Authorization` / `Lifecycle`。主カテゴリ 2。**Medium / P0**
- **出典** CVE記載なし（入力JSON）。同意付きの非公開データ出力は管理者権限が前提。Zulip Server 12.4で修正。 [GHSA-m9rx-7c4r-chrc](https://github.com/zulip/zulip/security/advisories/GHSA-m9rx-7c4r-chrc)
- **確認した修正コミットとファイル**
  - `2fe9886829896083c075265a0eb47afe46a90b8f`（`12.4`） 以前の購読を同意付き出力の対象選定から除外。`zerver/lib/export.py`、`zerver/tests/test_import_export.py`
- **攻撃シナリオ・何が起きたか** 管理者による同意付き出力に、同意したユーザーがすでに抜けた非公開チャンネルのメッセージと添付が含まれた。履歴共有型ではそのユーザーの脱退後に他のメンバーが送った内容まで、履歴保護型では購読中に受信していたが脱退時に閲覧権限を失った内容まで含まれた。
- **なぜ素朴な実装（Vibe Coding）だと踏み抜くか** 購読履歴を残すデータモデルで、購読行の存在だけを使って対象集合を作ると、有効・無効の購読が混ざる。本文に合意条件を適用しても、添付や関連メタデータを別に広く抽出すると出力範囲が再び広がる。
- **本番レベルの防御設計原則** 出力を許す条件として、同意と有効な購読、チャンネルの履歴ポリシーを明文化する。バッチ処理の認可時点を決め、認可済みのメッセージ集合から添付とメタデータを導出する。生成されたアーカイブには別途、対象組織・保管期限・ダウンロードの認可を適用する。
- **再発防止の検証テスト方法** 合成データで履歴共有・保護と、現在購読・脱退・除名を掛け合わせる。別の同意者がいない過去購読のチャンネルについては、期待するアーカイブに本文・添付・関連メタデータが0件であることを検証する。現在の購読と履歴ポリシーで許されるデータは出力に含まれることを確認する。

### PE-0017 認証主体と表示上の送信者の混同でグループDMの送信者を偽装できる

- **領域タグ / 深刻度 / 公開前必須度** `Message Integrity` / `Delegation` / `Authorization`。主カテゴリ 1。**Medium / P0**
- **出典** CVE記載なし（入力JSON）。特定の組織設定が前提で、影響は実行者自身が参加する会話に限定された。Zulip Server 12.3で修正。 [GHSA-42mq-rxcr-wj72](https://github.com/zulip/zulip/security/advisories/GHSA-42mq-rxcr-wj72)
- **確認した修正コミットとファイル**
  - `0c7414a1e1f48a0bd42a7efa65cb66971f1b6653`（`12.3`） 送信者の代理指定を明示的な権限に限定。`zerver/views/message_send.py`、`zerver/actions/message_send.py`、`zerver/tests/test_message_send.py`
- **攻撃シナリオ・何が起きたか** 一般メンバーの投稿が別ユーザーの名義で格納・配信され、受信者からは通常のグループDMに見えた。同じ不備により、そのメンバーには許されないDMの送信・開始が成立する場合もあった。主な影響は送信者の完全性。
- **なぜ素朴な実装（Vibe Coding）だと踏み抜くか** 外部連携用の送信機能を通常のメッセージ作成経路に追加すると、認証された実行者、画面に表示する送信者、送信権限を評価する主体が混同されやすい。クライアントの申告属性を権限判定の代わりに使うと、送信者の出所を保証できない。
- **本番レベルの防御設計原則** 通常の送信者はサーバーで認証済み主体から決定する。代理送信は、別途認可したサービス主体・対象テナント・許可した送信者・宛先範囲に限定する。実行主体と表示上の代理対象の両方を監査記録に残す。
- **再発防止の検証テスト方法** 通常利用者と認可済みの連携主体を合成データで用意する。本人名義の通常送信、許可された代理送信、権限外の代理指定と宛先を認可ポリシーのテストで検証する。拒否時の保存・通知イベントは0件、許可時の表示送信者と監査上の実行主体は期待値と一致させる。

### PE-0018 Stripeの決済セッション発行に請求権限の確認が抜ける

- **領域タグ / 深刻度 / 公開前必須度** `Billing` / `Authorization` / `Webhook`。主カテゴリ 1。**High / P0**
- **出典** `CVE-2026-25741`。Zulip Cloudの決済システムで修正済み。修正SHAは公式アドバイザリに掲載され、ローカルの12.0タグにも含まれる。 [GHSA-vhhx-84f7-rc8j](https://github.com/zulip/zulip/security/advisories/GHSA-vhhx-84f7-rc8j)
- **確認した修正コミットとファイル**
  - `bf28c82dc9b1f630fa8e9106358771b20a0040f7`（`12.0`） 支払方法の変更に請求権限を要求。`corporate/views/session.py`、`corporate/tests/test_stripe.py`
- **攻撃シナリオ・何が起きたか** 請求権限を持たない一般メンバーを起点とするカード更新セッションが受理され、決済連携を通じて組織の既定の支払方法が変更され得た。
- **なぜ素朴な実装（Vibe Coding）だと踏み抜くか** システム内の権限チェックを決済画面や決済事業者の通知検証だけに置くと、セッションを発行した主体の権限が見落とされる。署名が有効だと分かるのは通知の出所であり、業務操作の承認にはアプリ側の記録との照合が必要になる。
- **本番レベルの防御設計原則** 外部決済セッションを作る前にテナントと請求権限を検証し、実行者・操作・顧客IDをサーバー側の操作記録に紐づける。Webhookは署名と操作記録の両方を照合し、同じ通知を受け直しても更新を一度に限定する。
- **再発防止の検証テスト方法** ローカルの決済スタブで、権限のある担当者はセッションを発行でき、一般メンバーと別テナントの担当者は拒否されることを確認する。処理記録と一致する通知は支払方法を一度更新し、別テナントや不一致の通知は更新0件、再配信は追加更新0件を検証する。

### PE-0019 トピックのツールチップにユーザー入力がHTMLとして届く

- **領域タグ / 深刻度 / 公開前必須度** `XSS` / `Frontend` / `Output Encoding`。主カテゴリ 6。**High / P0**
- **出典** `CVE-2023-33186`。当時の開発ブランチと7.0-beta1・beta2に影響。7.0-beta3と開発ブランチで修正。 [GHSA-4r83-8f94-hrph](https://github.com/zulip/zulip/security/advisories/GHSA-4r83-8f94-hrph)
- **確認した修正コミットとファイル**
  - `3ca131743b00f42bad8edbac4ef92656d954c629`（`7.0-beta3`） トピックのツールチップのXSS修正。`web/src/tippyjs.js`、`web/templates/narrow_tooltip.hbs`、`web/templates/tooltip_templates.hbs`
- **攻撃シナリオ・何が起きたか** 影響のあるクライアントでトピックのツールチップを表示したとき、投稿者が設定したトピック名を通じて閲覧者のブラウザーでスクリプトが実行され得た。
- **なぜ素朴な実装（Vibe Coding）だと踏み抜くか** 本文や一覧で表示される同じ名称でも、ツールチップの描画ライブラリは別の出力境界になる。装飾用のHTMLと自由入力の文言をどちらも文字列として受け渡すと、表示先ごとのエスケープが抜けやすい。
- **本番レベルの防御設計原則** ユーザー入力はテキストノードとしてDOMに入れる。装飾が必要な場合は構造を固定テンプレートで作り、文字列を出力コンテキストに適した方法でエスケープする。ツールチップなどの副次画面にも同じ規則を適用する。
- **再発防止の検証テスト方法** 通常の文字、引用符、山括弧などを含む無害な合成タイトルでブラウザーのコンポーネントテストを行う。表示したツールチップのテキストが元のタイトルと一致し、タイトル由来のDOM要素・属性が生成されないことを検証する。

### PE-0020 Markdownの描画入口だけ本文上限を適用しない

- **領域タグ / 深刻度 / 公開前必須度** `Availability` / `Resource Limits` / `Markdown`。主カテゴリ 7。**Medium / P1**
- **出典** `CVE-2026-97701`。認証済みユーザー向けの描画機能が対象。Zulip Server 12.2で修正。 [GHSA-m257-w4r5-5rmf](https://github.com/zulip/zulip/security/advisories/GHSA-m257-w4r5-5rmf)
- **確認した修正コミットとファイル**
  - `4d94dd2ee6337a4b3351694dd314a45d3fe11031`（`12.2`） 描画リクエストに本文長の上限を適用。`zerver/views/message_send.py`
- **攻撃シナリオ・何が起きたか** 認証済みユーザーが、投稿・編集時の本文上限を超える内容を描画処理に渡せた。解析でCPU負荷が増え、他の利用者への応答性能や可用性が落ちる可能性があった。
- **なぜ素朴な実装（Vibe Coding）だと踏み抜くか** 送信と編集に共通のバリデーションがあっても、副作用が少ないと見なされるプレビューや描画には同じ上限が入りにくい。HTTPの全体サイズ上限だけでは、描画処理に割ける資源の上限を表現できない。
- **本番レベルの防御設計原則** 本文に対する長さ制限を共通化し、送信・編集・描画のすべてで負荷の高いパーサーを呼ぶ前に適用する。HTTPボディの上限、描画時間・同時実行数の制限、主体ごとの要求量の制御はそれぞれの境界に置く。
- **再発防止の検証テスト方法** パーサーを呼び出し回数が分かるスタブに置き換え、短い合成入力と小さなテスト用上限で境界値を比較する。上限以下は処理され、上限超過は制御された入力エラーとなり、描画処理の呼び出しが0回であることを各入口で検証する。

## 5. 最も重要な学び

1. **実際にデータを返したり変更したりする地点で認可を検証する。** 主要画面に加え、通知・履歴・エクスポート・外部決済なども同じテナントと対象リソースのポリシーに従わせる。
2. **権限変更を失効処理まで含めた状態遷移として設計する。** 脱退、Botの移管、公開設定の変更では、旧資格情報と過去の派生データが使われる場合をテストする。
3. **外部コンポーネントに渡す権限とデータを絞る。** アップロードサービスの未使用操作を閉じ、URLの許可判定を実際の接続先に適用し、取得と解析を制限された処理に閉じ込める。
