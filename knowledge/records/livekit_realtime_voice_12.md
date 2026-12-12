# LiveKitで学ぶリアルタイムAI音声の本番設計

**Wave 4 · Task 21　｜　2026年12月12日　｜　Agents 6件 ＋ Server 6件**

「予約を変更して」と頼んだ直後に利用者が言い直し、同時に回線も切れた。復帰時、前の音声は止めたい。すでに確定した予約結果は残したい。失効した権限は戻したくない。プロバイダに送信済みの音声には原価が発生し得る。この四つは同じ切断通知からは判定できない。

本稿では、**その応答をまだ流してよいか、外部処理はどこまで確定したか、接続の所有者は誰か、いくら消費したか**を別々に追う。対象はPingo AI型の会話サービスを想定した設計演習。特定製品の内部構成や実障害を示すものではない。

| 相談したいこと | 読む箇所 | 最初に確認する値 |
|---|---|---|
| 割り込み後に黙る、二度答える | [PE-0167](#pe-0167)・[PE-0172](#pe-0172) | 発話の終了、タスクの終了、ツール結果の反映 |
| 接続中なのに声が出ない | [PE-0168](#pe-0168)・[PE-0169](#pe-0169) | 最初の有効出力、音声フレーム、引継ぎ段階 |
| 終話後も費用や負荷が増える | [PE-0170](#pe-0170)・[PE-0171](#pe-0171) | 送信量、予約枠、終了済みジョブの再起動 |
| 退出済みの人が戻る、購読が残る | [PE-0173](#pe-0173)・[PE-0174](#pe-0174) | 失効の記録、現在の配信先と処理中の購読 |
| 復帰後に名簿が古い、同時復帰で詰まる | [PE-0175](#pe-0175)・[PE-0176](#pe-0176) | 受信済みの位置、滞留、再照合、孤立した待機処理 |
| 代替ノードで二重起動する、状態が消える | [PE-0177](#pe-0177)・[PE-0178](#pe-0178) | 所有世代、終了タイマー、保存結果の確定 |

### 証拠の読み方

- **上流**は各PRのマージコミット時点。説明と実装が異なるときは最終差分を優先した。技術的に起こり得る影響と、上流が報告した挙動を分けた。個別の変更を一つのリリースで同時検証したものではない。
- **設計判断・重要度・P0/P1・受入条件**は本稿の評価と自製品への提案。P0は該当経路の公開を止める条件、P1は限定公開中に計測し対象の拡大前に満たす条件。重大は権限・業務副作用・費用・広域停止に関わるもの、高は主に通話や個別機能の品質を損なうもの。提案の閾値は初期試験値で、上流既定値や実測SLOとは区別する。
- **実コード**は各固定SHAの該当行を抜粋し、行頭の共通インデントのみ調整した。周辺実装・補助PRは主事例に含めて数えない。上流テストはリンク先で定義と検証内容を確認した。今回の限定実行の範囲は各節と末尾の照合記録に示す。
- 公式Advisoryは入力でAgents 1件、Server 0件。前者の修正は [PE-0169](#pe-0169) に併記した別PR。主12件への直接のGHSA対応は入力で確認できない。空の一覧から安全性や脆弱性の不存在は判断できない。

### 会話を追跡する最小単位（自製品案）

| 対象 | 追跡キーの例 | 境界を越えたときの扱い |
|---|---|---|
| 会話と通信 | `session_id`、`connection_epoch`、`participant_sid` | 論理会話を保ち、古い接続からの更新を拒否する |
| 音声 | `turn_id`、`generation_id`、`frame_seq` | 割り込み確定時に旧世代の再生許可を取り消す |
| 外部操作 | `operation_id`、`call_id`、`result_version` | 事業上の同一操作を再照会し、配信と実行を別々に再試行する |
| 原価 | `provider_request_id`、`attempt_id`、`usage_event_id` | 実試行は保存し、同一メーターの重複通知を排除する |

これらのIDはアクセス制御したイベント記録で照合する。集計メトリクスには段階・結果・プロバイダなど種類数を制御できるラベルを使う。生音声、逐語録、認証情報は通常ログに入れない。

<a id="pe-0167"></a>

## PE-0167　割り込みが確定するまで、最新の文字起こしを取り置く

**領域タグ**　Realtime Voice / WS / STT → LLM → TTS / Barge-in / Race　　**重要度**　高　　**公開前必須度**　P1

**出典**　`livekit/agents` · [PR #8892](https://github.com/livekit/agents/pull/8892) · [`47433c785b01fb9af74c77eb965307e0541871ef`](https://github.com/livekit/agents/commit/47433c785b01fb9af74c77eb965307e0541871ef) · [親との差分](https://github.com/livekit/agents/compare/7e70d2fd984b6aaab7d2bcb4a67d405cd7716e3c...47433c785b01fb9af74c77eb965307e0541871ef)

**変更ファイル**

- [`livekit-agents/livekit/agents/voice/agent_activity.py` L2931–2986](https://github.com/livekit/agents/blob/47433c785b01fb9af74c77eb965307e0541871ef/livekit-agents/livekit/agents/voice/agent_activity.py#L2931-L2986)
- [`tests/test_agent_interruptions.py` L815–839](https://github.com/livekit/agents/blob/47433c785b01fb9af74c77eb965307e0541871ef/tests/test_agent_interruptions.py#L815-L839)

### 上流で確認できた事実

**何が問題だったか**　エージェントが話している途中でユーザーが話し始める。`resume_false_interruption` が有効だと、誤検出なら再開できるよう先に再生を一時停止する。この間にSTTの確定テキストが届くと、旧処理は「現在の発話があり、まだ割り込まれていない」として先行生成を見送った。その後に本当の割り込みと判明してもターン確定までLLM開始を待つ。報告された症状は応答の遅れ。二重再生の発生件数は未確認。

**変更前 → 変更後**　旧条件を単に外すと、割り込まれた側が会話履歴を更新する前に、次のLLM入力を組み立ててしまう。修正は未完了の `SpeechHandle` に完了コールバックを登録し、その時点で再評価する。最新の試行だけが再開できる。

```python
handle.remove_done_callback(_retry_after_interrupted_speech)
if self._refused_preemptive_info is not info:
    return
self._refused_preemptive_info = None
recognition = self._audio_recognition
```

1. 新しい試行、[先行生成の取消](https://github.com/livekit/agents/blob/47433c785b01fb9af74c77eb965307e0541871ef/livekit-agents/livekit/agents/voice/agent_activity.py#L2013-L2017)、[明示的なターン確定](https://github.com/livekit/agents/blob/47433c785b01fb9af74c77eb965307e0541871ef/livekit-agents/livekit/agents/voice/agent_activity.py#L2138-L2140)、[ターン終了](https://github.com/livekit/agents/blob/47433c785b01fb9af74c77eb965307e0541871ef/livekit-agents/livekit/agents/voice/agent_activity.py#L3059-L3063)で保留を無効化する。古いコールバックは自身を外し、新しい候補を消さずに戻る。
2. `interrupted` に加え、関連タスクが**すべて**完了したことを要求する。強制タイムアウトでハンドルだけが終了する経路がある。既存の先行生成が文字列・履歴・ツール・選択条件とも再利用可能なら重ねて生成しない。
3. 現在の文字起こしと同等のときだけ、フック側で保存した `contextvars` の文脈から再実行する。発話作成時の文脈で非表示になるツールを、次の発話に誤って引き継ぐのを避ける。

**上流テスト（実在・未実行）**　[`test_barge_in_reply_starts_preemptively`](https://github.com/livekit/agents/blob/47433c785b01fb9af74c77eb965307e0541871ef/tests/test_agent_interruptions.py#L816-L822) は一時停止可否の両方で発話開始をテスト内時刻6.8秒±0.1秒、対象リクエストを1件とする。[`test_barge_in_reply_includes_the_interrupted_tool_results`](https://github.com/livekit/agents/blob/47433c785b01fb9af74c77eb965307e0541871ef/tests/test_agent_interruptions.py#L825-L839) は呼出しと結果が同じ履歴に入ること、[`test_refused_preemptive_reply_follows_the_user_turn`](https://github.com/livekit/agents/blob/47433c785b01fb9af74c77eb965307e0541871ef/tests/test_agent_interruptions.py#L965-L980) は消去・語の追加後に再試行しないことを見る。6.8秒はシナリオの絶対位置で、実回線の応答時間ではない。

**今回の限定検証**　完了コールバックを抽出し、最新か・割り込みか・残作業が終わったか・同文か・既存生成を使えるかの32通りを実行した。再実行は前4条件が真で再利用不可の1通りのみ。文字列同等判定は完全一致に置き換えた。

### 設計判断とトレードオフ

一時停止には「続きから再生できる」価値がある。停止を即時確定すれば相づちで返答が途切れ、先行生成を急げば古い文脈を読む。**聞こえる音を止める時刻、前ターンの履歴を固定する時刻、次の音を出す時刻**を別に計測する。端末で既に再生された音の巻き戻しは未確認。

### 自製品向け受入条件（提案）

- 疑似STTで「明日」→「明日の午後」を連続確定させ、TTSを一時停止したまま旧ツールを完了させる。割り込み確定後は最新の発話だけを採用し、履歴には前の結果が1件。誤検出なら元の再生位置から戻し、新たな応答は0件。
- 音声出力キューに世代を刻み、無効化後に旧世代から新たに受理するフレームを0件にする。端末の再生終了は別途ループバックで測る。先行生成の採用率と破棄したトークン数を同時に比較する。P1の対象は先行生成の最適化で、旧音声の混入防止は公開前に必須。

**普遍原則**　停止要求は完了通知を兼ねない。次の応答を作る直前に、発話の所有者と履歴の確定を照合する。

<a id="pe-0168"></a>

## PE-0168　接続は生きているのに無音になるLLMを切り替える

**領域タグ**　Realtime Voice / WS / LLM / Streaming / Fallback / Timeout　　**重要度**　高　　**公開前必須度**　P0

**出典**　`livekit/agents` · [PR #8691](https://github.com/livekit/agents/pull/8691) · [`d4fb363a7e475b45eb3bee99c39a9227abb69610`](https://github.com/livekit/agents/commit/d4fb363a7e475b45eb3bee99c39a9227abb69610) · [親との差分](https://github.com/livekit/agents/compare/a3a3e6b7a851d36e40b2541c85cdbc8231fbf4f9...d4fb363a7e475b45eb3bee99c39a9227abb69610)

**変更ファイル（主要）**

- [`livekit-agents/livekit/agents/llm/fallback_adapter.py` L259–279](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/livekit-agents/livekit/agents/llm/fallback_adapter.py#L259-L279)
- [`tests/test_llm_fallback.py` L639–650](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/tests/test_llm_fallback.py#L639-L650)

### 上流で確認できた事実

**何が問題だったか**　プロバイダがSSEのコメントなどを送るだけで、読み取りのタイムアウトが更新され続ける場合がある。通信は継続してもTTSへ渡せる文は来ない。PRでは `attempt_timeout` がプラグインにより読み取り期限または全体期限として扱われる点を、別オプションを設ける理由に挙げた。

**変更前 → 変更後**　単純な `async for` を、期限付きの次要素取得に変更。[コンストラクタ](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/livekit-agents/livekit/agents/llm/fallback_adapter.py#L53-L61) で `first_token_timeout=None` が既定のため、更新だけでは有効にならない。`llm.chat` のコンテキストに入った後、[ループの単調時計で試行ごとに一度だけ期限を計算](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/livekit-agents/livekit/agents/llm/fallback_adapter.py#L243-L265)する。

```python
async with timeout_at(deadline):
    chunk = await stream.__anext__()
if chunk.has_response():
    deadline = None
```

- [ChatChunk.has_response の定義](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/livekit-agents/livekit/agents/llm/llm.py#L89-L96) はテキストまたはツール呼出しを見る。使用量だけのチャンクも下流に渡り得るが、期限は解除されない。最初のツール呼出しで解除され得るため、ここで測る時間と利用者が初音を聞くまでの時間は異なる。
- [復旧プローブ](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/livekit-agents/livekit/agents/llm/fallback_adapter.py#L329-L352) も同じ生成処理を使い、正常終了後に利用可能とする。[出力の追跡](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/livekit-agents/livekit/agents/llm/fallback_adapter.py#L368-L378) と [失敗後の分岐](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/livekit-agents/livekit/agents/llm/fallback_adapter.py#L407-L435) では、テキストかツールが既に出た後の失敗で `retry_on_chunk_sent=False` なら例外を再送出する。全候補の失敗もエラーになる。
- この追加期限が守るのは最初の有効チャンクまで。接続確立前、応答途中の停止、ツール完了、最初のPCM到達を一括で縛る保証は未確認。

**上流テスト（実在・未実行）**　[`test_first_token_timeout`](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/tests/test_llm_fallback.py#L640-L650) は[毎秒の使用量通知](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/tests/test_llm_fallback.py#L344-L354)を5回送るダミーと2秒の設定で、無出力なら予備、先に答えた場合は主系の文字列を期待する。生のSSEや実インターネットは使わない。

**今回の限定検証**　`_try_generate` と `has_response` を抽出した。最初にメタデータ／文／ツールを渡し、以降は12ms間隔でメタデータを6回送った。40msの設定で通常・復旧の計6条件を確認し、メタデータだけの2条件でタイムアウト。他4条件は末尾まで通過した。次候補の実呼出しは含まない。

### 設計判断とトレードオフ

毎回早く切り替えると、長い入力や推論中の正常な応答まで破棄し、予備への入力原価が増える。接続待ち、最初の有効出力、出力間の停滞、ターン全体に別々の期限を持たせ、長い入力と通常会話の分布を分けて調整する。

### 自製品向け受入条件（提案）

- 試験値をターン全体6秒、各候補の初出力2秒、主系＋予備の最大2試行、内部リトライ0回とする。主系を無出力のまま保ち、予備を1回だけ開始させる。各試行は残り時間に切り詰め、全失敗時は6秒以内に端末の定型案内へ移る。キャンセル済みのターンに予備を起動しない。
- 試験を「1文字後に停止」「ツール発行後に切断」「両系停止」でも行う。既に聞かせた部分の自動再読と同一操作の再実行は0件。復旧確認の同時数と原価を別枠で計測し、復旧直後に全セッションを一斉に戻さない。

**普遍原則**　生存確認とユーザーに届く進捗を分ける。再試行の可否は、外に出た音声と副作用で決める。

<a id="pe-0169"></a>

## PE-0169　音声ゲートウェイの交代で、単語・文末・応答を失わない

**領域タグ**　Realtime Voice / WS / STT / TTS / Realtime / Handoff / Recovery　　**重要度**　高　　**公開前必須度**　P0

**出典**　`livekit/agents` · [PR #8506](https://github.com/livekit/agents/pull/8506) · [`d5e9e5cb19faba9bafa05717bfc5b89395656b47`](https://github.com/livekit/agents/commit/d5e9e5cb19faba9bafa05717bfc5b89395656b47) · [親との差分](https://github.com/livekit/agents/compare/b07db78a4c9d11a59de45467bbe7305f2ca726e4...d5e9e5cb19faba9bafa05717bfc5b89395656b47)

**変更ファイル（主要）**

- [`livekit-agents/livekit/agents/inference/stt.py` L1131–1188](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/inference/stt.py#L1131-L1188)
- [`livekit-agents/livekit/agents/inference/tts.py` L702–742](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/inference/tts.py#L702-L742)
- [`livekit-agents/livekit/agents/inference/realtime/openai.py` L266–304](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/inference/realtime/openai.py#L266-L304)
- [`livekit-agents/livekit/agents/llm/_realtime/openai.py` L1310–1344](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/llm/_realtime/openai.py#L1310-L1344)

### 上流で確認できた事実

**何が問題だったか**　Inferenceゲートウェイが計画停止の猶予を使い切ると、その時点で開いている接続が閉じられる。STTは発話末尾が未確定、TTSは一文の途中、Realtimeはユーザーの発話や返答が進行中かもしれない。PRは対応を通知したセッションに引継ぎを依頼できるようにした。ここでのDrainはゲートウェイの交代であり、ジョブを受け付けるワーカーの停止は [PE-0171](#pe-0171) で扱う。

**変更前 → 変更後**　一律に接続終了を待つ経路へ、処理別の安全な切替点を加えた。

| 処理 | どこで切り替えるか | 失敗・競合の処理 |
|---|---|---|
| STT | [方式2](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/inference/stt.py#L1611)。[依頼を音声と同じ入力キューへ入れ](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/inference/stt.py#L1464-L1477)、先行フレームを出して設定更新の応答を待つ。旧接続を一時停止し、確定済みの設定で候補を開く | [10秒の期限](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/inference/stt.py#L50-L51)は依頼を受けた時から。[各段階で残時間と両reader、abortを監視](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/inference/stt.py#L1096-L1126)。候補を閉じて旧側にabortし、旧側も復帰不能なら接続エラー |
| TTS | [方式1](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/inference/tts.py#L322)。プール内の接続ごとにreaderを設け、空きなら即座に退役、使用中なら[ターンの後処理で退役](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/inference/tts.py#L990-L993) | 退役済みフラグで重複を抑え、プールから外して完了通知・close・次の事前接続へ。空き中の異常終了もプールから外す |
| Realtime | [サーバーがターン検出する場合に方式1を通知](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/inference/realtime/openai.py#L313-L315)。生成中、応答作成待ち、発話中、入力文字起こし待ちを確認。[発話停止後の猶予は1.5秒](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/inference/realtime/openai.py#L61-L62) | 完了通知の送信中にも入力は来る。送信後に静かな状態を再確認し、条件を失ったら接続の入替えを再予定 |

STTで所有権が変わる箇所を抜粋する。候補の準備完了を確認してから旧側の送出完了を待つ。`send` の宛先は旧接続である。

```python
await step(wait_event(candidate, "session.handoff.ready"))
await step(send("session.handoff.prepared"))
await step(wait_event(old, "session.handoff.drained"))
await step(send("session.handoff.complete"))
await step(wait_event(old, "session.handoff.accepted"))
await step(send("session.handoff.switched"))
self._connection = candidate
self._ws = candidate.ws
```

**計画停止と異常切断の境界。** [PR #9076](https://github.com/livekit/agents/pull/9076)（[`8fe0d445b`](https://github.com/livekit/agents/commit/8fe0d445b0341af519f0f62bcd680f38c0845202)） の[後続修正](https://github.com/livekit/agents/blob/8fe0d445b0341af519f0f62bcd680f38c0845202/livekit-agents/livekit/agents/inference/stt.py#L1737-L1751)では、STT終了時に無通信タイマーと現用readerの失敗が同時に届いた場合、キャンセルを除く現用側の失敗を先に回収する。[`test_drain_failure_wins_over_simultaneous_inactivity`](https://github.com/livekit/agents/blob/8fe0d445b0341af519f0f62bcd680f38c0845202/tests/test_inference_stt.py#L1109-L1142) は最終結果を一度出した後の1011切断で、接続1本、エラー通知1回を期待する。一方、外部TTSの [PR #8465](https://github.com/livekit/agents/pull/8465)（[`2e3ce9e54`](https://github.com/livekit/agents/commit/2e3ce9e543cf9ec5b61e591cbae86b3f1bf11bc7)） は[タイムアウト・失敗・非空テキストに対する無音](https://github.com/livekit/agents/blob/2e3ce9e543cf9ec5b61e591cbae86b3f1bf11bc7/livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py#L645-L672)で、そのソケットを[次の貸出対象から外す](https://github.com/livekit/agents/blob/2e3ce9e543cf9ec5b61e591cbae86b3f1bf11bc7/livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py#L379-L392)。他の利用者が残る間は即時closeを避ける。[`test_retry_runs_on_a_fresh_connection`](https://github.com/livekit/agents/blob/2e3ce9e543cf9ec5b61e591cbae86b3f1bf11bc7/tests/test_plugin_elevenlabs_tts.py#L622-L631) と [`test_interrupted_stream_keeps_the_socket`](https://github.com/livekit/agents/blob/2e3ce9e543cf9ec5b61e591cbae86b3f1bf11bc7/tests/test_plugin_elevenlabs_tts.py#L708-L716) で障害時の新規接続と、通常の割り込み時の再利用を分けている。いずれも主PRとは別の変更。

**障害ログの補足証拠。** [GHSA-q77r-q2p5-68vf](https://github.com/livekit/agents/security/advisories/GHSA-q77r-q2p5-68vf)（Moderate、CWE-532）は、`livekit-agents` 1.6.9以前でプラグイン利用中に失敗したWSハンドシェイクがログに記録された場合のAPIキー露出を扱う。公式の対処は1.6.10以降へ更新し、記録された鍵をローテーションしてログ転送先や閲覧権限を点検すること。修正は [PR #6740](https://github.com/livekit/agents/pull/6740)（[`6630de034`](https://github.com/livekit/agents/commit/6630de03404c2941cfafc8a27d6b69c02491fbfb)）。[事前接続の失敗は例外型だけを記録](https://github.com/livekit/agents/blob/6630de03404c2941cfafc8a27d6b69c02491fbfb/livekit-agents/livekit/agents/utils/connection_pool.py#L179-L192)し、[Cartesia TTSでは例外チェーンを切る](https://github.com/livekit/agents/blob/6630de03404c2941cfafc8a27d6b69c02491fbfb/livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py#L228-L239)。[`test_prewarm_failure_does_not_leak_api_key_in_logs`](https://github.com/livekit/agents/blob/6630de03404c2941cfafc8a27d6b69c02491fbfb/tests/test_connection_pool.py#L101-L122)、[`test_connect_ws_redacts_api_key_from_handshake_error`](https://github.com/livekit/agents/blob/6630de03404c2941cfafc8a27d6b69c02491fbfb/tests/test_plugin_cartesia_tts.py#L35-L53) がある。このAdvisoryと引継ぎ機能の因果関係は確認されていない。

**上流テスト（実在・未実行）**　[`test_handoff_failure_at_each_stage`](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/tests/test_inference_stt.py#L1586-L1642) は段階を止めてabort、旧接続断、候補エラーを注入する。[キュー滞留中からの期限](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/tests/test_inference_stt.py#L1724)、[`test_busy_connection_finishes_its_turn_before_leaving`](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/tests/test_inference_tts.py#L491)、[`test_idle_connection_closed_by_the_gateway_is_not_reused`](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/tests/test_inference_tts.py#L517)、[`test_handoff_preserves_input_arriving_during_acknowledgement`](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/tests/test_realtime/test_openai_inference_realtime_model.py#L1043) もある。各テストの実体は [STT](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/tests/test_inference_stt.py)、[TTS](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/tests/test_inference_tts.py)、[Realtime](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/tests/test_realtime/test_openai_inference_realtime_model.py) に分かれる。

**今回の限定検証**　Realtimeの `_handoff_quiet` を5条件の全32通りで実行。さらに `_before_recycle` で擬似送信中に発話が始まる場合と始まらない場合を比較し、前者だけが切替を見送って再予定した。STT・TTS本体と実ゲートウェイ間の試験は未確認。

### 設計判断とトレードオフ

新旧を一時的に併存させると、語尾を守れる一方で接続数、保留音声、重複原価が増える。回線が突然消える場合には合意手順を完了できない。どのフレームを相手が受理したか不明なら、重複し得る範囲を識別し、確定済みの応答を自動で読み直さない。

### 自製品向け受入条件（提案）

- 音声フレームに連番を付け、設定更新と終端通知を切替前後に置く。正常な引継ぎで確定語尾の欠落・同一文の再生・旧設定の復活を各0件にする。候補エラー時は旧側復帰か明示的な再接続に一度だけ進み、候補WS・reader・タイマーを残さない。
- 保留PCMの上限を秒数とバイト数で決める。上限を超えたら入力を黙って捨てず、再発話を案内する。両系停止時は接続試行を止める。ダミー鍵を含む握手失敗を繰り返し、通常ログ、例外表現、トレース、転送先でダミー鍵の検出0件を要求する。

**普遍原則**　入力、合成、対話モデルで切り替えられる瞬間は異なる。旧側の確定、新側の準備、失敗時の回収を一つの手順にする。

<a id="pe-0170"></a>

## PE-0170　接続秒・送信した音声秒・トークンを分けて原価を止める

**領域タグ**　Realtime Voice / WS / STT / Usage / FinOps / Idle　　**重要度**　重大　　**公開前必須度**　P0

**出典**　`livekit/agents` · [PR #8974](https://github.com/livekit/agents/pull/8974) · [`07df304553dece8f2b36c0fc9860a3bcd7ad3dc7`](https://github.com/livekit/agents/commit/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7) · [親との差分](https://github.com/livekit/agents/compare/503332fe0ac1b573a1bfa5989567afe35f72de01...07df304553dece8f2b36c0fc9860a3bcd7ad3dc7)

**変更ファイル**

- [`livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py` L660–665](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py#L660-L665)
- [`tests/test_plugin_deepgram_stt.py` L644–663](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/tests/test_plugin_deepgram_stt.py#L644-L663)

### 上流で確認できた事実

**何が問題だったか**　Deepgram NovaのストリーミングSTTは、フレーム送信前に長さを加算していた。さらに終了時にWSの経過時間から既報告分を引き、正の残余を音声量に足していた。入力の空白や遅いcloseが音声秒に化ける。逆に、終話時に通常の `end_input` を通らないと定期集計前の端数が残る。これはSDK側の使用量報告の不整合で、実際の二重請求は未確認。

**変更前 → 変更後**　接続開始時刻と報告済み秒数の差分補正を削除し、送信が戻った後で加算する。

```python
for frame in frames:
    await ws.send_bytes(frame.data.tobytes())
    self._audio_duration_collector.push(frame.duration)
```

[終了処理](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py#L723-L728)は `finally` で集計器をflushしてからソケットを閉じる。[認識使用量イベント](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py#L810-L813)を通じて報告する。PR作者は別々の通話で、修正前の音声63.45秒と報告81.99秒、修正後の音声82秒と報告82秒を記載した。前者の差は18.54秒。同一音声を流した対照実験や請求書との突合は未確認。

**周辺実装。** 同じSHAの [ModelUsageCollector.collect](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/livekit-agents/livekit/agents/metrics/usage.py#L204-L258) はプロバイダ・モデルごとに、LLMの入出力／キャッシュ、Realtimeの音声・テキスト・セッション時間、TTSの文字数・音声秒・トークン、STTの音声秒・トークンを積み上げる。[推論トークンは出力合計の内数](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/livekit-agents/livekit/agents/metrics/usage.py#L55-L65)。別の [PR #7532](https://github.com/livekit/agents/pull/7532)（[`8d2832621`](https://github.com/livekit/agents/commit/8d28326212fd2feb141cb68764dbcc438f25d6c1)） は[推論操作名があるスパンだけに使用量属性を設定](https://github.com/livekit/agents/blob/8d28326212fd2feb141cb68764dbcc438f25d6c1/livekit-agents/livekit/agents/llm/llm.py#L435-L437)し、[テストで使用量付きスパンと推論スパンの一致を確認](https://github.com/livekit/agents/blob/8d28326212fd2feb141cb68764dbcc438f25d6c1/tests/test_llm_telemetry.py#L170-L181)する。親のFallbackと子の推論を足す集計ミスを防ぐための証拠であり、実際に発生した複数の推論を1回にまとめる根拠にはならない。

**上流テスト（実在・未実行）**　NovaとFluxを偽WSで比較。[`test_usage_reports_unflushed_audio_when_closed`](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/tests/test_plugin_deepgram_stt.py#L645-L649) と [`test_usage_not_double_counted_after_end_input`](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/tests/test_plugin_deepgram_stt.py#L653-L655) は終了通知の有無にかかわらず3秒±0.05秒、[`test_usage_slow_close_does_not_add_audio`](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/tests/test_plugin_deepgram_stt.py#L659-L663) は0.5秒送ってcloseを1秒遅らせても0.5秒±0.05秒を期待する。

**今回の限定検証**　送信ループと終了処理の該当行を抜き、0.25秒を2フレーム、2枚目の成否×終端の有無で4通り実行した。成功時だけ各フレームを計上し、close前にflushする順序を確認。集計器は呼出しを記録するスタブであり、端数の実集約や料金は未確認。

### 設計判断とトレードオフ

`send_bytes` 成功はアプリ側の観測点で、プロバイダによる受理や課金確定の証明にはならない。**WSだけが開いている時間、無音PCMを送り続けた時間、発話と検出された時間**は別量。後二者の差は原価を調べる手掛かりになる。接続秒で課金される契約に音声秒の補正を適用すると逆に過少計上になる。

### 自製品向け受入条件（提案）

| 試験・判断 | 合格条件 |
|---|---|
| 60秒無送信、60秒無音PCM、30秒音声＋30秒close待ち | 送信音声の計測は順に0、60、30秒をフレーム精度で再現する。接続時間とVAD発話秒も別列で保管する |
| 原価台帳 | `推計原価 = Σ(契約に該当する重複しない数量 × 適用日付き単価)`。キャッシュ分の別単価がある場合だけ総入力から内数を分離。出力100のうち推論20なら合計100。TTS文字と音声秒も契約に応じて選ぶ。未取得の単価・数量は「未確定」とし0円扱いしない |
| 中断、再送、予備、復旧プローブ | 同一イベントの再配送は1件。異なる課金試行は失敗・破棄分も残す。累積値は試行別の差分、増分値は一意イベントで集計。端末への再生秒と別にプロバイダ明細と日次照合し、差額を試行まで追える |
| 無人通話の終了 | 例として利用者の発話・操作が60秒なければ確認し、さらに15秒反応がなければ入力・生成・TTS・WS・ジョブを閉じる。音声出力中や保留を明示した利用者には別猶予を設ける。pingだけでは延長しない |
| 上限の競合 | 試行開始前に確定分と処理中の予約分を原子的に比較し、会話時間または費用の上限を超える新規試行を拒否。通信断で端末側タイマーが止まってもサーバーで停止し、終了後の新規プロバイダ送信0件。遅着した使用量は引き続き精算する |

**普遍原則**　時計は目的ごとに選ぶ。計測の補正と、消費そのものを止める制御には別の合格条件が要る。

<a id="pe-0171"></a>

## PE-0171　終了したジョブが空きプロセスを得て復活するのを防ぐ

**領域タグ**　Realtime Voice / WS / Worker / Drain / Backpressure / Task lifetime　　**重要度**　重大　　**公開前必須度**　P0

**出典**　`livekit/agents` · [PR #8865](https://github.com/livekit/agents/pull/8865) · [`bc7d9ff67b57801bd5facff8ad01ea4d722901e6`](https://github.com/livekit/agents/commit/bc7d9ff67b57801bd5facff8ad01ea4d722901e6) · [親との差分](https://github.com/livekit/agents/compare/5b827eb9d303d13e976f471c93ca6d7e4e4ff814...bc7d9ff67b57801bd5facff8ad01ea4d722901e6)

**変更ファイル（主要）**

- [`livekit-agents/livekit/agents/ipc/proc_pool.py` L220–244](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/ipc/proc_pool.py#L220-L244)
- [`livekit-agents/livekit/agents/worker.py` L1787–1803](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/worker.py#L1787-L1803)
- [`tests/test_ipc.py` L420–448](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/tests/test_ipc.py#L420-L448)
- [`tests/test_worker.py` L580–701](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/tests/test_worker.py#L580-L701)

### 上流で確認できた事実

**何が問題だったか**　起動が遅いと、サーバーが仕事を割り当ててから実行プロセスが引き取るまでに空白が生まれる。その間の終了通知を実行中プロセスだけに配送すると宛先がない。利用者が退出し部屋を削除しても、待っていたジョブが後で立ち上がり部屋を再作成し得た。実際の追加費用と発生率は未確認。

**変更前 → 変更後**　`launch_job` が直ちに `JobLaunchHandle` を返す契約に変わった。[待機中の取消用Future](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/ipc/proc_pool.py#L32-L62) を作り、[空きキュー・起動中タスク・終了要求を同時に待つ](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/ipc/proc_pool.py#L183-L199)。キュー取得と取消が同時成立する場合は、取得後にもう一度確認する。

```python
if handle.cancelled():
    # The queue getter can take an executor before termination wakes the waiter.
    # The monitor may already have removed it if it exited in the meantime.
    if proc in self._executors:
        self._warmed_proc_queue.put_nowait(proc)
    return
```

| 終了が来る場所 | 固定SHAで確認した扱い |
|---|---|
| 割当の応答直後、プールへの引渡し前 | 完了済みの割当を取り除く。[受理側は対応エントリが消えていれば起動しない](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/worker.py#L1683-L1700) |
| 初回または再試行でプロセス待ち | ハンドルに取消を通知。取得済みなら生存リストに残るプロセスだけを返却する。待機数は `finally` で減らす |
| 実行担当が確定した後 | その時点でジョブIDに対応するプロセスの `aclose` をタスク化し、完了時に追跡集合から外す。[ハンドルの辞書](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/worker.py#L1105-L1112)も終了時に掃除する |
| 起動失敗・再読込み | [起動失敗ではプロセスを閉じて再試行](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/ipc/proc_pool.py#L250-L268)。起動試行上限は3。[最終失敗はJS_FAILEDの通知を試みる](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/worker.py#L1717-L1723)。[トークン再取得中の終了](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/worker.py#L1467-L1522)も保留集合で検知する |

**同じ版の負荷とDrain。** [実効負荷](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/worker.py#L1600-L1626)には観測負荷と未起動の予約枠×推定ジョブ負荷を入れる。[Drain中はWS_FULLを通知](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/worker.py#L1805-L1812)し、[drain](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/worker.py#L1012-L1040) は進行中のジョブ関連タスクを待ってから実行プロセスをjoinする。真と評価されるtimeoutを渡す場合だけ `wait_for` が掛かる。この処理の期限切れだけで全子プロセスが強制停止する保証は未確認。別の [PR #8897](https://github.com/livekit/agents/pull/8897)（[`7f7dafb43`](https://github.com/livekit/agents/commit/7f7dafb43b65cd1dfbfb030382517fab6bf09504)） では[終了コールバックの例外を結果として収集](https://github.com/livekit/agents/blob/7f7dafb43b65cd1dfbfb030382517fab6bf09504/livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py#L711-L728)し、[`test_failing_shutdown_callback_does_not_cut_off_others`](https://github.com/livekit/agents/blob/7f7dafb43b65cd1dfbfb030382517fab6bf09504/tests/test_ipc.py#L663-L689) で兄弟タスクの完了を検証している。

**上流テスト（実在・未実行）**　[`test_worker_terminates_job_waiting_for_a_process`](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/tests/test_worker.py#L580-L581) は初回待ち、再試行待ち、取得直後、既に終了した実行担当を扱う。[`test_cancel_job_launch_before_task_starts`](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/tests/test_ipc.py#L420-L448)、[`test_worker_reports_terminal_status_if_assigned_job_fails_to_launch`](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/tests/test_worker.py#L747-L780)、[`test_token_mode_reload_skips_terminated_job`](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/tests/test_worker.py#L1154-L1192) も確認した。

**今回の限定検証**　`JobLaunchHandle`、`_acquire_proc`、`_launch_job` とメモリ上のキューで、開始前取消・待機中取消・取得と取消の競合・既に終了したプロセス・通常起動の5条件を調べた。起動は通常時だけ1回。待機数は全件0に戻り、回収済みプロセスの再投入もなかった。実際のOSプロセスは起動していない。

### 設計判断とトレードオフ

実行前から終了先を持てば取りこぼしを減らせるが、辞書やFuture自体も解放対象になる。予約枠の負荷推定は実測より先に効く一方、重いモデルを混在させると過小評価し得る。メモリ上限、同時実行数、キューの最大待ち時間を別に設計する。

### 自製品向け受入条件（提案）

- プールを飽和させ、割当直後・再試行中・再読込み中に終話を入れる。遅延起動と削除済みルームの再作成は0、空きプロセスの二重返却は0。次の正当なジョブが動き、失敗の確定通知を重複処理しない。
- 終了信号後は新規受理を止め、進行中の会話に終了猶予を与える。例として停止猶予60秒のうち45秒を通常Drain、残り15秒を子の終了・計測の確定・残件記録に割り当てる。停止しないコールバックと例外を同時注入する。
- 同じ負荷を1,000回繰り返し、静止後に待機数・予約枠・起動ハンドル・未回収タスクが基準値へ戻ることを確認する。常駐メモリはウォームアップ後の複数区間で比較し、増加が続いたら参照元を調べる。

**普遍原則**　仕事の寿命は割当から始まる。待機中、実行中、交代中のどの段階でも取消の届け先を一つにする。

<a id="pe-0172"></a>

## PE-0172　ツールの実行結果を残し、割り込まれた応答の再生だけを止める

**領域タグ**　Realtime Voice / WS / Realtime model / Tool calling / Cancellation　　**重要度**　重大　　**公開前必須度**　P0

**出典**　`livekit/agents` · [PR #8492](https://github.com/livekit/agents/pull/8492) · [`8a212d0b865951bcc72e5ea0eaf1a25a13ee1133`](https://github.com/livekit/agents/commit/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133) · [親との差分](https://github.com/livekit/agents/compare/d315fc99786533eedcd9798d3da9c29159a28a16...8a212d0b865951bcc72e5ea0eaf1a25a13ee1133)

**変更ファイル**

- [`livekit-agents/livekit/agents/voice/agent_activity.py` L4939–4953](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/livekit-agents/livekit/agents/voice/agent_activity.py#L4939-L4953)
- [`tests/test_interrupt_timeout_release_tool.py` L111–167](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/tests/test_interrupt_timeout_release_tool.py#L111-L167)

### 上流で確認できた事実

**何が問題だったか**　ある応答の再生が終わっても、料金検索などのツールは裏で動いている。別の発話中に結果が戻ると、旧処理は現在の発話とキューが空くまで待った。その間に[5秒の割り込みタイムアウト](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/livekit-agents/livekit/agents/voice/speech_handle.py#L16)が来て旧タスクがキャンセルされ、返却済みの結果まで届かなくなり得た。結果待ちを続けるモデルでは以降の返答が止まる。

**変更前 → 変更後**　旧条件 `while self._current_speech or self._speech_q` に割り込み判定を加え、待機中の割り込みでも戻れるようにした。

```python
while not speech_handle.interrupted and (self._current_speech or self._speech_q):
    if (
        self._current_speech
        and not self._current_speech.done()
        and self._current_speech is not speech_handle
    ):
        # an interrupt during the wait also ends it, before the timeout can
        await speech_handle.wait_if_not_interrupted(
            [self._current_speech._done_fut]
        )
    else:
        await asyncio.sleep(0)
```

- [待機処理と強制終了](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/livekit-agents/livekit/agents/voice/speech_handle.py#L274-L301)は、他の発話の完了Futureを `shield` し、自分の割り込みと競争させる。こちらの待機をやめても他人の発話までキャンセルしない。
- [結果の反映と次の応答判定](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/livekit-agents/livekit/agents/voice/agent_activity.py#L4989-L5008)ではロック中に履歴をコピーし、結果を付加して更新する。モデルが自動で返答できる場合を除き、割り込まれた発話からは新たな返答を要求しない。更新自体の `RealtimeError` は警告処理で、永続配送の保証は未確認。
- **PR本文との差。** 本文には取消を捕捉して結果送信後に再送出する説明がある。マージ差分では割り込み時に待機を抜ける。[自動返答を待つ別の5秒タイマー](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/livekit-agents/livekit/agents/voice/agent_activity.py#L4969-L4982)との混同にも注意する。

**失敗と並行制御の周辺実装。** 同じSHAの非同期ツール実行器は[実行中の同一call_idを拒否](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/livekit-agents/livekit/agents/voice/tool_executor.py#L369-L378)し、[終了時に追跡を解除してdone・error・cancelledを分ける](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/livekit-agents/livekit/agents/voice/tool_executor.py#L466-L507)。`StopResponse` は通常の例外と扱いが異なる。[Drain](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/livekit-agents/livekit/agents/voice/tool_executor.py#L528-L556) は取消可能なものを止め、残りを待つ。これはプロセス内の管理。別の [PR #8703](https://github.com/livekit/agents/pull/8703)（[`8b202a2ab`](https://github.com/livekit/agents/commit/8b202a2abc49db9339b2e4ae3639293e58aeabfc)） は[生成が途切れた関数引数を実行系へ送らない](https://github.com/livekit/agents/blob/8b202a2abc49db9339b2e4ae3639293e58aeabfc/livekit-agents/livekit/agents/llm/_responses_engine.py#L583-L598)。互換性のため状態なしは通す。[`test_function_call_cut_off_by_incomplete_response_is_not_emitted`](https://github.com/livekit/agents/blob/8b202a2abc49db9339b2e4ae3639293e58aeabfc/tests/test_plugin_openai_responses.py#L1073-L1088) があり、外部APIの成功を確認する試験とは異なる。

**上流テスト（実在・未実行）**　[`test_interrupt_timeout_keeps_the_result_of_a_returned_tool`](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/tests/test_interrupt_timeout_release_tool.py#L112-L167) は2秒後に戻るダミーツールを用い、待機の前と途中で割り込む。別の発話を長く保持し、期限後も対象の `call_id` に出力が1件あり、料金の文言があることを確かめる。外部システムでの副作用の回数は対象外。

**今回の限定検証**　待機ループと `wait_if_not_interrupted` を抽出し、割り込み済み・待機中の割り込み・通常完了の3条件で復帰を確認。いずれも他の発話のFutureを取り消さなかった。結果送信のネットワーク経路は未確認。

### 設計判断とトレードオフ

「この応答をもう読まない」と「実行を取り消せた」は独立している。外部の予約が成立した後に音声を止めても予約は残る。履歴が欠けたまま再推論すると、同じ予約を再び作る危険がある。業務単位の記録と照会が必要になる分、応答前の待ち時間が増える。

### 自製品向け受入条件（提案）

- 読み取りの並行数を制限し、同じ対象を更新する操作は直列化する。引数が途切れた場合・型不一致・権限失効時の外部実行は0件。実行前後の権限、期限、業務操作IDを照合する。
- 模擬予約APIで「先方の確定直後に応答消失」を作る。状態を結果不明で保持し、操作IDで照会してから会話へ戻す。モデルが別の `call_id` を採番しても同一操作の確定は1回、履歴への終端結果も1件。不明なまま成功を読み上げない。
- 自動返答の有無、例外、取消不可、切断中の結果到着を組み合わせる。成功・業務失敗・取消・結果不明を区別して、結果待ちが無期限に残らず、旧世代の音を出力しないことを確認する。

**普遍原則**　実行の確定、結果の配送、利用者への読み上げを分ける。配送の失敗を理由に外部操作からやり直さない。

<a id="pe-0173"></a>

## PE-0173　強制退出と旧トークンの失効を別々に確かめる

**領域タグ**　Realtime Voice / WS / WebRTC / JWT / Revoke / RemoveParticipant　　**重要度**　重大　　**公開前必須度**　P0

**出典**　`livekit/livekit` · [PR #4344](https://github.com/livekit/livekit/pull/4344) · [`fdf40b94a3c03286b2c349b21da9deacde923f68`](https://github.com/livekit/livekit/commit/fdf40b94a3c03286b2c349b21da9deacde923f68) · [親との差分](https://github.com/livekit/livekit/compare/332a9d25697163e9da81d8e15aa8021ac5db5dd6...fdf40b94a3c03286b2c349b21da9deacde923f68)

**変更ファイル（主要）**

- [`pkg/service/roomservice.go` L251–277](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/roomservice.go#L251-L277)
- [`pkg/service/auth.go` L89–126](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/auth.go#L89-L126)
- [`pkg/service/redisstore.go` L953–985](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/redisstore.go#L953-L985)
- [`pkg/service/tokenrevocation_internal_test.go` L205–224](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/tokenrevocation_internal_test.go#L205-L224)
- [`pkg/service/tokenrevocation_test.go` L266–304](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/tokenrevocation_test.go#L266-L304)

### 上流で確認できた事実

**何が問題だったか**　参加者を退出させても、発行済みの参加資格を再入室時にどう扱うかは別に残る。PRは参加者ごとに過去のトークンを無効化できる仕組みを加えた。[設定例](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/config-sample.yaml#L53-L60)では `token_revocation.enabled` が既定で無効。導入だけで強制退出後の再入室が禁止されるとは限らない。

**変更前 → 変更後**　参加者の削除処理に、ルームと参加者ID単位の失効基準時刻を書き込む処理を追加した。認証側は署名検証後、対象ルームとIDがあり失効ストアが有効な場合に時刻を比較する。[比較関数](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/auth.go#L139-L156)は `nbf` を優先し、なければ `iat` を使う。失効記録があり両方の時刻が欠ける場合も失効と扱う。

```go
return notBefore.Unix() > issuedAt.Add(tokenRevocationLeeway).Unix()
```

| 場面 | 固定SHAの挙動 | 運用上の読み方 |
|---|---|---|
| 管理者による削除 | 削除成功または参加者不在で失効処理へ進む。明示時刻は現在の前後60秒内を検査し、比較用の猶予を足して保存する | 通常指定では1分の時計差を許容する。明示時刻ではその時刻より前を拒否し、同時刻はこの比較では拒否しない |
| 失効情報の書込み失敗 | `RemoveParticipant` は明示時刻を渡した場合に失効処理のエラーを返す | 通常の削除成功応答だけからは保存の成否が分からない |
| 権限変更 | [更新成功かつPermission指定ありなら失効処理](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/roomservice.go#L345-L348)。戻り値は破棄される。[RoomManager側で有効時はトークン更新も試みる](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/roommanager.go#L918-L924) | 現在の配信停止は [PE-0174](#pe-0174) の責務。発行済み資格の扱いは別途確認する |
| 失効情報の読取り失敗 | 認証処理は503、失効判定成立なら401 | ストア障害と資格の拒否を区別する。既存音声をこの読取りだけで止める処理は未確認 |

[ローカル保存](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/localstore.go#L320-L370)は排他制御と期限付きの記録を使う。Redisではスクリプト内で後の基準時刻と長い残存TTLを維持する。[既定TTLの式](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/revoketokenclient.go#L25-L26)はサーバーのトークン既定寿命＋70秒。設定例は11分10秒で、配布するトークンの有効期間より長くするよう注意がある。個々の環境で十分かは未確認。

**上流テスト（実在・未実行）**　[`TestRoomServiceRemoveParticipantTokenRevocation`](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/tokenrevocation_internal_test.go#L205) の[保存失敗の分岐](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/tokenrevocation_internal_test.go#L300)、[`TestRoomServiceUpdateParticipantTokenRevocation`](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/tokenrevocation_internal_test.go#L331-L361)、[`TestAuthMiddlewareTokenRevocationStoreFailure`](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/tokenrevocation_test.go#L266-L282)、[`TestAuthMiddlewareTokenRevocationBoundary`](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/tokenrevocation_test.go#L285-L304)、[`TestSingleNodeTokenRevocation`](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/test/tokenrevocation_test.go#L31-L111) を確認。単一ノードのテストだけで複数ノード間の失効伝播を証明できない。

**今回の限定検証**　独立モデルで現在時刻を1,000秒に固定。通常と明示時刻の境界前後、`iat` への代替、両方欠落、`nbf` 優先の計9条件を確認した。署名検証、Redis、強制切断は実行していない。

### 設計判断とトレードオフ

時計差を許すと正当な更新直後の拒否を減らせるが、即時失効の要件とは差が出る。失効確認を必須にするとストア障害が新規・再接続に直結する。停止命令の受理、配信停止、失効保存、再入室拒否を独立した観測点にする。

### 自製品向け受入条件（提案）

- 2ノードの検証環境で参加者を強制退出させ、両ノードで新規参加・Resume・資格更新を試す。失効対象の旧資格から音声・データ購読・有料ジョブが復活する回数を0、対象外の参加者への影響を0とする。
- 即時停止が要件なら権限の世代番号をサーバーで管理し、旧世代を無効化してから完了扱いにする。保存失敗は「退出済み・失効未確定」として再処理し、確認不能時の再参加を保留する。失効記録の保持期間は最長寿命と時計差を含めて試験する。
- アクセス拒否を自動再試行せず、確認ストアの一時障害だけに上限付きの再試行を適用する。管理操作の監査には操作者・対象・結果・時刻を残し、トークン本文は残さない。

**普遍原則**　接続を閉じる処理と再入室の資格を消す処理は独立して失敗する。管理画面の完了表示を両方の結果に結びつける。

<a id="pe-0174"></a>

## PE-0174　購読権限を外した後もデータが届く競合を閉じる

**領域タグ**　Realtime Voice / WS / WebRTC / Participant / Permission / Race　　**重要度**　重大　　**公開前必須度**　P0

**出典**　`livekit/livekit` · [PR #5011](https://github.com/livekit/livekit/pull/5011) · [`7dc6483fdc464d1b023a14d71862f5a50c6c344d`](https://github.com/livekit/livekit/commit/7dc6483fdc464d1b023a14d71862f5a50c6c344d) · [親との差分](https://github.com/livekit/livekit/compare/e357fdffb77a084a308e0284c31004e531fa4046...7dc6483fdc464d1b023a14d71862f5a50c6c344d)

**変更ファイル**

- [`pkg/rtc/participant.go` L901–909](https://github.com/livekit/livekit/blob/7dc6483fdc464d1b023a14d71862f5a50c6c344d/pkg/rtc/participant.go#L901-L909)
- [`pkg/rtc/participant_internal_test.go` L403–445](https://github.com/livekit/livekit/blob/7dc6483fdc464d1b023a14d71862f5a50c6c344d/pkg/rtc/participant_internal_test.go#L403-L445)

### 上流で確認できた事実

**何が問題だったか**　`RoomService.UpdateParticipant` で `canSubscribe` を取り消したとき、`SetPermission` は既存のメディア購読を解除したが、データトラックの購読が残った。以後の新規購読を拒否しても、確立済みの経路にパケットが流れ続ける。データトラックで字幕や業務イベントを送る製品では、その内容まで届き続けるおそれがある。実際の配信内容は未確認。

**変更前 → 変更後**　メディア側の解除に続けて、記録済みのデータ用ダウントラックも発行元から外す。

```go
for _, ddt := range p.SubscriptionManager.GetSubscribedDataTracks() {
	ddt.PublishDataTrack().RemoveSubscriber(p.ID())
}
```

購読したいという希望と現在の配信経路は異なる。PRの説明とテストでは権限を再付与すると再び購読が成立する。参加者ごと追放する [PE-0173](#pe-0173) とは異なる操作で、`canPublishData` や他のメッセージ経路への適用も本変更からは確認できない。

**後続の競合修正。** [PR #5056](https://github.com/livekit/livekit/pull/5056)（[`04f7cb71e`](https://github.com/livekit/livekit/commit/04f7cb71e3eed5264c773841a910f1ebe8227b90)） の名称はテストの不安定さに言及するが、実装も変えている。発行側が購読者を追加した後、購読管理側に登録される前に権限を失うと、上記の列挙では見えない。登録直後に[メディア](https://github.com/livekit/livekit/blob/04f7cb71e3eed5264c773841a910f1ebe8227b90/pkg/rtc/subscriptionmanager.go#L938-L943)と[データ](https://github.com/livekit/livekit/blob/04f7cb71e3eed5264c773841a910f1ebe8227b90/pkg/rtc/subscriptionmanager.go#L1171-L1176)で `CanSubscribe()` を再確認し、許可がなければ発行側から外して `ErrNoSubscribePermission` を返す。権限取消と登録がどちらの順に起きても後から照合できる。

**上流テスト（実在・未実行）**　[`TestSetPermissionDataTrackSubscriptions`](https://github.com/livekit/livekit/blob/7dc6483fdc464d1b023a14d71862f5a50c6c344d/pkg/rtc/participant_internal_test.go#L403-L445) は購読成立→剥奪→発行元から消える・ダウントラックが空→再付与→再購読を検証。[後続テストは両側の登録を待つ](https://github.com/livekit/livekit/blob/04f7cb71e3eed5264c773841a910f1ebe8227b90/pkg/rtc/participant_internal_test.go#L431-L434)。別途 [`TestSubscribeRevokedInFlight`](https://github.com/livekit/livekit/blob/04f7cb71e3eed5264c773841a910f1ebe8227b90/pkg/rtc/subscriptionmanager_test.go#L860-L919) は最初の権限照会だけtrueとし、登録途中の取消で両種の購読を外すことを確認する。

**今回の限定検証**　独立モデルで「許可確認→発行元追加→管理側登録→再確認」の前後5か所に取消を挿入。再確認なし・ありの10条件を比較した。管理側の記録だけで解除するモデルでは、最初の確認後から登録前までの2か所で購読が残る。再確認ありでは最終的な残存0件。実パケットが一時的に届くかは未確認。

### 設計判断とトレードオフ

権限を戻したときの自動再購読は使いやすいが、以前の希望まで復活させてよいかは業務要件による。会話相手の変更、別テナントへの移動、明示的な退会では、希望自体を消す必要がある。登録後の取り消しだけで送信済みパケットは回収できない。

### 自製品向け受入条件（提案）

- 送信側・転送側・受信端末で連番のある疑似字幕と音声を記録。権限剥奪の確定点以降に生成した対象データが受信された件数を0にする。剥奪前の送信分がバッファに残る場合は別集計し、端末側も旧世代を破棄する。
- 登録直前・直後に処理を止め、剥奪、再付与、再接続を交差させる。許可のない経路は0、許可を戻した経路は重複なく1、退会後の希望は0。字幕をDataChannel、アプリWS、別の配信サービスにも流すなら個別に反証試験を行う。
- 失効通知と購読開始を同時実行し、Goのrace検出と時間制限付きの完了検査を併用する。データ競合の警告が0でも論理的な登録漏れは受信履歴で判定する。

**普遍原則**　権限は参加時に検査し、変更時には既存経路と作成途中の経路の両方に適用する。

<a id="pe-0175"></a>

## PE-0175　再接続時に、相手が見逃した退出通知を復元する

**領域タグ**　Realtime Voice / WS / WebRTC / Resume / Room state / Replay　　**重要度**　高　　**公開前必須度**　P1

**出典**　`livekit/livekit` · [PR #5291](https://github.com/livekit/livekit/pull/5291) · [`347e639f46a13d56b7fbc1f78cafc5e01fad0efe`](https://github.com/livekit/livekit/commit/347e639f46a13d56b7fbc1f78cafc5e01fad0efe) · [親との差分](https://github.com/livekit/livekit/compare/7efe245d46162c38ae86ac49ba76c451ed3d6d35...347e639f46a13d56b7fbc1f78cafc5e01fad0efe)

**変更ファイル（主要）**

- [`pkg/rtc/participant_signal.go` L290–322](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/rtc/participant_signal.go#L290-L322)
- [`pkg/rtc/room.go` L552–606](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/rtc/room.go#L552-L606)
- [`pkg/service/rtcservice.go` L260–265](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/service/rtcservice.go#L260-L265)
- [`pkg/rtc/participant_internal_test.go` L630–666](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/rtc/participant_internal_test.go#L630-L666)

### 上流で確認できた事実

**何が問題だったか**　通信断の間にBが退出したが、Aの端末はその通知を受け取れなかった。復帰直前、Aの端末でたまったpingがまとめてサーバーに届く。旧実装はサーバーが最後に信号を受けた時刻から3秒だけ遡るため、古い退出は再送されず端末にBが残る。Aからの受信が新しいことは、Aがサーバーの通知を読めた証拠にならない。

**変更前 → 変更後**　通常の `last_pong_timestamp` パラメータと[JoinRequestの同名フィールド](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/service/rtcservice.go#L300-L304)から、端末が処理した最後のPongの時刻を受け取る。[RoomManager](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/service/roommanager.go#L379-L385) から `Room.ResumeParticipant` に渡し、既存の境界を早める場合だけ採用する。

```go
if lastPongTimestamp > 0 {
	if lastPongAt := time.UnixMilli(lastPongTimestamp).Add(-time.Second); lastPongAt.Before(lastSignalAt) {
		lastSignalAt = lastPongAt
	}
}
```

例えば最終信号受信が100秒、Bの退出が90秒、最後のPongが90.5秒なら、開始点は `min(97, 89.5) = 89.5` 秒。90秒の退出を拾える。値がなければ97秒のまま。未来のPongでも窓は狭まらない。[更新キャッシュの走査](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/rtc/participant_signal.go#L302-L322)はロック下で `Peek` し、境界**より前**を除き、切断状態のSID・identity・versionを取り出す。参照で退避順を変えない。

**再開順序と競合。** [Roomは既存の要求元を閉じて交換し、応答先も交換](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/rtc/room.go#L537-L564)する。対応クライアントでは[再接続応答、保留更新の解放、対応プロトコルでの切断再送](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/rtc/participant_signal.go#L208-L241)を経る。[現参加者とRoomの更新・ICE再始動](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/rtc/room.go#L586-L606)は別段階。さらに[退出処理](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/rtc/room.go#L1412-L1428)は指定された参加者SIDが現行と違えば戻る。これらの周辺処理のすべてがこのPRで追加されたわけではない。

**上流テスト（実在・未実行）**　[`TestRecentlyDisconnectedSinceLastPong`](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/rtc/participant_internal_test.go#L630-L666) は退出記録を10秒前にずらし、直近の信号受信を更新する。値なしでは空、退出から500ms後のPongでは復元、未来の値でも最近の退出を失わないと確認する。PR本文の時点では値を送るSDKはまだないとの記載。現在の対象SDKが送信するかは未確認。

**今回の限定検証**　独立モデルでPongなし・過去・未来・境界一致・記録消失の5条件を照合した。境界一致は含まれ、記録が失われた場合は窓を広げても復元できなかった。

### 設計判断とトレードオフ

窓を広げると再送量と重複は増える。Pongは相手の処理位置の手掛かりであり、個々のイベントを確実に適用したという確認ではない。キャッシュから追い出された更新や連続性不明の区間を扱うには、現状態の完全取得が必要になる。

### 自製品向け受入条件（提案）

- 2端末で一方のシグナリングを15秒止め、他方を退出・同一identityの新SIDで再入室させる。古いping・退出・重複更新を順不同に渡し、復帰後の名簿をサーバーのSID集合と一致させる。旧SIDの退出で新SIDを消さない。
- 差分の保持期限切れ、欠番、非対応SDKでは完全スナップショットを取得する。再取得中に届く差分は版番号で整列し、同じ通知を2回渡しても画面・購読・AI参加者数が変わらないことを確認する。
- WS再開、名簿整合、最初の受信音声、端末再生を別々に測る。名簿だけを課金継続や閲覧権の根拠にしない。P1は名簿補正を対象とし、認可は [PE-0173](#pe-0173)・[PE-0174](#pe-0174) で別途判定する。

**普遍原則**　双方向通信では両方向の進捗を独立して記録する。再送で埋められない穴には完全同期の経路を用意する。

<a id="pe-0176"></a>

## PE-0176　一斉再接続で購読キューが満杯になっても取り残さない

**領域タグ**　Realtime Voice / WS / WebRTC / Backpressure / Rate limit / Deadlock　　**重要度**　重大　　**公開前必須度**　P0

**出典**　`livekit/livekit` · [PR #4948](https://github.com/livekit/livekit/pull/4948) · [`b955b799531b7972606ca3de99b9cd97a0ae4461`](https://github.com/livekit/livekit/commit/b955b799531b7972606ca3de99b9cd97a0ae4461) · [親との差分](https://github.com/livekit/livekit/compare/1d7e761aad19f4c7d0ef9f5e9df57a134baf84de...b955b799531b7972606ca3de99b9cd97a0ae4461)

**変更ファイル**

- [`pkg/rtc/subscriptionmanager.go` L709–767](https://github.com/livekit/livekit/blob/b955b799531b7972606ca3de99b9cd97a0ae4461/pkg/rtc/subscriptionmanager.go#L709-L767)
- [`pkg/rtc/subscriptionmanager_test.go` L492–575](https://github.com/livekit/livekit/blob/b955b799531b7972606ca3de99b9cd97a0ae4461/pkg/rtc/subscriptionmanager_test.go#L492-L575)

### 上流で確認できた事実

**何が問題だったか**　入室や再購読の集中で、希望する購読と実際の配信を突き合わせる処理が追いつかなくなる。同版のキューは[メディア50、データ5](https://github.com/livekit/livekit/blob/b955b799531b7972606ca3de99b9cd97a0ae4461/pkg/rtc/subscriptionmanager.go#L97-L98)。送信が詰まると個別の再照合通知を捨て、[3秒周期](https://github.com/livekit/livekit/blob/b955b799531b7972606ca3de99b9cd97a0ae4461/pkg/rtc/subscriptionmanager.go#L40)の全件処理を待っていた。キューに入らなかったIDは希望状態からは消えていない。主PRの再現は購読集中で、WSの一斉再接続規模や遅延実測は未確認。

**変更前 → 変更後**　満杯なら種別ごとの `atomic.Bool` を立てる。workerが同種の次の項目を処理した後、フラグを読み取りつつ落とし、立っていれば全件照合する。

```go
if m.reconcileOverflow.Swap(false) {
	m.reconcileSubscriptions()
}
```

データ側にも[対応する分岐](https://github.com/livekit/livekit/blob/b955b799531b7972606ca3de99b9cd97a0ae4461/pkg/rtc/subscriptionmanager.go#L763-L765)がある。連続したあふれを一度の全件照合へまとめられるが、新たなあふれで再び走り得る。[周期処理と終了監視](https://github.com/livekit/livekit/blob/b955b799531b7972606ca3de99b9cd97a0ae4461/pkg/rtc/subscriptionmanager.go#L729-L739)も残る。この集約が安全なのは希望状態を再読できるためで、一度しか来ない決済や音声断片には転用できない。

**同じ負荷経路の補助証拠**

| 段階 | 固定SHAで確認した事実 | 限界 |
|---|---|---|
| WS開始前 | [RTCServiceの試行回数はConnectAttemptsで制限](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/service/rtcservice.go#L409-L416)。初回応答の待ち時間は `3 + attempt` 秒で、[待機失敗時には両端を閉じる](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/service/rtcservice.go#L780-L789) | 1回の接続処理内の制限。多数の端末の再試行時刻を散らす機能までは示さない |
| 中継の孤立 | [PR #4674](https://github.com/livekit/livekit/pull/4674)（[`dcd08bec6`](https://github.com/livekit/livekit/commit/dcd08bec63db8de0067edc4a6e2488aeed5b2e08)） の [RelaySignal](https://github.com/livekit/livekit/blob/dcd08bec63db8de0067edc4a6e2488aeed5b2e08/pkg/service/signal.go#L134-L148) は最初のStartSession待ちにストリームのキャンセルと `RetryTimeout` を追加。送り手が先に消えたgoroutineと保持オブジェクトの解放経路になる | この補助差分は1ファイルでテスト追加なし。別の上流回帰テストは未確認 |
| 同一トラックで競合 | [PR #4944](https://github.com/livekit/livekit/pull/4944)（[`6816ccdd9`](https://github.com/livekit/livekit/commit/6816ccdd9ca8fbedc00605f900648dfae815c44f)） は[検索・作成・希望フラグ更新を一つのロック内で行い](https://github.com/livekit/livekit/blob/6816ccdd9ca8fbedc00605f900648dfae815c44f/pkg/rtc/subscriptionmanager.go#L192-L204)、[削除時にはオブジェクトの同一性と希望を再確認](https://github.com/livekit/livekit/blob/6816ccdd9ca8fbedc00605f900648dfae815c44f/pkg/rtc/subscriptionmanager.go#L677-L687)する。[`TestConcurrentFirstSubscribe`](https://github.com/livekit/livekit/blob/6816ccdd9ca8fbedc00605f900648dfae815c44f/pkg/rtc/subscriptionmanager_test.go#L356-L424) がある | 同じIDでも以前の所有者からの遅い削除があり得る |
| データ購読の解除 | [PR #4843](https://github.com/livekit/livekit/pull/4843)（[`443549ae9`](https://github.com/livekit/livekit/commit/443549ae9077e43a73cd3f24898c742549b388d1)） は[削除判定と削除をロック内、通知を解放後](https://github.com/livekit/livekit/blob/443549ae9077e43a73cd3f24898c742549b388d1/pkg/rtc/subscriptionmanager.go#L670-L680)に移した。主SHAの[通知関数自身も同じロックを取る](https://github.com/livekit/livekit/blob/b955b799531b7972606ca3de99b9cd97a0ae4461/pkg/rtc/subscriptionmanager.go#L1195-L1215)。[解決前に解除するテスト](https://github.com/livekit/livekit/blob/443549ae9077e43a73cd3f24898c742549b388d1/pkg/rtc/subscriptionmanager_test.go#L530-L555)を確認 | ロックしたまま再入するデッドロックは、キュー容量を増やしても解消しない |
| レートの評価 | [PR #5046](https://github.com/livekit/livekit/pull/5046)（[`704c3280f`](https://github.com/livekit/livekit/commit/704c3280fe4a22742043a2a084e03d831c48b203)） は[ノードのトークンバケットで仮想待ち時間を計算](https://github.com/livekit/livekit/blob/704c3280fe4a22742043a2a084e03d831c48b203/pkg/rtc/subscribepacer.go#L73-L93)する。[非同期の映像購読に限定](https://github.com/livekit/livekit/blob/704c3280fe4a22742043a2a084e03d831c48b203/pkg/rtc/subscriptionmanager.go#L881-L888)し、[計測へ出力](https://github.com/livekit/livekit/blob/704c3280fe4a22742043a2a084e03d831c48b203/pkg/rtc/subscriptionmanager.go#L904-L907)する。[`TestSubscribePacerTakesVideoTokensOnly`](https://github.com/livekit/livekit/blob/704c3280fe4a22742043a2a084e03d831c48b203/pkg/rtc/subscriptionmanager_test.go#L810-L852) がある | **観測のみ**。音声やWS再接続の受付を実際に抑制する機能ではない |

**上流テスト（実在・未実行）**　[`TestSubscribeBurstOverflowsQueue`](https://github.com/livekit/livekit/blob/b955b799531b7972606ca3de99b9cd97a0ae4461/pkg/rtc/subscriptionmanager_test.go#L492-L575) は周期を1時間にして最初の購読をブロックし、各キュー容量＋10件を投入。解放後に全希望が成立することを、周期処理に頼らず検証する。

**今回の限定検証**　独立モデルで容量50・5と、各容量−1、同数、＋1、＋10の8条件を照合した。投入後の追加到着がない前提で、超過時は全件照合1回、非超過時は0回で希望集合に一致した。実装のスケジューリングや持続負荷での性能は未確認。

### 設計判断とトレードオフ

有界キューはメモリを抑えられる。全件照合の頻発はCPUを使う。**接続受付のレート、同時に進める復旧数、復旧後の購読処理量**はそれぞれ制御が必要になる。音声を映像と同じ待ち行列へ入れると、通話の再開が後回しになり得る。

### 自製品向け受入条件（提案）

- 検証環境で同時復帰を段階的に増やす。端末は会話あたり再接続を1本にまとめ、例として `0〜min(8秒, 0.25秒 × 2^試行番号)` の一様乱数で待ち、最大5回または通算20秒で打ち切る。認可拒否では停止し、サーバーの再試行指示を尊重する。
- サーバーはテナント別とノード全体の受付枠・同時実行上限を持つ。超過は早く返し、既存通話の音声枠を予約する。負荷試験では固定再試行と比較し、ピーク接続数、キュー最古待ち時間、全件走査回数、復帰から初音までのp95を記録する。
- 試験ごとにキューの実占有が設定容量を超える回数0、復旧後の購読差分0、同一トラックの二重所有0を要求する。開始前に切れた中継が期限内に消え、繰り返し後にgoroutine・ヒープ・ファイル記述子が平常域へ戻ることを、静止時のプロファイルで確認する。

**普遍原則**　あふれた通知は正本から復元できる場合だけまとめる。待ち行列に入る前と、作業を終えられない時の両方に上限を置く。

<a id="pe-0177"></a>

## PE-0177　移行中の参加者を旧ノードのタイマーで退室させない

**領域タグ**　Realtime Voice / WS / WebRTC / Migration / Node failure / Cleanup　　**重要度**　重大　　**公開前必須度**　P0

**出典**　`livekit/livekit` · [PR #5293](https://github.com/livekit/livekit/pull/5293) · [`db082fbd2671b49ca23b5176e0c676ea9f7e70de`](https://github.com/livekit/livekit/commit/db082fbd2671b49ca23b5176e0c676ea9f7e70de) · [親との差分](https://github.com/livekit/livekit/compare/cb9516a8cfbe128ef786a84772ddcb053e7be1f9...db082fbd2671b49ca23b5176e0c676ea9f7e70de)

**変更ファイル（主要）**

- [`pkg/rtc/participant.go` L2877–2912](https://github.com/livekit/livekit/blob/db082fbd2671b49ca23b5176e0c676ea9f7e70de/pkg/rtc/participant.go#L2877-L2912)
- [`pkg/service/roommanager.go` L1315–1317](https://github.com/livekit/livekit/blob/db082fbd2671b49ca23b5176e0c676ea9f7e70de/pkg/service/roommanager.go#L1315-L1317)
- [`pkg/rtc/participant_internal_test.go` L2249–2326](https://github.com/livekit/livekit/blob/db082fbd2671b49ca23b5176e0c676ea9f7e70de/pkg/rtc/participant_internal_test.go#L2249-L2326)

### 上流で確認できた事実

**何が問題だったか**　トランスポート障害の後、サーバーは一定時間を待って参加者をcloseする。別ノードへの移行中にも同じ終了処理を走らせると、移行先で会話が続いているのに、他の参加者には退室とトラックの公開終了が伝わり得た。逆に移行完了を際限なく待つと、移行元の参加者と関連リソースが残る。

**変更前 → 変更後**　[障害処理](https://github.com/livekit/livekit/blob/db082fbd2671b49ca23b5176e0c676ea9f7e70de/pkg/rtc/participant.go#L2929-L2933)から[通常5秒・移行待ち上限75秒](https://github.com/livekit/livekit/blob/db082fbd2671b49ca23b5176e0c676ea9f7e70de/pkg/rtc/participant.go#L80-L81)を渡す。期限はタイマー設定時に決め、最初の判定時から75秒を追加しない。移行判定をロック外で行い、ロックを再取得した後、調べているタイマーがまだ現役か確認する。

```go
wait := p.helper().IsMigratingOut(p) && time.Now().Before(migrationWaitDeadline)

p.lock.Lock()
// a timer cleared during the check above stays cleared
if p.disconnectTimer != timer {
	p.lock.Unlock()
	return
}
if wait {
	timer.Reset(cleanupDuration)
	p.lock.Unlock()
	return
}
p.disconnectTimer = nil
p.lock.Unlock()

_ = p.Close(true, types.ParticipantCloseReasonPeerConnectionDisconnected, false)
```

移行中かつ期限内なら再設定し、そうでなければタイマーを外してロック解放後にcloseする。Resume中にタイマーが消された場合、古いコールバックは再設定も切断もしない。判定は周期処理なので75秒ちょうどの解放を保証する値とは読めない。

**重要な適用限界。** このSHAの `roomManagerParticipantHelper.IsMigratingOut` は次の実装である。

```go
func (h *roomManagerParticipantHelper) IsMigratingOut(lp types.LocalParticipant) bool {
	return false
}
```

したがって待機分岐の実装と、実運用でノード移行を検出できることは分けて評価する。このリポジトリの当該ヘルパーを使う経路では移行待機に入らない。LiveKit Cloudの実装、無停止のフェイルオーバー、実際の復旧時間は未確認。

**同じ版のルーティング。** [RedisRouter](https://github.com/livekit/livekit/blob/db082fbd2671b49ca23b5176e0c676ea9f7e70de/pkg/routing/redisrouter.go#L85-L118) は利用不可ノードをノード表から削除し、部屋の対応表は別のキーで管理する。[DrainはSHUTTING_DOWNを登録し、Stopは登録解除を試みる](https://github.com/livekit/livekit/blob/db082fbd2671b49ca23b5176e0c676ea9f7e70de/pkg/routing/redisrouter.go#L185-L199)。[StandardRoomAllocator.SelectRoomNode](https://github.com/livekit/livekit/blob/db082fbd2671b49ca23b5176e0c676ea9f7e70de/pkg/service/roomallocator.go#L140-L178) は対応先が利用可能なら維持し、上限到達時は拒否する。見つからない、または利用できない場合は指定先または選定先を保存する。照会が「見つからない」以外のエラーなら処理を戻す。部屋の配置先を更新できても、音声バッファやAI会話履歴が移送された証明にはならない。

**上流テスト（実在・未実行）**　[`TestDisconnectTimerWaitsForMigrationOut`](https://github.com/livekit/livekit/blob/db082fbd2671b49ca23b5176e0c676ea9f7e70de/pkg/rtc/participant_internal_test.go#L2249-L2326) は偽ヘルパーと20ms周期で、通常終了、移行終了、長すぎる移行、待機中の解除、判定途中の解除を分ける。最後のケースはチャネルで判定を止め、その間に解除してから再開する。

**今回の限定検証**　独立モデルの5条件で通常は5秒、17秒で移行フラグが消えれば20秒、継続時は75秒で終了。10秒または75秒の判定中に解除した場合は終了しない。実タイマー・Goのロック・複数ノードは使っていない。

### 設計判断とトレードオフ

回収を急ぐと誤った退室を生み、長く保留するとメモリや二重稼働の費用が増える。プロセス内のタイマー同一性は局所的な防御である。ノード間では、どの世代が配信と有料推論を開始できるかを共有する必要がある。

### 自製品向け受入条件（提案）

1. AからBへ会話を移し、Bが引き継いだ直後にAの終了コールバックを再開する。所有世代が古い更新を永続層・配信先とも拒否し、BのSIDの退出通知0、同時に送出できるAI話者は最大1とする。
2. Aが応答不能、Bが準備途中で停止、共有ストアが読めない、Aが遅れて復帰の各条件を分ける。引継ぎの証拠がなければ再参加や再発話を案内し、権限・課金枠が未確定のまま両系から推論しない。
3. 期限後の旧接続、タイマー、配信トラック、AIジョブ、予約原価の残数を0にする。障害検知から最初の再生音までと、最後に確定した発話以降の欠落分を実測し、許容復旧時間・許容損失と照合する。

**普遍原則**　遅れて戻ってくる終了処理にも所有者の確認が要る。引継ぎを待つ期限と、完了を証明する情報を別に持つ。

<a id="pe-0178"></a>

## PE-0178　Redisの競合を成功と誤報せず、削除した入力経路を復活させない

**領域タグ**　Realtime Voice / WS / Redis / Ingress / Optimistic locking / Recovery　　**重要度**　重大　　**公開前必須度**　P0

**出典**　`livekit/livekit` · [PR #5049](https://github.com/livekit/livekit/pull/5049) · [`b50c7f09cf75c517654d8fb9c6712004aba6c53c`](https://github.com/livekit/livekit/commit/b50c7f09cf75c517654d8fb9c6712004aba6c53c) · [親との差分](https://github.com/livekit/livekit/compare/85c678c7f05cda6e5de50678a25c80dc6cdf6903...b50c7f09cf75c517654d8fb9c6712004aba6c53c)

**変更ファイル**

- [`pkg/service/redisstore.go` L533–545](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore.go#L533-L545)
- [`pkg/service/ingress.go` L312–317](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/ingress.go#L312-L317)
- [`pkg/service/redisstore_ingress_test.go` L68–107](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore_ingress_test.go#L68-L107)
- [`pkg/service/ingress_test.go` L114–155](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/ingress_test.go#L114-L155)

### 上流で確認できた事実

**何が問題だったか**　対象は外部メディアを取り込むIngressの管理経路。Redis内の設定情報と稼働状態は別に保存される。楽観ロックを取り損ね続けても旧コードは `nil` を返したため、作成成功と応答しても本体がなく状態キーだけが残る、状態遷移が保存されない、といった不整合が起こり得た。状態が読めないと更新・削除でnil参照の懸念もあった。通常のWebRTC音声パケットをRedisへ保存していたという事例ではない。

**変更前 → 変更後**　[最大5回](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore.go#L68)のWATCHで、[設定情報](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore.go#L612-L624)と[個別の状態キー](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore.go#L686-L698)の両方が競合を使い切ったら、成功の代わりに `redis.TxFailedErr` を包む `psrpc.Unavailable` を返す。次は設定側の最後の行である。

```go
return psrpc.NewError(psrpc.Unavailable, errors.Wrapf(redis.TxFailedErr, "could not store ingress %s after %d attempts", info.IngressId, maxRetries))
```

- 作成時は本体保存に失敗したら状態を書かない。更新は [mustExistを有効](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore.go#L837-L839)にし、[WATCH中の再読込](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore.go#L565-L575)で消えていれば `ErrIngressNotFound` を返す。確認後に別処理が削除してもトランザクションが競合する。先に読んだ古い設定で作り直すことを防ぐ。
- [UpdateIngress](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/ingress.go#L312-L317) と [DeleteIngress](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/ingress.go#L406-L412) は欠けた状態を空の状態として扱う。[別の既存処理](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore.go#L656-L671)では古いセッションの開始時刻はエラー、同じ開始時刻で古い更新時刻なら上書きを見送る。遅着の無視と、保存を試みたが失敗した場合を区別する。
- 設定と状態は依然として二つの書込み。設定の成功後に状態だけ失敗する余地がある。二つが原子的に確定する保証や、Redisのプライマリ交代後にすべての確定データが残る保証は未確認。

**上流テスト（実在・未実行）**　[`TestIngressStoreReportsLostOptimisticLock`](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore_ingress_test.go#L68-L107) は[WATCH直後に別クライアントから書き込むフック](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore_ingress_test.go#L31-L60)を使う。本体なし・孤立状態キーなし・競合エラーを確認し、[状態更新失敗](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore_ingress_test.go#L109-L129)でも旧状態の維持を見る。[`TestUpdateIngressDoesNotRecreateDeletedIngress`](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore_ingress_test.go#L136-L163) は本体、ストリームキー、部屋所属の復活を検査する。[`TestIngressAPIWithNilState`](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/ingress_test.go#L114-L155) は欠損時の更新と削除を扱う。

**今回の限定検証**　独立モデルの5条件で、競合5連続は失敗、4競合後の5回目は成功、競合後の消失は更新拒否、新規作成時の欠損は挿入可能、一般I/Oエラーは競合として反復しないと確認した。Redisの実トランザクション、レプリケーション、障害切替は未実行。

### 設計判断とトレードオフ

本体は共有ハッシュを監視するため、別IDの変更でも競合し得る。状態は個別キーで競合範囲が違う。回数だけを増やすと混雑を増幅させる。競合、対象消失、保存結果不明を区別してから再試行を選ぶ。状態の欠落を空として処理できても、外部プロセスが停止済みとは断定できない。

### 自製品向け受入条件（提案）

| 注入する故障 | 合格条件 |
|---|---|
| 全試行で競合、最後だけ成功、更新中の削除 | 未保存の成功応答0、削除済みの経路・索引の復活0。競合は全体期限内で再試行し、対象消失は打切り。明示的な再作成は別世代とする |
| 保存確定直後に応答を失いRedisの接続先を切替 | 業務操作IDで新しい書込み先に結果を問い合わせ、確定・未確定を分ける。確定済み入力の二重起動0、証拠不足の間は起動を保留。古いレプリカの欠損だけで再作成しない |
| 本体のみ、状態のみ、索引のみ、旧ノード復帰 | 正本・世代・稼働実体を照合して修復候補を記録。回収前に現行所有者を再確認し、新世代の削除0、猶予を超えた孤立資源0。回収処理を2回走らせても結果が変わらない |

会話サービスへ転用する場合は、対象を「部屋とノードの対応」「AIジョブの所有者」「未精算の利用量」に置き換える。本番相当の隔離環境でフェイルオーバー中の失敗件数、復旧までの時間、消失・重複した操作を記録する。これは本PRの実証範囲を超える受入試験である。

**普遍原則**　保存の成功には確定した書込みが必要になる。再試行する更新には、削除済みの対象を作り直さない条件も要る。

## 証拠と検証範囲のセルフチェック

調査対象は `data/candidates/wave4_livekit-{agents,server}_{prs,commits,advisories}.json` の6ファイルと、`data/repos/livekit-agents`・`data/repos/livekit-server` のGit履歴。参照先はマージSHAに固定した。部分クローンの自動取得を無効にし、足りない差分や本文はGitHubでコミット・ファイル単位に確認した。

| 検査 | 結果 |
|---|---|
| 選定 | PR候補299件・280件、コミット候補各150件から主要12件。PE-0167〜0172はAgents、PE-0173〜0178はServer。各6件、重複なし |
| 一次証拠 | 主12件すべてでPR JSONの番号・URL・40桁のマージSHAがGitの件名・コミットと一致。親との差分にある延べ70パス（22＋48）をGitHubの当該差分と照合。各主PRの変更ファイル数・追加削除行数もJSONと一致 |
| 選別済みコミット一覧 | 主12件中7件はcommits JSONにも収録。残るAgents #8691・#8974・#8865、Server #5011・#4948はPR JSONとGit実体で確認。補助11件中7件はPR JSON、残る#6740・#7532・#4674・#4843はGitHubのPR情報でマージSHAまで確認。#6740はAdvisoryとも照合 |
| 本文とテスト | 全文を読み込んだ16ファイルはメモリ上の内容から算出したGit blob IDが固定SHAのツリーと一致。その他は対象差分または指定範囲で確認。コード抜粋13か所、行番号付き参照189か所、明記した上流テスト名38か所を照合。主12件すべてに変更された上流テストが実在する |
| 限定実行 | Python 3.14.5でAgentsの関数・抜粋をスタブと組み合わせ、32＋6＋34＋4＋5＋3＝84条件で期待値に一致。ServerはGoの条件を別に表したPythonモデルで9＋10＋5＋8＋5＋5＝42条件に一致。後者は仕様の読み方の点検でありGo実装の合格数には含めない |
| 未確認 | 上流pytest・Goテスト・race検出器・実ブラウザ間のWebRTC・実プロバイダ・Redisクラスタ切替・実負荷・請求書突合は未実施。実環境の遅延、回収時間、課金、アプリの公開可否は判定していない |

### 複合試験の例（自製品案・未実施）

一通話の中で「顧客が予約を変更した直後に訂正する」ケースを再現する。自動テストでは外部予約APIと課金先を模擬し、次の箇所に処理を一時停止できるフックを設ける。

1. 外部APIで操作Aを確定し、応答だけを遅らせる。エージェントの説明中に利用者が割り込み、次のSTT確定を投入する。
2. シグナリングを切り、予約結果を到着させる。旧音声をキューに残した状態で、別参加者の購読を剥奪し、ゲートウェイとワーカーに停止を要求する。
3. 接続先を交代し、古いping、旧世代の完了通知、同じ使用量通知を遅れて流す。新しい接続が正しい名簿と確定履歴を得るまでの時間を記録する。
4. **合格条件**は操作Aの実行と確定結果が各1件、旧音声の再投入と剥奪後に生成された対象データの配送が各0件、AIの有効な送出元が最大1、実試行別の計上額が模擬明細と一致すること。最後に切断し、期限を超える未回収資源がないことまで検査する。

## Pingo AI 型の低遅延AI音声会話アプリを本番で壊さないための設計チェックリスト（10項目）

以下は自製品のリリース判定用。未実施のためチェックは空欄とした。各行の実コードは検討の根拠であり、提案した対策がすべて上流に実装済みという意味ではない。

- [ ] **01　割り込みの確定と音声停止**　相づちでは再開し、本当の割り込みでは旧世代の新規再生0、最新の履歴で採用する返答1件を確認する。[PE-0167](#pe-0167)・[発話完了時の再判定](https://github.com/livekit/agents/blob/47433c785b01fb9af74c77eb965307e0541871ef/livekit-agents/livekit/agents/voice/agent_activity.py#L2952-L2979)
- [ ] **02　無音の検出と代替モデル**　通信だけ続く場合に期限内で切り替える。最初のツール呼出し後の停滞、途中まで話した後の障害、全候補失敗も別々に試す。[PE-0168](#pe-0168)・[初出力期限](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/livekit-agents/livekit/agents/llm/fallback_adapter.py#L259-L279)・[出力後の再試行制御](https://github.com/livekit/agents/blob/d4fb363a7e475b45eb3bee99c39a9227abb69610/livekit-agents/livekit/agents/llm/fallback_adapter.py#L416-L424)
- [ ] **03　プロバイダ交代と障害ログ**　語尾、合成中の一文、送信中の追加発話をそれぞれ保護し、失敗した接続の再貸出とダミー鍵のログ出力を0にする。[PE-0169](#pe-0169)・[STT切替](https://github.com/livekit/agents/blob/d5e9e5cb19faba9bafa05717bfc5b89395656b47/livekit-agents/livekit/agents/inference/stt.py#L1152-L1163)・[TTS接続破棄](https://github.com/livekit/agents/blob/2e3ce9e543cf9ec5b61e591cbae86b3f1bf11bc7/livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py#L379-L392)・[例外記録](https://github.com/livekit/agents/blob/6630de03404c2941cfafc8a27d6b69c02491fbfb/livekit-agents/livekit/agents/utils/connection_pool.py#L185-L192)
- [ ] **04　消費量と停止条件**　接続秒・音声秒・トークンを試行ごとに照合する。無音PCM、切断忘れ、利用枠の同時取得で、上限を超す新規処理を開始しない。[PE-0170](#pe-0170)・[送信後の計上](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py#L660-L665)・[モデル別集計](https://github.com/livekit/agents/blob/07df304553dece8f2b36c0fc9860a3bcd7ad3dc7/livekit-agents/livekit/agents/metrics/usage.py#L204-L258)
- [ ] **05　ワーカーの負荷と終了**　予約枠を含めて受付を絞り、停止時は新規受付停止、待機取消、実行中の回収、期限超過時の処理を確認する。[PE-0171](#pe-0171)・[実効負荷](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/worker.py#L1600-L1626)・[Drain](https://github.com/livekit/agents/blob/bc7d9ff67b57801bd5facff8ad01ea4d722901e6/livekit-agents/livekit/agents/worker.py#L1012-L1040)
- [ ] **06　ツール呼出しの確定**　実行・結果配送・読み上げを分け、照会で結果不明を解消する。再接続しても同一の業務操作を重複確定しない。[PE-0172](#pe-0172)・[結果反映と応答判定](https://github.com/livekit/agents/blob/8a212d0b865951bcc72e5ea0eaf1a25a13ee1133/livekit-agents/livekit/agents/voice/agent_activity.py#L4989-L5009)
- [ ] **07　退出と権限剥奪**　管理操作後に旧資格、既存の音声とデータ、登録途中の購読を確認する。失効情報の保存失敗も監視する。[PE-0173](#pe-0173)・[PE-0174](#pe-0174)・[失効結果](https://github.com/livekit/livekit/blob/fdf40b94a3c03286b2c349b21da9deacde923f68/pkg/service/roomservice.go#L265-L277)・[登録後の再確認](https://github.com/livekit/livekit/blob/04f7cb71e3eed5264c773841a910f1ebe8227b90/pkg/rtc/subscriptionmanager.go#L1171-L1176)
- [ ] **08　Resumeの整合性**　再送の欠落・重複・逆順・履歴消失を試し、SIDごとの名簿と配信を正本に収束させる。音声復帰まで計測する。[PE-0175](#pe-0175)・[切断の再送範囲](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/rtc/participant_signal.go#L290-L322)・[旧SIDの除外](https://github.com/livekit/livekit/blob/347e639f46a13d56b7fbc1f78cafc5e01fad0efe/pkg/rtc/room.go#L1424-L1428)
- [ ] **09　再接続の集中とリーク**　再試行を分散し、受付と同時実行に上限を置く。購読漏れ、再入ロック、最初の信号を待ち続ける処理が残らない。[PE-0176](#pe-0176)・[キュー超過時の全件照合](https://github.com/livekit/livekit/blob/b955b799531b7972606ca3de99b9cd97a0ae4461/pkg/rtc/subscriptionmanager.go#L741-L765)・[中継待ちの期限](https://github.com/livekit/livekit/blob/dcd08bec63db8de0067edc4a6e2488aeed5b2e08/pkg/service/signal.go#L137-L146)
- [ ] **10　ノード障害とRedis復旧**　所有世代を照合し、古いタイマーや遅延更新で新しい参加者を消さない。未確定の保存を成功表示せず、孤立した資源を回収する。[PE-0177](#pe-0177)・[PE-0178](#pe-0178)・[タイマーの同一性](https://github.com/livekit/livekit/blob/db082fbd2671b49ca23b5176e0c676ea9f7e70de/pkg/rtc/participant.go#L2892-L2908)・[競合の上限](https://github.com/livekit/livekit/blob/b50c7f09cf75c517654d8fb9c6712004aba6c53c/pkg/service/redisstore.go#L612-L624)

## HTTP API設計と長寿命リアルタイム音声設計の決定的な5つの違い

比較対象は一般的な短い要求・応答型のHTTP API。HTTPストリーミングや非同期ジョブにも、右側の設計が必要になる場合がある。

| 観点 | 短いHTTP API | 長寿命の音声・双方向通信 | 判定に使う証拠 |
|---|---|---|---|
| 1　成功の単位 | 応答コード、本文、処理結果 | 接続後も音声入力・推論・初音・再生完了が別々に停滞する。利用者が聞いたところまで追う | [PE-0168](#pe-0168)・[PE-0169](#pe-0169)　最初の有効出力と初音の差 |
| 2　取消と副作用 | 1要求の結果を操作IDで照会する | 話を止めても既に確定したツール結果は残る。次の応答へ渡すものと破棄する音を分ける | [PE-0167](#pe-0167)・[PE-0172](#pe-0172)　旧音声0、業務確定1 |
| 3　認可の寿命 | 要求を受けるたびに資格を検証できる | 接続後にも権限が変化する。配信中・登録中・再入室の全経路に反映する | [PE-0173](#pe-0173)・[PE-0174](#pe-0174)　剥奪後の配送と旧資格での再開 |
| 4　再試行と整合 | 同じ操作の重複を抑え、最新状態を取得する | 両方向で進み具合が異なる。見逃した更新を再送し、欠損時は完全同期する。多数の再開も同時に起こる | [PE-0175](#pe-0175)・[PE-0176](#pe-0176)　名簿差分、再試行ピーク、待ち時間 |
| 5　資源と原価 | 要求の完了や期限を区切りに解放する | 無音中や片側の切断後もWS・推論・購読・タイマー・予約枠が残り得る。所有者の交代と精算を完了条件に含める | [PE-0170](#pe-0170)・[PE-0171](#pe-0171)・[PE-0177](#pe-0177)・[PE-0178](#pe-0178)　残留資源、未精算量、旧所有者の書込み |
