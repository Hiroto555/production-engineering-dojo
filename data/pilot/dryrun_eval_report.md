# パイロット評価レポート

パイロットは **300件**、既知陽性は **30件**です。外部有料APIの呼び出しは0件です。再現可能な疑似スコアを使って集計手順を検証しました。

データセットのSHA-256は cf57c72dc07c0ce03fcb3b3710a50b03c8b25f8c9d1ba5c4329586478b407c50 です。

## 既知陽性に対するRecall

各モデルのスコアが閾値以上だった既知陽性の割合を集計しました。Precisionの評価には、他の層の人手ラベルが必要です。

| 閾値 | Stage 2 mock_jev | Stage 3 mock_luna |
| ---: | ---: | ---: |
| 0.5 | 16/30 (53.3%) | 18/30 (60.0%) |
| 0.6 | 14/30 (46.7%) | 15/30 (50.0%) |
| 0.7 | 9/30 (30.0%) | 14/30 (46.7%) |
| 0.8 | 8/30 (26.7%) | 12/30 (40.0%) |

## スコア差の上位20件

| 順位 | パイロットID | リポジトリ / 種別 / ID | 層 | タイトル | mock_jev | mock_luna | 絶対差 |
| ---: | --- | --- | --- | --- | ---: | ---: | ---: |
| 1 | PILOT-0243 | zulip / pr / 40108 | boundary_normal | search-operators: Revise descriptions of DM operators in web app search filters overlay. | 0.9717 | 0.0295 | 0.9422 |
| 2 | PILOT-0256 | zulip / commit / 508e160a69f2566fbfb8e3ce26f2c6af28d344a6 | random_audit | input_pill: Make deactivated user icon a round circle. | 0.0106 | 0.9474 | 0.9368 |
| 3 | PILOT-0191 | papermark / commit / 3d8c44d3d2df69dd1874e7045a4494fa58e1b236 | boundary_normal | feat: add document signing | 0.0160 | 0.9521 | 0.9361 |
| 4 | PILOT-0120 | zulip / commit / d61322162c004e5f75c13118e013e6551e453020 | fast_track_top | stream_data: Fully reset stream state in clear_subscriptions. | 0.0458 | 0.9722 | 0.9264 |
| 5 | PILOT-0140 | zulip / commit / dd683adfc332abd7f26bc70c8e21f5bb2260f45c | fast_track_top | test_stripe: Normalize webhooks_delivered_at race. | 0.1102 | 0.9711 | 0.8610 |
| 6 | PILOT-0123 | zulip / commit / 403e7cb2ce44d3202c7bc1b433c88a2fcd64133a | fast_track_top | webhooks/gogs-gitea: Fix PR comments being reported as issue comments. | 0.8852 | 0.0314 | 0.8538 |
| 7 | PILOT-0011 | zulip / pr / 40398 | gold_known | registration: Handle realm creation subdomain races. | 0.9440 | 0.0917 | 0.8523 |
| 8 | PILOT-0222 | zulip / pr / 40399 | boundary_normal | settings: Present language notification in template. | 0.9228 | 0.0933 | 0.8295 |
| 9 | PILOT-0215 | zulip / pr / 39975 | boundary_normal | Developer docs update | 0.0656 | 0.8872 | 0.8217 |
| 10 | PILOT-0235 | zulip / pr / 40827 | boundary_normal | message_reminder: Fix stale reminders in redrawn message groups. | 0.9039 | 0.1035 | 0.8003 |
| 11 | PILOT-0175 | healthchecks / commit / f9caa5ecefe900544207a61d61b6521e4d60bc09 | boundary_normal | Styling | 0.9470 | 0.1612 | 0.7858 |
| 12 | PILOT-0275 | papermark / commit / c0fbb4b6e72fb7243f4e60eccd6b8f084d8ed896 | random_audit | Merge branch &#x27;main&#x27; into cursor/root-domain-redirects-96b8 | 0.1854 | 0.9638 | 0.7785 |
| 13 | PILOT-0218 | zulip / pr / 39735 | boundary_normal | compose: Allow arrow navigation from restored drafts. | 0.0169 | 0.7890 | 0.7721 |
| 14 | PILOT-0103 | papermark / commit / f58273a44d9a9f1c57362f22a4056b87aad35744 | fast_track_top | fix: repair Notion internal links handling | 0.8002 | 0.0374 | 0.7628 |
| 15 | PILOT-0014 | zulip / advisory / GHSA-2fx7-3vcm-hg62 | gold_known | Predictable Slack export upload URL allows taking over organizations being created with a Slack import | 0.1663 | 0.9212 | 0.7549 |
| 16 | PILOT-0286 | papermark / pr / 1641 | random_audit | Fix: Dashboard: broken table on small screens | 0.0249 | 0.7728 | 0.7479 |
| 17 | PILOT-0217 | zulip / pr / 39662 | boundary_normal | Empty topic only channel topic links | 0.8307 | 0.0845 | 0.7462 |
| 18 | PILOT-0264 | healthchecks / commit / c74f2b166aec43d9b0ce879fc32cb68f45de9c50 | random_audit | Update package versions | 0.8490 | 0.1072 | 0.7418 |
| 19 | PILOT-0247 | zulip / pr / 40334 | boundary_normal | buddy_list: Italicize unsubscribed participants in &quot;This conversation&quot;. | 0.0916 | 0.8324 | 0.7408 |
| 20 | PILOT-0007 | healthchecks / commit / 4f6f1d9f66bbcfcfee59f249e48aa63b6b1888d5 | gold_known | Fix sendalerts crash loop when encountering a bad cron schedule | 0.2420 | 0.9795 | 0.7375 |

## 費用試算

SQLiteに収録された全 **15,599件**（healthchecks 4,035件、papermark 6,209件、zulip 5,355件）に、各モデルを1回ずつ適用する前提です。各モデルのパイロット平均費用に収録件数を掛けました。

| モデル | パイロット合計 USD | 1件あたり USD | 全件へ拡張した場合 USD |
| --- | ---: | ---: | ---: |
| mock_jev | 0.007560420 | 0.000025201 | 0.393117 |
| mock_luna | 0.030463300 | 0.000101544 | 1.583990 |
| 合計 | 0.038023720 | 0.000126746 | 1.977107 |

入力トークンは文字数を4で割って切り上げ、100万トークンあたり Jev 0.042 USD、Decisions API 0.10 USD で試算しました。
層別サンプルの平均を用いた概算です。
