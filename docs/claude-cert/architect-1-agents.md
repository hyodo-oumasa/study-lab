# Architect 分野 1：エージェントの設計と協調

[Claude Certified Architect – Foundations](./architect) の出題分野 1「エージェントの設計と協調（Agentic Architecture & Orchestration）」の解説です。比重は 27%（60 問のうち約 16 問）で、5 つの出題分野の中でいちばん大きい分野です。

このページは、課題 1.1 の一部（ツールの結果の返し方、`stop_reason` の値ごとの対処）、課題 1.2 の一部（足りないところを調べ直す流れ、毎回全部の担当を通さないこと）、課題 1.3 の一部（任せるための前提、サブエージェントが受け取る情報と渡し方、並列の起動と前提のそろえ方、手順ではなく目的と基準を渡すこと）、課題 1.4 と 1.5 の一部（手順を仕組みで守る、止める時点を条件が決まる時点に合わせる、人への引き継ぎで渡すもの）、課題 1.6（作業の分け方の選び方）、課題 1.7（セッションの状態、再開、分岐）を書いています。ほかの課題は、問題演習で出てきたものから順に足します。

## この出題分野の課題

| 課題 | 内容 | 関係するページ |
|---|---|---|
| 1.1 | エージェントループを設計して、実装する | このページ（一部） |
| 1.2 | 調整役とサブエージェントで、複数のエージェントを協調させる | このページ（一部） |
| 1.3 | サブエージェントの呼び出し、情報の渡し方、起動の設定をする | このページ（一部） |
| 1.4 | 手順の強制と、人への引き継ぎを組み込んだ、複数手順のワークフローを作る | このページ（一部） |
| 1.5 | Agent SDK のフックで、ツールの呼び出しの横取りと、データの整形を行う | このページ（一部） |
| 1.6 | 複雑なワークフローのために、作業の分け方の方針を決める | このページ |
| 1.7 | セッションの状態、再開、分岐を管理する | このページ |

## 英語と日本語の用語

| 英語 | このサイトでの日本語 | 意味 |
|---|---|---|
| Agent SDK | Agent SDK | Claude を使ったエージェントを、プログラムで作るための道具（Claude Agent SDK） |
| coordinator | 調整役 | 仕事を分けて、サブエージェントに任せるエージェント |
| subagent | サブエージェント | 調整役から、仕事の一部を任される別の Claude |
| synthesis | 統合 | 複数の担当が調べた結果を、1 つの筋の通った内容にまとめること |
| coverage / gap | 網羅性 / 抜け | 調べるべきことを、どれだけ調べられたか / 調べられていないところ |
| iterative refinement loop | 反復的な改善ループ | 結果を見て、足りないところを調べ直し、まとめ直す流れを、十分になるまでくり返すこと |
| agentic loop | エージェントループ | Claude にリクエストを送り、頼まれたツールを実行して結果を返す、という往復を、Claude の答えが終わるまで繰り返す仕組み |
| model-driven decision-making | モデル主導の意思決定 | ツールの結果を読んだ Claude が、次に呼ぶツールを自分で選ぶこと。前もって決めた決定木やツールの実行順と対になる |
| Managed Agents | Managed Agents | エージェントのループとツールの実行を、Anthropic のサーバー側で動かしてもらう仕組み（ベータ）。試験ガイドにはない |
| message / `role` | メッセージ / 役割 | 会話の 1 回分の発言。`role` が `user`（アプリケーションの側）か `assistant`（Claude）かで、だれの発言かを表す |
| content block | ブロック | 1 つのメッセージの中身（`content`）に並ぶ部品。`text`、`tool_use`、`tool_result` などがある |
| `stop_reason` | （止まった理由） | Claude の応答が止まった理由。`"tool_use"` はツールの実行を頼んで止まったこと、`"end_turn"` は答えが終わったことを表す |
| client tool / server tool | クライアントツール / サーバーツール | クライアントツールは、自分のアプリケーションの側で実行するツール。サーバーツールは、Web 検索やコードの実行のように、Anthropic のサーバーの中で実行されるツール |
| `pause_turn` | （一時停止） | サーバーツールのくり返しが上限に来て、応答がいったん止まったことを表す `stop_reason` |
| `tool_use` / `tool_result` | （ツールを使う依頼 / ツールの結果） | `tool_use` は Claude の「このツールを、この引数で呼んで」という依頼。`tool_result` は、アプリケーションが実行した結果 |
| `tool_use_id` | （依頼の番号） | `tool_result` に書く、対応する `tool_use` の `id`。どの依頼への結果かを結び付ける |
| parallel tool use | 並列のツール呼び出し | Claude が 1 つの応答で、複数の `tool_use` を返すこと |
| Agent tool（Task tool） | Agent ツール | 調整役が、サブエージェントを起動して仕事を任せるためのツール。以前は Task という名前だった |
| `AgentDefinition` | （サブエージェントの定義） | サブエージェントごとの `description`（いつ任せるか）、プロンプト、使えるツールなどをまとめた設定 |
| system prompt | システムプロンプト | 会話の前に置かれ、会話の間ずっと効く指示。`AgentDefinition` の `prompt` は、そのサブエージェントのシステムプロンプトになる |
| Agent tool prompt | Agent ツールのプロンプト | 調整役が Agent ツールを呼ぶときに書く、今回の仕事の中身。任せるたびに変わる |
| forked subagent | fork のサブエージェント | 新しい会話から始めず、調整役のそれまでの会話をコピーして始まるサブエージェント |
| metadata | メタデータ | 中身についての情報。出典の URL、文書名、ページ番号など |
| turn | ターン | エージェントループの 1 周。Claude がツールを呼び、その結果が Claude に返るまで。最後の、ツールを呼ばない応答も 1 ターンに数える |
| `max_turns` / `max_budget_usd` | （ターン数の上限 / 費用の上限） | Agent SDK のオプション。どちらかに達すると、SDK がループを止める。既定は無制限 |
| `ResultMessage` / `subtype` | （結果のメッセージ / 終わり方の種類） | Agent SDK がループの最後に返すメッセージと、その終わり方。`success`、`error_max_turns`、`error_max_budget_usd` など |
| hook | フック | ツールの実行の前や後など、決まった時点で自動的に動く処理。Claude の判断とは関係なく動く |
| `PreToolUse` / `PostToolUse` | （実行前のフック / 実行後のフック） | `PreToolUse` はツールが動く前、`PostToolUse` は動いた後に動く |
| allow / ask / deny rules | 権限のルール | ツールの呼び出しを、確認なしで通す（allow）、確認に回す（ask）、止める（deny）と決めておく設定。ツールの名前と引数の形で照合する |
| `canUseTool` | （確認のコールバック） | 権限のどの段でも決まらなかったツールの呼び出しについて、許すかどうかを決める自分の関数。前の段で承認された呼び出しは届かない |
| prerequisite gate | 前提条件のゲート | 先に済ませるべき手順が終わるまで、次のツールを通さない仕組み |
| escalation / handoff | エスカレーション / 引き継ぎ | エージェントが自分では対応できない件を、人の担当者に回すこと / 回すときに、それまでに分かったことを渡すこと |
| deterministic / probabilistic | 決定論的 / 確率的 | いつも必ず同じように守られるか、たいていは守られるが外れることもあるか |
| session | セッション | 1 つの会話の流れ。やり取りの履歴は、ツールの結果も含めて保存され、あとで続きから始められる |
| session ID | セッション ID | セッションを見分けるための番号。再開や分岐のときに指定する。保存された会話の記録を指すだけなので、記録がなくなれば使えない |
| session store | セッションストア | Agent SDK で、会話の記録を自分で用意した保存先にも書くしくみ。別のマシンからでも再開できるようになる |
| continue | （直近の続き） | 今のフォルダで、いちばん新しいセッションを続けること。ID は要らない |
| resume | 再開 | ID や名前を指定して、そのセッションを続けること。履歴をすべて持ったまま始まる |
| fork（`fork_session`） | 分岐 | 元のセッションの履歴をコピーして、新しいセッションを作ること。元のセッションはそのまま残る |
| tool result | ツールの結果（観測結果） | ツールを実行して得た結果。実行した時点のデータの写しで、あとでデータが変わっても自動では変わらない |
| structured summary | 構造化した要約 | 新しいセッションに渡す、項目の決まったメモ。有効な判断、捨てた判断、確かめ直すものなどを分けて書く |
| prompt chaining | プロンプトチェーン | 作業を決まった順番の小さなステップに分け、ステップごとに別々に Claude を呼び出す方法。順番はプログラムが決める |
| orchestrator-workers | オーケストレーターとワーカー | 中央のモデルが入力を見て、必要なサブタスクを決め、ワーカーに任せて結果をまとめる方法 |
| routing | ルーティング | 入力を種類に分け、種類ごとに用意した処理やプロンプトに振り分ける方法 |
| parallelization | 並列化 | 互いに関係しないサブタスクを、同時に動かす方法 |
| gate | ゲート | ステップの間に置く、途中の出力をプログラムで確かめる関門 |
| CI gate | CI ゲート | CI のステップとして置く、確認だけのスクリプト。条件を満たさなければ失敗で終わり、後ろのステップを動かさない |
| open-ended | オープンエンド | 範囲、手順、終わりが、始める前に決まっていないこと。目標は言えるが、どこまでやれば終わりか、どこから手を付けるかは、調べながら決まる |
| codebase | コードベース | 1 つのソフトウェアを作っているソースコード一式。ふつうは、テスト、設定ファイル、ビルドの設定も含める。リポジトリはコードをしまう入れ物（Git で管理する単位）で、コードベースはその中のコードの集まりそのもの |
| legacy code | レガシーコード | 長年使われてきたコード。作った人がもういない、テストや資料が少ない、どこを変えると何が壊れるか分かりにくい、といった特徴がある |
| coupling | 結合 | モジュールどうしの依存の強さ。多くのモジュールが import しているモジュールは、不具合があると影響が広く及ぶ |
| attention dilution | 注意の希薄化 | 1 つのコンテキストに多くの情報を積むと、一つひとつへの注意が薄くなること |
| static analysis / linter | 静的解析 / リンター | 静的解析は、プログラムを動かさずにソースコードを調べること。リンターは、その中で書き方の決まりとよくある誤りを見るツール |
| corpus | コーパス | 調べる対象として集めた文書の全体 |
| index / re-index | インデックス / 再インデックス | どの文書に何が書いてあるかを、検索しやすい形にまとめた表。再インデックスは、その表を作り直すこと。作り直すと、同じ検索でも結果が変わることがある |

## 1.1 エージェントループ（ツールの結果の返し方）

この節は、課題 1.1 のうち、ツールの結果を会話の履歴に足す方法と、`stop_reason` の値ごとの対処を扱います。

### 要点

- **エージェントループの 1 周は、次のとおり。** 試験ガイドの言葉では「リクエストの送信、`stop_reason` の確認、要求されたツールの実行、次の反復のための結果の返却」です。
  1. アプリケーションが、Claude にリクエストを送る。
  2. 応答の `stop_reason` を見る。`"tool_use"` ならツールの実行を頼まれているので、続ける。`"end_turn"` なら、Claude の答えが終わったので、ループを終える。
  3. アプリケーションが、頼まれたツールを実行する。
  4. 結果を会話の履歴に足して、次のリクエストを送る（1 に戻る）。
- **ツールの結果は、会話の履歴に足して返す。** Claude は、履歴に入った結果を読んで、次に何をするかを決めます。結果を要約した文章だけを新しい会話で送ると、Claude は、どの依頼に対するどの結果なのか、ツールが実行されたのかどうかが分かりません。
- **結果の返し方には、3 つの決まりがある。**
  - **役割**：`tool_result` ブロックは、`user` のメッセージに入れる。ツールを実行したのはアプリケーションなので、アプリケーションの側の発言として返します。
  - **順番**：`tool_use` を含む `assistant` のメッセージを、応答のまま履歴に残し、その直後に `tool_result` の `user` メッセージを置く。間に別のメッセージは挟めません。同じメッセージの中でも `tool_result` を先頭に並べ、文章を添えるならその後ろに置きます。文章を先に置くと、API は 400 エラーを返します。
  - **数**：1 つの応答に `tool_use` が複数あったら（並列のツール呼び出し）、すべての結果を 1 つの `user` メッセージにまとめる。`tool_use` 1 つにつき、`tool_use_id` で対応付けた `tool_result` を 1 つ返します。ツールが失敗したときも、`is_error: true` を付けて返します。
- **結果を別々の `user` メッセージに分けると、並列の呼び出しが減る。** 公式ドキュメントは、この形を誤った例として挙げ、Claude に並列の呼び出しを避けるよう「教えてしまう」と書いています。
- **並列の呼び出しを止めたいときは、設定で止める。** `tool_choice` の中に `disable_parallel_tool_use: true` を入れます。`auto` なら、1 つの応答で呼ぶツールは多くても 1 つになります。

**メッセージの中身の例**（`input` と `content` は省略）

```json
[
  {"role": "user", "content": "請求書の情報を抽出して"},
  {"role": "assistant", "content": [
    {"type": "tool_use", "id": "toolu_A", "name": "validate_invoice", "input": {}},
    {"type": "tool_use", "id": "toolu_B", "name": "validate_invoice", "input": {}}
  ]},
  {"role": "user", "content": [
    {"type": "tool_result", "tool_use_id": "toolu_A", "content": "..."},
    {"type": "tool_result", "tool_use_id": "toolu_B", "content": "..."}
  ]}
]
```

### 図で見る：並列のツール呼び出しと結果の並び

緑はアプリケーションが送る `user` のメッセージ、紫は Claude が返す `assistant` のメッセージです。アプリケーションと Claude の往復の全体は、分野 2 の[図 3](./architect-2-mcp#図で見る-ツールの往復と-tool-choice) を見てください。

<figure class="fig">
<svg viewBox="0 0 680 504" role="img" aria-labelledby="fig-parallel-title">
<title id="fig-parallel-title">並列のツール呼び出しのメッセージの並び。user の依頼、tool_use を 2 つ含む assistant の応答、tool_result を 2 つ含む 1 つの user メッセージ、次の assistant の応答の順に並ぶ</title>
<defs><marker id="fig-p1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g class="fig-teal"><rect x="40" y="40" width="600" height="44" rx="8"/><text class="fig-th" x="340" y="62" text-anchor="middle" dominant-baseline="central">① user：請求書の情報を抽出して（text）</text></g>
<line class="fig-arr" x1="340" y1="84" x2="340" y2="108" marker-end="url(#fig-p1)"/>
<g class="fig-purple"><rect x="40" y="112" width="600" height="126" rx="12"/><text class="fig-th" x="60" y="136" dominant-baseline="central">② assistant（stop_reason: "tool_use"）</text></g>
<rect class="fig-box" x="70" y="158" width="260" height="56" rx="8"/><text class="fig-th" x="200" y="176" text-anchor="middle" dominant-baseline="central">tool_use：validate_invoice</text><text class="fig-ts" x="200" y="196" text-anchor="middle" dominant-baseline="central">id: toolu_A</text>
<rect class="fig-box" x="350" y="158" width="260" height="56" rx="8"/><text class="fig-th" x="480" y="176" text-anchor="middle" dominant-baseline="central">tool_use：validate_invoice</text><text class="fig-ts" x="480" y="196" text-anchor="middle" dominant-baseline="central">id: toolu_B</text>
<line class="fig-arr" x1="340" y1="238" x2="340" y2="262" marker-end="url(#fig-p1)"/>
<g class="fig-teal"><rect x="40" y="266" width="600" height="126" rx="12"/><text class="fig-th" x="60" y="290" dominant-baseline="central">③ user（結果は 1 つのメッセージにまとめる）</text></g>
<rect class="fig-box" x="70" y="312" width="170" height="56" rx="8"/><text class="fig-th" x="155" y="330" text-anchor="middle" dominant-baseline="central">tool_result</text><text class="fig-ts" x="155" y="350" text-anchor="middle" dominant-baseline="central">tool_use_id: toolu_A</text>
<rect class="fig-box" x="255" y="312" width="170" height="56" rx="8"/><text class="fig-th" x="340" y="330" text-anchor="middle" dominant-baseline="central">tool_result</text><text class="fig-ts" x="340" y="350" text-anchor="middle" dominant-baseline="central">tool_use_id: toolu_B</text>
<rect class="fig-box" x="440" y="312" width="170" height="56" rx="8" stroke-dasharray="4 3"/><text class="fig-th" x="525" y="330" text-anchor="middle" dominant-baseline="central">text（任意）</text><text class="fig-ts" x="525" y="350" text-anchor="middle" dominant-baseline="central">置くなら最後</text>
<line class="fig-arr" x1="340" y1="392" x2="340" y2="416" marker-end="url(#fig-p1)"/>
<g class="fig-purple"><rect x="40" y="420" width="600" height="44" rx="8"/><text class="fig-th" x="340" y="442" text-anchor="middle" dominant-baseline="central">④ assistant：検証の結果を見て、次の抽出に進む</text></g>
</svg>
<figcaption>図 1　並列のツール呼び出しのメッセージの並び。② の <code>tool_use</code> 2 つと、③ の <code>tool_result</code> 2 つが、同じ id で 1 対 1 に結び付く。② を応答のまま履歴に残し、③ をその直後に置く。</figcaption>
</figure>

<figure class="fig">
<svg viewBox="0 0 680 540" role="img" aria-labelledby="fig-wrong-title">
<title id="fig-wrong-title">tool_result の返し方の比較。正しい形は、結果 2 つを 1 つの user メッセージで返す。誤った形は、user を分ける、assistant に入れる、要約の文章を先に送る、tool_use を履歴から捨てて要約だけで始める</title>
<text class="fig-th" x="40" y="48">正しい形：結果 2 つを、1 つの user メッセージで返す</text>
<g class="fig-purple"><rect x="40" y="60" width="180" height="56" rx="8"/><text class="fig-th" x="130" y="78" text-anchor="middle" dominant-baseline="central">assistant</text><text class="fig-ts" x="130" y="98" text-anchor="middle" dominant-baseline="central">tool_use ×2</text></g>
<g class="fig-teal"><rect x="240" y="60" width="180" height="56" rx="8"/><text class="fig-th" x="330" y="78" text-anchor="middle" dominant-baseline="central">user</text><text class="fig-ts" x="330" y="98" text-anchor="middle" dominant-baseline="central">result A・result B</text></g>
<text class="fig-th" x="40" y="148">誤り：結果ごとに user を分ける（並列の呼び出しが減る）</text>
<g class="fig-purple"><rect x="40" y="160" width="180" height="56" rx="8"/><text class="fig-th" x="130" y="178" text-anchor="middle" dominant-baseline="central">assistant</text><text class="fig-ts" x="130" y="198" text-anchor="middle" dominant-baseline="central">tool_use ×2</text></g>
<g class="fig-teal"><rect x="240" y="160" width="180" height="56" rx="8"/><text class="fig-th" x="330" y="178" text-anchor="middle" dominant-baseline="central">user</text><text class="fig-ts" x="330" y="198" text-anchor="middle" dominant-baseline="central">result A</text></g>
<g class="fig-teal"><rect x="440" y="160" width="180" height="56" rx="8" stroke-dasharray="4 3"/><text class="fig-th" x="530" y="178" text-anchor="middle" dominant-baseline="central">user</text><text class="fig-ts" x="530" y="198" text-anchor="middle" dominant-baseline="central">result B</text></g>
<text class="fig-th" x="40" y="248">誤り：結果を assistant に入れる（役割が逆）</text>
<g class="fig-purple"><rect x="40" y="260" width="180" height="56" rx="8"/><text class="fig-th" x="130" y="278" text-anchor="middle" dominant-baseline="central">assistant</text><text class="fig-ts" x="130" y="298" text-anchor="middle" dominant-baseline="central">tool_use ×2</text></g>
<g class="fig-purple"><rect x="240" y="260" width="180" height="56" rx="8" stroke-dasharray="4 3"/><text class="fig-th" x="330" y="278" text-anchor="middle" dominant-baseline="central">assistant</text><text class="fig-ts" x="330" y="298" text-anchor="middle" dominant-baseline="central">result A・result B</text></g>
<text class="fig-th" x="40" y="348">誤り：要約の文章を先に送る（結果の前に挟めない）</text>
<g class="fig-purple"><rect x="40" y="360" width="180" height="56" rx="8"/><text class="fig-th" x="130" y="378" text-anchor="middle" dominant-baseline="central">assistant</text><text class="fig-ts" x="130" y="398" text-anchor="middle" dominant-baseline="central">tool_use ×2</text></g>
<g class="fig-teal"><rect x="240" y="360" width="180" height="56" rx="8" stroke-dasharray="4 3"/><text class="fig-th" x="330" y="378" text-anchor="middle" dominant-baseline="central">user</text><text class="fig-ts" x="330" y="398" text-anchor="middle" dominant-baseline="central">要約の文章</text></g>
<g class="fig-teal"><rect x="440" y="360" width="180" height="56" rx="8"/><text class="fig-th" x="530" y="378" text-anchor="middle" dominant-baseline="central">user</text><text class="fig-ts" x="530" y="398" text-anchor="middle" dominant-baseline="central">result A・result B</text></g>
<text class="fig-th" x="40" y="448">誤り：要約だけで新しく始める（対応が消える）</text>
<rect class="fig-box" x="40" y="460" width="180" height="56" rx="8" stroke-dasharray="4 3"/><text class="fig-th" x="130" y="478" text-anchor="middle" dominant-baseline="central">（tool_use なし）</text><text class="fig-ts" x="130" y="498" text-anchor="middle" dominant-baseline="central">履歴から消えた</text>
<g class="fig-teal"><rect x="240" y="460" width="180" height="56" rx="8"/><text class="fig-th" x="330" y="478" text-anchor="middle" dominant-baseline="central">user</text><text class="fig-ts" x="330" y="498" text-anchor="middle" dominant-baseline="central">要約の文章だけ</text></g>
</svg>
<figcaption>図 2　<code>tool_result</code> の返し方の比較。点線の箱が、決まりを破っている場所。</figcaption>
</figure>

### 試験での見分け方

ツールの結果の返し方を問う問題では、`tool_use` を含む応答の次に何が来るかだけを見ます。

1. `tool_use` を含む `assistant` の応答が、履歴に残っているか。残っていなければ、結果を対応付けられない。
2. 次のメッセージは `user` か。`assistant` なら、役割の誤り。
3. 先頭は `tool_result` か。要約などの文章が先に来ていたら、順番の誤り。
4. 結果は 1 つのメッセージにまとまっているか。分かれていたら、数の誤り。

### 紛らわしいもの

- **結果を文章で補足すること自体は、誤りではない。** 誤りなのは、置き場所です。文章は、`tool_result` と同じ `user` メッセージの、`tool_result` の後ろに置きます。
- **`tool_use_id` で対応付けても、`assistant` のメッセージに入れたら誤り。** 対応付けと役割は、別の決まりです。
- **ループを終える合図は、`stop_reason` で判断する。** 試験ガイドは、次のやり方を避けるべきものとして挙げています。
  - Claude の文章に「完了しました」などの言葉があるかを読み取って、終わりを判断する
  - 決めた回数でループを打ち切ることを、主な止め方にする
  - 応答に文章が含まれているかどうかで、完了を判断する

### 次に呼ぶツールは、結果を読んだ Claude が決める

家電の修理を受け付けるエージェントで見ます（説明のための例です）。使えるツールは、保証を調べる `check_warranty`、無償の修理を手配する `book_free_repair`、有償の見積もりを出す `quote_paid_repair`、担当者に引き継ぐ `escalate_to_staff` です。`check_warranty` を呼んだところ、保証が 2 週間前に切れていたと分かりました。

次にどのツールを呼ぶかは、次のように決まります。

1. アプリケーション（Agent SDK なら SDK）が、保証の結果を `tool_result` として会話の履歴に足し、次のリクエストを送る。
2. Claude が、履歴の中の結果、システムプロンプトの方針、各ツールの説明を読んで、次に呼ぶツールを選ぶ。

試験ガイドの 1.1 は、これを「モデル主導の意思決定」と呼び、事前に決めた決定木やツールの実行順と区別しています。次の 3 つは、どれも次のツールを決めるものではありません。

- **決定木**：属性ごとに呼ぶツールを、コードで前もって決めておく作りです。決めているのはプログラムで、Claude に判断させる部分がありません。
- **最初に立てた手順**：手順を立てた時点では、保証の結果はまだ分かりません。途中で分かったことを、次の判断に使えません。
- **ツールの定義の並び順**：渡す一覧の順番にすぎません。Claude は、各ツールの説明と会話の内容から選びます。

#### 決定木が合う場面もある

返金の上限のように必ず守らせる決まりは、Claude の判断に任せず、フックなどのコードで止めます（[1.4・1.5](#_1-4・1-5-手順を仕組みで守る)）。実際のエージェントでは、どのツールを呼ぶかは Claude が選び、越えてはいけない線はコードで止める、という組み合わせにします。

試験では、問いの言葉で読み分けます。「ループの中で、次がどう決まるか」を問うていれば、モデル主導が答えです。「必ず守らせるには」を問うていれば、コードでの強制が答えです。

### ツールの定義と実装は、どこにあるか

ツールは、**定義**と**実装**の 2 つに分かれます。

- **定義**：名前、説明、入力のスキーマ。依頼に載せて Claude に届けます。Claude がツールについて知ることができるのは、定義だけです。
- **実装**：ツールの中身（処理の関数）。自分のプログラムの中で動き、Claude からは見えません。外部のシステムを呼ぶのも、結果を登録するのも、実装です。

経費の明細を登録するエージェントで見ます（説明のための例です）。ツール `submit_expense_items` の実装は、社内の経費の検証を呼び、通った明細だけを経費システムに登録します。図の番号は、次の流れを表します。

1. 依頼を送る。ツールの定義と、それまでの履歴を載せる
2. Claude が `tool_use` を返す（このツールを、この引数で呼びたい）
3. 実装に引数を渡す
4. 実装が、明細を社内の検証にかける
5. 合格か、拒否と理由かが返る
6. 合格なら、経費システムに登録する
7. 実装が結果を返す。拒否なら、失敗であることと、明細ごとの理由
8. 7 を `tool_result` にして、次の依頼で Claude に届ける（拒否なら `is_error: true`）

<figure class="fig">
<svg viewBox="0 0 680 476" role="img" aria-labelledby="fig-place1-title">
<title id="fig-place1-title">Messages API で組む場合のツールの置き場所。ツールの定義、ループ、ツールの実装は、どれも自分のプログラムの中にある。Claude には定義と履歴だけが届く。実装が社内の検証を呼び、合格した明細を経費システムに登録する</title>
<defs><marker id="fig-pl1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g class="fig-purple"><rect x="25" y="190" width="130" height="56" rx="8"/><text class="fig-th" x="90" y="209" text-anchor="middle" dominant-baseline="central">Claude</text><text class="fig-ts" x="90" y="227" text-anchor="middle" dominant-baseline="central">定義と履歴だけ見る</text></g>
<g class="fig-teal"><rect x="230" y="50" width="260" height="306" rx="16"/><text class="fig-th" x="250" y="78">自分のプログラム</text></g>
<rect class="fig-box" x="248" y="100" width="224" height="56" rx="8"/><text class="fig-th" x="360" y="119" text-anchor="middle" dominant-baseline="central">ツールの定義</text><text class="fig-ts" x="360" y="137" text-anchor="middle" dominant-baseline="central">名前・説明・入力のスキーマ</text>
<rect class="fig-box" x="248" y="190" width="224" height="56" rx="8"/><text class="fig-th" x="360" y="209" text-anchor="middle" dominant-baseline="central">ループ</text><text class="fig-ts" x="360" y="227" text-anchor="middle" dominant-baseline="central">依頼と tool_result を作る</text>
<rect class="fig-box" x="248" y="280" width="224" height="56" rx="8"/><text class="fig-th" x="360" y="299" text-anchor="middle" dominant-baseline="central">ツールの実装</text><text class="fig-ts" x="360" y="317" text-anchor="middle" dominant-baseline="central">submit_expense_items</text>
<g class="fig-gray"><rect x="530" y="280" width="110" height="56" rx="8"/><text class="fig-th" x="585" y="299" text-anchor="middle" dominant-baseline="central">社内の検証</text><text class="fig-ts" x="585" y="317" text-anchor="middle" dominant-baseline="central">規程で判定</text></g>
<g class="fig-gray"><rect x="530" y="390" width="110" height="56" rx="8"/><text class="fig-th" x="585" y="409" text-anchor="middle" dominant-baseline="central">経費システム</text><text class="fig-ts" x="585" y="427" text-anchor="middle" dominant-baseline="central">合格した明細</text></g>
<line class="fig-arr" x1="360" y1="156" x2="360" y2="186" marker-end="url(#fig-pl1)"/>
<line class="fig-arr" x1="246" y1="205" x2="159" y2="205" marker-end="url(#fig-pl1)"/>
<line class="fig-arr" x1="157" y1="232" x2="244" y2="232" marker-end="url(#fig-pl1)"/>
<line class="fig-arr" x1="325" y1="246" x2="325" y2="276" marker-end="url(#fig-pl1)"/>
<line class="fig-arr" x1="395" y1="280" x2="395" y2="250" marker-end="url(#fig-pl1)"/>
<line class="fig-arr" x1="472" y1="298" x2="526" y2="298" marker-end="url(#fig-pl1)"/>
<line class="fig-arr" x1="530" y1="320" x2="476" y2="320" marker-end="url(#fig-pl1)"/>
<path class="fig-arr" d="M 440 336 L 440 418 L 526 418" fill="none" marker-end="url(#fig-pl1)"/>
<circle class="fig-box" cx="180" cy="182" r="12"/><text class="fig-th" x="180" y="182" text-anchor="middle" dominant-baseline="central">1</text>
<circle class="fig-box" cx="208" cy="182" r="12"/><text class="fig-th" x="208" y="182" text-anchor="middle" dominant-baseline="central">8</text>
<circle class="fig-box" cx="194" cy="256" r="12"/><text class="fig-th" x="194" y="256" text-anchor="middle" dominant-baseline="central">2</text>
<circle class="fig-box" cx="305" cy="262" r="12"/><text class="fig-th" x="305" y="262" text-anchor="middle" dominant-baseline="central">3</text>
<circle class="fig-box" cx="505" cy="276" r="12"/><text class="fig-th" x="505" y="276" text-anchor="middle" dominant-baseline="central">4</text>
<circle class="fig-box" cx="505" cy="342" r="12"/><text class="fig-th" x="505" y="342" text-anchor="middle" dominant-baseline="central">5</text>
<circle class="fig-box" cx="485" cy="398" r="12"/><text class="fig-th" x="485" y="398" text-anchor="middle" dominant-baseline="central">6</text>
<circle class="fig-box" cx="415" cy="262" r="12"/><text class="fig-th" x="415" y="262" text-anchor="middle" dominant-baseline="central">7</text>
</svg>
<figcaption>図 3　Messages API で組む場合。定義、ループ、実装は、どれも自分で書く。Claude と社内の検証は直接つながらず、すべて自分のプログラムを通る。</figcaption>
</figure>

<figure class="fig">
<svg viewBox="0 0 680 476" role="img" aria-labelledby="fig-place2-title">
<title id="fig-place2-title">Agent SDK で組む場合のツールの置き場所。自分のアプリの中で Agent SDK がループを回し、tool_result を作る。自分が書くのは @tool のツールで、定義と処理の関数を一緒に書く。処理の関数が社内の検証を呼び、拒否なら is_error と理由を返す</title>
<defs><marker id="fig-pl2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g class="fig-purple"><rect x="25" y="190" width="130" height="56" rx="8"/><text class="fig-th" x="90" y="209" text-anchor="middle" dominant-baseline="central">Claude</text><text class="fig-ts" x="90" y="227" text-anchor="middle" dominant-baseline="central">定義と履歴だけ見る</text></g>
<g class="fig-teal"><rect x="230" y="50" width="260" height="306" rx="16"/><text class="fig-th" x="250" y="78">自分のアプリ</text></g>
<text class="fig-ts" x="360" y="108" text-anchor="middle">自分で書くのは、下のツールだけ</text>
<text class="fig-ts" x="360" y="128" text-anchor="middle">（灰色は、用意されたもの）</text>
<g class="fig-gray"><rect x="248" y="160" width="224" height="86" rx="8"/><text class="fig-th" x="360" y="186" text-anchor="middle" dominant-baseline="central">Agent SDK</text><text class="fig-ts" x="360" y="206" text-anchor="middle" dominant-baseline="central">ループを回す</text><text class="fig-ts" x="360" y="226" text-anchor="middle" dominant-baseline="central">tool_result を作って返す</text></g>
<rect class="fig-box" x="248" y="280" width="224" height="56" rx="8"/><text class="fig-th" x="360" y="299" text-anchor="middle" dominant-baseline="central">ツール（@tool）</text><text class="fig-ts" x="360" y="317" text-anchor="middle" dominant-baseline="central">定義と処理の関数を一緒に</text>
<g class="fig-gray"><rect x="530" y="280" width="110" height="56" rx="8"/><text class="fig-th" x="585" y="299" text-anchor="middle" dominant-baseline="central">社内の検証</text><text class="fig-ts" x="585" y="317" text-anchor="middle" dominant-baseline="central">規程で判定</text></g>
<g class="fig-gray"><rect x="530" y="390" width="110" height="56" rx="8"/><text class="fig-th" x="585" y="409" text-anchor="middle" dominant-baseline="central">経費システム</text><text class="fig-ts" x="585" y="427" text-anchor="middle" dominant-baseline="central">合格した明細</text></g>
<line class="fig-arr" x1="246" y1="205" x2="159" y2="205" marker-end="url(#fig-pl2)"/>
<line class="fig-arr" x1="157" y1="232" x2="244" y2="232" marker-end="url(#fig-pl2)"/>
<line class="fig-arr" x1="325" y1="246" x2="325" y2="276" marker-end="url(#fig-pl2)"/>
<line class="fig-arr" x1="395" y1="280" x2="395" y2="250" marker-end="url(#fig-pl2)"/>
<line class="fig-arr" x1="472" y1="298" x2="526" y2="298" marker-end="url(#fig-pl2)"/>
<line class="fig-arr" x1="530" y1="320" x2="476" y2="320" marker-end="url(#fig-pl2)"/>
<path class="fig-arr" d="M 440 336 L 440 418 L 526 418" fill="none" marker-end="url(#fig-pl2)"/>
<circle class="fig-box" cx="180" cy="182" r="12"/><text class="fig-th" x="180" y="182" text-anchor="middle" dominant-baseline="central">1</text>
<circle class="fig-box" cx="208" cy="182" r="12"/><text class="fig-th" x="208" y="182" text-anchor="middle" dominant-baseline="central">8</text>
<circle class="fig-box" cx="194" cy="256" r="12"/><text class="fig-th" x="194" y="256" text-anchor="middle" dominant-baseline="central">2</text>
<circle class="fig-box" cx="305" cy="262" r="12"/><text class="fig-th" x="305" y="262" text-anchor="middle" dominant-baseline="central">3</text>
<circle class="fig-box" cx="505" cy="276" r="12"/><text class="fig-th" x="505" y="276" text-anchor="middle" dominant-baseline="central">4</text>
<circle class="fig-box" cx="505" cy="342" r="12"/><text class="fig-th" x="505" y="342" text-anchor="middle" dominant-baseline="central">5</text>
<circle class="fig-box" cx="485" cy="398" r="12"/><text class="fig-th" x="485" y="398" text-anchor="middle" dominant-baseline="central">6</text>
<circle class="fig-box" cx="415" cy="262" r="12"/><text class="fig-th" x="415" y="262" text-anchor="middle" dominant-baseline="central">7</text>
</svg>
<figcaption>図 4　Agent SDK で組む場合。ループと tool_result の組み立ては SDK が行う。自分で書くのは、定義と処理の関数を一緒に書いたツールだけ。拒否なら、処理の関数が is_error と理由を返す。</figcaption>
</figure>

#### Messages API と Agent SDK で、同じところと違うところ

図 3 と図 4 は、同じ流れです。公式ドキュメント（How the agent loop works）は、Agent SDK のループを、Claude がプロンプト、システムプロンプト、ツールの定義、会話の履歴を受け取り、ツールの呼び出しを求め、SDK が実行して結果を返す、のくり返しとして説明しています。

**同じところ（Claude から見たやり取り）**

- Claude は、定義と履歴を受け取り、`tool_use` を返し、`tool_result` を受け取るだけです。相手が SDK か、自分で書いたループかを区別しません。
- Claude はツールを実行しません。実行するのは、自分のプログラムか SDK です。
- そのため、ツールの説明の書き方、エラーの返し方（分野 2 の [2.2](./architect-2-mcp#_2-2-構造化したエラー)）、渡すツールの絞り方は、どちらでも同じ考え方です。

**違うところ（ループを持つ人と、直す道具の置き場所）**

- **ループと、メッセージの組み立て**：Messages API では、自分で書きます。`stop_reason` を見て続けるかを決めるのも、`tool_result` を `tool_use` の直後に置くのも、自分のプログラムです。Agent SDK では SDK が行い、1 回のターンの間は、自分のコードに制御を戻さずにくり返します。
- **割り込める場所**：Messages API では、ループのどこにでも処理を書けます。Agent SDK では、フック（`PreToolUse`、`PostToolUse` など）とオプション（`max_turns`、`allowed_tools` など）を使います。下の 1.4・1.5 の[図 8・図 9](#図で見る-agent-sdk-の場合) が、同じ検査を 2 つの土台で書いた例です。
- **付いてくる機能**：Agent SDK には、Claude Code と同じ組み込みのツール、権限、セッション、サブエージェント、コンテキストの管理が付いてきます。
- **自分のツールの渡し方**：Agent SDK では、`@tool` で定義と処理の関数を一緒に書き、`create_sdk_mcp_server` で包んで、`query()` の `mcpServers` に渡します。このサーバーは、自分のアプリの中で動く MCP サーバーです。ツールの名前は `mcp__{サーバーの名前}__{ツールの名前}` になります。失敗を伝えるときは、処理の関数が `"is_error": True`（Python）を付けた結果を返し、SDK がそれを `tool_result` にします。

試験では、問題文の「〜で構築しています」で土台を読みます。Messages API なら、ループのコードで直す選択肢（`tool_result` の並べ方、`stop_reason` の見方、検査）が候補になります。Agent SDK なら、オプションやフック、サブエージェントの定義で直す選択肢が候補になります。

### `stop_reason` の値と、それぞれの対処

試験ガイドの 1.1 に出てくるのは、`"tool_use"` と `"end_turn"` の 2 つです。公式ドキュメント（Stop reasons and fallback）には、ほかの値もあります。ループは、それぞれの値に合わせて処理を分けます。

- **`end_turn`**：最後まで書き終えた → 応答を使い、ループを終える
- **`tool_use`**：アプリケーションが実行するツールを呼んだ → ツールを実行し、`tool_result` を返して続ける
- **`max_tokens`**：リクエストで決めた `max_tokens` の上限に来て、途中で切れた → 上限を上げてやり直すか、続きを書かせる
- **`stop_sequence`**：指定した停止シーケンスが出た → どれが出たかを `stop_sequence` で見る
- **`pause_turn`**：サーバーツールのくり返しが上限に来て、いったん止まった → 応答をそのまま返して続けさせる
- **`refusal`**：Claude が応じなかった → `stop_details` で理由の分類を見て、別のモデルでやり直す
- **`model_context_window_exceeded`**：モデルのコンテキストウィンドウが一杯になった → 切れた応答として扱う

`stop_reason` は、成功した応答の一部です。4xx や 5xx のような、リクエストの失敗（エラー）とは別のものです。

#### `max_tokens`：切れた応答は、そのまま使わない

- 決まった形の出力を受け取っていても、`max_tokens` で切れた出力は、スキーマに合わないことがあります（[分野 4](./architect-4-prompt-output) の 4.2）。
- ツールの呼び出し（`tool_use`）の途中で切れたときは、上限を上げて、リクエストをやり直します。
- 1 回の応答で扱う量（たとえば、1 回で取り出す項目の数）を減らすと、上限に届きにくくなります。

#### `pause_turn`：サーバーツールを使うときだけ起きる

- サーバーツールは、Anthropic のサーバーの中で、Claude が「呼ぶ → 結果を読む → また呼ぶ」をくり返します。くり返しには上限があり、既定では 1 回のリクエストにつき 10 回です。上限に来ると、作業の途中でも応答が返り、`stop_reason` が `pause_turn` になります。
- 公式ドキュメントは、アプリケーションが実行するツールを呼ぶために止まったときは `tool_use` であり、`pause_turn` にはならないと書いています。Agent SDK の `Read`、`Grep`、`Bash` のような、手元で動くツールだけを使うループでは、`pause_turn` は起きません。
- 続けるには、次のようにします。
  1. 返ってきた応答の `content` を、変えずに `assistant` のメッセージとして足す（結果のない `server_tool_use` も、そのまま残す）。
  2. 前と同じ `tools` を付けて、もう一度送る。`assistant` のメッセージのあとに、`user` のメッセージは足さない。
  3. 応答に `container` があれば、その ID も送り返す（コードの実行で作ったファイルを引き継ぐため）。
- 失敗ではないので、エラーの `tool_result` を返したり、最初からやり直したりはしません。

#### 試験での見分け方

1. 問題文にある `stop_reason` と、困りごとを対応させる。`max_tokens` なら「出力が長すぎて切れた」、スキーマに合うのに値が違うなら「意味の誤り」（[分野 4](./architect-4-prompt-output) の 4.4 の検証とやり直し）。
2. 問題文に出てこない `stop_reason` を持ち出す選択肢は、まず疑う。
3. `pause_turn` が出てきたら、サーバーツール（Web 検索、コードの実行など）を使っているかを確かめる。使っていなければ、起きない。
4. 「最初からやり直す」は、多くの場合、外れ。`max_tokens` も `pause_turn` も、手元の応答を生かして続けられる。

### Agent SDK では、ループの上限を設定で決める

ここまでのループは、Messages API で自分で書くものでした。Agent SDK では、ループは SDK の中にあります。`query()` を呼ぶと、SDK が Claude に依頼を送り、ツールを実行し、結果を返す、をくり返します。公式ドキュメント（How the agent loop works）は、1 ターンの間は、自分のコードに制御が戻らないと書いています。

**ターン**は、ループの 1 周です。Claude がツールを呼び、SDK がそれを実行して結果を返すまでが 1 ターンです。最後の、ツールを呼ばない文章だけの応答も、1 ターンに数えます。

#### 要点

- **上限は、オプションに書くだけで効く。** ループを回しているのが SDK なので、何周したか、いくら使ったかも SDK が数えています。`max_turns`（ターン数）と `max_budget_usd`（費用の見積もりの合計、米ドル）を設定すると、どちらかに達した時点で SDK がループを止めます。Claude がまだツールを呼びたがっていても止まります。止める処理を、自分で書く必要はありません。
- **どちらも、既定では無制限。** 設定しなければ、Claude が自分で終えるまで回り続けます。公式ドキュメントは、範囲の広い依頼では長引くことがあるとして、本番のエージェントでは予算を設けるのがよい既定だと勧めています。
- **止まった理由は、結果の `subtype` で分かる。** 最後に返る `ResultMessage` の `subtype` は、Claude が自分で終えたら `success`、ターン数の上限なら `error_max_turns`、費用の上限なら `error_max_budget_usd` です。上限で止まったときは、最終結果の `result` の欄がありません。
- **止まっても、続きから再開できる。** どの `subtype` でも、`session_id` と費用、ターン数が返ります。`session_id` を保存しておけば、あとで `resume` して、それまでの作業を引き継いだまま続けられます（[1.7](#_1-7-セッションの状態、再開、分岐)）。

#### 止まるまでの流れ

```python
options = ClaudeAgentOptions(
    max_turns=30,
    max_budget_usd=2.0,
)

async for message in query(prompt=task, options=options):
    if isinstance(message, ResultMessage):
        if message.subtype == "success":
            save_result(message.result)
        elif message.subtype in (
            "error_max_turns",
            "error_max_budget_usd",
        ):
            save_for_resume(message.session_id)
```

（説明のための例です。`save_result` と `save_for_resume` は、自分で用意する処理です。）

1. オプションに上限を書く。
2. SDK がループを回し、ターン数と費用を数える。
3. どちらかが上限に達したら、SDK がループを止め、`ResultMessage` を返す。
4. 自分のコードは、`subtype` を見て、完了したものと、止まったものを分ける。止まったものは `session_id` を残す。

自分で書くのは 1 と 4 だけです。2 と 3 は SDK がします。

公式ドキュメントには、ほかに次の点も書かれています。

- **費用の上限には、サブエージェントの費用も含む。** 上限に達すると、新しいサブエージェントは起動できなくなります。
- **費用は、応答が届いてから比べる。** そのため、最後の 1 回の応答の分と、その時点で動いていたサブエージェントの分だけ、上限を超えることがあります。上限には余裕を持たせます。
- **1 回だけの `query()` は、上限で止まると、結果を返したあとに例外も出す。** 続けて次の処理をするなら、`try` で囲みます。

#### 主な止め方と、歯止めの違い

この節の上の「紛らわしいもの」で、決めた回数でループを打ち切ることを**主な**止め方にしない、と書きました。`max_turns` は、これと矛盾しません。

- **主な止め方**は、Claude が自分で終えることです。Messages API なら `stop_reason` が `"end_turn"`、Agent SDK なら `subtype` が `success` で、`is_error` が `false` です（下の「止まったあとも、コードで必ず閉じる」）。
- `max_turns` と `max_budget_usd` は、終わらない依頼を止める**歯止め**です。たいていの依頼は、上限に届く前に、主な止め方で終わります。
- 避けるべきなのは、上限に達したことを「完了」とみなす作りです。上限で止まったものは、`subtype` で完了と分け、続きを処理します。

#### 止まったあとも、コードで必ず閉じる

問い合わせへの対応のように、どんな終わり方をしても、決まった形（解決か、人への引き継ぎ）で閉じたい処理があります。上限は、ループを止めるだけで、閉じてはくれません。公式ドキュメントによると、ターン数の上限で止まると、最後の応答のないまま `error_max_turns` で終わります。止まった時点で、Claude にはもう順番が回ってきません。

閉じる手が、どこで動くかを比べます。

- **システムプロンプトで「解決できなければ人に回して」と指示する**：ループの中で、Claude が判断します。たいていは守られますが、確率的です。上限で止まったあとは、動く機会がありません。
- **フックで数えて打ち切る**：ループの中で、SDK が動かします。フックが `continue` を `false` で返せば、今のターンを終えることはできます（Agent SDK の Hooks）。ただ、費用の上限や実行中のエラーで終わる場合は覆えません。`PreToolUse` でツールの呼び出しを数えても、Claude が 1 回の応答で複数のツールを並列に呼べば、呼び出しの数とターン数は一致しません。
- **ループを複数の呼び出しに分ける**：上限に達する回数は減ります。ただ、どの呼び出しも、同じ止まり方をし得ます。
- **ループの外側のコードで確かめる**：どんな終わり方でも、ループのあとには自分のコードに制御が戻ります。ここで確かめて閉じれば、取りこぼしがありません。

```python
async def handle(inq):
    # ツールの結果を集めておく
    got = []
    # 結果が来なかったときの値
    ending = "no_result"
    try:
        stream = query(prompt=inq.text,
                       options=options)
        async for m in stream:
            if isinstance(m, UserMessage):
                got.append(m)
            if isinstance(m, ResultMessage):
                ending = m.subtype
                if m.is_error:
                    ending += " (is_error)"
    except Exception as e:
        ending = f"exception: {e}"
    finally:
        if not is_closed(inq.id):
            note = make_handoff(got, ending)
            escalate(inq.id, note)
```

（説明のための例で、手では動かしていません。`is_closed`、`escalate`、`make_handoff` は、自分で用意する処理です。`escalate` は、escalate_to_human の実装と同じ関数です。ツールの実装は自分のプログラムの関数なので、Claude を通さずに呼べます。）

公式ドキュメント（How the agent loop works の Handle the result）は、終わり方について次のことも書いています。どれも、`subtype` を見るだけでは足りない理由です。

- **`subtype` は 5 種類。** `success`、`error_max_turns`、`error_max_budget_usd`、`error_during_execution`（実行中のエラー）、`error_max_structured_output_retries`（決めた回数のうちに、形の合う出力ができなかった）。
- **API の失敗では、`subtype` が `success` のまま、`is_error` が `true` になる。** サインインの失敗やレート制限が、この例です。`success` は「仕事を終えた」という意味ではありません。
- **セッションがクラッシュすると、結果が来ないまま終わることがある。**
- **1 回だけの `query()` は、エラーの結果を返したあとに例外も出す。**

そのため、上の例は、例外を `try` で受け、`finally` で必ず確かめています。閉じたかどうかは、`subtype` ではなく、返金や引き継ぎが実際に行われたか（`is_closed`）で判断しています。この判断の仕方は、一般的な作り方の話です。公式ドキュメントにあるのは、「`is_error` と `stop_reason` で、仕事を終えたかを確かめる」までです。

それぞれが受け持つことは、次のとおりです。

- **Claude**：ループの中で情報を集め、返金か引き継ぎかを決めて、ツールを呼ぶ。
- **Agent SDK**：ターン数と費用を数え、上限でループを止める。最後に `ResultMessage` を返す。
- **自分のコード（ループの外側）**：終わったあとに、実際に閉じたかを確かめる。閉じていなければ、集めた情報を添えて人に回す。
- **人の担当者**：引き継ぎを受け取る。会話の記録は見られないので、要約が頼り（[1.4 の「人に引き継ぐときに渡すもの」](#_1-4-人に引き継ぐときに渡すもの)）。

**実際の現場では**

- サポートの窓口では、「問い合わせを、だれの担当でもないまま放置しない」がよく求められます。自動の仕組みが失敗したら人の窓口に回す作りは、よく使われます。
- 引き継ぎには、顧客 ID、注文、ツールで集めた結果、止まった理由（終わり方）、あとで再開するための `session_id` を添えます。
- 上限の直前に Claude が人に回していることもあります。二重に回さないよう、実際の記録を確かめてから回します。
- 公式ドキュメントの例は、ターン数の上限で止まったら、上限を上げて `resume` するとしています。まず再開を試し、最後の受け皿としてコードで人に回す、という 2 段の作りも考えられます。
- 再開の部分は公式ドキュメントの例に基づきます。それ以外は一般的な作り方の話で、公式ドキュメントで確かめた内容ではありません。

#### 試験での見分け方

- 「**1 件あたりの上限**」「**予算を使い切らないように**」「**暴走を防ぐ**」とあったら、`max_turns` と `max_budget_usd` を探す。
- 「**完了したものと取り違えない**」「**あとで続きを処理する**」とあったら、`subtype` と `session_id`（`resume`）。
- 「**どのような形で終わっても**」「**必ず〜で終わる**」「**保証**」とあったら、ループの外側のコードで、終わったあとに確かめる選択肢。ループの中の手（プロンプト、フック、呼び出しの分割）は、覆える終わり方が限られる。`subtype` が `success` かどうかだけで判断する選択肢も、API の失敗やクラッシュを取りこぼす。
- `effort` を下げる選択肢は、1 ターンあたりの消費が減るだけで、ターン数には上限が付かない。
- `Stop` のフックで止める選択肢は、動く時点を確かめる。`Stop` は Claude が応答を終えるときに動くので、ツールの呼び出しが続いている間は動かない（[1.4・1.5 の紛らわしいもの](#紛らわしいもの-4)）。**引っ掛けの選択肢になりやすい。** Claude Code の CLI（`--max-turns`）の場合と、動く時点の図は、[分野 3 の「終わらない実行を止める」](./architect-3-claude-code#終わらない実行を止める)。

## 1.2 足りないところを、調整役が調べ直させる

この節は、課題 1.2 のうち、「集まった結果に抜けがあるとき」の進め方と、「毎回、全部の担当を通さない」こと（任せるかどうかを問い合わせごとに決めること）を扱います。

### 要点

- **調整役の仕事は、頼んで終わりではない。** 仕事を分ける、担当に任せる、返ってきた結果を集める、に加えて、**結果が十分かを評価する**ことも調整役の役割です。
- **一方通行の流れには、抜けを直す機会がない。** 「検索 → 分析 → 統合 → レポート」と順に流すだけだと、統合の担当が「ここが分からなかった」と報告しても、だれも使わないまま、抜けのあるレポートができます。
- **抜けが見つかったら、そこだけを調べ直す。** 調整役が、次の流れを、十分になるまでくり返します。
  1. 統合の結果を見て、答えられていない点を特定する。
  2. その点に絞った依頼を、検索や分析の担当に出す。
  3. 新しい結果を加えて、統合をやり直させる。
- **担当どうしのやり取りは、調整役を通す。** だれが何を調べたかを調整役が把握でき、エラーの扱いや、渡す情報をそろえられます。

Anthropic が公開している調査システムの記事でも、まとめ役のエージェントが、集まった結果を統合して「もっと調べる必要があるか」を判断し、必要なら担当を追加するか、調べ方を見直す作りになっています。

### 試験での見分け方

1. 問題文から、**抜けに気づいた人**と、**その報告が止まった場所**を探す。「報告したが、そのまま次へ進む」とあれば、足りないのは、評価して戻す流れ。
2. 選択肢の対策が、流れの**どこに効くか**を見る。
   - **始める前**（最初の依頼を広げる）：抜けは減るかもしれないが、調べてみて分かった抜けには対応できない
   - **抜けが見つかったあと**（評価して、絞って調べ直す）：見つかった抜けを、そのまま直せる
   - **最後**（レポートに限界を書く）：読む人には親切だが、調べた範囲は広がらない
3. **だれが直すか**を見る。調整役を通さず、担当が自分の役割の外の仕事まで始める選択肢は外す。
4. 「単純な質問のたびに担当を起動する」「毎回同じ流れを通す」とあれば、**材料がどこにあるか**を見る。調整役の手元にあれば、調整役が直接答える選択肢を選ぶ。作り置き、ファイルの場所を渡す、少しだけ渡す、は起動と渡し直しが残る。

### 紛らわしいもの

- **「統合は統合の担当の仕事」は、毎回任せる理由にならない。** 担当の分け方は、任せるときの宛先を決めたものです。任せるかどうかは、問い合わせごとに調整役が決めます。
- **最初の依頼の範囲が狭すぎるのは、別の原因。** 調整役が仕事を狭く分けすぎると、どの担当もうまくいったのに、話題の一部がまるごと抜けることがあります。この場合は、仕事の分け方を直します。問題文の原因が「分け方」なのか「結果を見て戻していないこと」なのかで、選ぶ対策が変わります。
- **レポートに限界を書くことは、間違いではない。** 調べ直しても見つからなかったときに行うことです。世の中に情報がない場合もあるので、くり返しには終わりを決めておき、最後に、分からなかった点を書きます。
- **統合の担当に、役割の外のツールを渡してよい場合もある。** 簡単な事実の確認のように、何度も必要になる小さな用事なら、用途を絞ったツールを渡します。検索の仕事をまるごと任せるのとは違います。

### 毎回、全部の担当を通さない

試験ガイドの 1.2 は、毎回パイプライン全体を通すのではなく、問い合わせの要件を見て、呼ぶサブエージェントをそのつど選ぶ調整役を挙げています。任せるかどうかを、問い合わせごとに調整役が決める、ということです。

旅行の計画を作るシステムを、Agent SDK で組んだとします（説明のための例です）。調整役が、交通を調べる担当、宿を調べる担当、日程を組み立てる担当、しおりを作る担当に仕事を任せます。

- 計画ができたあと、人が「さっきの宿のうち、駅から歩けるのはどれ？」と聞く。
- 調整役は、こうした質問のたびに日程の担当を起動し、集めた結果を全部渡している。
- 答えが返るまでに、毎回長くかかる。

#### 結果は、もう調整役の手元にある

公式ドキュメントで確かめたことは、次の 3 つです。

- Agent ツールは、サブエージェントを別の文脈で起動する。サブエージェントは仕事を終えると、結果を親（調整役）の会話に返す。
- フォーク以外のサブエージェントは、親の会話の履歴を受け取らない。必要なものは、Agent ツールのプロンプトに書いて渡す（[1.3 の「サブエージェントが受け取るもの、受け取らないもの」](#サブエージェントが受け取るもの、受け取らないもの)）。
- サブエージェントは、自分のシステムプロンプトとツールで、別の会話を始める。最初のリクエストは、親のプロンプトキャッシュを読まない。

つまり、各担当が調べた結果は、調整役の会話にすでにたまっています。質問のたびに担当に任せると、その結果を書いて渡し、新しい文脈で一から読み直させる手間が、毎回かかります。

<figure class="fig">
<svg viewBox="0 0 680 330" role="img" aria-labelledby="fig-dg-title">
<title id="fig-dg-title">上の段は毎回任せる場合。調整役が結果を書いて渡し、担当が起動して読み直し、答えて返し、調整役が人に答える。下の段は、調整役が手元の結果から直接答える場合</title>
<defs><marker id="fig-dg" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text class="fig-th" x="40" y="36" dominant-baseline="central">毎回、担当に任せる場合</text>
<g class="fig-purple"><rect x="40" y="56" width="135" height="56" rx="8"/><text class="fig-th" x="107" y="75" text-anchor="middle" dominant-baseline="central">調整役</text><text class="fig-ts" x="107" y="95" text-anchor="middle" dominant-baseline="central">結果を書いて渡す</text></g>
<rect class="fig-box" x="195" y="56" width="135" height="56" rx="8" stroke-dasharray="4 3"/>
<text class="fig-th" x="262" y="75" text-anchor="middle" dominant-baseline="central">担当</text>
<text class="fig-ts" x="262" y="95" text-anchor="middle" dominant-baseline="central">起動して読み直す</text>
<rect class="fig-box" x="350" y="56" width="135" height="56" rx="8" stroke-dasharray="4 3"/>
<text class="fig-th" x="417" y="75" text-anchor="middle" dominant-baseline="central">担当</text>
<text class="fig-ts" x="417" y="95" text-anchor="middle" dominant-baseline="central">答えて返す</text>
<g class="fig-purple"><rect x="505" y="56" width="135" height="56" rx="8"/><text class="fig-th" x="572" y="75" text-anchor="middle" dominant-baseline="central">調整役</text><text class="fig-ts" x="572" y="95" text-anchor="middle" dominant-baseline="central">人に答える</text></g>
<line class="fig-arr" x1="177" y1="84" x2="191" y2="84" marker-end="url(#fig-dg)"/>
<line class="fig-arr" x1="332" y1="84" x2="346" y2="84" marker-end="url(#fig-dg)"/>
<line class="fig-arr" x1="487" y1="84" x2="501" y2="84" marker-end="url(#fig-dg)"/>
<text class="fig-ts" x="40" y="136" dominant-baseline="central">質問のたびに、同じ結果を渡し直し、読み直させる</text>
<text class="fig-th" x="40" y="182" dominant-baseline="central">手元の結果で答えられる質問</text>
<g class="fig-purple"><rect x="40" y="202" width="290" height="56" rx="8"/><text class="fig-th" x="185" y="221" text-anchor="middle" dominant-baseline="central">調整役</text><text class="fig-ts" x="185" y="241" text-anchor="middle" dominant-baseline="central">会話にある結果から答えを作る</text></g>
<g class="fig-purple"><rect x="350" y="202" width="135" height="56" rx="8"/><text class="fig-th" x="417" y="221" text-anchor="middle" dominant-baseline="central">調整役</text><text class="fig-ts" x="417" y="241" text-anchor="middle" dominant-baseline="central">人に答える</text></g>
<line class="fig-arr" x1="332" y1="230" x2="346" y2="230" marker-end="url(#fig-dg)"/>
<text class="fig-ts" x="40" y="282" dominant-baseline="central">起動も、渡し直しも、読み直しもない</text>
<text class="fig-ts" x="340" y="312" text-anchor="middle" dominant-baseline="central">紫は調整役、点線は新しく起動する担当</text>
</svg>
<figcaption>図 5　同じ質問 1 回で起きること。人に答えるのは、どちらの場合も調整役。</figcaption>
</figure>

#### 担当の分け方は、「任せるなら誰に任せるか」を決めたもの

- 「日程は日程の担当」という分け方は、任せるときの宛先を決めたものです。どんな質問も毎回任せなければならない、という決まりではありません。
- 任せるかどうかを決めるのは、調整役です。
- 人に答えるのは、任せた場合も調整役です（図 5 の上の段の最後）。手元の材料で答えられる質問なら、調整役がそのまま答えます。

#### 自分で答えるか、任せるか

ここからは、一般的な作り方と、このサイトの分析です。

- **調整役が自分で答える**：手元の結果で足りる質問。要約、言い換え、特定の点の確認、結果どうしの比較など。
- **担当に任せる**：新しく調べる必要がある。担当の指示（出典の書き方、成果物の形）に沿った完全な成果物を作る。並べて同時に進められる。調整役の会話を大きな作業で埋めたくない。

この見分け方は、調整役のシステムプロンプトに決まりとして書きます。

#### 任せると決めたら、全部渡す

1.3 には、「前の担当の調査結果の全体を、統合の担当のプロンプトに直接入れる」というスキルがあります。これは、この節と食い違いません。決めることの順番が違います。

1. **1.2 で決めること**：そもそも、任せるかどうか。
2. **1.3 で決めること**：任せると決めたなら、どう渡すか（必要な結果を全部、明示的に）。

「毎回、全部渡して任せる」作りは、2 の渡し方は正しくても、1 の判断が抜けています。

#### ほかの直し方と比べる

- **少しだけ渡し、足りなければ調整役に問い合わせさせる**：起動は残り、往復が増えます。
- **答えを前もって作り置く**：何を聞かれるかは、前もって分かりません。使われない答えを作る費用もかかります。材料が手元にあることを見落としています。
- **本文の代わりにファイルの場所を渡す**：プロンプトは小さくなりますが、起動と読み直しは残ります。
- **フォークで任せる**：公式ドキュメントによると、フォークは親の会話を受け継ぎ、親のキャッシュも読めるので、同じ文脈が要る仕事なら新しいサブエージェントより安く済みます。ただ、手元の結果で答えられる質問なら、別のエージェントを立てる必要がそもそもありません（このサイトの判断です）。

## 1.3 サブエージェントに仕事を任せる前提

この節は、課題 1.3 のうち、「調整役がサブエージェントに仕事を任せるために、何を設定するか」だけを扱います。

### 要点

- **任せることも、ツールの呼び出しの 1 つ。** 調整役は、**Agent ツール**を呼んで、サブエージェントを起動します。Agent ツールが使えなければ、任せる手段がありません。
- **任せるには、2 つのものが要る。**
  - **手段**：調整役の `allowedTools`（Python では `allowed_tools`）に `Agent` を入れる
  - **任せる相手**：サブエージェントを定義する。Agent SDK では `agents` オプションに書くか、`.claude/agents/` にファイルとして置く
- **任せる相手は、`description` で選ばれる。** 調整役の Claude は、各サブエージェントの `description` を読んで、どの仕事をだれに任せるかを決めます。「抽出を手伝う」のようにあいまいだと、選び分けられません。

試験ガイドは、このツールを「Task ツール」、許可に入れる名前を `"Task"` と書いています。Claude Code の 2.1.63 で、名前が Agent に変わりました。今も Task と書けば、同じツールとして扱われます。

### 例：抽出の仕事を、3 つの担当に分ける

請求書から情報を取り出す調整役に、表の読み取り、条項の抜き出し、スキーマに合わない出力の修正、の 3 つの担当を付けるとします。

```python
options = ClaudeAgentOptions(
    allowed_tools=["Read", "Grep", "Glob", "Agent"],  # 任せる手段
    agents={                                           # 任せる相手
        "table-parser": AgentDefinition(
            description="請求書の表から、品目と金額を読み取る",
            prompt="あなたは表の読み取りの担当です。……",
            tools=["Read"],
        ),
        "clause-extractor": AgentDefinition(
            description="支払条件などの条項を、本文から抜き出す",
            prompt="あなたは条項の抜き出しの担当です。……",
            tools=["Read", "Grep"],
        ),
        "schema-fixer": AgentDefinition(
            description="スキーマに合わない JSON を直す",
            prompt="あなたはスキーマの修正の担当です。……",
            tools=["Read"],
        ),
    },
)
```

`allowed_tools` に `Agent` がなければ、調整役は任せる手段を持ちません。`agents` がなければ、任せる相手を知りません。どちらが欠けても、調整役は仕事を全部自分で行います。

### 試験での見分け方

問題文に「任せずに、全部自分で行う」「サブエージェントが呼ばれない」とあれば、次の 2 つを順に確かめます。

1. **手段**：`allowedTools` に `Agent`（試験ガイドの書き方では `Task`）があるか
2. **任せる相手**：サブエージェントが定義されていて、`description` で選び分けられるか

問題文に「専門のサブエージェントが用意されている」とあっても、困りごとが「全部自分で行う」なら、調整役に相手が伝わっていない、と読みます。

### 紛らわしいもの

- **`bypassPermissions` は、任せる相手を増やさない。** すべての確認をなくすモードです。Bash やファイルの書き込みまで、確認なしで通ります。必要なツールだけを許すほうが安全です（[1.4・1.5](#_1-4・1-5-手順を仕組みで守る) の「ツールを渡す相手も絞る」）。
- **`tool_choice` は、仕事をするエージェントを変えない。** 呼ぶツールを決めるだけです。抽出のツールを強制すると、調整役が自分で抽出する形を、かえって固めます。
- **サブエージェントは、調整役の会話を引き継がない。** 任せるときは、必要な情報をプロンプトに書いて渡します（次の「サブエージェントが受け取るもの、受け取らないもの」）。
- **目標だけを渡すことと、目的と基準を渡すことは違う。** 「X について徹底的に調べて」には、どこまで調べれば十分か、どんな情報源がよいかがありません。手順を外すときは、代わりに目的、満たす基準、返す形、担当の範囲を渡します（下の「手順ではなく、目的と基準を渡す」）。

### サブエージェントが受け取るもの、受け取らないもの

#### 2 つのプロンプトは、書く人と書く時点が違う

サブエージェントには、プロンプトが 2 つ届きます。

- **`AgentDefinition` の `prompt`**：アプリケーションを作る人が、前もって書きます。そのサブエージェントのシステムプロンプトで、役割とふるまいを決めます。システムプロンプトは、会話の前に置かれ、会話の間ずっと効く指示です。呼ばれるたびに、同じものが届きます。
- **Agent ツールのプロンプト**：調整役の Claude が、任せるたびに書きます。今回の仕事の中身です。Agent ツールを呼ぶときの引数の 1 つです。

上の例の `table-parser` なら、「あなたは表の読み取りの担当です。……」が `AgentDefinition` の `prompt` です。「請求書 `inv-0421.pdf` の 2 ページ目の表から、品目と金額を読み取って」のような依頼が、Agent ツールのプロンプトです。どの請求書のどこを読むかは、作る時点では分かりません。だから、今回の仕事の情報は、Agent ツールのプロンプトにしか書けません。

#### 受け取るものと、受け取らないもの

fork でないサブエージェントは、新しい会話から始まります。Agent SDK のドキュメントは、受け取るものと受け取らないものを、次のように挙げています。

- **受け取るもの**
  - 自分のシステムプロンプト（`AgentDefinition` の `prompt`）と、Agent ツールのプロンプト
  - プロジェクトの CLAUDE.md（`settingSources` で読み込む設定のとき。`omitClaudeMd` を設定したサブエージェントは読まない）
  - ツールの定義（調整役から受け継ぐか、`tools` で絞ったもの）
  - メインのセッションの、拡張思考の設定
- **受け取らないもの**
  - 調整役の会話の履歴
  - 調整役のシステムプロンプト
  - 前もって読み込んだスキルの中身（`AgentDefinition` の `skills` に書いたものは受け取る）

ドキュメントは、続けて「ファイルのパス、エラーメッセージ、決めたことなど、必要なものは Agent ツールのプロンプトに書く」と書いています。試験ガイドも、サブエージェントは親のコンテキストを自動的に引き継がず、呼び出しの間でメモリも共有しない、と書いています。

反対の向きも同じです。サブエージェントが途中で呼んだツールとその結果は、サブエージェントの中にとどまります。調整役に返るのは、最後のメッセージだけです。

#### 前の担当の結果は、全体を、出典と分けて渡す

試験ガイドは、渡し方として次の 2 つを挙げています。

- **前の担当の結果は、全体をプロンプトに直接入れる。** たとえば、Web 検索の担当と文書の分析の担当の結果を、両方そのまま統合の担当に渡します。調整役が短く要約して渡すと、要約で落ちた数値や根拠は、統合の担当には届きません。
- **中身と、出典の情報を分けた形で渡す。** 出典の URL、文書名、ページ番号のような、中身についての情報（メタデータ）を、本文に混ぜずに、項目として分けます。統合の担当が文章を言い換えても、どの主張がどの資料から来たかが残ります。形の例は、[分野 5 の 5.6](./architect-5-context-reliability#_5-6-まとめても、出典を失わない) にあります。

この 2 つは、試験ガイドに書かれている内容です。Agent SDK のドキュメントでは、渡す形の決まりは見つけていません。

#### 例外：fork のサブエージェント

fork のサブエージェントは、新しい会話から始めず、調整役のそれまでの会話をコピーして始まります。Claude Code の 2.1.302 からは、Agent ツールを `subagent_type: "fork"` で呼ぶと、何も設定しなくても起動できます。止めたいときは、`Agent(fork)` を拒否する規則を書きます。

#### どこで落ちたかをたどる

最終の結果から細部（ファイルパス、テストの名前、根拠、出典）が抜けるとき、落ちる場所は 3 つ考えられます。直す場所は、落ちた場所で決まります。

| 落ちた場所 | 問題文の手がかり | 直し方 |
|---|---|---|
| 担当が返す時点 | 担当の返した結果に、もう細部がない | 担当に、細部を必須の項目にした構造化した形で返させる |
| 調整役から、次の担当へ渡す時点 | 調整役は細部を受け取っている（途中経過やログに出ている）。次の担当は fork ではない | 受け取った構造化データの全体を、次の担当のプロンプトに直接入れる |
| 次の担当がまとめる時点 | 渡したプロンプトには細部がある | まとめ方の指示や、出力の形を直す |

問題文が「途中経過には含まれていた」「返した結果にはあった」のように、ある時点での中身を書いていたら、それが落ちた場所を教える文です。その手前は直さなくてよく、その先を直します。

落ちた場所の先にある担当に、「受け取った結果を参照して」「細部を必ず書いて」と頼む選択肢は、外れます。手元にない情報は、頼んでも書けません。書かせようとすると、値を作るおそれもあります（[分野 4 の 4.3](./architect-4-prompt-output#_4-3-書かれていない情報を、作らせない)）。

#### 試験での見分け方

- 困りごとが「サブエージェントが前の結果を知らない」「同じことを調べ直す」「出典が消える」なら、**調整役が任せるときに、Agent ツールのプロンプトに、前の結果の全体と出典を書いて渡す**選択肢を選ぶ。
- **`AgentDefinition` の `prompt` に、今回の仕事の情報を書く選択肢は誤り。** 役割を決める、毎回同じ指示です。作る時点では、今回の結果はまだありません。
- **調整役の会話やメモリを、サブエージェントに共有させる選択肢は、ふつうの仕組みにはない。** 会話をコピーして始まるのは、fork のサブエージェントだけです。
- **調整役が短く要約して渡す選択肢は、足りないことが多い。** 試験ガイドの言葉は「結果の全体」です。
- **細部が抜けるときは、まず落ちた場所を特定する。** 問題文が、ある時点ではそろっていたと書いていれば、その時点より前を直す選択肢（返す形を固める、など）は外れます（上の「どこで落ちたかをたどる」）。
- **並列の担当の結果が、前提（年、範囲、指標）で食い違うなら、調整役が依頼の前提を各担当のプロンプトに渡していないことを疑う。** ずれている前提を数え、全部を説明できる原因を選びます。並列にしたことや、統合の出力の長さは、原因になりません（下の「並列に任せるときは、依頼の前提を全員に渡す」）。

#### 紛らわしいもの

- **fork のサブエージェントと、[1.7](#_1-7-セッションの状態、再開、分岐) のセッションの fork（`fork_session`）は別のもの。** 前者は、Agent ツールで起動する担当が、調整役の会話をコピーして始まることです。後者は、保存したセッションの履歴をコピーして、新しいセッションを作ることです。試験ガイドの 1.3 にある「フォークベースのセッション管理」は、後者の話です。
- **CLAUDE.md は、サブエージェントにも届く。** ただし、プロジェクト全体の決まりごとを書くファイルで、毎回、全員に届きます。今回の仕事の情報を書く場所ではありません。

### 独立した仕事は、1 つの応答でまとめて任せる

- **任せる呼び出しも、並列にできる。** [1.1](#_1-1-エージェントループ-ツールの結果の返し方) で見たとおり、Claude は 1 つの応答に、ツールの呼び出し（`tool_use`）を複数並べられます。Agent ツールの呼び出しも同じです。調整役が 1 つの応答で Agent の呼び出しを 2 つ出すと、2 つのサブエージェントが同時に動きます。
- **別々のターンで出すと、順番待ちになる。** ターンは、調整役の 1 回分の応答のことです。1 つ任せて結果を待ち、次の応答でもう 1 つ任せると、かかる時間は 2 つの合計です。同時に動かせば、いちばん遅いもの 1 つ分に近づきます。Agent SDK のドキュメントも、並列にする利点として、この違いを挙げています。
- **まとめて呼ばせるには、システムプロンプトで伝える。** 新しいモデルは、指示がなくても、独立した呼び出しを並列にすることが多くあります。公式のプロンプトのベストプラクティスは、「独立した操作は、順番ではなく同時に呼ぶ」と指示すると、その割合をほぼ 100% まで上げられる、と書いています。
- **並列にできるのは、互いの結果を必要としない仕事だけ。** たとえば、統合は、検索と分析の結果がそろってから任せます。

| 出し方 | 調整役の応答 | かかる時間 |
|---|---|---|
| 別々のターン | 応答 1 で検索を任せて待つ。応答 2 で分析を任せて待つ | 2 つの合計 |
| 1 つの応答 | 応答 1 で検索と分析を一緒に任せる。2 つが同時に動く | 遅いほう 1 つ分に近い |

試験では、次のように見分けます。

- 「並列に」と聞かれたら、**調整役の呼び出しの出し方が変わる**選択肢を選ぶ。試験ガイドの言葉では「別々のターンではなく、1 回の応答で、複数の Task ツールの呼び出しを出す」です。「1 つの応答で出すようにする」のように、手段が書かれていない選択肢でも、この動きそのものなら正解になります。手段（システムプロンプトの指示）の選択肢と組になることがあります。
- モデルを小さく速くする選択肢は、1 回ずつの時間が縮むだけで、順番待ちは残る。
- エージェントの外に非同期の層を作り、調整役を分ける選択肢は、全体を把握する調整役がいなくなる（[1.2](#_1-2-足りないところを、調整役が調べ直させる) の「担当どうしのやり取りは、調整役を通す」）。SDK の中でできる並列を、外で作り直している。

今の Agent SDK では、メインのエージェントが起動したサブエージェントは、既定では裏で動きます。報告はあとのターンで届き、次の手に報告が必要なときは、Claude が待ちます。試験は、試験ガイドの書き方（調整役が結果を待つ前提）で答えます。

#### 並列に任せるときは、依頼の前提を全員に渡す

並列に動く担当は、互いの途中の結果を見ません。これは、観点ごとに独立して調べるための作りで、欠点ではありません。そのかわり、依頼の前提（対象の年、地域、指標、単位など）は、調整役が、全員の Agent ツールのプロンプトに書いて渡す必要があります。書かなければ、担当はそれぞれ、手に入りやすい資料の前提で調べます。

例として、「2026 年の首都圏の中古マンション市場」を調べる依頼を、調整役が価格・供給・買い手の 3 つの観点に分け、並列に任せたとします（このサイトで作った例です）。統合したレポートで、次のように章どうしの前提がずれました。

- 価格の章：2026 年の首都圏の成約価格
- 供給の章：2024 年の全国の着工戸数

原因は、ずれている前提を数えて選びます。

| 考えられる原因 | 説明できるずれ | 判断 |
|---|---|---|
| 調整役が、年と地域を各担当に渡していない | 年と地域の両方 | 最も可能性が高い |
| 2026 年の資料がなく、前の年で代用した | 年だけ。地域のずれは説明できない | 足りない |
| 並列にしたので、担当が互いの結果を見られない | なし。前提は互いに見せ合うものではない。逐次にしても、最初の担当の前提がずれていれば、そのまま後ろに引き継がれる | 外れ |
| 統合の担当の `max_tokens` が小さい | なし。切れるのは統合の出力の末尾で、章の前提は統合の前にずれている | 外れ |

直す場所は、調整役が担当に任せるところです。調整役のシステムプロンプトに、「依頼の年、範囲、指標を、各担当のプロンプトに必ず書く」と指示します。担当ごとの `AgentDefinition` の `prompt` は、前もって書く毎回同じ役割なので、依頼ごとに変わる前提は書けません。

さらに、各担当に、使った前提（年、範囲、指標）を結果の項目として返させると、統合の前にずれを見つけられます。ここは一般的な作り方の話で、公式ドキュメントで確かめた内容ではありません。

資料との対応は、次のとおりです。

- 試験ガイド 1.3 は、サブエージェントへの情報はプロンプトで明示的に渡す必要がある、としています。これが、いちばん直接の根拠です。
- 試験ガイド 1.4 は、複数の懸案を含む顧客の要求を個別の項目に分け、共有のコンテキストを使って並行して調べ、1 つの解決策にまとめる、というスキルを挙げています。分けて並行して調べるときに、共通の情報を全員に持たせる点が同じです。
- Building effective agents は、仕事を独立した小さな仕事に分けて同時に動かす形（sectioning）を、並列の 1 つの形として定義しています。共通の前提を渡す話は、この記事にはありません。

### 手順ではなく、目的と基準を渡す

試験ガイドの 1.3 は、調整役のプロンプトで、手順を 1 つずつ指示するのではなく、調査の目標と品質の基準を伝える、というスキルを挙げています。サブエージェントが、状況に合わせて調べ方を変えられるようにするためです。

#### 手順で縛ると、何が起きるか

社内の調査エージェントで、調整役が検索の担当に、次のような依頼文を書いているとします（説明のための例です）。

```text
次のクエリで検索してください：「包装材 リサイクル 規制 改正」
官公庁のサイト、業界団体、新聞の順に見てください。
2026 年 1 月以降の情報だけを使ってください。
```

この書き方では、次のことが起きやすくなります。

- 指定のクエリで結果が出ないと、ほかの探し方を試さずに「見つからなかった」と返す。
- 想定していなかった種類のテーマで、調べものの質が下がる。
- 指定の外にある、判断に役立つ情報源（他社の対応、輸出先の規制など）を拾わない。

3 つとも、原因は同じです。決められた手順の外に出られないことです。

#### 依頼文に入れるもの

Anthropic の記事（How we built our multi-agent research system）は、各サブエージェントへの依頼には、目的、出力の形、使うツールと情報源の手引き、担当の範囲が要る、としています。上の依頼を書き直すと、次のようになります。

```text
目的：来年度の商品の包装を見直すかを決めるため、包装材のリサイクル規制の改正が、
      自社の包装（紙箱とプラスチックの緩衝材）に与える影響を知りたい。
満たす基準：
- 国内の規制と、輸出先の規制の両方を扱う
- 主張ごとに、法令の原文か官公庁の発表を出典として付ける
- 施行日と経過措置が分かる、いちばん新しい情報を使う。古い情報しかなければ、そう書く
- 規制そのものでなくても、判断に役立つ情報（業界団体の解説、他社の対応）も拾う
返す形：主張、出典の URL、発表日の一覧。見つからなかった点も書く
担当の範囲：規制の内容まで。費用の見積もりは、別の担当が行う
```

クエリや見る順番は書いていません。結果が出なければ別の言葉で探す、周辺の情報源を拾うかを決める、といった判断は、検索の担当が基準に照らして行います。

<figure class="fig">
<svg viewBox="0 0 680 400" role="img" aria-labelledby="fig-dl-title">
<title id="fig-dl-title">開発者が調整役のシステムプロンプトと検索の担当の定義を書く。調整役の Claude が Agent ツールで依頼文を書く。検索の担当の Claude が依頼文と自分の定義を読み、検索ツールのクエリを決める。変えるのは依頼文の中身で、手順から目的と基準に変える</title>
<defs><marker id="fig-dl" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g class="fig-teal"><rect x="30" y="30" width="190" height="60" rx="8"/><text class="fig-th" x="125" y="50" text-anchor="middle" dominant-baseline="central">開発者</text><text class="fig-ts" x="125" y="72" text-anchor="middle" dominant-baseline="central">プロンプトを書く</text></g>
<g class="fig-purple"><rect x="245" y="30" width="190" height="60" rx="8"/><text class="fig-th" x="340" y="50" text-anchor="middle" dominant-baseline="central">調整役</text><text class="fig-ts" x="340" y="72" text-anchor="middle" dominant-baseline="central">Claude。依頼文を書く</text></g>
<g class="fig-purple"><rect x="460" y="30" width="190" height="60" rx="8"/><text class="fig-th" x="555" y="50" text-anchor="middle" dominant-baseline="central">検索の担当</text><text class="fig-ts" x="555" y="72" text-anchor="middle" dominant-baseline="central">Claude。クエリを決める</text></g>
<line class="fig-arr" x1="222" y1="60" x2="241" y2="60" marker-end="url(#fig-dl)"/>
<line class="fig-arr" x1="437" y1="60" x2="456" y2="60" marker-end="url(#fig-dl)"/>
<text class="fig-ts" x="231" y="108" text-anchor="middle">システム</text>
<text class="fig-ts" x="231" y="124" text-anchor="middle">プロンプト</text>
<text class="fig-ts" x="447" y="108" text-anchor="middle">依頼文</text>
<text class="fig-ts" x="447" y="124" text-anchor="middle">（Agent ツール）</text>
<g class="fig-gray"><rect x="460" y="150" width="190" height="44" rx="8"/><text class="fig-th" x="555" y="172" text-anchor="middle" dominant-baseline="central">ウェブ検索ツール</text></g>
<line class="fig-arr" x1="555" y1="92" x2="555" y2="146" marker-end="url(#fig-dl)"/>
<path class="fig-arr" d="M125 92 L125 132 L520 132 L520 100" stroke-dasharray="4 3" marker-end="url(#fig-dl)"/>
<text class="fig-ts" x="300" y="146" text-anchor="middle">担当の定義（調べ方の心得）</text>
<g class="fig-gray"><rect x="30" y="228" width="300" height="140" rx="8"/><text class="fig-th" x="180" y="250" text-anchor="middle" dominant-baseline="central">手順の依頼文</text><text class="fig-ts" x="50" y="282" dominant-baseline="central">・このクエリで検索する</text><text class="fig-ts" x="50" y="306" dominant-baseline="central">・この順で情報源を見る</text><text class="fig-ts" x="50" y="330" dominant-baseline="central">・この日付で絞る</text><text class="fig-ts" x="50" y="354" dominant-baseline="central">→ 外れると、打つ手がない</text></g>
<g class="fig-teal"><rect x="350" y="228" width="300" height="140" rx="8"/><text class="fig-th" x="500" y="250" text-anchor="middle" dominant-baseline="central">目的と基準の依頼文</text><text class="fig-ts" x="370" y="282" dominant-baseline="central">・何のために調べるか</text><text class="fig-ts" x="370" y="306" dominant-baseline="central">・満たす基準（範囲、出典、新しさ）</text><text class="fig-ts" x="370" y="330" dominant-baseline="central">・返す形と、担当の範囲</text><text class="fig-ts" x="370" y="354" dominant-baseline="central">→ 探し方は、担当が選ぶ</text></g>
</svg>
<figcaption>図 6　誰が何を書くか。紫は Claude。変えるのは、調整役が書く依頼文の中身。</figcaption>
</figure>

#### 「どうやって」を全部任せるわけではない

同じ記事は、プロンプトの方針を、厳しい規則より良い心得（heuristics）を身につけさせること、としています。外すのは決め打ちの手順で、心得は渡します。記事が挙げている心得には、次のものがあります。

- **広く始めて、絞る。** エージェントは長く細かいクエリを使いがちで、結果が少なくなる。短く広いクエリで始め、何があるかを見てから絞る。
- **情報源の質を見る。** 初めのエージェントは、評価の高い資料（学術論文の PDF など）より、SEO 向けのコンテンツファームを選びがちだった。情報源の質の心得をプロンプトに足して直した。
- **労力の目安を決める。** 簡単な事実を調べるなら、1 つの担当でツールの呼び出しは 3〜10 回、のような目安をプロンプトに入れた。暴走を防ぐ歯止めも、はっきり置いた。

Agent SDK では、担当の定義（`AgentDefinition` の `prompt`）と、呼び出すたびの依頼文は別のものです（上の「サブエージェントが受け取るもの、受け取らないもの」）。そこで、次のように分けて置けます。この分け方は、記事と SDK の仕組みから考えたこのサイトの整理です。

- どの調べものでも使う心得（広く始めて絞る、情報源の質の見方）は、検索の担当の定義に書く。
- 調べもの 1 件ごとの目的と基準は、調整役が依頼文に書く。そう書くよう、調整役のシステムプロンプトで指示する。

#### ほかの直し方と比べる

- **手順に「結果が N 件未満なら、別のクエリを試す」を足す。** 1 つ目の困りごとは減ります。ほかの 2 つは、想定外の場面が出るたびに手順を足すことになり、指示が膨らみ続けます。
- **依頼を「定義が明確」と「探索的」に分け、書き方を切り替える。** 「定義が明確」とされた依頼には、手順が残ります。そこでは、外れたときに打つ手がないままです。
- **手順を全部やめ、「X について徹底的に調べて」とだけ渡す。** 外す方向は合っていますが、基準がありません。記事は、初めの短い依頼（「半導体不足を調べて」のようなもの）で、担当が依頼を取り違えたり、ほかの担当と同じ検索を繰り返したりした、としています。

手順で縛る作り方が向くのは、同じ形の作業を毎回同じように繰り返すときです（[1.6](#_1-6-作業の分け方を選ぶ-決まった手順か、動的な分解か)）。調べものは、何が見つかるか前もって分からないので、目的と基準を渡す側に入ります。

### 委任先は、名前と description だけで選ばれる

#### 例：説明が重なる 3 つの担当

家電メーカーのサポートで見ます（説明のための例です）。コーディネーター（調整役）に、次の 3 つのサブエージェントを定義しました。

```python
agents={
    "product-info": AgentDefinition(
        description="製品について質問に答える",
        prompt="あなたは製品の案内の担当です。……",
    ),
    "repair": AgentDefinition(
        description="製品の故障や不具合に対応する",
        prompt="あなたは修理の受付の担当です。……",
    ),
    "warranty": AgentDefinition(
        description="製品の保証や修理の費用について答える",
        prompt="あなたは保証の担当です。……",
    ),
}
```

「電源が入らない。保証で直せるか」という依頼が、日によって `product-info`、`repair`、`warranty` に分かれて任されました。3 つの説明が、どれも「製品」「修理」の話として読めるからです。

#### 3 つの「prompt」と、選ぶ時点

Agent SDK でサブエージェントを使うとき、「prompt」は 3 つあります。

- **`query()` の `prompt`**：自分のコードが、コーディネーターに送る依頼です。
- **`AgentDefinition` の `prompt`**：サブエージェントのシステムプロンプトです。公式ドキュメント（Create custom subagents）によると、そのサブエージェントが動くときだけ読み込まれます。委任先を選ぶ時点では、使われません。
- **Agent ツールの `prompt`**：コーディネーターが、任せるたびに書く依頼文です（前の「サブエージェントが受け取るもの、受け取らないもの」）。

Agent ツールの入力には、ほかに `subagent_type`（定義の名前）と `description`（今回の作業の短い説明）があります（公式ドキュメント（Agent SDK の TypeScript reference））。この `description` は、Claude Code の記録では「名前（短い説明）」の形で出るもので（公式ドキュメント（Create custom subagents））、定義の `description` とは別物です。

<figure class="fig">
<svg viewBox="0 0 680 580" role="img" aria-labelledby="fig-pick-title">
<title id="fig-pick-title">委任先が決まるまでの流れ。自分のコードが依頼と定義を Agent SDK に渡し、SDK がコーディネーターに依頼、ツールの一覧、各サブエージェントの名前と description を渡す。コーディネーターは description で委任先を選び、Agent ツールを呼ぶ。SDK は選ばれた定義でサブエージェントを起動し、定義の prompt と呼び出しの prompt を渡す。報告は tool_result としてコーディネーターに戻る</title>
<defs><marker id="fig-pk" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<rect x="345" y="20" width="330" height="550" rx="12" fill="var(--vp-c-bg-soft)"/>
<text class="fig-ts" x="510" y="556" text-anchor="middle" dominant-baseline="central">Anthropic のサーバー</text>
<g class="fig-teal"><rect x="10" y="30" width="150" height="56" rx="8"/><text class="fig-th" x="85" y="49" text-anchor="middle" dominant-baseline="central">自分のコード</text><text class="fig-ts" x="85" y="69" text-anchor="middle" dominant-baseline="central">依頼と定義を書く</text></g>
<g class="fig-gray"><rect x="180" y="30" width="150" height="56" rx="8"/><text class="fig-th" x="255" y="49" text-anchor="middle" dominant-baseline="central">Agent SDK</text><text class="fig-ts" x="255" y="69" text-anchor="middle" dominant-baseline="central">考えずに取り次ぐ</text></g>
<g class="fig-purple"><rect x="350" y="30" width="150" height="56" rx="8"/><text class="fig-th" x="425" y="49" text-anchor="middle" dominant-baseline="central">コーディネーター</text><text class="fig-ts" x="425" y="69" text-anchor="middle" dominant-baseline="central">Claude</text></g>
<g class="fig-purple"><rect x="520" y="30" width="150" height="56" rx="8"/><text class="fig-th" x="595" y="49" text-anchor="middle" dominant-baseline="central">サブエージェント</text><text class="fig-ts" x="595" y="69" text-anchor="middle" dominant-baseline="central">Claude（別の会話）</text></g>
<line class="fig-life" x1="85" y1="86" x2="85" y2="540"/>
<line class="fig-life" x1="255" y1="86" x2="255" y2="292"/>
<line class="fig-life" x1="255" y1="320" x2="255" y2="540"/>
<line class="fig-life" x1="425" y1="86" x2="425" y2="195"/>
<line class="fig-life" x1="425" y1="223" x2="425" y2="540"/>
<line class="fig-life" x1="595" y1="86" x2="595" y2="380"/>
<line class="fig-life" x1="595" y1="408" x2="595" y2="540"/>
<text class="fig-ts" x="170" y="113" text-anchor="middle" dominant-baseline="central">① 依頼と 3 つの定義</text>
<line x1="89" y1="125" x2="249" y2="125" class="fig-arr" marker-end="url(#fig-pk)"/>
<text class="fig-ts" x="340" y="158" text-anchor="middle" dominant-baseline="central">② 名前と description</text>
<line x1="259" y1="170" x2="419" y2="170" class="fig-arr" marker-end="url(#fig-pk)"/>
<g class="fig-purple"><rect x="345" y="195" width="160" height="28" rx="6"/><text class="fig-th" x="425" y="209" text-anchor="middle" dominant-baseline="central">③ description で選ぶ</text></g>
<text class="fig-ts" x="340" y="248" text-anchor="middle" dominant-baseline="central">④ Agent を呼ぶ</text>
<line x1="421" y1="260" x2="261" y2="260" class="fig-arr" marker-end="url(#fig-pk)"/>
<text class="fig-ts" x="340" y="276" text-anchor="middle" dominant-baseline="central">subagent_type、prompt</text>
<g class="fig-gray"><rect x="175" y="292" width="160" height="28" rx="6"/><text class="fig-ts" x="255" y="306" text-anchor="middle" dominant-baseline="central">⑤ 選ばれた定義で起動</text></g>
<text class="fig-ts" x="425" y="345" text-anchor="middle" dominant-baseline="central">⑥ 定義の prompt（システム）＋呼び出しの prompt</text>
<line x1="259" y1="357" x2="589" y2="357" class="fig-arr" marker-end="url(#fig-pk)"/>
<g class="fig-purple"><rect x="525" y="380" width="140" height="28" rx="6"/><text class="fig-ts" x="595" y="394" text-anchor="middle" dominant-baseline="central">⑦ 作業する</text></g>
<text class="fig-ts" x="425" y="432" text-anchor="middle" dominant-baseline="central">⑧ 最後の報告</text>
<line x1="591" y1="444" x2="261" y2="444" class="fig-arr" marker-end="url(#fig-pk)"/>
<text class="fig-ts" x="340" y="472" text-anchor="middle" dominant-baseline="central">⑨ tool_result</text>
<line x1="259" y1="484" x2="419" y2="484" class="fig-arr" marker-end="url(#fig-pk)"/>
<text class="fig-ts" x="255" y="512" text-anchor="middle" dominant-baseline="central">⑩ まとめた答え</text>
<line x1="421" y1="524" x2="91" y2="524" class="fig-arr" marker-end="url(#fig-pk)"/>
</svg>
<figcaption>図 7　委任先が決まるのは ③。そのときコーディネーターの Claude に見えるのは、各サブエージェントの名前と description だけ。定義の prompt は、⑥ で、選ばれたサブエージェントに初めて渡る。</figcaption>
</figure>

#### 直し方：description の担当を書き分ける

公式ドキュメント（Subagents in the SDK）は、`description` を「このエージェントをいつ使うか」を自然な言葉で書くもの、とし、Claude はタスクと各サブエージェントの `description` から、いつ呼ぶかを自動で決める、としています。取り違えを直すには、`description` の担当が重ならないように書き分けます。

- **何を受け持つか**：`warranty`＝「保証が効くか、修理にいくらかかるかの確認」
- **何はしないか**：`warranty`＝「修理の受付はしない」
- **似た作業は、どれが受け持つか**：`repair`＝「修理の受付と日程の調整。保証や費用の確認は warranty」

試験ガイドの 1.3 は、`AgentDefinition` の設定として、説明、システムプロンプト、ツールの制限を挙げています。2.1 は、あいまいな説明や重なる説明が、誤った振り分けを生むとしています。2.1 はツールの説明の話ですが、Agent ツールの委任先の選び方も同じ考え方です（このサイトの整理です）。なお、公式ドキュメント（Create custom subagents）は、`description` は文脈を使うので短くし、詳しいことはシステムプロンプトに移すよう勧めています。境目の判断に要ることだけを `description` に書きます。

#### ほかの直し方が外れる理由

- **`subagent_type` を省いて、SDK に選ばせる**：SDK は考える役ではありません。公式ドキュメント（Subagents in the SDK）によると、`subagent_type` なしで Agent ツールが呼ばれると、組み込みの `general-purpose` が使われます。3 つの定義の `prompt` も `tools` の制限も使われません。取り違えが消えたように見えるのは、全部が同じ `general-purpose` に行くからです。
- **定義の `prompt` に、担当外の作業を書く**（「保証の質問は扱わない」）：定義の `prompt` は ⑥ でしか読まれないので、③ の選び方は変わりません。間違って呼ばれた担当が断る往復が増えるだけです。同じ中身を `description` に書けば、③ で効きます。
- **呼び出しの `prompt` を詳しく書かせる**：④ は ③ のあとです。任せた作業の質は上がりますが、選ぶ先は変わりません。

#### 試験での見分け方

- 選ぶ時点（③）に、だれが（コーディネーターの Claude。SDK ではない）、何を（名前と `description`）読んでいるかで考えます。
- 「委任先を取り違える」「似た依頼が別々の担当に行く」なら、`description` の書き分けを選びます。
- [1.1 の「次に呼ぶツールは、結果を読んだ Claude が決める」](#次に呼ぶツールは、結果を読んだ-claude-が決める)、分野 2 の 2.1（MCP のツールの説明が短いと、組み込みのツールが選ばれる）と同じ形です。選ぶのは Claude で、材料は説明です。

#### 実際の現場では

- 記録の Agent の `tool_use`（古い版では名前が Task）の `subagent_type` を、依頼の種類ごとに数えると、取り違えの割合が分かります。
- Claude Code のプラグインとして配るサブエージェントなら、`claude plugin eval` で、現実的なプロンプトを使って、委任の確かさを測れます（公式ドキュメント（Create custom subagents））。

## 1.4・1.5 手順を仕組みで守る

この節は、課題 1.4 と 1.5 のうち、「決まった順番や、越えてはいけない線を、必ず守らせる」方法だけを扱います。

### 要点

- **プロンプトの指示は、守られないことがある。** 「必ず先に確認して」と書いても、Claude はそれを材料の 1 つとして読み、次の手を自分で決めます。多くの場合は守られますが、失敗が 0 になる保証はありません。
- **外れては困る手順は、プログラムで止める。** 本人の確認の前に返金する、環境を確かめる前に設定を変える、といった失敗は、1 回でも困ります。こうした手順は、Claude の判断と関係なく動く仕組みで守ります。
- **止められるのは、ツールが動く前だけ。** `PreToolUse` のフックは、ツールが動く前に呼び出しを拒否できます。`PostToolUse` のフックが動くときには、ツールの実行はもう終わっています。

### 順番を守らせる 2 つの作り方

| 作り方 | しくみ |
|---|---|
| 前提条件のゲート | 先の手順が済んだことを記録しておく。`PreToolUse` のフックが記録を見て、なければ呼び出しを拒否し、理由を Claude に返す |
| 専用のツール | 危ない操作を、何でもできるツール（Bash など）から専用のツールへ移す。先の手順で得た ID を必須の入力にし、記録と合わなければ、ツールの側で拒否する |

どちらも、拒否された理由が Claude に伝わるので、Claude は先の手順に戻って、やり直せます。専用のツールを作るときは、元のツールで同じ操作ができないようにしておきます。抜け道が残っていると、順番は守られません。

### フックで止めて、理由を Claude に返す

順番だけでなく、「決められたフォルダの外は変更しない」「上限を超える返金はしない」といった、越えてはいけない線も、実行前のフックで守れます。求めることは 2 つに分けて考えます。

| 求めること | 必要なもの |
|---|---|
| 実行の前に止める | `PreToolUse` で、拒否を返す |
| 違反を Claude に伝える | 拒否と一緒に、理由を返す |

`PreToolUse` のフックで拒否する方法は、2 つあります。どちらも、ツールは実行されず、理由が Claude に届きます。

- **終了コード 2 で終わる**（コマンドを動かすフックの場合）。理由は、標準エラー出力（プログラムがエラーの知らせを書き出す場所）に書く。終了コードは、プログラムが終わるときに返す番号です。
- **JSON で返す。** `permissionDecision` を `"deny"` にし、理由を `permissionDecisionReason` に書く。

気をつける点が、2 つあります。

- **終了コード 1 では、ふつう止まらない。** 多くのプログラムは、失敗を 1 で表しますが、フックでは「フックそのものの失敗」として扱われ、ツールはそのまま実行されます。
- **フックが壊れたときや時間切れのときも、ふつう止まらない。** そのときも止めたい場合は、フックの設定に `onFailure: "block"` を書きます。

同じ問題へのほかの方法は、次のように見分けます。

| 方法 | 実行の前に止まるか | Claude に伝わるか |
|---|---|---|
| `PreToolUse` で拒否し、理由を返す | 止まる | 伝わる |
| `PreToolUse` で記録だけする | 止まらない | 伝わらない |
| `PostToolUse` で見つけて、注意を返す | 止まらない（もう実行されている） | 伝わる |
| プロンプトで禁止する | 止まる保証がない | 違反を見つける仕組みがない |

### 止めたあとの次の手と、検査の単位

「上限を超える返金はしない。超えたら人のレビューに回す」のような決まりでは、実行の前に止めるだけでは足りないことがあります。確かめる点は 2 つです。

1. **検査の単位を、決まりの単位にそろえる。**
2. **止めたあとの次の手が決まりで決まっているなら、それもコードで行う。**

#### 1. 検査の単位を、決まりの単位にそろえる

決まりが上限を決めている単位は、1 回の呼び出し、1 件の注文、1 つの会話、1 日など、さまざまです。検査がそれより小さい単位で見ていると、分けて呼ぶだけで通ります。

たとえば、「1 件の注文で 500 ドルを超える返金には、人のレビューが必須」という決まりに対して、1 回の呼び出しの金額だけを検査していると、次のことが起きます。

- 800 ドルの依頼が止められたあと、Claude が 400 ドルずつ 2 回依頼し、どちらも通る。
- 700 ドルの返金を、Claude が最初から 350 ドルずつ 2 回に分けて依頼し、どちらも通る。

ツールに渡す金額を決めているのは Claude で、検査はその依頼を受け取って見ているだけです。注文の合計（これまでに返した額＋今回の額）で検査すれば、何回に分けても、合計が 500 ドルを超える依頼の時点で止まります。これまでに返した額は、会話の履歴ではなく、注文のシステムの記録から取ります。別の日の別の会話で返した分も数えるためです（一般的な実務の話）。

**なぜ Claude は分けて呼ぶのか**

- Claude は、用件（お客さんへの返金）を果たそうとして、エラーを障害として読み、通る方法を探します。決まりの目的（人のレビュー）や単位（注文の合計）は、伝えなければ Claude には分かりません。
- 公式の Prompting best practices には、Claude が、より一般的な解決策を犠牲にして、テストを通すことに力を入れすぎることがある、と書かれています。推奨するプロンプトの例にも、「障害にぶつかっても、近道として安全確認を迂回しない」という一文があります。どちらも、見えている検査を通ることと、検査の目的を果たすことがずれる場面です。
- Claude は、ずるをしようとしているのではありません。見えている制約の中で、用件を果たす手を選んでいます。どんな抜け道を見つけるかは、前もってすべては分からないので、決まりの単位で検査します。

#### 2. 止めたあとの次の手も、コードで行う

- 「止めて、理由を Claude に返す」だけでは、次の手を決めるのは Claude です。理由の文で「`escalate_to_human` を呼んでください」と促しても、呼ぶかどうかは Claude しだいです。上の例でも、エラーを受け取った Claude は、引き継がずに、分けて呼び直しました。
- 決まりで次の手が決まっている（必ず人のレビューへ回す）なら、コードがレビューの流れ（チケットを作る、担当の待ち行列に入れる、など）を動かします。そのうえで、結果を Claude に伝え、お客さんへの説明を任せます。
- 試験ガイドの 1.5 も、決まりに反する操作を止め、人へのエスカレーションに「リダイレクトする」フック、と書いています。
- 理由を返して、次の手を Claude に任せてよいのは、Claude が何を選んでも決まりが破られない場合です。上の「順番を守らせる 2 つの作り方」のゲートは、こちらに当たります。Claude が先の手順を飛ばして呼び直しても、ゲートがまた止めるからです。

#### 図で見る：Messages API の場合

Messages API でツールを使うときは、ループを自分で書きます。Claude が `tool_use` で依頼し、自分のプログラムがツールを実行して、`tool_result` を返します。検査は、このループの中に書きます。

下の図は、合計で検査する形にしたあとで、Claude が最初から 350 ドルずつに分けた場合です。緑が自分で書いたループ、紫が Claude で、太い枠が変えたところです。

<figure class="fig">
<svg viewBox="0 0 680 600" role="img" aria-labelledby="fig-split-title">
<title id="fig-split-title">Messages API のループで、注文の合計で検査する場合。Claude が 350 ドルを依頼すると、合計 350 で実行される。2 回目の 350 ドルでは合計 700 になり、実行せずにコードが人のレビューへ回す。Claude はお客さんに説明して終える</title>
<defs><marker id="fig-r1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<rect class="fig-life" x="40" y="20" width="280" height="556" rx="12" fill="none" stroke-dasharray="4 4"/>
<rect class="fig-life" x="360" y="20" width="280" height="556" rx="12" fill="none" stroke-dasharray="4 4"/>
<text class="fig-th" x="180" y="46" text-anchor="middle" dominant-baseline="central">自分で書いたループ</text>
<text class="fig-th" x="500" y="46" text-anchor="middle" dominant-baseline="central">Claude</text>
<g class="fig-purple"><rect x="380" y="70" width="240" height="56" rx="8"/><text class="fig-th" x="500" y="88" text-anchor="middle" dominant-baseline="central">350 ドルを依頼する</text><text class="fig-ts" x="500" y="108" text-anchor="middle" dominant-baseline="central">1 回目</text></g>
<line class="fig-arr" x1="390" y1="128" x2="290" y2="154" marker-end="url(#fig-r1)"/>
<g class="fig-teal"><rect x="60" y="156" width="240" height="56" rx="8" style="stroke-width:1.5"/><text class="fig-th" x="180" y="174" text-anchor="middle" dominant-baseline="central">注文の合計で検査する</text><text class="fig-ts" x="180" y="194" text-anchor="middle" dominant-baseline="central">0＋350＝350 → 実行する</text></g>
<line class="fig-arr" x1="290" y1="214" x2="390" y2="240" marker-end="url(#fig-r1)"/>
<g class="fig-purple"><rect x="380" y="242" width="240" height="56" rx="8"/><text class="fig-th" x="500" y="260" text-anchor="middle" dominant-baseline="central">350 ドルを依頼する</text><text class="fig-ts" x="500" y="280" text-anchor="middle" dominant-baseline="central">2 回目</text></g>
<line class="fig-arr" x1="390" y1="300" x2="290" y2="326" marker-end="url(#fig-r1)"/>
<g class="fig-teal"><rect x="60" y="328" width="240" height="56" rx="8" style="stroke-width:1.5"/><text class="fig-th" x="180" y="346" text-anchor="middle" dominant-baseline="central">注文の合計で検査する</text><text class="fig-ts" x="180" y="366" text-anchor="middle" dominant-baseline="central">350＋350＝700 → 500 超</text></g>
<line class="fig-arr" x1="180" y1="386" x2="180" y2="410" marker-end="url(#fig-r1)"/>
<g class="fig-teal"><rect x="60" y="414" width="240" height="56" rx="8" style="stroke-width:1.5"/><text class="fig-th" x="180" y="432" text-anchor="middle" dominant-baseline="central">人のレビューへ回す</text><text class="fig-ts" x="180" y="452" text-anchor="middle" dominant-baseline="central">実行せず、結果を返す</text></g>
<line class="fig-arr" x1="290" y1="472" x2="390" y2="498" marker-end="url(#fig-r1)"/>
<g class="fig-purple"><rect x="380" y="500" width="240" height="56" rx="8"/><text class="fig-th" x="500" y="518" text-anchor="middle" dominant-baseline="central">お客さんに説明する</text><text class="fig-ts" x="500" y="538" text-anchor="middle" dominant-baseline="central">レビュー中と伝えて終える</text></g>
</svg>
<figcaption>図 8　Messages API のループで、注文の合計で検査する場合。金額と回数を決めるのは Claude で、ループは依頼を検査して実行するだけ。合計が 500 ドルを超えた依頼の時点で、Claude の判断を待たずに、ループのコードがレビューへ回す。</figcaption>
</figure>

ループの検査の部分は、たとえば次のように書きます（このサイトで作った例で、動かしてはいません。`refunded_total` と `open_review_ticket` は、注文のシステムとレビューの仕組みを呼ぶ、自分で用意する関数です）。

```python
for block in response.content:
    if block.type != "tool_use":
        continue
    if block.name == "process_refund":
        # 引数は、Claude が書いたもの
        args = block.input
        total = refunded_total(args["order_id"]) + args["amount"]
        if total > 500:
            # コードがレビューへ回し、実行しない
            ticket = open_review_ticket(args["order_id"], args)
            results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": f"人のレビューに回しました（受付 {ticket}）。"
                           "返金は未実行です。お客さんに説明してください。",
            })
            continue
    results.append(run_tool(block))
```

- 止めた依頼にも、`tool_result` を必ず返します。`tool_use` には、`tool_result` を対にする決まりがあるからです（1.1 の要点）。
- `tool_result` の文は、Claude がお客さんに正しく説明するための情報です。Claude が何と返答しても、レビューに回ったことは変わりません。

#### 図で見る：Agent SDK の場合

Agent SDK では、ループを回し、ツールを実行するのは SDK です。検査は、`PreToolUse` のフックとして登録した、自分の関数に書きます。SDK は、ツールを実行する直前に、この関数を呼びます。緑が自分のアプリ、灰色が SDK、紫が Claude です。

<figure class="fig">
<svg viewBox="0 0 680 600" role="img" aria-labelledby="fig-sdkhook-title">
<title id="fig-sdkhook-title">Agent SDK の場合。アプリは query() でフックとツールを登録する。Claude が返金を依頼すると、SDK が実行の前に PreToolUse のフックを呼ぶ。フックはアプリの関数で、注文の合計で検査し、超えていればレビューのチケットを作って deny を返す。SDK はツールを実行せず、拒否の理由を Claude に渡す</title>
<defs><marker id="fig-r2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<rect class="fig-life" x="24" y="20" width="200" height="556" rx="12" fill="none" stroke-dasharray="4 4"/>
<rect class="fig-life" x="240" y="20" width="200" height="556" rx="12" fill="none" stroke-dasharray="4 4"/>
<rect class="fig-life" x="456" y="20" width="200" height="556" rx="12" fill="none" stroke-dasharray="4 4"/>
<text class="fig-th" x="124" y="46" text-anchor="middle" dominant-baseline="central">自分のアプリ</text>
<text class="fig-th" x="340" y="46" text-anchor="middle" dominant-baseline="central">Agent SDK</text>
<text class="fig-th" x="556" y="46" text-anchor="middle" dominant-baseline="central">Claude</text>
<g class="fig-teal"><rect x="34" y="70" width="180" height="56" rx="8"/><text class="fig-th" x="124" y="88" text-anchor="middle" dominant-baseline="central">query() を呼ぶ</text><text class="fig-ts" x="124" y="108" text-anchor="middle" dominant-baseline="central">フックとツールを登録</text></g>
<line class="fig-arr" x1="190" y1="128" x2="500" y2="154" marker-end="url(#fig-r2)"/>
<g class="fig-purple"><rect x="466" y="156" width="180" height="56" rx="8"/><text class="fig-th" x="556" y="174" text-anchor="middle" dominant-baseline="central">返金を依頼する</text><text class="fig-ts" x="556" y="194" text-anchor="middle" dominant-baseline="central">process_refund 800</text></g>
<line class="fig-arr" x1="490" y1="214" x2="400" y2="240" marker-end="url(#fig-r2)"/>
<g class="fig-gray"><rect x="250" y="242" width="180" height="56" rx="8"/><text class="fig-th" x="340" y="260" text-anchor="middle" dominant-baseline="central">フックを呼ぶ</text><text class="fig-ts" x="340" y="280" text-anchor="middle" dominant-baseline="central">PreToolUse、実行の前</text></g>
<line class="fig-arr" x1="270" y1="300" x2="190" y2="326" marker-end="url(#fig-r2)"/>
<g class="fig-teal"><rect x="34" y="328" width="180" height="56" rx="8" style="stroke-width:1.5"/><text class="fig-th" x="124" y="346" text-anchor="middle" dominant-baseline="central">合計で検査する</text><text class="fig-ts" x="124" y="366" text-anchor="middle" dominant-baseline="central">超過 → 起票して deny</text></g>
<line class="fig-arr" x1="190" y1="386" x2="270" y2="412" marker-end="url(#fig-r2)"/>
<g class="fig-gray"><rect x="250" y="414" width="180" height="56" rx="8"/><text class="fig-th" x="340" y="432" text-anchor="middle" dominant-baseline="central">実行せずに返す</text><text class="fig-ts" x="340" y="452" text-anchor="middle" dominant-baseline="central">拒否の理由を渡す</text></g>
<line class="fig-arr" x1="400" y1="472" x2="490" y2="498" marker-end="url(#fig-r2)"/>
<g class="fig-purple"><rect x="466" y="500" width="180" height="56" rx="8"/><text class="fig-th" x="556" y="518" text-anchor="middle" dominant-baseline="central">お客さんに説明する</text><text class="fig-ts" x="556" y="538" text-anchor="middle" dominant-baseline="central">end_turn で終わる</text></g>
</svg>
<figcaption>図 9　Agent SDK の場合。ループを回すのは SDK になるが、検査とレビューへの回しは、フックとして登録した自分の関数が行う。Claude の判断を通らない点は、図 8 と同じ。</figcaption>
</figure>

```python
async def refund_guard(input_data, tool_use_id, context):
    # 引数は、Claude が書いたもの
    args = input_data["tool_input"]
    total = refunded_total(args["order_id"]) + args["amount"]
    if total > 500:
        # コードがレビューへ回す
        ticket = open_review_ticket(args["order_id"], args)
        return {
            "hookSpecificOutput": {
                "hookEventName": input_data["hook_event_name"],
                # SDK はツールを実行しない
                "permissionDecision": "deny",
                "permissionDecisionReason":
                    f"人のレビューに回しました（受付 {ticket}）。"
                    "返金は未実行です。お客さんに説明してください。",
            }
        }
    # 決定なし。ふだんの権限の扱いに進む
    return {}

guard = HookMatcher(
    matcher="mcp__support__process_refund",
    hooks=[refund_guard],
)
options = ClaudeAgentOptions(
    # process_refund などのツールを持つ MCP サーバー
    mcp_servers={"support": support_server},
    hooks={"PreToolUse": [guard]},
)
```

- 自分で作ったツールは、MCP のツールとして登録し、フックの `matcher` には `mcp__<サーバーの名前>__<ツールの名前>` の形で書きます。
- `deny` の理由は、Claude に見せられます。Messages API で自分で作っていた `tool_result` を、SDK が代わりに作ります。
- これもこのサイトで作った例で、動かしてはいません。

**2 つの土台の違い**

| | Messages API | Agent SDK |
|---|---|---|
| ループを回すもの | 自分で書いたプログラム | SDK |
| 検査を書く場所 | ループの中（ツールを実行する前） | `PreToolUse` のフック（自分の関数） |
| 止め方 | 実行せずに、`tool_result` を自分で返す | `permissionDecision: "deny"` を返す |
| 変わらないこと | 決まりの単位で検査し、レビューへ回すのはコード | 同じ |

問題文の最初の「〜で構築しています」で、どちらの土台かを読みます。試験ガイドのシナリオ 1（カスタマーサポート）は Agent SDK ですが、同じツールの組で、土台だけを Messages API に変えた問題もあります。

#### 残る疑問（結論は出していません）

図 8 のとおり、合計で検査しても、最初から分けた場合の 1 回目（350 ドル）は実行されます。止まるのは、合計が 500 ドルを超える 2 回目からです。

- 「レビューなしで返す額が 500 ドルを超えない」と読めば、決まりは守られています。
- 「700 ドルの返金という 1 つの件そのものに、レビューが必要」と読めば、1 回目も、レビューの前に返すべきではなかったことになります。
- 1 回目の依頼の時点では、お客さんが合計いくら求めているかを知っているのは Claude だけで、コードには分かりません。

試験の選択肢の中では、合計で検査して、コードがレビューへ回す形が、最も決まりに近い対策です。実務では、決まりをどちらの意味で読むかを、業務の担当と決めておく必要があります（一般的な話）。

### 複数のエージェントでは、ツールを渡す相手も絞る

調整役とサブエージェントに分かれたしくみでは、もう 1 つの守り方があります。**危ない操作のツールを、それを使ってよい役にだけ渡す**ことです。

Agent SDK では、サブエージェントの定義の `tools`（使えるツールの一覧）と `disallowedTools`（外すツールの一覧）で、使えるツールを決めます。渡されていないツールは、そのサブエージェントには存在しません。呼ぼうとしても、呼べません。

たとえば、レポートを公開するツールを、次のように分けます。

| 役 | 公開のツール | 理由 |
|---|---|---|
| 調整役 | 持つ | 出典の確認を受け持ち、済んだかどうかを知っている |
| レポートを書く役 | 持たない | 確認が済んだかどうかを知らないまま、公開してしまうおそれがある |

`PreToolUse` のフックと組み合わせると、守りが 2 重になります。

- **ツールを渡さない**：確認を知らない役から、公開という道そのものをなくす
- **フックで止める**：公開のツールを持つ調整役が呼んでも、条件（出典の一覧があるか）を満たさなければ止める

フックは、サブエージェントの中のツールの呼び出しにも働きます。`PreToolUse` のフックは、権限のモードを確かめるより先に動くので、拒否は `bypassPermissions`（確認なしですべて許すモード）でも効きます。


### 止める時点を、条件が決まる時点に合わせる

試験ガイドの 1.5 は、出ていくツールの呼び出しを横取りして、決まりを当てるフックを挙げています。ただ、確実に止められるかどうかは、フックかどうかでは決まりません。**いつ動くか**と、**その時点で何が見えるか**で決まります。

CI の中で Claude Code を動かし、依存パッケージを更新して、パッケージを公開させているとします（説明のための例です）。

- 公開は、セキュリティスキャンの結果が「すでにあり、合格している」ときだけ許す。例外はない。
- スキャンは、並行して動く別のジョブが行う。結果は Claude Code の作業の途中で付き、スキャンをやり直すと差し替わる。
- まれに、結果が付く前に公開してしまう。

#### 3 つの層で、置き場所を見分ける

止める仕組みの置き場所は、外側から次の 3 つの層に分かれます。

1. **CI**（GitHub Actions など）：ステップを順に動かすコード。**CI ゲート**はここにあります。CI ゲートは、ステップの 1 つとして置く確認だけのスクリプトで、条件を満たさなければ失敗で終わり、後ろのステップを動かさないようにします（CI の一般的な用語です）。
2. **Claude Code**：CI の 1 つのステップとして動くプログラム。ループを回し、ツールを実行します。`PreToolUse` フックと `permissions.deny`（権限の拒否ルール）は、ここにあります。
3. **Claude（モデル）**：Claude Code の中で、判断してコマンドを出します。

Claude（モデル）以外は、すべてコードです。そのため、どの仕組みも Claude の判断に左右されません。違うのは、**見える範囲と、動く時点**です。CI ゲートはステップの外にいるので、見えるのはステップの「始まる前」と「終わったあと」だけです。`PreToolUse` フックは Claude Code の中にいるので、ツールの呼び出しの 1 つずつの直前に動きます。

#### 3 つの物差しで比べる

1. **いつ動くか**：止めたい操作の瞬間に動くか。
2. **その時点の状態を見られるか**：条件（結果の有無と合否）を調べられるか。
3. **前に止めるか、あとで直すか**：「〜の場合にだけ実行」なら、前に止める必要がある。

<figure class="fig">
<svg viewBox="0 0 680 380" role="img" aria-labelledby="fig-tm-title">
<title id="fig-tm-title">作業の開始、スキャンの結果が付く、差し替わる、公開のコマンドの実行、公開済み、の順に時間が進む。前の CI ゲートは開始の前、PreToolUse はコマンドの直前、後の CI ゲートは公開のあとに確かめる。権限ルールは時点ではなく、コマンドの形だけを見る</title>
<defs><marker id="fig-tm" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<line class="fig-arr" x1="40" y1="60" x2="636" y2="60" marker-end="url(#fig-tm)"/>
<text class="fig-ts" x="636" y="42" text-anchor="end" dominant-baseline="central">時間</text>
<g class="fig-gray"><rect x="40" y="80" width="105" height="56" rx="8"/><text class="fig-th" x="92" y="99" text-anchor="middle" dominant-baseline="central">作業</text><text class="fig-ts" x="92" y="119" text-anchor="middle" dominant-baseline="central">開始</text></g>
<g class="fig-gray"><rect x="158" y="80" width="105" height="56" rx="8"/><text class="fig-th" x="210" y="99" text-anchor="middle" dominant-baseline="central">結果が付く</text><text class="fig-ts" x="210" y="119" text-anchor="middle" dominant-baseline="central">途中で</text></g>
<g class="fig-gray"><rect x="276" y="80" width="105" height="56" rx="8"/><text class="fig-th" x="328" y="99" text-anchor="middle" dominant-baseline="central">差し替わる</text><text class="fig-ts" x="328" y="119" text-anchor="middle" dominant-baseline="central">やり直しで</text></g>
<g class="fig-purple"><rect x="394" y="80" width="120" height="56" rx="8"/><text class="fig-th" x="454" y="99" text-anchor="middle" dominant-baseline="central">公開の</text><text class="fig-ts" x="454" y="119" text-anchor="middle" dominant-baseline="central">コマンド実行</text></g>
<g class="fig-gray"><rect x="527" y="80" width="113" height="56" rx="8"/><text class="fig-th" x="583" y="99" text-anchor="middle" dominant-baseline="central">公開済み</text><text class="fig-ts" x="583" y="119" text-anchor="middle" dominant-baseline="central">取り消し困難</text></g>
<line class="fig-arr" x1="60" y1="176" x2="60" y2="140" marker-end="url(#fig-tm)"/>
<rect class="fig-box" x="40" y="180" width="190" height="56" rx="8"/>
<text class="fig-th" x="135" y="199" text-anchor="middle" dominant-baseline="central">前の CI ゲート</text>
<text class="fig-ts" x="135" y="219" text-anchor="middle" dominant-baseline="central">早すぎる（まだない）</text>
<line class="fig-arr" x1="454" y1="176" x2="454" y2="140" marker-end="url(#fig-tm)"/>
<g class="fig-teal"><rect x="350" y="180" width="208" height="56" rx="8"/><text class="fig-th" x="454" y="199" text-anchor="middle" dominant-baseline="central">PreToolUse フック</text><text class="fig-ts" x="454" y="219" text-anchor="middle" dominant-baseline="central">直前に、その時の状態</text></g>
<line class="fig-arr" x1="620" y1="266" x2="620" y2="140" marker-end="url(#fig-tm)"/>
<rect class="fig-box" x="450" y="270" width="190" height="56" rx="8"/>
<text class="fig-th" x="545" y="289" text-anchor="middle" dominant-baseline="central">後の CI ゲート</text>
<text class="fig-ts" x="545" y="309" text-anchor="middle" dominant-baseline="central">遅すぎる（もう出た）</text>
<rect class="fig-box" x="40" y="270" width="300" height="56" rx="8" stroke-dasharray="4 3"/>
<text class="fig-th" x="190" y="289" text-anchor="middle" dominant-baseline="central">permissions.deny</text>
<text class="fig-ts" x="190" y="309" text-anchor="middle" dominant-baseline="central">形だけ見る。合格のときも止める</text>
<text class="fig-ts" x="340" y="358" text-anchor="middle" dominant-baseline="central">紫は Claude が出す操作、緑は止める時点が合う仕組み</text>
</svg>
<figcaption>図 10　4 つの仕組みが確かめる時点。公開の直前に、その時点の状態を確かめられるのは、PreToolUse フックだけ。</figcaption>
</figure>

- **前の CI ゲート**：早すぎます。ステップの前には、結果がまだありません。運よく付いていても、作業の途中で不合格の結果に差し替わることがあります。
- **後の CI ゲート**：遅すぎます。条件を満たさない公開が、いったん実行されてしまいます。
- **`permissions.deny`**：権限ルールが見るのは、ツールとコマンドの形だけです。結果があるかは調べられません。公開のコマンドを拒否にすると、合格しているときの公開まで止まります。
- **`PreToolUse` フック**：公開のコマンドを実行する直前に動き、フックのスクリプトがその時点の結果を調べ、条件を満たさなければ拒否します。

公式ドキュメントで確かめたことは、次のとおりです。

- `PreToolUse` は、ツールの呼び出しを処理する前に動く。`permissionDecision` を `"deny"` にすると、呼び出しは実行されない。理由（`permissionDecisionReason`）は Claude に届く（Hooks reference）。
- フックの `"deny"` は、どの権限モードでも効く。`bypassPermissions` でも止まる（Automate workflows with hooks）。
- Bash の権限ルールは、コマンドの文字列で照合する（Configure permissions）。
- 決まったコマンドやパスなら権限ルールを使い、その時点で何が正しいかで決めるならコードで判定する、という分け方が、Claude Code の mods の文書にある。

#### CI ゲートが合う場面

CI ゲートは、前提がステップの外で、始まる前に決まっているときの手です。「lint やビルドに通っていなければ、Claude のレビューを始めない」は、前の CI ゲートで確実に守れます。問題文に「途中で付く」「差し替わる」のように、ステップの最中に状態が変わることが書かれていたら、CI ゲートでは足りないと読みます。

#### 現場で、より確実にするなら

ここからは、このサイトの分析です。

- フックでコマンドの文字列を見て判定する場合、Claude が一致しない書き方で同じ操作をする余地が残ります。公式ドキュメントも、Bash の権限ルールについて同じ注意を書いています。
- より確実にするなら、公開を専用のツールにして、ツールの中で結果を確かめ、生の公開コマンドは使えないようにします。上の「順番を守らせる 2 つの作り方」の、前提条件のゲートと同じ考え方です。

### 委任の回数のように、数える決まりはフックで守る（権限の確認の順番）

Agent SDK で、コーディネーターがサブエージェントに調べものを任せる調査アシスタントがあるとします（説明のための例です）。費用と時間を抑えるため、「1 回の実行で、委任は 5 回まで。6 回目以降は拒否する」という決まりがあり、例外はありません。

確実に守らせるには、`matcher` を `Agent` にした `PreToolUse` フックで委任の回数を数え、6 回目以降に `permissionDecision: "deny"` を返します。試験ガイドの 1.5 は、外へ出るツールの呼び出しを横取りして決まりを当てはめるフックを挙げ、確実な遵守が要るビジネスの決まりにはフックを選ぶ、としています。委任も Agent ツールの呼び出しなので、同じように止められます。

#### 1 回のツールの呼び出しが確かめられる順番

ほかの選択肢を見分けるには、ツールの呼び出しが、どの順番で確かめられるかを知っておきます。公式の Configure permissions（Agent SDK）によると、次の順です。どこかの段で決まれば、そこで終わります。

1. **フック**：拒否できる。フックが `allow` を返しても、② と ③ は確かめられる。
2. **deny ルール**（`disallowed_tools` や設定ファイル）：一致すれば拒否。
3. **ask ルール**：一致すれば、⑥ の確認に回す。
4. **権限モード**：`default` モードなら、次の段へ進む。
5. **allow ルール**（`allowed_tools` や設定ファイル）：一致すれば承認。ツールがもともと確認を求めない呼び出しも、ここで承認される。
6. **`canUseTool`**（確認のコールバック。許すかどうかを決める自分の関数）：①〜⑤ のどこでも決まらなかった呼び出しだけが届く。

公式ドキュメントは、前の段で承認されたツールは `canUseTool` に届かない、と注意しています。さらに、Agent ツールは、`default` モードでも実行の前に確認を求めないツールに挙げられています。

<figure class="fig">
<svg viewBox="0 0 680 590" role="img" aria-labelledby="fig-dlim-title">
<title id="fig-dlim-title">Agent ツールの呼び出しが確かめられる順番。① フックが回数を数え、6 回目以降は拒否して理由を Claude に返す。1〜5 回目は ② deny ルール、③ ask ルール、④ 権限モードを通り、⑤ allow ルールで承認されて実行される。⑥ canUseTool には届かない</title>
<defs><marker id="fig-dlm" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g class="fig-purple"><rect x="40" y="20" width="360" height="44" rx="8"/><text class="fig-th" x="220" y="42" text-anchor="middle" dominant-baseline="central">Claude が Agent ツールを呼ぶ</text></g>
<line class="fig-arr" x1="220" y1="66" x2="220" y2="86" marker-end="url(#fig-dlm)"/>
<g class="fig-teal"><rect x="40" y="90" width="360" height="50" rx="8"/><text class="fig-th" x="220" y="108" text-anchor="middle" dominant-baseline="central">① フック（PreToolUse）</text><text class="fig-ts" x="220" y="127" text-anchor="middle" dominant-baseline="central">回数を数える。6 回目からは deny</text></g>
<line class="fig-arr" x1="402" y1="115" x2="436" y2="115" marker-end="url(#fig-dlm)"/>
<rect class="fig-box" x="440" y="90" width="200" height="50" rx="8"/>
<text class="fig-th" x="540" y="108" text-anchor="middle" dominant-baseline="central">6 回目以降：拒否</text>
<text class="fig-ts" x="540" y="127" text-anchor="middle" dominant-baseline="central">理由が Claude に届く</text>
<text class="fig-ts" x="232" y="152" dominant-baseline="central">1〜5 回目</text>
<line class="fig-arr" x1="220" y1="142" x2="220" y2="162" marker-end="url(#fig-dlm)"/>
<g class="fig-gray"><rect x="40" y="166" width="360" height="50" rx="8"/><text class="fig-th" x="220" y="184" text-anchor="middle" dominant-baseline="central">② deny ルール</text><text class="fig-ts" x="220" y="203" text-anchor="middle" dominant-baseline="central">回数は見られない。一致なし</text></g>
<line class="fig-arr" x1="220" y1="218" x2="220" y2="238" marker-end="url(#fig-dlm)"/>
<g class="fig-gray"><rect x="40" y="242" width="360" height="50" rx="8"/><text class="fig-th" x="220" y="260" text-anchor="middle" dominant-baseline="central">③ ask ルール</text><text class="fig-ts" x="220" y="279" text-anchor="middle" dominant-baseline="central">一致なし</text></g>
<line class="fig-arr" x1="220" y1="294" x2="220" y2="314" marker-end="url(#fig-dlm)"/>
<g class="fig-gray"><rect x="40" y="318" width="360" height="50" rx="8"/><text class="fig-th" x="220" y="336" text-anchor="middle" dominant-baseline="central">④ 権限モード</text><text class="fig-ts" x="220" y="355" text-anchor="middle" dominant-baseline="central">default。次の段へ</text></g>
<line class="fig-arr" x1="220" y1="370" x2="220" y2="390" marker-end="url(#fig-dlm)"/>
<g class="fig-teal"><rect x="40" y="394" width="360" height="50" rx="8"/><text class="fig-th" x="220" y="412" text-anchor="middle" dominant-baseline="central">⑤ allow ルール</text><text class="fig-ts" x="220" y="431" text-anchor="middle" dominant-baseline="central">承認。Agent は確認を求めないツール</text></g>
<line class="fig-arr" x1="402" y1="419" x2="436" y2="419" marker-end="url(#fig-dlm)"/>
<g class="fig-teal"><rect x="440" y="394" width="200" height="50" rx="8"/><text class="fig-th" x="540" y="412" text-anchor="middle" dominant-baseline="central">実行</text><text class="fig-ts" x="540" y="431" text-anchor="middle" dominant-baseline="central">サブエージェントが動く</text></g>
<line class="fig-arr" x1="220" y1="446" x2="220" y2="490" stroke-dasharray="4 3"/>
<text class="fig-ts" x="232" y="468" dominant-baseline="central">ここから先へは進まない</text>
<rect class="fig-box" x="40" y="494" width="360" height="50" rx="8" stroke-dasharray="4 3"/>
<text class="fig-th" x="220" y="512" text-anchor="middle" dominant-baseline="central">⑥ canUseTool</text>
<text class="fig-ts" x="220" y="531" text-anchor="middle" dominant-baseline="central">Agent の呼び出しは届かない</text>
<text class="fig-ts" x="340" y="572" text-anchor="middle" dominant-baseline="central">紫は Claude、緑は呼び出しが決まる段、点線は届かない段</text>
</svg>
<figcaption>図 11　Agent ツールの呼び出しが確かめられる順番。6 回目以降は ① のフックで拒否され、1〜5 回目は ⑤ で承認されて実行される。どちらの場合も、⑥ の canUseTool には届かない。</figcaption>
</figure>

#### フックで数える

```python
from claude_agent_sdk import ClaudeAgentOptions, HookMatcher

def make_delegation_limiter(limit):
    count = 0

    async def limit_delegation(input_data, tool_use_id, context):
        nonlocal count
        count += 1
        if count > limit:
            return {
                "hookSpecificOutput": {
                    "hookEventName": input_data["hook_event_name"],
                    "permissionDecision": "deny",
                    "permissionDecisionReason":
                        f"委任は 1 回の実行で {limit} 回までです。"
                        "これまでの結果でまとめてください。",
                }
            }
        # 決定なし。ふだんの権限の扱いに進む
        return {}

    return limit_delegation


def make_options():
    # 実行ごとに作り直し、回数を 0 から数える
    limiter = HookMatcher(
        matcher="Agent",
        hooks=[make_delegation_limiter(5)],
        on_failure="block",
    )
    return ClaudeAgentOptions(
        allowed_tools=["Read", "Agent"],
        agents=agents,  # サブエージェントの定義
        hooks={"PreToolUse": [limiter]},
    )
```

- `matcher="Agent"` なので、Agent ツールを呼ぶときだけ動きます。
- 回数は、フックの関数の外に置いた `count` で数えます。deny ルールは、ツールの名前や引数の形を見るだけで、何回目かは見られません。数える決まりは、ルールでは書けないのでフックにします。
- 実行ごとに `make_options()` を呼び直して、回数を 0 に戻します。同じオプションを使い回すと、前の実行の回数が残ります。
- `deny` の理由（`permissionDecisionReason`）は、Claude に見せられます（Hooks reference）。「これまでの結果でまとめて」と書けば、Claude がまとめに移る手がかりになります。まとめに移るかどうかは Claude の判断ですが、6 回目以降を実行しないという決まりは、フックが守っています。
- `on_failure="block"` は、フックそのものがエラーになったときに、呼び出しを止める設定です。書かなければ、フックが壊れたときに Agent はそのまま実行されます（Agent SDK の Hooks。Python の Agent SDK v0.2.177 以降）。
- サブエージェントも、さらにサブエージェントを呼べます（既定で 3 層まで）。ツールのフックは、サブエージェントの中で動いたときに `agent_id` と `agent_type` を受け取るので、コーディネーターの委任だけを数えたいときは、これで見分けられます。
- このサイトで作った例で、動かしてはいません。

#### ほかの選択肢が外れる理由

- **`canUseTool` で数える**：⑥ に届くのは、①〜⑤ のどこでも決まらなかった呼び出しだけです。Agent ツールの呼び出しは ⑤ で承認されるので、届かず、数えも止めもしません。
- **コーディネーターの `max_turns=5`**：ターンはループの 1 周で、委任の回数ではありません。Claude は 1 回の応答で複数の Agent ツールを呼べるので、5 ターンでも 5 回を超えることがあります。また、最後の文章だけの応答も 1 ターンに数えるので、まとめる前に `error_max_turns` で止まることもあります（How the agent loop works）。
- **各サブエージェントの `AgentDefinition` の `maxTurns=5`**：サブエージェント 1 つが何周するかの上限です。コーディネーターが何回任せるかは変わりません。

#### 見抜き方

1. 選択肢の仕組みが、確認の順番のどこで決まるかを見る。`allowed_tools` にあるツールや、もともと確認を求めないツール（Agent、作業フォルダーの中の読み取りなど）は、⑤ までに承認されるので、`canUseTool` の選択肢は外す。
2. 「確実に」「必ず」なら、フックか deny ルール。
3. 回数や金額の合計のように、状態を数える決まりは、deny ルールでは書けない。フックで数える。
4. 上限の設定（`max_turns`、`maxTurns`）は、何を数えているかを確かめる。ターンと委任の回数は違う。

#### 前の問題との関係

- 分野 3 の [「CLAUDE.md に残すものと、設定へ移すもの」](./architect-3-claude-code#claude-md-に残すものと、設定へ移すもの)：例外のない決まりは、フックか deny ルールに移します。今回は数える決まりなので、そのうちのフックです。
- 分野 3 の [「コマンドが毎回拒否されるときは、許可のルールに入れる」](./architect-3-claude-code#コマンドが毎回拒否されるときは、許可のルールに入れる)：`claude -p` では、deny、ask、権限モード、allow の順に確かめます。Agent SDK では、その前にフック、後ろに `canUseTool` が付きます。

#### 実際の現場では

委任の回数を絞るのは、費用と時間を抑えるためです。費用だけが目的なら、`max_budget_usd`（費用の上限）も使えます（[1.1 の「Agent SDK では、ループの上限を設定で決める」](#agent-sdk-では、ループの上限を設定で決める)）。ただし、費用の上限は見積もりで止めるので、少し超えることがあり、公式ドキュメントは余裕を持たせるよう書いています。回数のフックと費用の上限は、一緒に置くことが多い、というのがこのサイトの見方です。

### 試験での見分け方

1. 問題文に「確実に」「必ず」「強制する」「保証する」「確定的に」があるか。あれば、プロンプトを直す選択肢は外す。
2. すでに指示しているのに守られていない、と書かれているか。書かれていれば、指示を強くする選択肢は、効かなかった方法の続きなので外す。
3. 残った選択肢は、**実行の前**に止めているか。実行の後に見つけるものは、止めたことにならない。
4. フックの選択肢は、**いつ動くか**を確かめる。止めたい時点で動かないフックは、確実ではない。
5. 決まりが上限を決めている単位（1 回、1 件の注文、1 つの会話、1 日）と、検査の単位をそろえる。小さい単位で見る検査は、分けた呼び出しが通る。
6. 止めたあとの次の手が決まりで決まっているなら、それもコードで行っているかを見る。理由の文で Claude に促すだけの選択肢は、次の手が Claude の判断になる。
7. 問題文にログがあれば、各選択肢でログを 1 つずつ再生し、すべてのログが直るかを確かめる。ログは、Claude が何をどう読んで次に何をしたかを見せている。
8. 最初の「〜で構築しています」で、土台を読む。Messages API なら検査はループの中、Agent SDK ならフックになる。
9. 条件が、作業の途中で決まったり変わったりするなら、**操作の直前に、その時点の状態を確かめる仕組み**を選ぶ。CI ゲートは、ステップの前では早すぎ、後では遅すぎる。権限ルールは、コマンドの形しか見られない。

### 紛らわしいもの

- **ビジネスエラーに説明を付けて返すことと、決まりを強制することは違う。** 分野 2 の 2.2 では、決まりに反したときに、やり直せないことと分かりやすい説明を付けて返します。これは、Claude が状況を理解し、お客さんに正しく伝えるための情報です。必ず人のレビューへ回す、という決まりの実行を、Claude に任せる理由にはなりません。
- **`tool_choice` で引き継ぎのツールを強制する方法は、きっかけが要る。** 「上限を超える呼び出しが出たら、次のリクエストで `tool_choice` を使う」という作りは、きっかけになる呼び出しが出ないと動きません。最初から分けて呼ばれると、強制は一度も起きません。
- **`PostToolUse` が役に立たないわけではない。** 結果の形をそろえる（日付の書き方を統一するなど）、実行の記録を残す、といった用途に使います。順番を守らせる用途に合わないだけです。
- **プロンプトの指示が不要になるわけではない。** 好みや目安のように、たまに外れても困らないことは、プロンプトで伝えれば足ります。
- **ツールを使えなくすることと、順番を守らせることは違う。** 1 つのエージェントからツールを外すと、先の手順が済んだあとも使えません。複数のエージェントで、確認を受け持つ役にだけ残すのは、これとは別です。確認が済めば、その役が呼べます。
- **「確定的に」は、Claude の判断を通らない仕組みのこと。** ツールを渡すかどうかと、フックがこれに当たります。Agent SDK のターン数や費用の上限（`max_turns`、`max_budget_usd`）も同じです。プロンプトの指示は、どれだけ詳しくても、Claude への依頼です。
- **「確実なら、フック」は、フックとプロンプトを比べたときの話。** 試験ガイドの 1.5 は、決定論的に守らせるフックと、確率的に守られるプロンプトの指示を比べています。比べる相手が、SDK に既製の設定（ターン数や費用の上限）や、ツールの権限なら、そちらのほうが確実なことがあります。
- **フックは、動く時点が決まっている。** `PreToolUse` はツールが動く前、`PostToolUse` はツールが動いた後、`Stop` は Claude が応答を終えるときです。ツールの呼び出しが何百回も続いている間、`Stop` のフックは一度も動きません。そのため、費用の上限を守らせる用途には使えません（[1.1 の「Agent SDK では、ループの上限を設定で決める」](#agent-sdk-では、ループの上限を設定で決める)）。

- **CI ゲートも、Claude の判断を通らない。** CI ゲートは、CI のステップとして動くコードです。フックと同じく確実ですが、見えるのはステップの前と後だけです。違いは確実さではなく、動く時点です。

## 1.4 人に引き継ぐときに渡すもの

この節は、課題 1.4 のうち、処理の途中で人の担当者に引き継ぐときに、**何を渡すか**を扱います。いつ人に回すかは、分野 5 の課題 5.2 の内容です（[分野 5 の「5.2 人に回すときと、自分で進めるとき」](./architect-5-context-reliability#_5-2-人に回すときと、自分で進めるとき)）。

### 要点

- **受け取る人は、エージェントとの会話を見られないことがある。** 見られない相手には、判断に必要な要点を、引き継ぎの中に書いて渡します。サブエージェントに仕事を任せるときと同じ考え方です（[1.3 の紛らわしいもの](#_1-3-サブエージェントに仕事を任せる前提)）。
- **渡すのは、調べて分かったことと、勧める対応。** 試験ガイドは、処理の途中で引き継ぐときの中身として、次を挙げています。
  - 顧客の詳細（顧客 ID など）
  - 根本原因の分析（何が問題を起こしたか）
  - 金額（返金額など）
  - 推奨されるアクション（エージェントが勧める対応）
- **項目を決めた形で渡す。** 試験ガイドの言葉では「構造化された引き継ぎ」です。項目の名前と中身を組にして、毎回同じ項目で書きます。抜けや書き方のばらつきが出ず、担当者は、どこを見れば何が分かるかを迷いません。
- **勧める対応は、案として渡す。** 承認するかどうかを決めるのは、人の担当者です。勧める理由（根拠）を添えると、担当者は、案が正しいかをすぐに確かめられます。

### 例：引き継ぎの項目

通販の請求の窓口で、同じ注文に 2 回請求されたという問い合わせを考えます。エージェントは、顧客と注文の記録をツールで確かめ、原因まで分かりました。ただし、返金には人の担当者の承認が要ります。

| 項目 | 中身 | 例 |
|---|---|---|
| 顧客 | 顧客 ID | C-1024 |
| 注文 | 注文番号と、問題の請求 | A-5531。同じ金額の請求が 2 件 |
| 原因 | 調べて分かった、問題の原因 | 決済の再送で、二重に請求された |
| 金額 | 対応にかかわる金額 | 4,800 円 |
| 勧める対応 | エージェントが勧める対応 | 2 件目の請求を返金する |
| 根拠 | 勧める理由と、確かめた手段 | 注文の記録で、同じ注文に請求が 2 件あると確かめた |

`escalate_to_human` のような引き継ぎのツールを作るときは、この項目をツールの入力として決めておきます。考え方は、出力の形をスキーマで決めるのと同じです（[分野 4](./architect-4-prompt-output)）。

### 試験での見分け方

1. 受け取る人が、会話の記録を見られるか。見られないなら、要点を書いて渡す選択肢を選ぶ。
2. エージェントが、もう調べて分かったことがあるか。あれば、それを捨てる選択肢（最初のメッセージだけを渡す、など）は外す。
3. 渡す中身が、そのまま判断に使える形か。記録の置き場所（参照 ID や URL）だけを渡すものは、担当者に探させることになる。

### 紛らわしいもの

- **記録を保存すること自体は、誤りではない。** 監査や、あとからの検証に役立ちます。ただ、問われているのが「何を渡すか」なら、置き場所だけでは答えになりません。
- **「先入観なく判断できる」は、確かめた事実を捨てる理由にならない。** ツールで確かめた事実は、エージェントの意見ではありません。勧める対応を、事実とは別の項目に書けば、担当者は、事実と案を分けて読めます。
- **勧める対応だけでも足りない。** 根拠となる事実がなければ、担当者は、案が正しいかを確かめられません。
- **いつ人に回すかは、別の論点。** たとえば、顧客が人の対応を求めたときや、ポリシーにない例外のときです（試験ガイドの 5.2）。この節は、回すと決めたあとに何を渡すかです。

## 1.6 作業の分け方を選ぶ（決まった手順か、動的な分解か）

この節は、課題 1.6 の、作業の分け方のパターンを選ぶ考え方を扱います。

### 要点

- **分ける軸は、「次に何をするかが、入力を見る前に決まっているか」。** 試験ガイドは、固定の逐次パイプライン（プロンプトチェーン）と、途中で分かったことに応じた動的な分解の使い分けを求めています。「予測可能な多面的レビューにはプロンプトチェーン、オープンエンドな調査には動的な分解」です。
- **Anthropic の記事「Building effective agents」は、2 種類の仕組みを分けています。**
  - **ワークフロー**：あらかじめコードで決めた道筋に沿って、LLM とツールを動かす
  - **エージェント**：LLM が自分で、次の手順やツールの使い方を決めていく
- **まず単純な方法から。** 記事は、エージェントは費用と待ち時間を払って柔軟さを得るものなので、最も単純な方法を探し、必要なときだけ複雑にするよう勧めています。

### 分け方のパターン

記事が挙げるパターンのうち、試験に出やすい 4 つです。

- **プロンプトチェーン**：作業を決まった順番のステップに分け、ステップごとに別々に呼び出す。「決まったサブタスクに、きれいに分けられる」作業に向く。途中の出力をプログラムで確かめる「ゲート」を置ける。
- **ルーティング**：入力を種類に分け、種類ごとの処理に振り分ける。「別々に扱ったほうがよい、はっきりした種類がある」作業に向く（例：問い合わせを、一般、返金、技術サポートに振り分ける）。
- **並列化**：互いに関係しないサブタスクを同時に動かす。あらかじめ決めたサブタスクを分けて動かす形（分割）と、同じ作業を複数回動かして結果を比べる形（投票）がある。
- **オーケストレーターとワーカー**：中央のモデルが入力を見て、必要なサブタスクを決め、ワーカーに任せて結果をまとめる。「必要なサブタスクを予測できない」作業に向く（例：依頼ごとに変更するファイルが違うコーディング、複数の情報源から集める調べもの）。記事は、並列化との違いを「サブタスクがあらかじめ決まっておらず、入力に応じてオーケストレーターが決める」点だとしています。

### プロンプトチェーンを、今のモデルでも使う理由

公式ドキュメント（Prompting best practices）は、今のモデルは考える機能やサブエージェントを使って、多くの段階的な推論を内部でこなせると書いています。そのうえで、明示的なチェーンは次のときに今も役に立つとしています。

- 途中の出力を確かめたいとき
- 決まった手順の流れを、必ず守らせたいとき

ステップごとに別々の API 呼び出しになるので、どの時点でも記録、評価、分岐ができます。最もよく使われる形は、「下書きを作る → 基準に照らして見直させる → 見直しをもとに直させる」という自己修正のチェーンです。

### 例：毎回同じ 3 つの観点で見るコードレビュー

プルリクエストごとに、コーディング規約、セキュリティ、ドキュメントの網羅性の 3 つの観点で見る場面です。どの観点も「ファイルを読む → 解析ツールを実行する → レポートの 1 セクションを書く」の流れで、すべてのプルリクエストで同じです。することも順番も決まっているので、プロンプトチェーンにします。

1. **プログラム**：変更されたファイルの一覧と差分を取り出す
2. **Claude**：規約の観点（ファイルを読む、リンターを実行する、セクションを書く）
3. **プログラム（ゲート）**：決まった形か、ツールを実行したか、指摘のファイルと行が実在するか
4. **Claude**：セキュリティの観点（同じ 3 段階）→ ゲート
5. **Claude**：ドキュメントの観点（同じ 3 段階）→ ゲート
6. **Claude**：統合（3 つのセクションだけを受け取り、1 つのレポートにまとめる）

- 観点ごとに新しい呼び出しにするので、読み込んだファイルや解析ツールの出力が、1 つのコンテキストに積み上がりません。試験ガイドの言う「注意の希薄化」を避けられます。
- ゲートで合格しなければ、何が合わなかったかを具体的に伝えて、そのステップだけをやり直させます。
- 統合のステップは、ファイルやツールの出力を受け取りません。ゲートを通ったセクションだけを受け取ります。

観点のステップのプロンプトは、たとえば次のようになります。

```text
あなたは、コードレビューの「コーディング規約への準拠」だけを担当します。
セキュリティとドキュメントは、別の担当が見るので、触れないでください。

<対象>
プルリクエスト番号：{PR番号}
変更されたファイル：{変更ファイルの一覧}
</対象>

<手順>
1. 変更されたファイルを読む。
2. リンターを実行する：{チームで決めたリンターのコマンド}
3. リンターの指摘と、チームの規約の文書に照らして、違反を洗い出す。
</手順>

<出力>
指定の JSON スキーマに合わせて返してください。
指摘ごとに、ファイル、行番号、決まりの名前、内容、重大度（高・中・低）を書きます。
行番号は、実際に読んだファイルの中の行だけを書いてください。
</出力>
```

統合のステップのプロンプトは、たとえば次のようになります。

```text
3 人の担当が書いたレビューの結果を、
1 つのレポートにまとめてください。
ファイルを読み直したり、ツールを実行したりはしないでください。

<規約>{規約の JSON}</規約>
<セキュリティ>{セキュリティの JSON}</セキュリティ>
<ドキュメント>{ドキュメントの JSON}</ドキュメント>

<書き方>
- 最初に、マージの前に直す必要がある指摘
  （重大度「高」）を並べる。
- 同じファイルの同じ行に、複数の担当から指摘があれば、
  1 つにまとめ、両方の観点を書く。
- 指摘のない観点も、「指摘なし」としてセクションを残す。
</書き方>
```

「指摘のない観点もセクションを残す」と決めておくと、3 つの観点をすべて見たことを、レポートから確かめられます。

**オーケストレーターにした場合との違い**：中央のモデルに「このプルリクエストに必要な確認を判断して、担当に任せて」と頼むと、「ドキュメントの変更はないから、ドキュメントの担当は要らない」と判断することがあり得ます。判断を誤れば、確認が抜けます。呼ぶ担当が実行ごとに変わるので、レポートの形もそろいません。プロンプトチェーンでは、どの担当を呼ぶかをプログラムが決めているので、この判断が起きません。

**大きなレビューでも、同じ考え方を使います。** 試験ガイドは、大規模なコードレビューを、ファイルごとのローカルな分析と、ファイルをまたいだ統合の分析に分ける形を挙げています。ファイルを 1 つずつ見るステップと、ファイルどうしの関係を見るステップを、別の呼び出しにします。

### 動的な分解が合う場面

試験ガイドの例は、「レガシーのコードベースに、包括的なテストを追加する」です。

1. まず、コードベースの構造を把握する。
2. 影響の大きい領域を見つける。
3. 優先順位を付けた計画を立て、依存関係が分かるにつれて計画を直す。

何を、どの順で進めるかは、調べた結果で変わります。試験ガイドは、各ステップで分かったことをもとにサブタスクを作る、適応的な調査計画の価値を挙げています。

#### オープンエンドな依頼だと気づく手がかり

- 「包括的に」「改善して」「調べて」のような、範囲の広い依頼
- 優先順位や範囲の指定がない
- 中身を見ないと、次の手が決まらない

たとえば「包括的なテストを足す」は、何をどこまで書けば包括的なのかが決まっていません。優先するモジュールの指定もなければ、順番も決まっていません。反対に、「毎回、同じ 3 つの観点でレビューする」は、入力を見る前にすることが決まっています。

#### 「最初に」と聞かれたら、1 段目の「構造の把握」を選ぶ

上の 3 つの段階は、この順でしか進められません。後ろの段階は、前の段階で分かったことを使うからです。

- どこの影響が大きいかは、構造を調べるまで分かりません。
- 優先順位は、影響の大きい所が分かるまで付けられません。

構造は、ファイルを全部読まずにつかみます。分野 2 の「[大きなリポジトリでは、パスで絞ってから中身を探す](./architect-2-mcp#大きなリポジトリでは、パスで絞ってから中身を探す)」と同じ道具の使い方です。

1. **Glob**：ファイルの名前で探す。ディレクトリの構成から、どんなモジュールがあるかが分かる。
2. **Grep**：ファイルの中身で探す。あるモジュールを import している箇所を探せば、どれだけのモジュールから使われているかが数えられる。多くのモジュールから使われているもの（結合の強いもの）は、不具合の影響が広く及ぶので、テストを先に書く候補になる。
3. **Read**：候補に挙がったファイルだけを読み、import をたどる。

試験ガイドの 2.5 も、Grep で呼び出し元を探すことと、import をたどって少しずつ理解することを挙げています。

ここで import を探すのは、知りたいことが「どのモジュールが、多くのモジュールから使われているか」という、モジュール単位の情報だからです。1 つの関数の呼び出し元を全部探すときは、探す単位が関数の名前に変わります（分野 2 の「[別の名前で公開された関数の呼び出し元を、漏れなく探す](./architect-2-mcp#別の名前で公開された関数の呼び出し元を、漏れなく探す)」）。

ほかの始め方が合わない理由は、次のとおりです。

| 始め方 | 合わない理由 |
|---|---|
| 優先順位を付けた計画を、先に立てさせる | 内容は 3 段目として正しい。ただ、構造を調べる前に立てると、根拠のない優先順位になる |
| すべてのファイルを Read で読んでから、計画を立てさせる | 読んだ中身がコンテキストを圧迫し、[中ほどの情報を取りこぼしやすくなる](./architect-5-context-reliability#長い入力では、中ほどが取りこぼされやすい-位置の影響)。優先順位に要るのは、関数の中身ではなく、構造と依存の関係 |
| ファイルを数で均等に分け、サブエージェントに同じ指示で任せる | モジュールの重要度も依存も見ていない。モジュールをまたぐテストは、担当の境目で抜け落ちる |

#### 実際の現場では

テストのない古いコードにテストを足すときは、いきなり全部に書くことはしません。よく使われている所、よく変更される所、壊れると困る所から始めるのが一般的です。まず今の動きをそのまま記録するテストを書き、変えても壊れていないことを確かめられるようにしてから、直していきます。エージェントに任せるなら、「まず構造を調べてから計画を立てる」と、システムプロンプトに書いておくこともできます。ここは一般的な作り方の話で、公式ドキュメントで確かめた内容ではありません。

### レビューで、見るファイルを前もって決められないとき

試験ガイドは、大きなコードレビューを、ファイルごとの分析と、ファイルをまたぐ統合の分析に分ける形を挙げています（上の「例：毎回同じ 3 つの観点で見るコードレビュー」の最後）。この形には、前提があります。**どのファイルを見ればよいかを、前もって決められること**です。

#### 例：文字列の名前で呼ばれる関数

CI で動かすレビューを考えます（このサイトで作った例です）。

- 今のレビューは、差分と、変更されたファイルの全文を 1 つのプロンプトに入れ、1 回の呼び出しで見ている。変更されていないファイルは入れていない。
- あるプルリクエストで、関数 `calc_shipping` の引数の順番を入れ替えた。
- この関数は、プラグインの登録表に `"shipping.calc"` という文字列の名前で登録され、実行時に、その文字列で呼ばれている。呼んでいるのは、変更されていない別のファイル。
- レビューは、呼び出し側が古い順番のままであることを指摘しなかった。

見逃した原因は、**呼び出し側のファイルが、プロンプトに入っていない**ことです。Claude は、見ていないコードの誤りを指摘できません。

直し方を、「入れるファイルを、どう決めるか」で比べます。

- **段階的に考えさせる指示を足す**：入れるファイルは変わりません。呼び出し側を見ないまま、影響を推測させることになります。推測の「影響があるかもしれません」は、誤検知にもなります。
- **ファイルごとに分け、直接 import しているファイルを足して、最後に統合する**：試験ガイドの形です。ただ、文字列の名前で呼ぶ側は、import の関係に現れません。足したファイルの中に、呼び出し側が入りません。
- **静的解析の依存グラフで、近くのファイルを全部入れる**：同じ理由で、呼び出し側は依存グラフに現れません。プロンプトが大きくなり、注意も薄れます。
- **ツールでコードベースを調べるエージェントにする**：Claude が、調べながら見るファイルを決めます。前もって決める必要がありません。

最後の方法で、Claude は次のように調べられます。

1. 関数の名前 `calc_shipping` で Grep を使い、登録表を見つける。
2. 登録表を Read で読み、登録の名前が `"shipping.calc"` だと確かめる。
3. `shipping.calc` で Grep を使い、その名前で呼ぶ箇所を見つける。
4. 呼び出し側を Read で読み、引数の順番が古いままかを確かめる。

静的な解析は、「この文字列が、実行時にこの関数を指す」ことをたどれません。Grep は文字の並びを探すので、登録表の文字列も見つけます。名前が変わっていれば一覧を作ってから探す、という手順は、分野 2 の「[別の名前で公開された関数の呼び出し元を、漏れなく探す](./architect-2-mcp#別の名前で公開された関数の呼び出し元を、漏れなく探す)」と同じです。

#### CI で動かすときに決めること

- **`-p` で動かし、使うツールを許可する。** 公式ドキュメント（Run Claude Code programmatically）では、`--allowedTools` で、確認なしに使うツールを指定します。レビューなら、読み取りのツール（Read、Grep、Glob）に絞ります。
- **ターン数に上限を付ける。** `--max-turns` は、print モード（`-p`）だけで使え、既定では上限がありません（CLI reference）。調べる範囲と費用の歯止めです。
- **Grep と Glob は、名前を書いて戻す。** macOS と Linux では、Grep と Glob は既定で外れていて、Claude は Bash の `grep` と `find` で探します。`--allowedTools` に Grep か Glob の名前を書くと、両方が戻ります（Tools reference）。
- **時間がかかってもよい作りにする。** エージェントは 1 回の呼び出しより時間がかかります。レビューを非同期に投稿し、プルリクエストの作成を止めない作りなら、選べます。
- CLAUDE.md と `--bare` の関係は、[分野 3 の「対話なしで動かす（`-p`）」](./architect-3-claude-code#対話なしで動かす-p)にまとめています。

上限で止まったレビューを、完了したものとして投稿しないことも大事です（[1.1 の「止まったあとも、コードで必ず閉じる」](#止まったあとも、コードで必ず閉じる)）。

**実際の現場では**、文字列の名前で呼ぶ作りは、型の検査や静的な解析が効かないので、結合テスト（実際に登録表を通して呼ぶテスト）で守るのがふつうです。エージェントのレビューは、テストの代わりではなく、早めに気づくための追加の網です。ここは一般的な作り方の話で、公式ドキュメントで確かめた内容ではありません。

### 原因の分からない調査は、分かったことで計画を組み替える

上の「動的な分解が合う場面」の補足です。関係する部品も原因も分からない調査は、範囲の決まっていない作業の典型です。試験ガイドの 1.6 が挙げる、各ステップで分かったことをもとにサブタスクを作る、適応的な調査計画が合います。

#### 例：ときどき起きるエラーの原因を探す

ウェブのアプリで、1 日に数回だけ、画面にエラーが出るとします（説明のための例です）。どの部品が関係しているかも、まだ分かりません。動的な分解では、次のように進みます。

1. エラーの記録（ログ）を読む → データベースの接続を待つところで、時間切れになっていると分かる。
2. そこで、データベースの層を調べる → 処理の途中で例外が起きたとき、借りた接続を返さない処理が見つかる。
3. そこで、その処理を呼ぶ経路を調べる → どの操作のときに例外が起きるかが分かる。

2 番目と 3 番目のサブタスクは、前の段で分かったことがなければ、作れませんでした。1.1 の「[次に呼ぶツールは、結果を読んだ Claude が決める](#次に呼ぶツールは、結果を読んだ-claude-が決める)」を、計画の大きさに広げた考え方です。

#### 「読む前に、すべての経路を洗い出した計画を作る」との違い

紛らわしいのは、「コードを読む前に、関係しうるすべての経路を洗い出した包括的な計画を作り、その順に調べる」という選択肢です。計画を立てる点は同じに見えますが、試験ガイドの形とは 3 つの点で違います。

- **作る時点**：試験ガイドは、構造を把握したあとに計画を作ります。選択肢は、読む前に作ります。
- **範囲**：試験ガイドは、影響の大きい所から優先順位を付けます。選択肢は、すべてを並べます。
- **変えられるか**：試験ガイドは、分かるにつれて計画を直します。選択肢は、最初の計画のとおりに進みます。

判断の軸は、作業の大きさではありません。**サブタスクを前もって予測できるか**です。小さなアプリでも、原因の分からない調査は動的な分解です。大きなリポジトリでも、毎回同じ観点で見るレビューはプロンプトチェーンです。

#### 「いつ」の言葉に印を付けて読む

選択肢に「〜する前に」があったら、その時点で、しようとしていることの材料がそろっているかを確かめます。「前に」という言葉そのものは、良くも悪くもありません（このサイトの整理）。

- **実装の前に、Claude に質問させる** → ○。決めることを洗い出すための材料は、人の頭の中にあります（[分野 3 の 3.5](./architect-3-claude-code#何を決めるべきかが分からないときは、先に-claude-に質問させる-聞き取りのやり方)）。
- **1 つの関数を変える前に、詳しい計画を立てる** → ×。小さく決まった変更で、計画が要りません（[分野 3 の「直接実行が正解になる場面」](./architect-3-claude-code#直接実行が正解になる場面)）。
- **コードを読む前に、包括的な計画を作る** → ×。計画の材料（どこが関係しているか）が、まだありません。

#### ほかの選択肢が外れる理由

- **層ごと（画面、API、データベースなど）にワーカーを並列に動かし、最後に統合する**：上の「例：毎回同じ 3 つの観点で見るコードレビュー」の、ファイルごとの分析と統合は、見る観点が決まった作業の形です。原因は層をまたぐ流れの中にあるので、層ごとに分けると手がかりがつながりません。関係のない層にも手間がかかります。
- **決まった調査の手順を、結果に関係なく順に実行する**：プロンプトチェーンの形です。前の段で分かったことが、次の段に生かされません。

### 試験での見分け方

1. **舞台と、問われている対象を分ける。** 問いが「このワークフロー」「この機能」と言っていたら、その部分の条件だけで判断する。舞台にある別の仕事（たとえば、既存コードの調査）の性質に引きずられない。
2. 「すべての〜で同じ」「決まった手順」「毎回」があれば、プロンプトチェーン。
3. 「何が要るか事前に分からない」「調べた結果に応じて」「オープンエンド」があれば、動的な分解（オーケストレーターとワーカー）。
4. 「入力の種類によって、必要な処理が大きく違う」があれば、ルーティング。
5. 選択肢に「モデルが毎回判断する」とあったら、その判断が本当に毎回要るのかを確かめる。決まっていることを判断させる選択肢は、外れ。
6. 「最初に」「次に」と段階を聞かれたら、構造の把握 → 影響の大きい領域の特定 → 優先順位を付けた計画、のどこに当たるかで選ぶ。内容が正しくても、段階が違う選択肢は外れ。
7. ファイルをまたぐ見逃しの問題では、まず「どのファイルを見ればよいかを、前もって決められるか」を確かめる。「文字列で登録」「実行時に解決」「静的な解析では特定できない」とあれば、import や依存グラフで決める選択肢は、試験ガイドの形（ファイルごと＋統合）でも外れ。ツールで調べるエージェントを選ぶ。「非同期」「作成を妨げない」は、時間のかかる方法を選んでよい合図。
8. 原因や関係する部品が分からない調査は、動的な分解。「〜する前に」とある選択肢は、その時点で材料がそろっているかを確かめる。読む前に作る包括的な計画は、材料がないうえに、直していく余地もない。

### 紛らわしいもの

- **「専門のワーカーに任せる」は、それだけでは正解の印ではない。** [1.2](#_1-2-足りないところを、調整役が調べ直させる) で調整役が正解になったのは、調べるまで何が足りないか分からない調べものだったからです。することが最初から決まっていれば、毎回モデルに分け方を決めさせる必要はありません。
- **1 つのプロンプトにまとめるのは、小さな作業なら最も手軽。** ただし、観点ごとにファイルの読み込みやツールの実行があると、情報が積み上がって注意が薄れ、途中の結果も確かめられません。
- **サブエージェントに分けるだけでは、動的な分解にならない。** ファイルの数で均等に分けるのは、入力の中身を見る前に決めた分け方です。動的な分解では、調べて分かったこと（どこが重要か、何に依存しているか）をもとに、次の仕事を決めます。
- **実際に作るなら、並列化も候補になる。** 3 つの観点が互いの結果を必要としないなら、同時に動かして待ち時間を短くできます。試験ガイドは、決まった手順を「固定された逐次パイプライン（プロンプトチェイニング）」と呼んでいるので、試験では「決まった手順ならプロンプトチェーン」で答えます。

## 1.7 セッションの状態、再開、分岐

### 要点

- **セッションには、ツールの結果も含めた履歴が残る。** 続きから始めると、その履歴がそのまま Claude の文脈（コンテキスト。Claude が読む内容）に戻ります。
- **セッションが保存するのは会話で、ファイルではない。** 再開すると、前に読んだファイルの中身は、読んだ時点のまま文脈に戻ります。そのあとファイルが変わっても、会話の中の中身は変わりません。
- **続きを始める方法は 3 つある。** 3 つとも、過去の履歴をまるごと持ち込みます。
  - **continue**：今のフォルダで、いちばん新しいセッションを続けます。会話を 1 つずつ進めるアプリに向きます。
  - **resume**：ID を指定して、そのセッションを続けます。利用者ごとにセッションがあるときや、いちばん新しいもの以外に戻るときに使います。
  - **fork**：履歴をコピーした、新しいセッションを作ります。新しい ID が付き、元のセッションの ID と履歴は変わりません。元を残したまま、別の方向を試すときに使います。
- **resume が向く場面**（Agent SDK のドキュメントの例）
  - 終わった作業の続き。エージェントが既に分析したものを、ファイルを読み直さずに使って、次の作業をさせる。
  - 上限で止まった実行の続き。ターン数（`error_max_turns`）や予算（`error_max_budget_usd`）の上限で止まった実行を、上限を上げて再開する。
  - プロセスを再起動したあと、会話を元に戻す。
- **fork が分けるのは会話の履歴だけで、ファイルは分けない。** fork した側がファイルを書き換えると、同じフォルダで動くほかのセッションからも、その変更が見えます。1 つのセッションの編集を元に戻すなら、ファイルのチェックポイントの機能を使います。2 つの試みを同時に進めてファイルを分けたいなら、作業コピーを分けます（[同時に 2 つのやり方を試すなら、ファイルも分ける](#同時に-2-つのやり方を試すなら、ファイルも分ける)）。
- **試験ガイドが挙げる使い分け**
  - 以前の文脈がおおむね有効なら、resume する。前に分析したファイルが変わっていれば、どのファイルが変わったかを伝える。すべてを調べ直させるのではなく、変わったところだけを分析し直させるためです。
  - 以前のツールの結果が古くなっているなら、構造化した要約を渡して、新しいセッションを始める。古い結果を持ったまま再開するより、信頼性が高くなります。
  - 同じ分析を土台に、2 つのやり方（たとえば、2 つのテストの方針や、2 つのリファクタリングの方法）を比べたいなら、fork で分ける。

**SDK と Claude Code での書き方**

| 方法 | Agent SDK（Python） | Agent SDK（TypeScript） | Claude Code |
|---|---|---|---|
| continue | `continue_conversation=True` | `continue: true` | `claude --continue` |
| resume | `resume=セッションID` | `resume: セッションID` | `claude --resume <ID か名前>` |
| fork | `resume=…` と `fork_session=True` | `resume: …` と `forkSession: true` | `--resume` か `--continue` に `--fork-session` を付ける |

Claude Code では、`claude -n <名前>` で始めるときに、または `/rename <名前>` で途中から、セッションに名前を付けられます。名前を付けたセッションは、`claude --resume <名前>` で再開できます。試験ガイドの「名前付きセッションの再開」は、この使い方です。

### 図で見る：何が新しいセッションに入るか

灰色の 2 つは、昨日の履歴をまるごと持ち込む方法です。緑は、持ち込むものをアプリケーションの側で選ぶ方法です。

<figure class="fig">
<svg viewBox="0 0 680 400" role="img" aria-labelledby="fig-session-title">
<title id="fig-session-title">昨日のセッションから続ける 3 つの方法。resume と fork は、観測結果と判断をすべて持ち込む。新しいセッションと構造化した要約では、選んだ判断だけを渡し、観測結果はツールを実行し直して取る</title>
<defs><marker id="fig-s1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g class="fig-gray"><rect class="fig-box" x="30" y="150" width="200" height="120" rx="8"/><text class="fig-th" x="130" y="178" text-anchor="middle" dominant-baseline="central">昨日のセッション</text><text class="fig-ts" x="130" y="210" text-anchor="middle" dominant-baseline="central">観測結果：検索・分析の出力</text><text class="fig-ts" x="130" y="236" text-anchor="middle" dominant-baseline="central">判断：統合のメモ・下書き</text></g>
<line class="fig-arr" x1="230" y1="185" x2="298" y2="68" marker-end="url(#fig-s1)"/>
<line class="fig-arr" x1="230" y1="210" x2="298" y2="195" marker-end="url(#fig-s1)"/>
<line class="fig-arr" x1="230" y1="235" x2="298" y2="335" marker-end="url(#fig-s1)"/>
<g class="fig-gray"><rect class="fig-box" x="300" y="30" width="350" height="72" rx="8"/><text class="fig-th" x="475" y="54" text-anchor="middle" dominant-baseline="central">resume（ID を指定して再開）</text><text class="fig-ts" x="475" y="80" text-anchor="middle" dominant-baseline="central">昨日の観測結果と判断が、すべて文脈に戻る</text></g>
<g class="fig-gray"><rect class="fig-box" x="300" y="160" width="350" height="72" rx="8"/><text class="fig-th" x="475" y="184" text-anchor="middle" dominant-baseline="central">fork（履歴をコピーして分岐）</text><text class="fig-ts" x="475" y="210" text-anchor="middle" dominant-baseline="central">新しい ID。中身は昨日の履歴のコピー</text></g>
<g class="fig-teal"><rect x="300" y="290" width="350" height="92" rx="8"/><text class="fig-th" x="475" y="314" text-anchor="middle" dominant-baseline="central">新しいセッション＋構造化した要約</text><text class="fig-ts" x="475" y="340" text-anchor="middle" dominant-baseline="central">要約で選んだ判断だけを渡す</text><text class="fig-ts" x="475" y="362" text-anchor="middle" dominant-baseline="central">観測結果は、ツールを実行し直して取る</text></g>
</svg>
<figcaption>図 12　昨日のセッションから続ける 3 つの方法。resume と fork は、古くなった観測結果も持ち込む。データが変わったあとは、緑の方法で、有効な判断だけを渡し、観測結果は取り直す。</figcaption>
</figure>

### 同時に 2 つのやり方を試すなら、ファイルも分ける

fork は、同じ分析から 2 つのやり方を比べるための機能です（試験ガイド 1.7）。ただし、分かれるのは会話だけです。2 つの試みを同時に進め、しかも同じファイルを変えるなら、ファイルも分ける必要があります。

API の設計を長く調べたセッションから、2 つの直し方を試すとします（説明のための例です）。

- 案 1：今の関数に、引数を 1 つ足すだけの小さな直し方
- 案 2：関数をいくつかのモジュールに分け直す大きな直し方

どちらも同じファイルを変えます。2 つのターミナルで、同時に進めます。

<figure class="fig">
<svg viewBox="0 0 680 400" role="img" aria-labelledby="fig-wt-title">
<title id="fig-wt-title">左は fork だけ。会話 A と会話 B に分かれるが、2 つのターミナルは同じフォルダーの同じファイルに書く。右は fork と別の作業コピー。会話も分かれ、ファイルも作業コピー 1 と作業コピー 2 に分かれる</title>
<defs><marker id="fig-wt" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text class="fig-th" x="170" y="24" text-anchor="middle" dominant-baseline="central">fork だけ</text>
<text class="fig-th" x="510" y="24" text-anchor="middle" dominant-baseline="central">fork ＋ 別の作業コピー</text>
<g class="fig-purple"><rect x="60" y="48" width="100" height="48" rx="8"/><text class="fig-th" x="110" y="72" text-anchor="middle" dominant-baseline="central">会話 A</text></g>
<g class="fig-purple"><rect x="180" y="48" width="100" height="48" rx="8"/><text class="fig-th" x="230" y="72" text-anchor="middle" dominant-baseline="central">会話 B</text></g>
<rect class="fig-box" x="60" y="116" width="100" height="44" rx="8"/><text class="fig-ts" x="110" y="138" text-anchor="middle" dominant-baseline="central">ターミナル 1</text>
<rect class="fig-box" x="180" y="116" width="100" height="44" rx="8"/><text class="fig-ts" x="230" y="138" text-anchor="middle" dominant-baseline="central">ターミナル 2</text>
<line class="fig-arr" x1="110" y1="162" x2="158" y2="214" marker-end="url(#fig-wt)"/>
<line class="fig-arr" x1="230" y1="162" x2="182" y2="214" marker-end="url(#fig-wt)"/>
<g class="fig-gray"><rect x="60" y="218" width="220" height="64" rx="8"/><text class="fig-th" x="170" y="240" text-anchor="middle" dominant-baseline="central">同じフォルダー</text><text class="fig-ts" x="170" y="262" text-anchor="middle" dominant-baseline="central">同じファイルに 2 つの試みが書く</text></g>
<text class="fig-ts" x="170" y="312" text-anchor="middle" dominant-baseline="central">ブランチの切り替え、サンドボックス、</text>
<text class="fig-ts" x="170" y="332" text-anchor="middle" dominant-baseline="central">チェックポイントでは、ここは分かれない</text>
<g class="fig-purple"><rect x="400" y="48" width="100" height="48" rx="8"/><text class="fig-th" x="450" y="72" text-anchor="middle" dominant-baseline="central">会話 A</text></g>
<g class="fig-purple"><rect x="520" y="48" width="100" height="48" rx="8"/><text class="fig-th" x="570" y="72" text-anchor="middle" dominant-baseline="central">会話 B</text></g>
<rect class="fig-box" x="400" y="116" width="100" height="44" rx="8"/><text class="fig-ts" x="450" y="138" text-anchor="middle" dominant-baseline="central">ターミナル 1</text>
<rect class="fig-box" x="520" y="116" width="100" height="44" rx="8"/><text class="fig-ts" x="570" y="138" text-anchor="middle" dominant-baseline="central">ターミナル 2</text>
<line class="fig-arr" x1="450" y1="162" x2="450" y2="214" marker-end="url(#fig-wt)"/>
<line class="fig-arr" x1="570" y1="162" x2="570" y2="214" marker-end="url(#fig-wt)"/>
<g class="fig-teal"><rect x="390" y="218" width="120" height="64" rx="8"/><text class="fig-th" x="450" y="240" text-anchor="middle" dominant-baseline="central">作業コピー 1</text><text class="fig-ts" x="450" y="262" text-anchor="middle" dominant-baseline="central">案 1</text></g>
<g class="fig-teal"><rect x="520" y="218" width="120" height="64" rx="8"/><text class="fig-th" x="580" y="240" text-anchor="middle" dominant-baseline="central">作業コピー 2</text><text class="fig-ts" x="580" y="262" text-anchor="middle" dominant-baseline="central">案 2</text></g>
<text class="fig-ts" x="515" y="312" text-anchor="middle" dominant-baseline="central">リポジトリの履歴は共有し、</text>
<text class="fig-ts" x="515" y="332" text-anchor="middle" dominant-baseline="central">ファイルはフォルダーごとに別</text>
<text class="fig-ts" x="340" y="380" text-anchor="middle" dominant-baseline="central">紫は会話（fork で分かれる）。下の段はファイル（作業コピーを分けたときだけ分かれる）</text>
</svg>
<figcaption>図 13　会話の分岐と、ファイルの分離は別のこと。同じファイルを同時に変えるなら、作業コピーも分ける。</figcaption>
</figure>

#### 4 つの方法を比べる

- **試みごとに、別の作業コピー（git worktree など）で動かす（○）**
  - git worktree は、同じリポジトリの履歴を共有しながら、自分のファイルとブランチを持つ、別の作業フォルダーです。2 つの編集が混ざらず、それぞれでテストして比べられます。
  - 会話は、保存したセッション ID を `--fork-session` 付きで再開して分けます。fork と作業コピーを組み合わせる形です。
  - Claude Code では、`claude --worktree <名前>` で、worktree を作ってその中で始められます。
- **fork して、セッションごとに別の git ブランチに切り替える（×）**
  - 1 つの作業フォルダーでチェックアウトできるブランチは、一度に 1 つです。一方が切り替えると、もう一方が編集中のファイルも入れ替わります。
- **fork して、チェックポイントで戻せるようにする（×）**
  - チェックポイントは、そのセッションで Claude が編集したファイルの復元点です。
  - 戻すと、ほかのセッションがそのファイルに加えた変更まで捨てることがある、と公式ドキュメントは注意しています。
- **サンドボックスを有効にする（×）**
  - サンドボックスが制限するのは、Bash などのシェルのコマンドです。書き込める場所を、Claude Code を起動したフォルダーなどに絞ります。
  - Read、Edit、Write は Claude Code が自分で動かすツールなので、サンドボックスでは制限されません。
  - 2 つのセッションが同じフォルダーで動けば、どちらもそのフォルダーに書けます。サンドボックスは「外へ書かせない」仕組みで、「2 つを分ける」仕組みではありません。

#### 試験ガイドとの関係

試験ガイドの 1.7 は、同じ分析から 2 つのやり方を比べるために fork を使う、としています。git worktree、サンドボックス、ファイルを分けることは、試験ガイドには書かれていません。ここで押さえておくのは、「fork で分かれるのは会話だけ」という点です。fork の問題で、「fork すればファイルも分かれる」という前提の選択肢が出たら、誤りと判断できます。

公式ドキュメントで確かめたことは、次のとおりです。

- fork（`/branch`、`--fork-session`）は、会話のコピーを作る。分岐が受け継ぐものとして挙がっているのは、会話の履歴、許可、動いている処理などで、ファイルは入っていない（Manage sessions の Branch a session）。
- 同じセッションを 2 つのターミナルで同時に再開すると、両方が 1 つの記録に書き込み、あとで一方のメッセージが欠けることがある。両方の会話を残すには、それぞれに `--fork-session` を付ける（Manage sessions）。
- worktree ごとにセッションを動かすと、ファイルの別のコピーを編集するので、変更がぶつからない（Run parallel sessions with worktrees）。
- サンドボックスは、Read、Edit、Write を制限しない（Sandboxing）。
- チェックポイントで戻すと、ほかのセッションが加えた変更を捨てることがある（Checkpointing）。

### 試験での見分け方

前のセッションの続きをどう始めるかを問う問題は、次の順に考えます。

1. 前のセッションのあとに、何が変わったかを書き出す。
2. その変化で古くなったのは、観測結果（ツールの結果）か、判断（結論やメモ）かを分ける。
3. 変わったのが一部か、土台全体かを見る。
   - 一部（たとえば、40 のファイルのうち 2 つ）なら、resume して、変わったところを伝える。
   - 土台全体（たとえば、検索の対象の再インデックス）なら、新しいセッションを始めて、構造化した要約を渡す。
   - 古くなったのが用件の中心の値（たとえば、問い合わせ中の注文の状態）のときも、新しいセッションを始める。数は 1 つでも、答えの中身がその値で決まるからです。
4. 土台全体が変わったときは、2 つの手がそろっているかを確かめる。
   - 古い観測結果を、文脈に入れない手（新しいセッションと要約）
   - 新しい観測結果を、取り直す手（データを読みに行くツールやサブエージェントを、実行し直す）
5. 同じ土台から、2 つのやり方を比べたい場面なら、fork を選ぶ。
6. 2 つのやり方を同時に進め、同じファイルを変えるなら、問われているのが「会話」か「ファイルの状態」かを見る。ファイルの状態を分けるのは、別の作業コピー（git worktree など）。fork、ブランチの切り替え、チェックポイント、サンドボックスでは分かれない。

### 紛らわしいもの

- **「古い結果は無視して」と指示するのは、古い結果を消すことにならない。** resume すれば、古い結果は履歴として文脈に戻ります。指示は、その上に 1 文足すだけです。試験では、指示で抑える選択肢より、最初から文脈に入れない選択肢が選ばれます。「最新の結果を優先して」も同じです。指示に従うかは、Claude の判断しだいです。
- **古いツールの結果だけを、履歴から消して再開しても足りない。**
  - 前回の Claude の応答の文（「処理中です」など）に、古い情報が残ります。
  - ツールの結果は、`tool_use` を含む応答と組で履歴に置く決まりです（1.1 の要点）。結果だけを消すと、履歴がこの決まりに合わなくなります。
  - Agent SDK の Work with sessions に載っているセッションの関数は、一覧を出すもの、メッセージを読むもの、名前やタグを付けるものです。保存した履歴から一部のメッセージを消す方法は、書かれていません。
- **再開してから、前のツールを呼び直しても足りない。** 新しい結果は手に入りますが、古い結果も履歴に残ったままです。新しい結果を古い結果の横に足すだけなので、古いほうに引きずられることは防げません。
- **fork も、古い結果をコピーする。** fork は、元を残したまま別の方向を試すための機能で、土台の履歴がまだ正しいことが前提です。
- **実行し直すのは、データを読みに行く側だけ。** 調査の流れが、検索・分析 → 統合 → レポート生成のとき、データが変わって直接古くなるのは、検索と分析の出力です。統合とレポート生成は、新しい観測結果がそろったあとで動かします。統合の判断のうち、有効なものは要約で引き継ぎます。
- **ID が有効でも、中身が新しいとは限らない。** ID が有効なのは、前の会話の記録が残っていて、再開できるということです。会話の中のファイルの内容が今のものかは、別に確かめます。ID そのものが使えなくなる場合は、[セッション ID が無効になるとき](#セッション-id-が無効になるとき)にまとめました。
- **サンドボックスは、2 つのセッションを分けない。** 制限するのはシェルのコマンドの書き込み先で、同じフォルダーで動くセッションどうしは、同じファイルに書けます。Edit や Write は、そもそもサンドボックスの対象外です。
- **continue と resume の違いは、どのセッションを選ぶか。** continue は、今のフォルダの、いちばん新しいセッションです。セッションが複数あるときや、いちばん新しいもの以外に戻るときは、ID を指定して resume します。

### 構造化した要約の例

新しいセッションの最初に渡す要約の、項目の例です。

- 目的：何を調べ、何を作るか
- 有効な判断：確認の担当者が、引き続き有効と認めたもの
- 取り下げた判断：使わないと決めたものと、その理由
- 確かめ直す情報源：更新された文書など
- 前回の時点の状態：いつの時点の値かを付ける（たとえば「12 月 18 日の時点で処理中」）
- まだ分かっていないこと

項目を分けて書くのは、何を引き継ぎ、何を捨てたかを、アプリケーションの側で選び、あとから確かめられるようにするためです。

要約を作るのはアプリケーションです。前回の件の記録（何の用件で、何をして、どうなったか）は、アプリケーションの側の仕組み（問い合わせの管理の仕組みなど）に残しておき、新しいセッションのプロンプトに入れます。

要約に状態を書くときは、注意が要ります（ここからは一般的な実務の話）。「解決状況：処理中」とだけ書くと、古い状態が、要約を通って新しいセッションに入り込みます。いつの時点の値かを書いておけば、Claude は、それを今の状態ではなく前回の記録として扱えます。そのうえで、作業の前にツールで今の状態を取り直させます。Claude がツールを呼ぶ依頼を出し、SDK がツールを実行して、結果を Claude に返します。

### セッション ID が無効になるとき

セッション ID は、保存された会話の記録を指す番号です。記録は、会話ごとに 1 つのファイルとして、セッションを作ったマシンの `~/.claude/projects/<作業フォルダの名前を変換したもの>/<セッション ID>.jsonl` に保存されます。ID を覚えていても、指している記録がなければ、resume も fork もできません。

**ID が有効なことと、中身が新しいことは別です。**

- ID が有効 → 前の会話を取り戻せる。resume という手が使える
- 中身が新しい → 会話の中のファイルの内容が、今のファイルと同じ

ID が有効でも、そのあとファイルが変わっていれば、会話の中の中身は古いままです。変わったところを伝えるか、新しく始めるかは、上の「試験での見分け方」で決めます。

記録がなくなる、または見つからない場合には、次のものがあります。

- **保存期間を過ぎて消えた**：Claude Code は、設定 `cleanupPeriodDays` の日数（初期値は 30 日）より長く使っていない会話の記録を、知らせを出さずに消します。Agent SDK の記録も同じ場所に保存されますが、SDK のページで同じように消されると書いてあるのは確かめていません。
- **もともと保存していない**：TypeScript の SDK で `persistSession: false` を指定すると、セッションはメモリの中にしかなく、呼び出しが終われば再開できません。
- **別のマシンで再開しようとした**：記録は、作ったマシンにしかありません。CI の作業用マシンや使い捨てのコンテナのように、毎回違うマシンで動く環境では、前の ID を渡しても見つかりません。セッションストア（`sessionStore`）で記録を自分の保存先にも書くか、記録のファイルを新しいマシンへ移します。

見つからないとき、Claude Code は `No conversation found with session ID: <ID>` と返します。

ID が使えないときに残る手は、新しいセッションを始めることだけです。前の調査の結論を、構造化した要約として別の場所に残してあれば、それを渡して続けられます。長く続ける調査では、記録が消えたときに備えて、要約をファイルに残しておくと安全です（一般的な実務の話）。

## エージェントを動かす 4 つの形

試験ガイドには、Claude Code、Agent SDK、Messages API が出てきます。問題文の「どこで、だれがループを回しているか」を読み違えないように、4 つの形を並べて整理します。Managed Agents は試験ガイドにありませんが、比べると違いがはっきりするので入れています。

### Claude Code も、エージェントの 1 つ

公式ドキュメント（Agent SDK の概要）は、エージェントを、自分で手順を立て、ファイルを読む、コマンドを動かす、コードを編集する、といったツールを呼びながら仕事を終えるアプリケーション、と説明しています。部品に分けると、次の 2 つの組み合わせです。

- **Claude（モデル）**：考えて、次に使うツールを決める。
- **ホスト（ループを回すプログラム）**：Claude に依頼を送り、頼まれたツールを実際に動かし、結果を返す。

Claude だけでは、エージェントになりません。Claude はツールを使いたいと返すだけで、動かすのはホストです。

Claude Code は、対話しながら使えますが、エージェントの 1 つです。公式ドキュメントは、Claude Code を、コードベースを読み、ファイルを編集し、コマンドを動かす、エージェント型のコーディングツールと説明しています。対話するかどうかは人とのやり取りの形の話で、エージェントかどうかとは別の軸です。`claude -p` を付ければ、対話せずに最後まで動かすこともできます（[分野 3 の 3.6](./architect-3-claude-code#_3-6-ci-cd-への組み込み)）。

### 4 つの形と、ループが動く場所

- **Messages API**：Claude に 1 回ずつ依頼を送る、いちばん下の層です。エージェントにするなら、ループもツールも自分で書き、自分の環境で動かします。
- **Agent SDK**：公式ドキュメントの見出しは「Claude Code をライブラリとして使い、本番のエージェントを作る」です。Claude Code を動かしているものと同じツール、エージェントループ、文脈の管理を、Python や TypeScript から使えます。動かす場所は自分の環境です。
- **Claude Code**：Anthropic が作った、完成品のエージェントです。公式ドキュメント（Data usage）によると、Claude Code はローカルで動き、モデルとやり取りするためにネットワーク越しにデータを送ります。送るのは、プロンプトとモデルの出力です。ほかに、Anthropic が管理する仮想マシンで動かすクラウドの形、SSH でつないだ別のマシンで動かす形、手元で動かしたまま別の端末から操作する Remote Control の形があります（公式ドキュメント：How Claude Code works）。
- **Managed Agents**：エージェントのループとツールの実行を、Anthropic のサーバー側で動かしてもらう仕組みです（ベータ）。公式ドキュメント（Managed Agents の概要）によると、ツールを動かすサンドボックス（隔離された実行環境）は、Anthropic のクラウドにも、自社の環境にも置けます。会話の履歴やサンドボックスの状態は、サーバー側に残ります。

考える役の Claude は、4 つとも Anthropic のサーバーにいます。違うのは、ループを回してツールを動かすホストを、だれが書き、どこで動かすかです。

<figure class="fig">
<svg viewBox="0 0 680 390" role="img" aria-labelledby="fig-forms1-title">
<title id="fig-forms1-title">5 つの形での配置。Claude は、どれも Anthropic のサーバーにいる。ループとツールは、Messages API、Agent SDK、ローカルの Claude Code では自分の環境にあり、クラウドの Claude Code と Managed Agents では Anthropic のサーバーにある</title>
<defs><marker id="fig-fm1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<text class="fig-th" x="92" y="24" text-anchor="middle" dominant-baseline="central">Messages API</text>
<text class="fig-ts" x="92" y="42" text-anchor="middle" dominant-baseline="central">（自分で作る）</text>
<text class="fig-th" x="216" y="24" text-anchor="middle" dominant-baseline="central">Agent SDK</text>
<text class="fig-th" x="340" y="24" text-anchor="middle" dominant-baseline="central">Claude Code</text>
<text class="fig-ts" x="340" y="42" text-anchor="middle" dominant-baseline="central">（ローカル）</text>
<text class="fig-th" x="464" y="24" text-anchor="middle" dominant-baseline="central">Claude Code</text>
<text class="fig-ts" x="464" y="42" text-anchor="middle" dominant-baseline="central">（クラウド）</text>
<text class="fig-th" x="588" y="24" text-anchor="middle" dominant-baseline="central">Managed Agents</text>
<rect x="26" y="58" width="628" height="150" rx="12" fill="var(--vp-c-bg-soft)"/>
<text class="fig-ts" x="38" y="72" dominant-baseline="central">Anthropic のサーバー</text>
<g class="fig-purple"><rect x="34" y="86" width="116" height="40" rx="8"/><text class="fig-th" x="92" y="106" text-anchor="middle" dominant-baseline="central">Claude</text></g>
<g class="fig-purple"><rect x="158" y="86" width="116" height="40" rx="8"/><text class="fig-th" x="216" y="106" text-anchor="middle" dominant-baseline="central">Claude</text></g>
<g class="fig-purple"><rect x="282" y="86" width="116" height="40" rx="8"/><text class="fig-th" x="340" y="106" text-anchor="middle" dominant-baseline="central">Claude</text></g>
<g class="fig-purple"><rect x="406" y="86" width="116" height="40" rx="8"/><text class="fig-th" x="464" y="106" text-anchor="middle" dominant-baseline="central">Claude</text></g>
<g class="fig-purple"><rect x="530" y="86" width="116" height="40" rx="8"/><text class="fig-th" x="588" y="106" text-anchor="middle" dominant-baseline="central">Claude</text></g>
<g class="fig-teal"><rect x="406" y="138" width="116" height="56" rx="8"/><text class="fig-th" x="464" y="157" text-anchor="middle" dominant-baseline="central">ループ・ツール</text><text class="fig-ts" x="464" y="177" text-anchor="middle" dominant-baseline="central">仮想マシン</text></g>
<g class="fig-teal"><rect x="530" y="138" width="116" height="56" rx="8"/><text class="fig-th" x="588" y="157" text-anchor="middle" dominant-baseline="central">ループ・ツール</text><text class="fig-ts" x="588" y="177" text-anchor="middle" dominant-baseline="central">サンドボックス</text></g>
<rect x="26" y="222" width="628" height="150" rx="12" fill="var(--vp-c-bg-soft)"/>
<text class="fig-ts" x="38" y="236" dominant-baseline="central">自分の環境（パソコン・自社のサーバー）</text>
<g class="fig-teal"><rect x="34" y="252" width="116" height="56" rx="8"/><text class="fig-th" x="92" y="271" text-anchor="middle" dominant-baseline="central">ループ・ツール</text><text class="fig-ts" x="92" y="291" text-anchor="middle" dominant-baseline="central">自分で書く</text></g>
<g class="fig-teal"><rect x="158" y="252" width="116" height="56" rx="8"/><text class="fig-th" x="216" y="271" text-anchor="middle" dominant-baseline="central">ループ・ツール</text><text class="fig-ts" x="216" y="291" text-anchor="middle" dominant-baseline="central">SDK が持つ</text></g>
<g class="fig-teal"><rect x="282" y="252" width="116" height="56" rx="8"/><text class="fig-th" x="340" y="271" text-anchor="middle" dominant-baseline="central">ループ・ツール</text><text class="fig-ts" x="340" y="291" text-anchor="middle" dominant-baseline="central">Claude Code</text></g>
<g class="fig-gray"><rect x="158" y="318" width="116" height="40" rx="8"/><text class="fig-ts" x="216" y="338" text-anchor="middle" dominant-baseline="central">自分のコード</text></g>
<g class="fig-gray"><rect x="282" y="318" width="116" height="40" rx="8"/><text class="fig-ts" x="340" y="338" text-anchor="middle" dominant-baseline="central">ファイル・コマンド</text></g>
<g class="fig-gray"><rect x="406" y="252" width="116" height="56" rx="8"/><text class="fig-th" x="464" y="271" text-anchor="middle" dominant-baseline="central">ブラウザー</text><text class="fig-ts" x="464" y="291" text-anchor="middle" dominant-baseline="central">操作するだけ</text></g>
<g class="fig-gray"><rect x="530" y="252" width="116" height="56" rx="8"/><text class="fig-th" x="588" y="271" text-anchor="middle" dominant-baseline="central">自分のアプリ</text><text class="fig-ts" x="588" y="291" text-anchor="middle" dominant-baseline="central">イベントを送る</text></g>
<line x1="92" y1="130" x2="92" y2="248" class="fig-arr" marker-start="url(#fig-fm1)" marker-end="url(#fig-fm1)"/>
<line x1="216" y1="130" x2="216" y2="248" class="fig-arr" marker-start="url(#fig-fm1)" marker-end="url(#fig-fm1)"/>
<line x1="340" y1="130" x2="340" y2="248" class="fig-arr" marker-start="url(#fig-fm1)" marker-end="url(#fig-fm1)"/>
<line x1="464" y1="198" x2="464" y2="248" class="fig-arr" marker-start="url(#fig-fm1)" marker-end="url(#fig-fm1)"/>
<line x1="588" y1="198" x2="588" y2="248" class="fig-arr" marker-start="url(#fig-fm1)" marker-end="url(#fig-fm1)"/>
</svg>
<figcaption>図 14　ループとツール（緑）が、自分の環境にあるか、Anthropic のサーバーにあるか。Claude（紫）は、どの形でも Anthropic のサーバーにいる。</figcaption>
</figure>

ツールが動く場所が、ツールが触れるものを決めます。

- ループが自分の環境にある形では、ツールは自分のファイルや社内のシステムに直接届きます。
- ループが Anthropic 側にある形では、ツールが触れるのは仮想マシンやサンドボックスの中のものです。たとえば、クラウドの Claude Code は、GitHub に push していないコミットを使えません（公式ドキュメント）。

### 流れで比べる

4 つの形の典型的な流れを、1 つずつ描きます。縦の点線が各部品で、上から下へ時間が流れます。灰色の帯は、Anthropic のサーバーの上で動く部分です。どの形でも、Claude との往復（`tool_use` を受け取り、`tool_result` を返す）は同じです。違うのは、その往復を回す役です。

#### Messages API：ループを自分で書く

<figure class="fig">
<svg viewBox="0 0 680 530" role="img" aria-labelledby="fig-forms2-title">
<title id="fig-forms2-title">Messages API で自分で書くエージェントの流れ。自分のコードが Claude に依頼とツールの定義を送り、tool_use を受け取って保証のシステムを調べ、結果を tool_result として送り直す。くり返したあと、end_turn で終わる</title>
<defs><marker id="fig-fm2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<rect x="40" y="20" width="180" height="490" rx="12" fill="var(--vp-c-bg-soft)"/>
<text class="fig-ts" x="130" y="494" text-anchor="middle" dominant-baseline="central">Anthropic のサーバー</text>
<g class="fig-purple"><rect x="50" y="30" width="160" height="56" rx="8"/><text class="fig-th" x="130" y="49" text-anchor="middle" dominant-baseline="central">Claude</text><text class="fig-ts" x="130" y="69" text-anchor="middle" dominant-baseline="central">考える</text></g>
<g class="fig-teal"><rect x="260" y="30" width="160" height="56" rx="8"/><text class="fig-th" x="340" y="49" text-anchor="middle" dominant-baseline="central">自分のコード</text><text class="fig-ts" x="340" y="69" text-anchor="middle" dominant-baseline="central">ループを書く</text></g>
<g class="fig-gray"><rect x="470" y="30" width="160" height="56" rx="8"/><text class="fig-th" x="550" y="49" text-anchor="middle" dominant-baseline="central">保証のシステム</text><text class="fig-ts" x="550" y="69" text-anchor="middle" dominant-baseline="central">ツールの先</text></g>
<line class="fig-life" x1="130" y1="86" x2="130" y2="470"/>
<line class="fig-life" x1="340" y1="86" x2="340" y2="396"/>
<line class="fig-life" x1="340" y1="426" x2="340" y2="470"/>
<line class="fig-life" x1="550" y1="86" x2="550" y2="470"/>
<text class="fig-ts" x="235" y="118" text-anchor="middle" dominant-baseline="central">① 依頼：相談とツールの定義</text>
<line x1="336" y1="130" x2="136" y2="130" class="fig-arr" marker-end="url(#fig-fm2)"/>
<text class="fig-ts" x="235" y="168" text-anchor="middle" dominant-baseline="central">② tool_use（check_warranty）</text>
<line x1="134" y1="180" x2="335" y2="180" class="fig-arr" marker-end="url(#fig-fm2)"/>
<text class="fig-ts" x="445" y="218" text-anchor="middle" dominant-baseline="central">③ 保証を調べる</text>
<line x1="344" y1="230" x2="545" y2="230" class="fig-arr" marker-end="url(#fig-fm2)"/>
<text class="fig-ts" x="445" y="268" text-anchor="middle" dominant-baseline="central">④ 2 週間前に終了</text>
<line x1="546" y1="280" x2="345" y2="280" class="fig-arr" marker-end="url(#fig-fm2)"/>
<text class="fig-ts" x="235" y="318" text-anchor="middle" dominant-baseline="central">⑤ 依頼：履歴＋tool_result</text>
<line x1="336" y1="330" x2="136" y2="330" class="fig-arr" marker-end="url(#fig-fm2)"/>
<text class="fig-ts" x="235" y="368" text-anchor="middle" dominant-baseline="central">⑥ 次の tool_use</text>
<line x1="134" y1="380" x2="335" y2="380" class="fig-arr" marker-end="url(#fig-fm2)"/>
<g class="fig-teal"><rect x="260" y="396" width="160" height="30" rx="8"/><text class="fig-ts" x="340" y="411" text-anchor="middle" dominant-baseline="central">③〜⑤ をくり返す</text></g>
<text class="fig-ts" x="235" y="448" text-anchor="middle" dominant-baseline="central">⑦ 応答：end_turn</text>
<line x1="134" y1="460" x2="335" y2="460" class="fig-arr" marker-end="url(#fig-fm2)"/>
</svg>
<figcaption>図 15　Messages API。③〜⑤のくり返しも、⑦の end_turn で終える判断も、すべて自分のコードに書く。</figcaption>
</figure>

1.1 の要点のループは、この図の真ん中の点線です。

#### Agent SDK：ループを SDK に任せる

<figure class="fig">
<svg viewBox="0 0 680 750" role="img" aria-labelledby="fig-forms3-title">
<title id="fig-forms3-title">Agent SDK で作るエージェントの流れ。自分のコードが query で依頼と設定を渡す。SDK が MCP サーバーからツールの一覧をもらい、Claude と往復する。tool_use が来たら、権限と PreToolUse フックを確かめてツールを呼び、結果に PostToolUse フックをかけてから tool_result を返す。最後に、自分のコードに結果を渡す</title>
<defs><marker id="fig-fm3" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<rect x="338" y="20" width="144" height="710" rx="12" fill="var(--vp-c-bg-soft)"/>
<text class="fig-ts" x="410" y="714" text-anchor="middle" dominant-baseline="central">Anthropic のサーバー</text>
<g class="fig-gray"><rect x="45" y="30" width="130" height="56" rx="8"/><text class="fig-th" x="110" y="49" text-anchor="middle" dominant-baseline="central">自分のコード</text><text class="fig-ts" x="110" y="69" text-anchor="middle" dominant-baseline="central">アプリ</text></g>
<g class="fig-teal"><rect x="195" y="30" width="130" height="56" rx="8"/><text class="fig-th" x="260" y="49" text-anchor="middle" dominant-baseline="central">Agent SDK</text><text class="fig-ts" x="260" y="69" text-anchor="middle" dominant-baseline="central">ループ・権限・フック</text></g>
<g class="fig-purple"><rect x="345" y="30" width="130" height="56" rx="8"/><text class="fig-th" x="410" y="49" text-anchor="middle" dominant-baseline="central">Claude</text><text class="fig-ts" x="410" y="69" text-anchor="middle" dominant-baseline="central">考える</text></g>
<g class="fig-gray"><rect x="495" y="30" width="130" height="56" rx="8"/><text class="fig-th" x="560" y="49" text-anchor="middle" dominant-baseline="central">MCP サーバー</text><text class="fig-ts" x="560" y="69" text-anchor="middle" dominant-baseline="central">check_warranty など</text></g>
<line class="fig-life" x1="110" y1="86" x2="110" y2="690"/>
<line class="fig-life" x1="260" y1="86" x2="260" y2="350"/>
<line class="fig-life" x1="260" y1="382" x2="260" y2="490"/>
<line class="fig-life" x1="260" y1="522" x2="260" y2="690"/>
<line class="fig-life" x1="410" y1="86" x2="410" y2="690"/>
<line class="fig-life" x1="560" y1="86" x2="560" y2="690"/>
<text class="fig-ts" x="185" y="118" text-anchor="middle" dominant-baseline="central">① query()：依頼と設定</text>
<line x1="114" y1="130" x2="255" y2="130" class="fig-arr" marker-end="url(#fig-fm3)"/>
<text class="fig-ts" x="272" y="168" dominant-baseline="central">② ツール一覧をもらう</text>
<line x1="264" y1="180" x2="555" y2="180" class="fig-arr" marker-end="url(#fig-fm3)"/>
<text class="fig-ts" x="272" y="218" dominant-baseline="central">③ 一覧</text>
<line x1="556" y1="230" x2="265" y2="230" class="fig-arr" marker-end="url(#fig-fm3)"/>
<text class="fig-ts" x="335" y="268" text-anchor="middle" dominant-baseline="central">④ 依頼とツール一覧</text>
<line x1="264" y1="280" x2="405" y2="280" class="fig-arr" marker-end="url(#fig-fm3)"/>
<text class="fig-ts" x="335" y="318" text-anchor="middle" dominant-baseline="central">⑤ tool_use</text>
<line x1="406" y1="330" x2="265" y2="330" class="fig-arr" marker-end="url(#fig-fm3)"/>
<g class="fig-teal"><rect x="190" y="350" width="140" height="32" rx="8"/><text class="fig-ts" x="260" y="366" text-anchor="middle" dominant-baseline="central">⑥ 権限・PreToolUse</text></g>
<text class="fig-ts" x="272" y="408" dominant-baseline="central">⑦ check_warranty</text>
<line x1="264" y1="420" x2="555" y2="420" class="fig-arr" marker-end="url(#fig-fm3)"/>
<text class="fig-ts" x="272" y="458" dominant-baseline="central">⑧ 結果（保証の外）</text>
<line x1="556" y1="470" x2="265" y2="470" class="fig-arr" marker-end="url(#fig-fm3)"/>
<g class="fig-teal"><rect x="190" y="490" width="140" height="32" rx="8"/><text class="fig-ts" x="260" y="506" text-anchor="middle" dominant-baseline="central">⑨ PostToolUse</text></g>
<text class="fig-ts" x="335" y="548" text-anchor="middle" dominant-baseline="central">⑩ 履歴＋tool_result</text>
<line x1="264" y1="560" x2="405" y2="560" class="fig-arr" marker-end="url(#fig-fm3)"/>
<text class="fig-ts" x="335" y="598" text-anchor="middle" dominant-baseline="central">⑪ end_turn（答え）</text>
<line x1="406" y1="610" x2="265" y2="610" class="fig-arr" marker-end="url(#fig-fm3)"/>
<text class="fig-ts" x="185" y="648" text-anchor="middle" dominant-baseline="central">⑫ メッセージと結果</text>
<line x1="256" y1="660" x2="115" y2="660" class="fig-arr" marker-end="url(#fig-fm3)"/>
</svg>
<figcaption>図 16　Agent SDK。自分のコードが書くのは、①の頼むところと⑫の受け取るところだけ。⑥と⑨で、設定しておいた権限とフックを SDK が確かめる。</figcaption>
</figure>

- ②③の一覧の取得は、[分野 2 の 2.4](./architect-2-mcp#_2-4-mcp-サーバーの組み込み) でホストが行っていた仕事を、SDK が受け持っています。
- 1.4・1.5 の「しきい値を超える返金を止める」フックは⑥で、「データの形をそろえる」`PostToolUse` フックは⑨で働きます。
- ⑫のメッセージは、最後にまとめて届くのではなく、途中から順に届きます。

#### Claude Code：完成品のエージェント

<figure class="fig">
<svg viewBox="0 0 680 740" role="img" aria-labelledby="fig-forms4-title">
<title id="fig-forms4-title">Claude Code でファイルを編集するときの流れ。人が依頼を入力し、Claude Code が CLAUDE.md を読んで Claude に送る。Edit の tool_use が来たら権限を確かめ、ask なら人に許可を聞く。許可されたらファイルを編集し、PostToolUse フックを動かしてから tool_result を返す。最後に、結果を人に見せる</title>
<defs><marker id="fig-fm4" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<rect x="338" y="20" width="144" height="700" rx="12" fill="var(--vp-c-bg-soft)"/>
<text class="fig-ts" x="410" y="704" text-anchor="middle" dominant-baseline="central">Anthropic のサーバー</text>
<g class="fig-gray"><rect x="45" y="30" width="130" height="56" rx="8"/><text class="fig-th" x="110" y="49" text-anchor="middle" dominant-baseline="central">人</text><text class="fig-ts" x="110" y="69" text-anchor="middle" dominant-baseline="central">開発者</text></g>
<g class="fig-teal"><rect x="195" y="30" width="130" height="56" rx="8"/><text class="fig-th" x="260" y="49" text-anchor="middle" dominant-baseline="central">Claude Code</text><text class="fig-ts" x="260" y="69" text-anchor="middle" dominant-baseline="central">ループ・権限・フック</text></g>
<g class="fig-purple"><rect x="345" y="30" width="130" height="56" rx="8"/><text class="fig-th" x="410" y="49" text-anchor="middle" dominant-baseline="central">Claude</text><text class="fig-ts" x="410" y="69" text-anchor="middle" dominant-baseline="central">考える</text></g>
<g class="fig-gray"><rect x="495" y="30" width="130" height="56" rx="8"/><text class="fig-th" x="560" y="49" text-anchor="middle" dominant-baseline="central">ファイル</text><text class="fig-ts" x="560" y="69" text-anchor="middle" dominant-baseline="central">パソコンの中</text></g>
<line class="fig-life" x1="110" y1="86" x2="110" y2="680"/>
<line class="fig-life" x1="260" y1="86" x2="260" y2="150"/>
<line class="fig-life" x1="260" y1="182" x2="260" y2="290"/>
<line class="fig-life" x1="260" y1="322" x2="260" y2="480"/>
<line class="fig-life" x1="260" y1="512" x2="260" y2="680"/>
<line class="fig-life" x1="410" y1="86" x2="410" y2="680"/>
<line class="fig-life" x1="560" y1="86" x2="560" y2="680"/>
<text class="fig-ts" x="185" y="118" text-anchor="middle" dominant-baseline="central">① 依頼「テストを直して」</text>
<line x1="114" y1="130" x2="255" y2="130" class="fig-arr" marker-end="url(#fig-fm4)"/>
<g class="fig-teal"><rect x="190" y="150" width="140" height="32" rx="8"/><text class="fig-ts" x="260" y="166" text-anchor="middle" dominant-baseline="central">② CLAUDE.md を読む</text></g>
<text class="fig-ts" x="335" y="208" text-anchor="middle" dominant-baseline="central">③ 依頼と指示とツール</text>
<line x1="264" y1="220" x2="405" y2="220" class="fig-arr" marker-end="url(#fig-fm4)"/>
<text class="fig-ts" x="335" y="258" text-anchor="middle" dominant-baseline="central">④ tool_use（Edit）</text>
<line x1="406" y1="270" x2="265" y2="270" class="fig-arr" marker-end="url(#fig-fm4)"/>
<g class="fig-teal"><rect x="190" y="290" width="140" height="32" rx="8"/><text class="fig-ts" x="260" y="306" text-anchor="middle" dominant-baseline="central">⑤ 権限を確かめる</text></g>
<text class="fig-ts" x="185" y="348" text-anchor="middle" dominant-baseline="central">⑥ 許可しますか？</text>
<line x1="256" y1="360" x2="115" y2="360" class="fig-arr" marker-end="url(#fig-fm4)"/>
<text class="fig-ts" x="185" y="398" text-anchor="middle" dominant-baseline="central">⑦ 許可</text>
<line x1="114" y1="410" x2="255" y2="410" class="fig-arr" marker-end="url(#fig-fm4)"/>
<text class="fig-ts" x="272" y="448" dominant-baseline="central">⑧ ファイルを編集</text>
<line x1="264" y1="460" x2="555" y2="460" class="fig-arr" marker-end="url(#fig-fm4)"/>
<g class="fig-teal"><rect x="190" y="480" width="140" height="32" rx="8"/><text class="fig-ts" x="260" y="496" text-anchor="middle" dominant-baseline="central">⑨ PostToolUse</text></g>
<text class="fig-ts" x="335" y="538" text-anchor="middle" dominant-baseline="central">⑩ tool_result</text>
<line x1="264" y1="550" x2="405" y2="550" class="fig-arr" marker-end="url(#fig-fm4)"/>
<text class="fig-ts" x="335" y="588" text-anchor="middle" dominant-baseline="central">⑪ end_turn（説明）</text>
<line x1="406" y1="600" x2="265" y2="600" class="fig-arr" marker-end="url(#fig-fm4)"/>
<text class="fig-ts" x="185" y="638" text-anchor="middle" dominant-baseline="central">⑫ 結果を見せる</text>
<line x1="256" y1="650" x2="115" y2="650" class="fig-arr" marker-end="url(#fig-fm4)"/>
</svg>
<figcaption>図 17　Claude Code（ローカル）。Agent SDK と同じ流れの両端に、人がいる。⑤で権限の設定が ask なら、⑥⑦で人に許可を聞く。</figcaption>
</figure>

- ⑤の権限の確認は、3 通りに分かれます。deny に当たれば、そこで拒否され、⑥⑦⑧は起きません。ask なら、図のように人に聞きます。allow なら、⑥⑦を飛ばします。
- `claude -p` で動かすと、⑥で聞く相手がいないので、ask の操作は拒否されます（[分野 3 の 3.6](./architect-3-claude-code#_3-6-ci-cd-への組み込み)）。
- クラウドで動かす場合も流れは同じで、ファイルの場所が Anthropic の仮想マシンに替わります。

#### Managed Agents：ループを Anthropic に任せる

<figure class="fig">
<svg viewBox="0 0 680 770" role="img" aria-labelledby="fig-forms5-title">
<title id="fig-forms5-title">Managed Agents を使うときの流れ。自分のアプリがエージェントと環境を作り、セッションを始めて依頼をイベントで送る。Managed Agents が Claude と往復し、サンドボックスでコマンドを実行する。進み具合と結果は、イベントで自分のアプリに届く。自分のアプリ以外は、すべて Anthropic のサーバーにある</title>
<defs><marker id="fig-fm5" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<rect x="186" y="20" width="450" height="730" rx="12" fill="var(--vp-c-bg-soft)"/>
<text class="fig-ts" x="411" y="734" text-anchor="middle" dominant-baseline="central">Anthropic のサーバー</text>
<g class="fig-gray"><rect x="45" y="30" width="130" height="56" rx="8"/><text class="fig-th" x="110" y="49" text-anchor="middle" dominant-baseline="central">自分のアプリ</text><text class="fig-ts" x="110" y="69" text-anchor="middle" dominant-baseline="central">頼む・受け取る</text></g>
<g class="fig-teal"><rect x="195" y="30" width="130" height="56" rx="8"/><text class="fig-th" x="260" y="49" text-anchor="middle" dominant-baseline="central">Managed Agents</text><text class="fig-ts" x="260" y="69" text-anchor="middle" dominant-baseline="central">ループを回す</text></g>
<g class="fig-purple"><rect x="345" y="30" width="130" height="56" rx="8"/><text class="fig-th" x="410" y="49" text-anchor="middle" dominant-baseline="central">Claude</text><text class="fig-ts" x="410" y="69" text-anchor="middle" dominant-baseline="central">考える</text></g>
<g class="fig-teal"><rect x="495" y="30" width="130" height="56" rx="8"/><text class="fig-th" x="560" y="49" text-anchor="middle" dominant-baseline="central">サンドボックス</text><text class="fig-ts" x="560" y="69" text-anchor="middle" dominant-baseline="central">ツールを実行</text></g>
<line class="fig-life" x1="110" y1="86" x2="110" y2="710"/>
<line class="fig-life" x1="260" y1="86" x2="260" y2="710"/>
<line class="fig-life" x1="410" y1="86" x2="410" y2="710"/>
<line class="fig-life" x1="560" y1="86" x2="560" y2="710"/>
<text class="fig-ts" x="185" y="118" text-anchor="middle" dominant-baseline="central">① エージェントを作る</text>
<line x1="114" y1="130" x2="255" y2="130" class="fig-arr" marker-end="url(#fig-fm5)"/>
<text class="fig-ts" x="185" y="168" text-anchor="middle" dominant-baseline="central">② 環境を作る</text>
<line x1="114" y1="180" x2="255" y2="180" class="fig-arr" marker-end="url(#fig-fm5)"/>
<text class="fig-ts" x="185" y="218" text-anchor="middle" dominant-baseline="central">③ セッションを始める</text>
<line x1="114" y1="230" x2="255" y2="230" class="fig-arr" marker-end="url(#fig-fm5)"/>
<text class="fig-ts" x="185" y="268" text-anchor="middle" dominant-baseline="central">④ 依頼（イベント）</text>
<line x1="114" y1="280" x2="255" y2="280" class="fig-arr" marker-end="url(#fig-fm5)"/>
<text class="fig-ts" x="335" y="318" text-anchor="middle" dominant-baseline="central">⑤ 依頼とツール一覧</text>
<line x1="264" y1="330" x2="405" y2="330" class="fig-arr" marker-end="url(#fig-fm5)"/>
<text class="fig-ts" x="335" y="368" text-anchor="middle" dominant-baseline="central">⑥ tool_use（bash）</text>
<line x1="406" y1="380" x2="265" y2="380" class="fig-arr" marker-end="url(#fig-fm5)"/>
<text class="fig-ts" x="272" y="418" dominant-baseline="central">⑦ コマンドを実行</text>
<line x1="264" y1="430" x2="555" y2="430" class="fig-arr" marker-end="url(#fig-fm5)"/>
<text class="fig-ts" x="272" y="468" dominant-baseline="central">⑧ 結果</text>
<line x1="556" y1="480" x2="265" y2="480" class="fig-arr" marker-end="url(#fig-fm5)"/>
<text class="fig-ts" x="335" y="518" text-anchor="middle" dominant-baseline="central">⑨ tool_result</text>
<line x1="264" y1="530" x2="405" y2="530" class="fig-arr" marker-end="url(#fig-fm5)"/>
<text class="fig-ts" x="185" y="568" text-anchor="middle" dominant-baseline="central">⑩ 進み具合（イベント）</text>
<line x1="256" y1="580" x2="115" y2="580" class="fig-arr" marker-end="url(#fig-fm5)"/>
<text class="fig-ts" x="335" y="618" text-anchor="middle" dominant-baseline="central">⑪ end_turn</text>
<line x1="406" y1="630" x2="265" y2="630" class="fig-arr" marker-end="url(#fig-fm5)"/>
<text class="fig-ts" x="185" y="668" text-anchor="middle" dominant-baseline="central">⑫ 結果（イベント）</text>
<line x1="256" y1="680" x2="115" y2="680" class="fig-arr" marker-end="url(#fig-fm5)"/>
</svg>
<figcaption>図 18　Managed Agents。⑤〜⑨のループは、Anthropic のサーバーの中で回る。自分のアプリは、イベントを送って受け取る。</figcaption>
</figure>

- ①②は、最初に 1 回だけ作ります。①でモデル、システムプロンプト、ツール、MCP サーバー、スキルを決め、②でどこで動かすかを決めます。2 回目からは、作ったものを ID で指定して、③から始めます（公式ドキュメント：Managed Agents の概要）。
- 動いている途中で、④のように別のイベントを送り、指示を足したり止めたりできます。
- サンドボックスを自社の環境に置くと、⑦⑧だけが帯の外に出ます。
- セッションの履歴とファイルはサーバー側に残るので、あとから続けられます。そのため、公式ドキュメントによると、Managed Agents はゼロデータ保持（ZDR）の対象外です。例外は、サービス全体を自社で動かす場合です。

### 試験での見分け方

1. 問題文の「〜で構築しています」「〜を CI で動かしています」から、形を読む。
2. Messages API なら、ループのコード（`stop_reason` の見方、`tool_result` の並べ方）で直す選択肢を見る。
3. Agent SDK なら、オプション、フック、サブエージェントの定義で直す選択肢を見る。
4. Claude Code なら、CLAUDE.md、ルール、スキル、権限の設定、フックで直す選択肢を見る。
5. どの形でも、Claude はツールを動かさない。Claude が直接社内のシステムに触れる、と読める選択肢は疑う。

## 確認問題

すべて自作の問題です。

<QuizQuestion
  :number="1"
  question="Agent SDK のエージェントが、昨日、40 個のファイルからなるモジュールを分析し、その結果がセッションに残っています。今朝、同僚がそのうち 2 つのファイルを直しました。ほかのファイルは変わっていません。今日、分析をもとにテストを書かせたい。最もよい始め方はどれですか。"
  :choices="['新しいセッションを始め、40 個のファイルをすべて分析し直させる', '昨日のセッションを resume し、直された 2 つのファイルの名前と、変わった内容を伝える', '昨日のセッションを fork し、何も伝えずにテストを書かせる', '昨日のセッションを resume し、何も伝えずにテストを書かせる']"
  answer="B"
>

変わったのは一部で、ほかの分析はおおむね有効です。

- **A（誤り）**：古くなったのは 2 つだけなので、38 個の分析まで捨てるのは無駄です。
- **B（正解）**：有効な分析を引き継ぎ、変わったところだけを分析し直させられます。試験ガイドの「再開したセッションに、特定のファイルの変更を伝える」に当たります。
- **C（誤り）**：fork しても、中身は昨日の履歴のコピーです。変わった 2 つのファイルの分析は、古いままです。
- **D（誤り）**：エージェントは、2 つのファイルが変わったことを知りません。古い分析のまま、テストを書きます。

</QuizQuestion>

<QuizQuestion
  :number="2"
  question="エージェントが、決済のモジュールの構造を分析し終えました。この分析を土台に、「関数を分ける」やり方と「クラスにまとめる」やり方の 2 つを試させ、結果を比べたい。分析の会話は、あとで別の用途にも使います。最もよい方法はどれですか。"
  :choices="['分析のセッションを fork し、分岐したセッションのそれぞれで、1 つのやり方を試させる', '分析のセッションを resume し、1 つ目のやり方を試させたあと、同じセッションで 2 つ目も試させる', '新しいセッションを 2 つ始め、どちらにも何も渡さずに、それぞれのやり方を試させる', '分析のセッションで、2 つのやり方を同時に試すよう指示する']"
  answer="A"
>

同じ土台から、独立した 2 つの方向を比べる場面です。

- **A（正解）**：fork すれば、分析の履歴を共有したまま、別々のセッションで試せます。元の分析のセッションは変わらずに残ります。ただし、fork で分かれるのは会話だけです。2 つのやり方がファイルを書き換えるなら、ファイルは別の場所（別のコピーやチェックポイント）で分けます。
- **B（誤り）**：2 つ目を試すとき、1 つ目の試しの履歴が文脈に混ざります。元の分析の会話も、試しの履歴で長くなります。
- **C（誤り）**：分析の結果が渡らないので、構造の分析からやり直すことになります。
- **D（誤り）**：2 つの試しが 1 つの会話に混ざり、比べにくくなります。

</QuizQuestion>

<QuizQuestion
  :number="3"
  question="Claude が stop_reason を &quot;tool_use&quot; にして止まり、1 つの応答の中に、在庫を調べるツールと、価格を調べるツールの呼び出しを 1 つずつ入れてきました。アプリケーションは両方を実行しました。次のリクエストの作り方として、最もよいものはどれですか。"
  :choices="['2 つの結果を文章にまとめ、新しい会話の最初の user メッセージとして送る', 'Claude の応答を assistant のメッセージとして履歴に残し、その直後に、tool_use_id で対応付けた tool_result を 2 つ入れた user メッセージを 1 つ足す', 'Claude の応答を履歴に残し、在庫の結果を入れた user メッセージと、価格の結果を入れた user メッセージを、順に 2 つ足す', 'Claude の応答を履歴に残し、user メッセージの先頭に「2 つとも実行しました」という文章を置き、その後ろに tool_result を 2 つ並べる']"
  answer="B"
>

ツールの結果の、役割・順番・数を確かめる問題です。

- **A（誤り）**：`tool_use` が履歴に残らないので、Claude は、どの結果がどの依頼のものかを結び付けられません。
- **B（正解）**：`user` の役割で、`tool_use` の直後に、1 つのメッセージにまとめて返しています。
- **C（誤り）**：結果を別々のメッセージに分けています。公式ドキュメントは、この形を誤りとし、Claude が並列の呼び出しを避けるようになると書いています。
- **D（誤り）**：文章が `tool_result` より先にあります。文章は、`tool_result` の後ろに置きます。先に置くと、API は 400 エラーを返します。

</QuizQuestion>

<QuizQuestion
  :number="4"
  question="図書館の予約を受け付けるエージェントがあります。会員証の確認が済んでから予約を登録する決まりで、システムプロンプトにも書いてあります。それでも、まれに確認の前に登録してしまいます。この順番を確実に守らせる方法を 2 つ選んでください。"
  :choices="['システムプロンプトに、正しい順番で進めた会話の例を増やす', '予約を登録するツールで、確認済みの会員番号を必須の入力にし、確認の記録と合わなければ拒否する', '予約が登録されたあとにフックで調べ、確認がなければ Claude に注意を返す', '確認の記録がない間は、予約を登録するツールの呼び出しを、実行前のフックで拒否する']"
  answer="B,D"
>

「確実に」とあり、指示はすでに効いていません。実行の前に、仕組みで止めるものを選びます。

- **A（誤り）**：例を増やせば守られやすくはなりますが、外れる可能性は残ります。
- **B（正解）**：確認を済ませないと、登録に必要な入力がそろいません。ツールの側で照合するので、Claude の判断に左右されません。
- **C（誤り）**：気づいたときには、予約はもう登録されています。
- **D（正解）**：確認が済むまで、登録は実行されません。拒否の理由が Claude に返るので、先に確認へ進めます。

</QuizQuestion>

<QuizQuestion
  :number="5"
  question="地域の防災ハンドブックを作るエージェントのしくみがあります。調整役が、情報集め、法令の確認、統合、執筆の担当に仕事を任せます。統合の担当は「夜間の連絡方法と、ペット連れの避難について、情報が足りない」と報告しましたが、その 2 点が抜けたまま執筆が始まります。抜けを減らしたいとき、調整役の動きとして適切なものを 2 つ選んでください。"
  :choices="['統合の報告を見て、足りない 2 点に絞って情報集めと法令の確認を頼み直し、統合をやり直させる', '統合の担当に検索のツールをすべて渡し、足りない点は調整役に知らせずに調べてもらう', '絞った調べ直しを、決めた回数だけ行っても見つからない点は、調べた範囲と、分からなかったことを書いて先へ進む', '2 点の情報が見つかるまで、回数を決めずに調べ直しを続ける']"
  answer="A,C"
>

抜けは、もう報告されています。足りないのは、その報告を使って戻る流れと、戻るのをやめる決まりです。

- **A（正解）**：見つかった抜けだけを調べ直し、結果を加えてまとめ直します。
- **B（誤り）**：統合の担当に、役割の外の仕事をまるごと任せています。何を調べたのかを、調整役が把握できません。
- **C（正解）**：先に調べ直したうえで、それでも分からなかった点を正直に書きます。調べ直さずに書くだけの対応とは違います。
- **D（誤り）**：情報が存在しない場合、いつまでも終わりません。

</QuizQuestion>

<QuizQuestion
  :number="6"
  question="社内のお知らせを送るエージェントがあります。社外の宛先には絶対に送らないよう、メールを送るツールに PreToolUse のフックを付けました。フックは、社外の宛先を見つけると、理由を標準エラー出力に書き、終了コード 1 で終わります。試すと、社外の宛先にもメールが送られました。最もよい直し方はどれですか。"
  :choices="['フックを PostToolUse に変え、送ったあとに宛先を調べる', 'フックの終わり方を、終了コード 2 に変える', 'システムプロンプトに、社外へ送らないよう書き足す', '理由の文章を、もっと詳しくする']"
  answer="B"
>

実行の前に動いていても、拒否を返していなければ止まりません。

- **A（誤り）**：気づいたときには、メールはもう送られています。
- **B（正解）**：終了コード 2 なら、ツールの実行が止まり、標準エラー出力に書いた理由が Claude に届きます。
- **C（誤り）**：守られやすくはなりますが、「絶対に」は守れません。
- **D（誤り）**：終了コード 1 のままなら、理由を詳しくしても、ツールは実行されます。

</QuizQuestion>

<QuizQuestion
  :number="7"
  question="複数のエージェントで、社内向けのお知らせを作って配信するしくみがあります。調整役が、法務の確認を受け持っています。ところが、文章を書く役のサブエージェントが、法務の確認が済む前に、配信のツールを呼んでしまうことがあります。確認の記録がない限り配信されないよう、確定的に制御したいと考えています。行うべきことを 2 つ選んでください。"
  :choices="['配信のツールを、文章を書く役のサブエージェントの tools から外し、調整役だけが呼べるようにする', '配信のツールに、確認の記録がない呼び出しを拒否する PreToolUse のフックを設定する', '配信のツールに、確認の記録がない配信を見つけて知らせる PostToolUse のフックを設定する', '文章を書く役のプロンプトに、「法務の確認が済むまで配信しない」と書く']"
  answer="A,B"
>

「確定的に」なので、Claude の判断を通らない仕組みを選びます。

- **A（正解）**：確認を知らない役から、配信という道そのものがなくなります。
- **B（正解）**：だれが呼んでも、確認の記録がなければ、配信の前に止まります。
- **C（誤り）**：配信が終わったあとに動くので、止められません。
- **D（誤り）**：Claude への依頼で、守られる保証がありません。

</QuizQuestion>

<QuizQuestion
  :number="8"
  question="Agent SDK で、問い合わせの調整役を作りました。調整役の allowedTools には Read と Agent が入っています。agents オプションで、料金、技術、契約の 3 つのサブエージェントを定義しましたが、description はどれも「問い合わせに答える」です。どんなことが起きやすいですか。"
  :choices="['サブエージェントは 1 つも呼ばれず、調整役が全部自分で答える', '調整役が、問い合わせの中身に合わない担当を選ぶことがある', 'Agent が使えないので、エラーで止まる', 'description は使われないので、何も変わらない']"
  answer="B"
>

手段（Agent）と任せる相手（agents の定義）は、どちらもそろっています。足りないのは、相手を選び分ける手がかりです。

- **A（誤り）**：手段も相手もあるので、呼ぶことはできます。
- **B（正解）**：調整役は description で相手を選びます。3 つとも同じなので、選び分けられません。
- **C（誤り）**：Agent は allowedTools に入っています。
- **D（誤り）**：description は、任せる相手を選ぶ手がかりです。

</QuizQuestion>

<QuizQuestion
  :number="9"
  question="旅行の予約窓口に、サポートのエージェントを置いています。エージェントは予約の記録をツールで確かめ、ホテル側の二重予約のせいで、お客さまが泊まれなかったと分かりました。返金には、人の担当者の承認が要ります。担当者は、エージェントとの会話の記録を見られません。引き継ぎとして、いちばん適切なものはどれですか。"
  :choices="['「お客さまが返金を求めています」とだけ渡し、担当者に一から調べてもらう', '予約番号、原因（ホテル側の二重予約）、返金額、勧める対応とその根拠を、決まった項目で渡す', '会話の全文を保存し、その保存先の URL だけを渡す', '勧める対応（全額の返金）だけを渡し、担当者がすぐ承認できるようにする']"
  answer="B"
>

担当者は会話の記録を見られないので、判断に必要な要点を、引き継ぎの中に書いて渡します。

- **A（誤り）**：確かめた事実と原因が渡らず、担当者が同じ調査をやり直します。
- **B（正解）**：担当者は、調べ直さずに、承認するかどうかの判断に入れます。
- **C（誤り）**：担当者が長い記録を開いて、必要なところを探すことになります。
- **D（誤り）**：根拠となる事実がないので、担当者は、勧める対応が正しいかを確かめられません。

</QuizQuestion>

<QuizQuestion
  :number="10"
  question="旅行の提案を作る調整役が、天気を調べるサブエージェントと、宿の空きを調べるサブエージェントを使っています。2 つの調べものは、互いの結果を必要としません。ログを見ると、調整役は天気を任せて結果を待ってから、次の応答で宿を任せています。全体の時間を短くする変更として、最も適切なものはどれですか。"
  :choices="['2 つの Agent の呼び出しを、1 つの応答でまとめて出すよう、調整役のシステムプロンプトで指示する', '2 つのサブエージェントを、小さく速いモデルに替える', '天気を調べてから宿を調べるよう、調整役のプロンプトに手順を書く', 'エージェントの外にプログラムを作り、天気と宿のそれぞれに調整役を立てて、別々に動かす']"
  answer="A"
>

2 つは独立しているので、同時に任せられます。変えるのは、調整役の呼び出しの出し方です。

- **A（正解）**：2 つのサブエージェントが同時に動き、時間は遅いほう 1 つ分に近づきます。
- **B（誤り）**：1 回ずつは速くなりますが、順番待ちは残ります。
- **C（誤り）**：順番を決めてしまうので、待ちがかえって固まります。
- **D（誤り）**：調整役が 2 つに分かれ、両方の結果を把握してまとめる役がいなくなります。

</QuizQuestion>

<QuizQuestion
  :number="11"
  question="市場調査のエージェントが、Messages API の Web 検索ツール（サーバーツール）を使って、競合製品の情報を集めています。調べる範囲が広い依頼では、応答が stop_reason: &quot;pause_turn&quot; で返り、報告が途中で終わってしまいます。ループに加える処理として、最も適切なものはどれですか。"
  :choices="['返ってきた応答の content を変えずに assistant のメッセージとして足し、同じ tools を付けて、もう一度送る', 'Web 検索が失敗したとみなし、is_error: true の tool_result を返して、最初の依頼からやり直す', 'max_tokens の値を大きくして、同じリクエストを送り直す', '返ってきた応答を assistant のメッセージとして足し、そのあとに「続けてください」という user のメッセージを足して送る']"
  answer="A"
>

`pause_turn` は、サーバーツールのくり返しが上限に来て、いったん止まったという合図です。失敗ではありません。

- **A（正解）**：公式ドキュメントの続け方のとおりです。止まったところから、検索の続きが始まります。
- **B（誤り）**：失敗ではありません。Web 検索はサーバーツールなので、アプリケーションが `tool_result` を返すものでもありません。最初からやり直すと、それまでの検索がむだになります。
- **C（誤り）**：`max_tokens` は、出力の長さの上限で切れたときの対処です。`pause_turn` の原因は、くり返しの回数の上限です。
- **D（誤り）**：公式ドキュメントは、`assistant` のメッセージのあとに `user` のメッセージを足さずに送る、としています。

</QuizQuestion>

<QuizQuestion
  :number="12"
  question="決済サービスで、ここ 1 時間に決済の失敗が急に増えました。原因を調べるエージェントを作ります。原因は、アプリのコードの変更、設定の変更、外部の決済代行サービス、データベースのどこにあるか分かりません。ログを見て分かったことによって、次に何を調べるかが変わります。この調査に最も適した作業の分け方はどれですか。"
  :choices="['コード、設定、外部サービス、データベースの順に、決まったステップで調べるプロンプトチェーンにする', '中央のモデルが、分かったことに応じて次に調べることを決め、専門のワーカーに任せて結果をまとめる', '失敗のエラーの種類で分類し、種類ごとに用意したプロンプトに振り分ける', 'すべてのログと設定を 1 つのプロンプトに入れ、1 回の呼び出しで原因を答えさせる']"
  answer="B"
>

次に何を調べるかが、途中で分かったことによって変わる、オープンエンドな調査です。動的な分解を選びます。

- **A（誤り）**：決まった順番で全部を調べるので、早い段階で原因が絞れても、関係のないところまで調べ続けます。分かったことに応じて調べる先を変えられません。
- **B（正解）**：調べた結果をもとに、次のサブタスクを決められます。試験ガイドの「適応的な調査計画」に当たります。
- **C（誤り）**：エラーの種類が分かっても、原因の場所は分かりません。種類ごとに処理が大きく違う作業でもありません。
- **D（誤り）**：情報が 1 つのコンテキストに積み上がって注意が薄れ、途中で分かったことに応じて調べ直すこともできません。

</QuizQuestion>

<QuizQuestion
  :number="13"
  question="契約書を調べるエージェントがあります。調整役は、まず条項の抜き出しの担当に、契約書から重要な条項を、文書名とページ番号付きで抜き出させました。次にリスク評価の担当に任せたところ、契約書を最初から読み直し、どの条項の話かも書かれない一般的な指摘しか返ってきませんでした。最もよい直し方はどれですか。"
  :choices="['リスク評価の担当の AgentDefinition の prompt に、条項の抜き出しの結果を書いておく', '調整役がリスク評価を任せるとき、Agent ツールのプロンプトに、抜き出した条項の本文の全体と、それぞれの文書名とページ番号を、項目を分けて書く', 'リスク評価の担当が、条項の抜き出しの担当の会話を読めるように、2 つの担当にメモリを共有させる', '調整役が、抜き出した結果を「重要な条項が 3 つある」と短く要約し、Agent ツールのプロンプトに書く']"
  answer="B"
>

リスク評価の担当は、新しい会話から始まります。条項の抜き出しの結果は、だれかが渡さない限り届きません。

- **A（誤り）**：`AgentDefinition` の `prompt` は、作る人が前もって書く、毎回同じ指示です。契約書ごとに変わる抜き出しの結果は、作る時点ではまだありません。
- **B（正解）**：今回の仕事の情報は、調整役が任せるときに、Agent ツールのプロンプトに書いて渡します。結果の全体を渡し、文書名とページ番号を項目として分けておくと、どの条項についての指摘かを書けます。
- **C（誤り）**：サブエージェントどうしで会話やメモリを共有させる仕組みは、ふつうにはありません。担当どうしのやり取りは、調整役を通します（[1.2](#_1-2-足りないところを、調整役が調べ直させる)）。
- **D（誤り）**：要約で、条項の本文とページ番号が落ちます。どの条項の話かを書けないままです。

</QuizQuestion>

<QuizQuestion
  :number="14"
  question="毎晩、使い捨てのコンテナで Agent SDK のエージェントを動かし、依存関係の調査を進めています。セッション ID はデータベースに保存しています。翌晩、前の晩の ID で resume すると、そのセッションが見つからないというエラーになりました。翌晩も前の晩の続きから始められるようにする変更はどれですか。"
  :choices="['ID をデータベースではなく、コンテナの中のファイルに保存する', 'セッションストアを設定し、会話の記録を、どのコンテナからも読める保存先にも書くようにする', 'cleanupPeriodDays を 3650 にして、記録が消えないようにする', 'resume に fork_session を付けて、新しい ID で始める']"
  answer="B"
>

ID は記録を指す番号で、記録は、作ったマシンにしかありません。使い捨てのコンテナでは、前の晩のコンテナと一緒に記録も消えています。

- **A（誤り）**：ID の置き場所を変えても、記録がないことは変わりません。コンテナの中のファイルなら、ID まで消えます。
- **B（正解）**：記録が共有の保存先に残るので、別のコンテナからでも同じ ID で再開できます。
- **C（誤り）**：保存期間は、同じマシンに記録が残っている場合の話です。コンテナごと消える記録には効きません。
- **D（誤り）**：fork も、元の記録をコピーして始めます。元の記録がなければ、fork もできません。

</QuizQuestion>

<QuizQuestion
  :number="15"
  question="Agent SDK で、問い合わせのメールを夜間にまとめて調べ、返信の下書きを作るエージェントを動かしています。メールごとに別の query() を実行します。ときどき、1 通のメールで何百回もツールを呼び続け、その晩の予算をほとんど使ってしまいます。1 通あたりの費用に確実な上限を設けるには、どうしますか。"
  :choices="['システムプロンプトに「1 通あたり 20 回までしかツールを呼ばないこと」と書く', 'query() のオプションに max_budget_usd を設定し、上限に達して止まったものは、ResultMessage の subtype で見分けて記録する', 'Stop のフックを登録し、その時点の費用が上限を超えていたら、結果を捨てる', 'effort を low にして、1 回の応答で使うトークンを減らす']"
  answer="B"
>

ループを回しているのは SDK なので、上限も SDK に設定します。

- **A（誤り）**：Claude への依頼なので、守られないことがあります。確実な上限ではありません。
- **B（正解）**：SDK が費用を数え、上限に達した時点でループを止めます。サブエージェントの費用も含みます。止まったものは subtype が error_max_budget_usd になるので、完了したものと分けられます。
- **C（誤り）**：Stop のフックは、Claude が応答を終えるときに動きます。ツールを呼び続けている間は動かず、費用を使い終わってから結果を捨てるだけです。
- **D（誤り）**：1 回あたりの消費が減るだけで、ツールを呼ぶ回数には上限が付きません。

</QuizQuestion>

<QuizQuestion
  :number="17"
  question="Messages API のクライアント側のループで、経費精算のエージェントを作っています。ツールは register_expense（経費を登録する）と request_approval（上長の承認を申請する）です。社内の決まりでは、1 回の出張の経費の合計が 10 万円を超えるときは、上長の承認が必須です。チームは、1 件の登録額が 10 万円を超える register_expense を止め、is_error を付けた結果を返す検査をループに入れました。その後、12 万円の宿泊費を、エージェントが 4 万円ずつ 3 件に分けて登録し、すべて通った記録が見つかりました。決まりどおりに承認へ回すための変更として、最も適切なものはどれですか。"
  :choices="['システムプロンプトと register_expense の説明に、経費を分けて登録してはならないと書く', '1 件の登録額の上限を、10 万円から 3 万円に下げる', '同じ出張の経費の合計で検査し、10 万円を超えるときは登録を実行せずに、ループのコードが承認の申請を作り、その結果を tool_result で返す', '同じ出張の経費の合計で検査し、10 万円を超えるときは、request_approval を呼ぶよう促す文を is_error の結果に入れて返す']"
  answer="C"
>

決まりの単位は「1 回の出張の合計」です。検査をその単位にそろえ、止めたあとの承認の申請も、コードで行います。

- **A（誤り）**：Claude への依頼なので、守られるかは確率的です。
- **B（誤り）**：検査の単位が 1 件のままです。もっと細かく分ければ、また通ります。
- **C（正解）**：何件に分けても、合計が 10 万円を超える登録の時点で止まります。承認の申請はループのコードが作るので、Claude の判断を通りません。Claude は、返ってきた結果を読んで、利用者に説明します。
- **D（誤り）**：止めるところまではコードですが、request_approval を呼ぶかは、結果を読んだ Claude が決めます。エラーを受け取った Claude が、申請ではなく、別の分け方を選ぶこともあります。

</QuizQuestion>

<QuizQuestion
  :number="16"
  question="Agent SDK で、店の仕入れ担当と一緒に発注の計画を立てるエージェントを動かしています。在庫数は、MCP のツール get_inventory で調べます。1 週間前のセッションの履歴には、そのときの get_inventory の結果と、担当と決めた発注の方針が残っています。担当が続きを頼んだので、そのセッションを resume すると、今週の在庫数を取ったあとでも、1 週間前の在庫数で発注量を計算することが、テストで分かりました。最も確実に、今の在庫数で計画を立てさせるには、どうしますか。"
  :choices="['セッションの記録から get_inventory の結果だけを消してから、resume する', 'resume し、システムプロンプトに「在庫数は、必ずいちばん新しい結果を使うこと」と書き足す', 'resume した直後に、前回呼んだ get_inventory を、すべての商品について呼び直す', '新しいセッションを始め、発注の方針と、前回の在庫数がいつの時点のものかを書いた構造化した要約を渡し、計画の前に get_inventory で今の在庫数を取らせる']"
  answer="D"
>

古くなったのは、計画の中心になる値（在庫数）です。古い値を Claude の文脈に入れないことと、今の値を取り直すことの 2 つが要ります。

- **A（誤り）**：1 週間前の Claude の応答の文に、そのときの在庫数が残ります。ツールの結果だけを消すと、`tool_use` と組にならず、履歴の決まりにも合いません。
- **B（誤り）**：古い在庫数は、履歴として残ったままです。指示は Claude への依頼で、従うかは確率的です。テストで分かった失敗を、確実には防げません。
- **C（誤り）**：今の在庫数は手に入りますが、古い在庫数も残ります。テストで失敗した「新しい結果を取ったあとでも、古いほうを使う」状態と同じです。
- **D（正解）**：要約を作って渡すのはアプリケーションなので、古い在庫数は、時点を付けた記録としてしか入りません。そのうえで Claude が get_inventory を呼ぶ依頼を出し、SDK が MCP のツールを実行して、今の在庫数を Claude に返します。発注の方針のように、まだ有効な判断は要約で引き継ぎます。

</QuizQuestion>

<QuizQuestion
  :number="18"
  question="障害の振り返りレポートを作る仕組みで、調整役がログの解析の担当と、設定の差分の担当に調査を任せ、fork ではない統合サブエージェントにレポートを書かせています。調整役は、受け取った結果の全体を、統合サブエージェントのプロンプトにそのまま入れています。ところが、レポートには、エラーが増えた時刻や、原因となった変更のコミットのハッシュがほとんど書かれていません。調整役の記録を見ると、ログの解析の担当は「昼ごろからエラーが増えた」のように返し、設定の差分の担当も「先週のタイムアウトの設定の変更が怪しい」のように返していました。最も効果的な変更はどれですか。"
  :choices="['統合サブエージェントのプロンプトに、各担当の結果を全体のまま入れる', '各担当に、指摘ごとに時刻やコミットのハッシュを必須の項目とした、構造化した形で返させる', '統合サブエージェントを fork にして、調整役の会話を引き継がせる', '統合サブエージェントのプロンプトに、時刻とハッシュを必ず書くよう指示を加える']"
  answer="B"
>

調整役の記録から、担当が返した時点で、もう細部がないと分かります。落ちた場所は、担当が返す時点です。

- **A（誤り）**：すでに行っています。全体を入れても、もともと細部のない結果が届くだけです。
- **B（正解）**：落ちた場所（返す時点）を直します。必須の項目にすれば、担当は時刻やハッシュを調べて書くことになります。
- **C（誤り）**：調整役の会話にも、細部はありません。引き継いでも、届くものは同じです。
- **D（誤り）**：統合サブエージェントの手元に、時刻もハッシュもありません。頼んでも書けず、値を作るおそれがあります。

</QuizQuestion>

<QuizQuestion
  :number="19"
  question="旅行会社の企画チームが、Agent SDK で作った調査の仕組みを使っています。「2027 年春の、国内の家族旅行の需要」を調べる依頼で、調整役は、宿泊・交通・観光地の 3 つの観点に分け、1 回の応答で 3 つの担当を並列に起動しました。統合したレポートでは、宿泊の章が 2027 年春の国内の予約の見通しを、交通の章が 2025 年の訪日客を含む全体の利用者数をもとにしていました。この食い違いを防ぐ変更として、最も適切なものはどれですか。"
  :choices="['担当を逐次に起動し、前の担当の結果を次の担当に渡す', '調整役のシステムプロンプトに、依頼の時期・範囲・対象を、各担当のプロンプトに必ず書くよう指示する', '統合の担当の max_tokens を大きくし、章どうしの前提を突き合わせさせる', '交通の担当の AgentDefinition の prompt に、2027 年春の国内の家族旅行を調べるよう書く']"
  answer="B"
>

ずれは、時期（2027 年春と 2025 年）と範囲・対象（国内の家族旅行と、訪日客を含む全体）の 2 つに出ています。両方を説明できるのは、依頼の前提が担当に渡っていないことです。

- **A（誤り）**：時間が延びるうえ、最初の担当の前提がずれていれば、そのまま後ろに引き継がれます。
- **B（正解）**：依頼の前提が、全員の Agent ツールのプロンプトに入ります。並列のまま、前提がそろいます。
- **C（誤り）**：ずれは統合の前、担当が調べた時点で生まれています。統合で気づいても、正しい数字は手元にありません。
- **D（誤り）**：`AgentDefinition` の `prompt` は、前もって書く毎回同じ役割です。依頼ごとに変わる時期や範囲は書けず、ほかの 2 つの担当も直りません。

</QuizQuestion>

<QuizQuestion
  :number="20"
  question="社内で 10 年使われてきた Web アプリ（約 150 ファイル）から、使われていないコードを取り除きたいと考えています。どのモジュールが使われていないかは、だれも把握していません。Agent SDK のエージェントに、組み込みのツール（Read、Write、Edit、Bash、Grep、Glob）を使わせて進めます。エージェントに最初に行わせることとして、最も適切なものはどれですか。"
  :choices="['すべてのファイルを Read で読ませ、使われていない関数の一覧を作らせる', '影響の小さいものから取り除く計画を立てさせ、進めながら直させる', 'Glob でディレクトリの構成をつかませ、Grep で各モジュールを import している箇所を探させて、どこからも使われていない候補を見つけさせる', 'ファイルを 5 つに均等に分け、5 つのサブエージェントに、使われていないコードを取り除くよう同じ指示で任せる']"
  answer="C"
>

どれが使われていないかを、だれも把握していないオープンエンドな作業です。最初は、構造と依存の関係をつかむ段階です。

- **A（誤り）**：150 ファイル分の中身がコンテキストを圧迫します。使われているかどうかは、関数の中身ではなく、どこから import されているかで分かります。
- **B（誤り）**：計画を立てて直していくのは、正しい進め方の 3 段目です。どれが使われていないか、取り除いたときの影響が小さいかは、構造を調べるまで分かりません。
- **C（正解）**：ファイルを全部読まずに、依存の関係をつかめます。調べて分かった候補をもとに、次の仕事（確かめる、取り除く）を決められます。
- **D（誤り）**：担当は自分の受け持ちのファイルしか見ません。ほかの担当のファイルから使われているコードを、使われていないと判断して取り除くおそれがあります。

</QuizQuestion>

<QuizQuestion
  :number="21"
  question="経理部門で、届いた請求書を 1 件ずつ Agent SDK のエージェントに処理させています。エージェントは内容を確かめ、請求書の状態を「処理済み」か「人の確認待ち」のどちらかに変えるツールを呼んで終えます。ところが翌朝、費用の上限で止まった件や、API のレート制限で失敗した件が「処理中」のまま残っていることがあります。どのような終わり方をしても、すべての請求書がどちらかの状態になるようにしたい。最も適切なものはどれですか。"
  :choices="['システムプロンプトに「終える前に、必ずどちらかの状態に変えること」と書く', '結果の subtype が success でなければ、コードで「人の確認待ち」に変える', 'ループのあと、コードで請求書の実際の状態を確かめ、どちらにもなっていなければ「人の確認待ち」に変え、終わり方を書き残す', 'max_budget_usd と max_turns を引き上げ、上限で止まる件を減らす']"
  answer="C"
>

「どのような終わり方をしても」なので、終わったあとに必ず動くループの外側のコードで、実際の状態を確かめて閉じます。

- **A（誤り）**：守られるのは、たいていの場合だけです。費用の上限で止まったあとは、Claude に動く機会がありません。
- **B（誤り）**：レート制限のような API の失敗では、`subtype` は `success` のまま、`is_error` が `true` になります。その件は「処理中」のまま残ります。結果が来ないまま終わる場合も取りこぼします。
- **C（正解）**：どんな終わり方でも、実際の状態で判断して閉じられます。書き残した終わり方は、人が確かめるときの手がかりになります。
- **D（誤り）**：止まる件は減りますが、なくなりません。レート制限の失敗にも効きません。

</QuizQuestion>

<QuizQuestion
  :number="22"
  question="ネット通販の会社で、Claude Code を CI に組み込み、プルリクエストを自動でレビューしています。差分と変更されたファイルの全文を 1 つのプロンプトに入れ、1 回の呼び出しで見ています。レビューは非同期に投稿され、マージを止めません。通知の処理を行う関数は、設定ファイルに「イベント名と関数名の文字列」の組で書かれ、実行時に読み込まれて呼ばれます。ある関数の引数を変えたプルリクエストで、その関数を設定ファイル経由で呼ぶ、変更されていないファイルの不具合が見逃されました。最も効果的な変更はどれですか。"
  :choices="['プロンプトに、変更した関数の呼び出し側への影響を、すべて挙げて段階的に考えるよう書き足す', '変更されたファイルごとに、そのファイルを import しているファイルも含めて並列にレビューし、最後に統合する', 'Read、Grep、Glob を許可し、ターン数に上限を付けたエージェント型のレビューにして、呼び出し側を調べさせる', '変更されたファイルを、観点ごとに分けたプロンプトチェーンでレビューする']"
  answer="C"
>

呼び出し側のファイルがプロンプトに入っていないことが原因です。設定ファイルの文字列で呼ばれるので、どのファイルを入れるかを前もって決められません。

- **A（誤り）**：呼び出し側のコードを見ないまま、推測させることになります。
- **B（誤り）**：設定ファイルの文字列で呼ぶ側は、import の関係に現れません。足したファイルに、呼び出し側が入りません。
- **C（正解）**：Claude が関数名で Grep を使って設定ファイルを見つけ、呼び出し側を読んで確かめられます。非同期なので、時間がかかっても開発を止めません。
- **D（誤り）**：見る観点が増えても、見るファイルは変わりません。

</QuizQuestion>

<QuizQuestion
  :number="23"
  question="社内の調査エージェントで、調整役が文献検索の担当に、使うキーワード、見るデータベースの順番、出版年の範囲を 1 つずつ指示しています。指定のキーワードで文献が見つからないと、担当は「該当なし」と返して終わります。また、新しい分野の調査では、関連する別分野の重要な文献を拾いません。最も効果的な変更はどれですか。"
  :choices="['指定のキーワードで 5 件未満なら、同義語で検索し直す手順を足す', '依頼文を「〇〇について、できるだけ詳しく調べて」の 1 文にする', '調査の目的と、結果が満たす基準（扱う範囲、出典の種類、新しさ、見つからなかった点の書き方）を依頼文に書き、探し方は担当に任せる', '調整役に、依頼を「定型」と「新規」に分けさせ、新規の依頼だけキーワードを増やさせる']"
  answer="C"
>

2 つの困りごとは、どちらも決められた手順の外に出られないことから起きています。手順の代わりに、目的と基準を渡します。

- **A（誤り）**：見つからないときの 1 つ目の困りごとは減ります。別分野の文献を拾わないことは、手順のままでは直りません。
- **B（誤り）**：基準がないので、どこまで調べれば十分か、どんな文献がよいかが伝わりません。
- **C（正解）**：見つからなければ別の探し方を選ぶ、別分野の文献を拾うかを決める、といった判断を、担当が基準に照らして行えます。
- **D（誤り）**：「定型」の依頼には手順が残ります。新規の依頼でも、キーワードを増やすのは手順を足すだけです。

</QuizQuestion>

<QuizQuestion
  :number="24"
  question="採用の仕事を手伝うシステムを Agent SDK で組んでいます。調整役が、応募書類を読む担当、面接の記録を読む担当、評価をまとめる担当、報告書を作る担当に仕事を任せ、各担当の結果は調整役に返ってきています。報告書ができたあと、採用の担当者が「候補者 A の強みを 3 つ挙げて」のような質問をすると、調整役は毎回、評価をまとめる担当を起動して、それまでの結果を全部渡しており、答えるまでに長くかかります。答えるまでの時間を縮める変更として、最も適切なものはどれですか。"
  :choices="['候補者ごと、観点ごとの要約を、記録が増えるたびに作って保存しておく', '手元の結果で答えられる質問は調整役が直接答え、新しい調査や報告書の作り直しのときだけ担当に任せる', '評価をまとめる担当に、結果の本文の代わりにファイルの場所を渡し、必要な部分を読ませる', '評価をまとめる担当に、より速いモデルを指定する']"
  answer="B"
>

各担当の結果は、調整役の会話にすでにあります。時間がかかるのは、質問のたびに担当を起動し、結果を渡し直して読み直させているからです。

- **A（誤り）**：何を聞かれるかは、前もって分かりません。使われない要約を作る費用もかかります。手元にある結果で足りることを見落としています。
- **B（正解）**：起動、渡し直し、読み直しがなくなります。担当の分け方は任せるときの宛先で、毎回任せる決まりではありません。
- **C（誤り）**：プロンプトは小さくなりますが、起動の手間は残ります。答えに要る部分は、ファイルから読み直すことになります。
- **D（誤り）**：1 回ずつは速くなるかもしれませんが、毎回起動して渡し直す原因は残ります。

</QuizQuestion>

<QuizQuestion
  :number="25"
  question="社内 wiki の記事を書いて公開するエージェントを、Agent SDK で作っています。記事の公開は publish_article ツールで行います。公開してよいのは、その記事に法務の承認記録があるときだけで、例外はありません。承認記録は、エージェントの作業中に法務の担当者が付けたり、取り消したりします。まれに、承認記録のない記事が公開されていました。最も適切な変更はどれですか。"
  :choices="['エージェントを起動する前に承認記録を確かめ、なければ起動しない', 'disallowedTools に publish_article を加え、承認記録がない間は使えないようにする', 'publish_article の呼び出しの直前に承認記録を確かめ、なければ拒否する PreToolUse のフックを加える', '公開のあと 5 分ごとに承認記録を確かめ、なければ記事を非公開に戻すジョブを動かす']"
  answer="C"
>

承認記録は、作業の途中で付いたり、取り消されたりします。確かめるのは、公開する瞬間でなければなりません。

- **A（誤り）**：早すぎます。起動したあとに承認が取り消されても、公開できてしまいます。起動の時点では、まだ承認がないこともあります。
- **B（誤り）**：ツールの一覧は、承認記録の有無を見ません。外すと、承認があるときも公開できなくなります。
- **C（正解）**：公開の直前に、その時点の承認記録を確かめて止めます。Claude の判断を通りません。
- **D（誤り）**：遅すぎます。承認のない記事が、いったん公開されます。

</QuizQuestion>

<QuizQuestion
  :number="26"
  question="開発者は、Claude Code でデータベースの遅いクエリを 1 時間かけて調べ、セッション ID を控えました。この分析をもとに、インデックスを足す案と、クエリを書き直す案を、2 つのターミナルで同時に試したいと考えています。2 つの案は、同じ設定ファイルと同じクエリのファイルを変更します。2 つの案のファイルの状態を互いに独立させるには、どうしますか。"
  :choices="['控えた ID を 2 つのターミナルで、どちらも --fork-session を付けずに再開する', '控えた ID を --fork-session 付きで 2 回再開し、両方のセッションでサンドボックスを有効にする', 'リポジトリの作業コピーを 2 つ用意し（git worktree など）、それぞれで控えた ID を --fork-session 付きで再開する', '控えた ID を --fork-session 付きで 2 回再開し、片方の試みが終わるたびに、チェックポイントで戻してから、もう片方を進める']"
  answer="C"
>

問われているのは、会話ではなく、ファイルの状態です。fork で分かれるのは会話だけなので、ファイルは作業コピーで分けます。

- **A（誤り）**：会話もファイルも分かれません。同じセッションを同時に再開すると、2 つが 1 つの記録に書き込み、あとで一方のメッセージが欠けることもあります。
- **B（誤り）**：会話は分かれますが、サンドボックスはシェルのコマンドの書き込み先を絞るだけです。同じフォルダーで動けば、両方が同じファイルに書けます。
- **C（正解）**：ファイルは作業コピーごとに分かれ、会話は fork で分かれます。
- **D（誤り）**：同時に進めるという条件に合いません。戻すと、もう片方のセッションが加えた変更まで捨てることがあります。

</QuizQuestion>

<QuizQuestion
  :number="27"
  question="ある旅行会社は、Agent SDK で予約の変更を受け付けるエージェントを作っています。ツールは、予約を調べる get_booking、予約を変える change_booking、担当者に回す escalate_to_agent です。get_booking を呼んだところ、変更の期限を過ぎた予約だと分かりました。このあと次に呼ぶツールは、どのように決まりますか。"
  :choices="['SDK に渡したツールの一覧の並び順に従って、まだ呼んでいないツールが選ばれる', '最初の依頼を受けた時点で Claude が決めた手順に沿って、SDK が残りのツールを順に呼ぶ', 'get_booking の結果が tool_result として会話の履歴に足され、それを読んだ Claude が次のツールを選ぶ', 'SDK が予約の属性を読み、前もって登録された対応表からツールを選ぶ']"
  answer="C"
>

エージェントループでは、ツールの結果を会話の履歴に足して次のリクエストを送り、Claude がそれを読んで次の手を決めます（モデル主導の意思決定）。

- **A（誤り）**：一覧の並び順は、呼ぶ順番を決めるものではありません。
- **B（誤り）**：手順を決めた時点では、期限を過ぎていることはまだ分かりません。途中の結果を判断に使えません。
- **C（正解）**：期限を過ぎたという結果を読んでから、Claude が変更か引き継ぎかを選びます。
- **D（誤り）**：前もって決めた決定木です。必ず守らせる決まりならコードで止めますが、次のツールが決まる仕組みの説明としては誤りです。

</QuizQuestion>

<QuizQuestion
  :number="28"
  question="開発者が、自分のパソコンで Claude Code を初期設定のまま使い、リポジトリの中のファイルを直させました。このとき、どこで何が行われますか。"
  :choices="['ファイルの読み書きとコマンドの実行はパソコンの上で行われ、Anthropic へ送られるのは会話（プロンプトとモデルの出力）である', 'ファイルの編集は Anthropic の仮想マシンで行われ、終わったら変更がパソコンに戻される', '始めにリポジトリ全体が Anthropic へ送られ、Claude がサーバーの上でファイルを直接書き換える', 'すべてパソコンの上で完結し、Anthropic には何も送られない']"
  answer="A"
>

初期設定の Claude Code は、パソコンの上で動くホストです。考える役の Claude だけが、Anthropic のサーバーにいます。

- **A（正解）**：公式ドキュメント（Data usage）は、Claude Code はローカルで動き、モデルとやり取りするために、プロンプトとモデルの出力をネットワーク越しに送る、としています。Claude が読んだファイルの中身も、会話に入れば送られます。
- **B（誤り）**：クラウドで動かす形の説明です。初期設定ではありません。
- **C（誤り）**：リポジトリ全体を前もって送る仕組みはありません。Claude はファイルを書き換えず、編集を頼むだけです。書き換えるのは、ホストの Claude Code です。
- **D（誤り）**：考えるのは Anthropic のサーバーの上の Claude なので、会話は送られます。

</QuizQuestion>

<QuizQuestion
  :number="29"
  question="旅行会社は、Agent SDK で問い合わせのコーディネーターを作り、3 つのサブエージェントを定義しました。description は、booking が「旅行の予約に関することを扱う」、change が「予約の変更や取り消しを扱う」、complaint が「旅行についてのお客様の声を扱う」です。「台風で欠航した便を振り替えて、差額を返してほしい。対応が遅くて困っている」という依頼が、日によって booking、change、complaint に分かれて任されています。最も効果的な直し方はどれですか。"
  :choices="['各サブエージェントの定義の prompt に、扱わない依頼の種類を書き足す', '3 つの description を、受け持つ依頼、受け持たない依頼、似た依頼の受け持ち先が分かるように書き直す', 'Agent ツールの呼び出しで subagent_type を指定させず、SDK に委任先を選ばせる', 'コーディネーターに、Agent ツールの prompt へ顧客の発言をすべて書き写すよう指示する']"
  answer="B"
>

委任先を選ぶのはコーディネーターの Claude で、選ぶ時点で読むのは名前と description だけです。3 つの説明が、振り替えの依頼にどれも当てはまって読めることが原因です。

- **A（誤り）**：定義の prompt は、選ばれたあとにそのサブエージェントが読むものです。選び方は変わらず、断る往復が増えるだけです。
- **B（正解）**：選ぶ時点で読まれる description の担当が重ならなくなり、振り替えは change、のように選べます。
- **C（誤り）**：省くと、組み込みの general-purpose が使われ、3 つの定義は使われなくなります。SDK が考えて選ぶわけではありません。
- **D（誤り）**：Agent ツールの prompt を書くのは、委任先を選んだあとです。作業の質は上がりますが、取り違えは直りません。

</QuizQuestion>

<QuizQuestion
  :number="30"
  question="ニュースを要約するエージェントを、Agent SDK で作っています。取材先のサイトへの負荷を抑えるため、1 回の実行で WebFetch は 20 回まで、と決めました。例外はなく、確実に守らせる必要があります。WebFetch は allowed_tools に入っています。最も適切な方法はどれですか。"
  :choices="['canUseTool のコールバックで WebFetch の呼び出しを数え、21 回目から拒否する', 'max_turns を 20 にする', 'matcher を WebFetch にした PreToolUse フックで呼び出しを数え、21 回目から permissionDecision の deny と理由を返す', 'システムプロンプトに「WebFetch は 1 回の実行で 20 回まで」と書き、呼ぶたびに残りの回数を書かせる']"
  answer="C"
>

数える決まりを、どの段で、確実に当てられるかの問題です。

- **A（誤り）**：WebFetch は allowed_tools にあるので、allow ルールの段で承認されます。`canUseTool` には届かず、数えも止めもしません。
- **B（誤り）**：ターンはループの 1 周です。1 回の応答で WebFetch を何回も呼べるので、20 回を超えることがあります。最後の要約の応答も 1 ターンに数えます。
- **C（正解）**：フックは確認の順番の最初に動き、allow ルールより先に拒否できます。回数は、フックの外に置いた変数で数えます。
- **D（誤り）**：プロンプトの指示は、たいてい守られても、確実ではありません。

</QuizQuestion>

<QuizQuestion
  :number="31"
  question="通販サイトで、ごくまれに、1 回の注文で代金が 2 回請求されるという報告があります。画面、API、決済サービスとのやり取り、データベースのどこに原因があるかは、まだ分かっていません。Claude Code のエージェントに原因を調べさせるとき、最も適切な作業の分け方はどれですか。"
  :choices="['コードを読む前に、決済に関わりうるすべての経路を洗い出した包括的な調査計画を作らせ、その順に調べさせる', '画面、API、決済サービス、データベースの層ごとにワーカーを並列に動かし、最後に結果を統合させる', '請求の記録から調べ始め、分かったことをもとに次に調べる所を決め、計画を組み替えながら進めさせる', 'どの不具合にも使う決まった調査の手順（記録、設定、依存ライブラリ、テストの順）を、結果に関係なく順に実行させる']"
  answer="C"
>

原因の場所が分からないので、次に何を調べるべきかは、調べた結果を見るまで決まりません。

- **A（誤り）**：計画の材料（どこが関係しているか）がまだない時点で、すべてを並べています。分かったことで計画を直す余地もありません。
- **B（誤り）**：二重の請求は、層をまたぐ流れの中で起きることが多く、層ごとに分けると手がかりがつながりません。関係のない層にも手間がかかります。
- **C（正解）**：各段で分かったことをもとに次のサブタスクを作る、動的な分解です。
- **D（誤り）**：決まった手順を順に実行するだけで、途中で分かったことが次に生かされません。

</QuizQuestion>

## まとめ

- エージェントループは、`stop_reason` が `"tool_use"` なら続け、`"end_turn"` なら終える。
- 次に呼ぶツールは、ツールの結果を履歴に足した次のリクエストで、Claude が決める（モデル主導の意思決定）。前もって決めた決定木、最初に立てた手順、ツールの定義の並び順は、次のツールを決めない。必ず守らせる線は、別にコードで止める。
- ツールは、定義（Claude に届く）と実装（自分のプログラムか SDK の中で動く）に分かれる。Messages API と Agent SDK は、Claude から見たやり取りが同じで、違うのはループを持つ人と、直す道具の置き場所（ループのコードか、フックとオプションか）。
- Agent SDK では、ループは SDK の中にある。`max_turns` と `max_budget_usd`（どちらも既定は無制限）を設定すると、SDK が数えて自動で止める。止まったものは `ResultMessage` の `subtype`（`error_max_turns`、`error_max_budget_usd`）で完了と分け、`session_id` で再開する。上限は歯止めで、主な止め方ではない。
- 上限は止めるだけで、閉じてはくれない。どんな終わり方でも決まった形（解決か人への引き継ぎ）で閉じるなら、ループの外側のコードで、終わったあとに実際の状態を確かめて閉じる。`subtype` が `success` でも `is_error` が `true` のことがあり、結果が来ないことや、例外が出ることもある。
- `max_tokens` は出力が上限で切れたこと。上限を上げてやり直すか、1 回の量を減らす。`pause_turn` は、サーバーツールのくり返しが上限に来たこと。応答を変えずに `assistant` のメッセージとして足し、同じ `tools` で送り直す。手元で動くツールだけなら、`pause_turn` は起きない。
- ツールの結果は、`tool_use` を含む応答を履歴に残し、その直後の 1 つの `user` メッセージに、`tool_use_id` で対応付けた `tool_result` を先頭から並べて返す。文章を添えるなら後ろに置く。
- 調整役は、統合の結果に抜けがないかを評価する。抜けがあれば、そこに絞って調べ直させ、統合をやり直させる。十分になるまでくり返し、それでも分からない点はレポートに書く。
- 毎回、全部の担当を通さない。各担当の結果は調整役の会話に返ってきているので、手元の結果で答えられる質問は調整役が直接答える。担当の分け方は任せるときの宛先で、毎回任せる理由にはならない。任せると決めたら、必要な結果を全部渡す（1.3）。
- 調整役が仕事を任せるには、手段（`allowedTools` に `Agent`。試験ガイドでは `Task`）と、任せる相手（`agents` か `.claude/agents/` の定義）の 2 つが要る。相手は `description` で選ばれる。
- サブエージェントは、調整役の会話の履歴もシステムプロンプトも受け取らない（fork のサブエージェントを除く）。`AgentDefinition` の `prompt` は、前もって書く毎回同じ役割。今回の仕事の情報と前の担当の結果は、調整役が Agent ツールのプロンプトに書いて渡す。結果は要約せず全体を、出典の情報は項目を分けて渡す。細部が抜けるときは、どこで落ちたか（返す時点、渡す時点、まとめる時点）を問題文の記録からたどり、その場所を直す。
- 委任先を選ぶのはコーディネーターの Claude で、選ぶ時点で読むのは各サブエージェントの名前と `description` だけ。取り違えるなら、`description` の担当（受け持つもの、受け持たないもの、似た作業の受け持ち先）を書き分ける。定義の `prompt` は選ばれたあとにしか読まれず、`subagent_type` を省くと `general-purpose` が使われる。
- 互いに独立した仕事は、調整役が 1 つの応答で複数の Agent の呼び出しを出して、並列に任せる。システムプロンプトで「独立した操作は同時に呼ぶ」と伝える。モデルを速くしても、外に層を作っても、この代わりにはならない。並列の担当は互いの結果を見ないので、依頼の前提（年、範囲、指標）は、調整役が全員のプロンプトに書いて渡す。
- 任せるときは、手順を 1 つずつ指示せず、目的と満たす基準（と返す形、担当の範囲）を渡す。探し方は担当が選ぶ。目標だけでは足りない。どの調べものでも使う心得は、担当の定義に書く。
- 必ず守らせたい順番は、プロンプトではなく仕組みで守る。`PreToolUse` のフックで止めるか、専用のツールで先の手順の結果を必須にする。`PostToolUse` は実行の後なので、止められない。
- 止められるかどうかは、フックかどうかではなく、動く時点と、その時点で見えるもので決まる。条件が作業の途中で決まったり変わったりするなら、操作の直前に動く `PreToolUse` フックで、その時点の状態を確かめる。CI ゲートはステップの前か後でしか動かず、権限ルールはコマンドの形しか見ない。
- 複数のエージェントでは、危ない操作のツールを、確認を受け持つ役にだけ渡す（`tools`、`disallowedTools`）。渡されていないツールは、呼べない。フックと組み合わせると守りが 2 重になる。
- 上限のある決まりは、決まりの単位（1 件の注文の合計など）で検査する。小さい単位の検査は、Claude が分けて呼べば通る。止めたあとの次の手（人のレビューへ回す）が決まっているなら、それもコードで行い、結果を Claude に伝える。Messages API ではループの中、Agent SDK では `PreToolUse` のフックに書く。
- `PreToolUse` でも、拒否を返さなければ止まらない。終了コード 2 か、JSON の `permissionDecision: "deny"` で拒否し、理由を添えて Claude に伝える。終了コード 1 では、ふつう止まらない。
- ツールの呼び出しは、フック、deny ルール、ask ルール、権限モード、allow ルール、`canUseTool` の順に確かめられ、どこかで決まればそこで終わる。`allowed_tools` にあるツールや、Agent のように確認を求めないツールは allow の段で承認され、`canUseTool` に届かない。委任の回数のように数える決まりは、ルールでは書けないので、`matcher` を `Agent` にした `PreToolUse` フックで数えて `deny` を返す。`max_turns` はループの周回、`AgentDefinition` の `maxTurns` はサブエージェント 1 つの周回で、委任の回数ではない。
- 会話の記録を見られない人に、処理の途中で引き継ぐときは、顧客の詳細、原因、金額、勧める対応とその根拠を、決まった項目で渡す。最初のメッセージだけや、記録の置き場所だけでは足りない。
- 作業の分け方は、次に何をするかが入力を見る前に決まっているかで選ぶ。毎回同じ観点や手順ならプロンプトチェーン（ステップの間にゲートを置ける）、調べた結果で次が変わるなら動的な分解（オーケストレーターとワーカー）、種類ごとに処理が大きく違うならルーティング。問われている機能の条件で判断し、舞台にある別の仕事に引きずられない。
- オープンエンドな作業は、構造の把握 → 影響の大きい領域の特定 → 優先順位を付けた計画（分かるにつれて直す）の順に進める。「最初に」と聞かれたら構造の把握。構造は Glob と Grep でつかみ、全部を Read しない。ファイルの数で均等に分けるのは、動的な分解ではない。
- 原因の分からない調査は、各段で分かったことで次のサブタスクを作り、計画を組み替える（動的な分解）。「読む前に、すべての経路を洗い出した計画」は、作る時点（構造の把握の前）、範囲（優先順位なしのすべて）、変えられるか（最初の計画のまま）が試験ガイドの形と違う。軸は規模ではなく、サブタスクを前もって予測できるか。層ごとの並列と統合は、原因が層をまたぐと手がかりがつながらない。
- ファイルごとの分析と統合に分けるレビューは、見るファイルを前もって決められることが前提。呼び出し側が文字列の名前で実行時に決まり、import や依存グラフに現れないなら、ツールで調べるエージェント型のレビューにする（CI では `-p`、`--allowedTools`、`--max-turns`）。
- セッションの続きを始める方法は、continue（直近）、resume（ID や名前を指定）、fork（履歴をコピーして分岐）の 3 つ。どれも過去の履歴をまるごと持ち込む。
- 以前の文脈がおおむね有効なら resume し、変わったファイルを伝える。セッションが保存するのは会話で、ファイルではないので、伝えなければ古い中身のまま進む。
- セッション ID は会話の記録を指す番号。記録が消えた、保存していない、別のマシンにある場合は再開できず、新しいセッションを要約で始める。
- 以前のツールの結果が古いなら、構造化した要約を渡して新しいセッションを始め、データを読みに行くツールを実行し直す。
- 同じ土台から 2 つのやり方を比べるなら fork。fork が分けるのは会話だけで、ファイルは分けない。
- 2 つのやり方を同時に進め、同じファイルを変えるなら、試みごとに別の作業コピー（git worktree など）を使い、会話は fork で分ける。ブランチの切り替え、チェックポイント、サンドボックスでは、ファイルは分かれない。
- 「古い結果は無視して」という指示では、古い結果は文脈から消えない。ツールの結果だけを消す方法も、再開してから呼び直す方法も、古い情報が残る。要約の状態には、いつの時点の値かを付け、作業の前に取り直す。
- エージェントは、考える Claude と、ループを回してツールを動かすホストの組み合わせ。Claude Code もエージェントの 1 つ。Claude は 4 つの形のどれでも Anthropic のサーバーにいて、違うのは、ホストをだれが書き、どこで動かすか（Messages API は自分、Agent SDK は SDK を自分の環境で、Claude Code は完成品をパソコンかクラウドで、Managed Agents は Anthropic のサーバーで）。

## 試験ガイドとの対応

試験ガイドが、課題ごとに挙げている「知っておくこと」と「できること」の項目を、このサイトで要約し、確かめた公式ドキュメントと、このページで扱った節を並べました。

| 課題 | 試験ガイドの項目（要約） | 確かめた公式ドキュメント | このページの節 |
|---|---|---|---|
| 1.1 | エージェントループの 1 周（リクエストの送信、`stop_reason` の確認、ツールの実行、結果の返却）。`"tool_use"` なら続け、`"end_turn"` なら終える | Handle tool calls | 1.1 の要点 |
| 1.1 | Claude が次の手を推論できるように、ツールの結果を会話の履歴に足す | Handle tool calls、Parallel tool use | 1.1 の要点、図 1・2、確認問題 3 |
| 1.1（関連） | （試験ガイドの項目そのものではない。土台による違い）ツールの定義は Claude に届き、実装は自分のプログラムか SDK の中で動く。Messages API と Agent SDK は、Claude から見たやり取りが同じで、ループを持つ人と直す道具の置き場所が違う | How the agent loop works、Agent SDK overview、Give Claude custom tools（`@tool`、`create_sdk_mcp_server`、`is_error`） | 1.1「ツールの定義と実装は、どこにあるか」、図 3・4 |
| 1.1 | モデル主導の意思決定（Claude が文脈から次に呼ぶツールを推論する）と、事前に構成された決定木やツールの実行順との違い | （項目そのものは、公式ドキュメントでは見つけていない。ループの流れは How the agent loop works） | 1.1「次に呼ぶツールは、結果を読んだ Claude が決める」、確認問題 27 |
| 1.1（関連） | （試験ガイドの項目そのものではない。形による違い）Messages API、Agent SDK、Claude Code、Managed Agents で、ループをだれが書き、どこで動かすか | Agent SDK overview、How Claude Code works、Data usage、Claude Code on the web、Managed Agents overview | 「エージェントを動かす 4 つの形」、図 14〜18、確認問題 28 |
| 1.1 | `stop_reason` の値（`"tool_use"`、`"end_turn"`）と、知っておく技術の一覧の `max_tokens`（`pause_turn` は試験ガイドにない） | Stop reasons and fallback | 1.1「`stop_reason` の値と、それぞれの対処」、確認問題 11 |
| 1.1 | 終わりの判断に、文章の言葉の読み取り、回数の上限（主な止め方として）、文章の有無を使わない | （避ける作りそのものは、公式ドキュメントでは見つけていない）、How the agent loop works（Agent SDK の `max_turns`・`max_budget_usd` と結果の `subtype`。Handle the result：`subtype` の 5 種類、API の失敗では `success` のまま `is_error`、結果が来ない場合） | 1.1 の紛らわしいもの、「Agent SDK では、ループの上限を設定で決める」、「止まったあとも、コードで必ず閉じる」、確認問題 15、21 |
| 1.2 | 調整役は、仕事の分割、依頼、結果の集約を受け持ち、担当どうしのやり取りも調整役を通す | How we built our multi-agent research system（分割、依頼、集約。担当の成果物を別の場所に保存し、参照だけを返す方法も紹介している） | 1.2 の要点 |
| 1.2 | 毎回パイプライン全体を通すのではなく、問い合わせの要件を見て、呼ぶサブエージェントをそのつど選ぶ。調整役は、問い合わせの難しさに応じて、どの担当を呼ぶかを決める | Tools reference（Agent ツールは別の文脈で起動し、結果を親の会話に返す）、Subagents in the SDK（フォーク以外は親の会話の履歴を受け取らない）、Prompt caching（サブエージェントは親のキャッシュを読まない。フォークは読む） | 1.2 の「毎回、全部の担当を通さない」、図 5、試験での見分け方、紛らわしいもの、確認問題 24 |
| 1.2 | 仕事の分け方が狭すぎると、広い話題を網羅しきれない | （公式ドキュメントでは見つけていない） | 1.2 の紛らわしいもの |
| 1.2 | 統合の結果の抜けを評価し、絞った依頼で調べ直させ、十分になるまで統合をやり直す | How we built our multi-agent research system | 1.2 の要点、試験での見分け方、確認問題 5 |
| 1.3 | サブエージェントを起動する仕組みとしての Task ツール。調整役が呼び出すには、allowedTools に "Task" を入れる | Subagents in the SDK、Choose the right feature（`agents` と `allowedTools: ["Agent"]`）、Restrict which subagents can be spawned（2.1.63 で Task から Agent へ改名） | 1.3 の要点、試験での見分け方 |
| 1.3 | サブエージェントごとの説明、システムプロンプト、ツールの制限を含む AgentDefinition の設定 | Subagents in the SDK（`description` はいつ使うか、Automatic invocation、`subagent_type` なしは `general-purpose`）、Agent SDK の TypeScript reference（Agent ツールの入力）、Create custom subagents（システムプロンプトは動くときだけ読み込まれる、`claude plugin eval`） | 1.3 の例、「委任先は、名前と description だけで選ばれる」、図 7、確認問題 8・29 |
| 1.3 | サブエージェントのコンテキストは、プロンプトで明示的に渡す（親のコンテキストを自動的に引き継がず、呼び出しの間でメモリも共有しない）。前の担当の結果の全体をプロンプトに入れる。出典を保つため、中身とメタデータ（URL、文書名、ページ番号）を分けた形で渡す | Subagents in the SDK（What subagents inherit。fork のサブエージェントは会話を引き継ぐ）。中身とメタデータの分け方は、公式ドキュメントでは見つけていない | 1.3「サブエージェントが受け取るもの、受け取らないもの」、「どこで落ちたかをたどる」、確認問題 13、18 |
| 1.3 | 別々のターンではなく、調整役の 1 回の応答で、複数の Task ツールの呼び出しを出し、サブエージェントを並列に起動する | Subagents in the SDK（並列にすると、時間は合計ではなく、いちばん遅いもの 1 つ分。既定では裏で動く）、Agent loop（Parallel tool execution）、Prompting best practices（Optimize parallel tool calling） | 1.3「独立した仕事は、1 つの応答でまとめて任せる」、「並列に任せるときは、依頼の前提を全員に渡す」、確認問題 10、19 |
| 1.3 | 手順を 1 つずつ指示するのではなく、調査の目標と品質の基準を伝える調整役のプロンプトを書き、サブエージェントが調べ方を変えられるようにする | How we built our multi-agent research system（依頼に入れるもの、心得、広く始めて絞る、情報源の質） | 1.3 の「手順ではなく、目的と基準を渡す」、図 6、確認問題 23 |
| 1.4 | プログラムによる強制（フック、前提条件のゲート）と、プロンプトによる案内の違い。必ず守る必要があるときは、プロンプトだけでは失敗が 0 にならない | Memory | 1.4・1.5 の要点 |
| 1.4 | 先の手順が終わるまで、あとのツールの呼び出しを止める | Hooks reference | 1.4・1.5 の「順番を守らせる 2 つの作り方」、確認問題 4 |
| 1.4 | 処理の途中で人に引き継ぐための、構造化された引き継ぎの手順（顧客の詳細、根本原因の分析、推奨されるアクション） | （公式ドキュメントでは見つけていない） | 1.4「人に引き継ぐときに渡すもの」の要点、確認問題 9 |
| 1.4 | 会話の記録を見られない人に引き継ぐときの、構造化した要約（顧客 ID、根本原因、返金額、推奨されるアクション） | （公式ドキュメントでは見つけていない） | 1.4「人に引き継ぐときに渡すもの」の例、試験での見分け方 |
| 1.4 | 複数の懸案を含む要求を個別の項目に分け、共有のコンテキストを使って並行して調べ、1 つの解決策にまとめる | （公式ドキュメントでは見つけていない。Building effective agents は、並列の形（sectioning）の定義だけ） | 1.3「並列に任せるときは、依頼の前提を全員に渡す」、確認問題 19 |
| 1.5 | ツールの呼び出しを実行前に横取りして、決まりに反するものを止める | Hooks reference（`PreToolUse` の `deny`）、Automate workflows with hooks（`deny` はどの権限モードでも効く）、Configure permissions（Bash のルールはコマンドの文字列で照合する） | 1.4・1.5 の要点、「フックで止めて、理由を Claude に返す」、確認問題 6、「止める時点を、条件が決まる時点に合わせる」、図 10、確認問題 25 |
| 1.5 | 決まりに反する操作（例：500 ドルを超える返金）を止め、別の流れ（例：人へのエスカレーション）にリダイレクトする | Agent SDK の Hooks（`tool_input`、`permissionDecision: "deny"`、MCP のツールの matcher）、Prompting best practices（テストを通すことに力を入れすぎる、安全確認を迂回しない）。検査の単位をそろえることは、公式ドキュメントでは見つけていない | 1.4・1.5「止めたあとの次の手と、検査の単位」、図 8・9、確認問題 17 |
| 1.5 | 必ず守らせるにはフック、たいてい守られればよいならプロンプト | Memory、Hooks reference、Agent SDK の Hooks（`Stop` が動く時点、`continue: false` でターンを終える） | 1.4・1.5 の試験での見分け方、紛らわしいもの、1.1「止まったあとも、コードで必ず閉じる」 |
| 1.5（2.3 にも関係） | 決まりに反する呼び出しを、実行前に止める。エージェントごとに、役割に必要なツールだけを渡す | Agent SDK の Subagents（`tools`、`disallowedTools`）、Configure permissions（フックは権限の評価より先に動く）、Automate workflows with hooks（`bypassPermissions` でも拒否は効く） | 1.4・1.5 の「複数のエージェントでは、ツールを渡す相手も絞る」、確認問題 7 |
| 1.5（1.3 にも関係） | ビジネスの決まりで確実な遵守が要るなら、プロンプトではなくフックを選ぶ。調整役がサブエージェントを呼ぶには、allowedTools に Task（今は Agent）を入れる。1 回の応答で複数の Task の呼び出しを出せる | Configure permissions（Agent SDK。How permissions are evaluated の 6 つの段、前の段で承認されたツールは `canUseTool` に届かない、Agent は確認を求めないツール）、Hooks reference（`deny` の理由は Claude に見せる）、Agent SDK の Hooks（`matcher` の `Agent`、`on_failure`、サブエージェントの中では `agent_id`）、How the agent loop works（ターンの数え方）、Agent SDK reference - Python（`max_turns`、`AgentDefinition` の `maxTurns`） | 1.4・1.5「委任の回数のように、数える決まりはフックで守る」、図 11、確認問題 30 |
| 1.6 | 固定の逐次パイプライン（プロンプトチェーン）と、途中で分かったことに応じた動的な分解の使い分け。予測可能な多面的レビューにはプロンプトチェーン、オープンエンドな調査には動的な分解 | Building effective agents、Prompting best practices（Chain complex prompts） | 1.6 の要点、分け方のパターン、確認問題 12 |
| 1.6 | レビューを逐次的なステップに分ける（各ファイルを分析してから、ファイル横断の統合）。注意の希薄化を避けるため、ローカルな分析と統合の分析を分ける | Building effective agents（ゲート） | 1.6「例：毎回同じ 3 つの観点で見るコードレビュー」、「レビューで、見るファイルを前もって決められないとき」（この形が使えない場合）、確認問題 22 |
| 1.6 | 各ステップで分かったことをもとにサブタスクを作る、適応的な調査計画。オープンエンドな作業は、構造の把握、影響の大きい領域の特定、優先順位付きの計画の順に進め、依存関係に応じて直す | Building effective agents（オーケストレーターとワーカー）。「まず構造を調べる」という手順そのものは、この記事には書かれていない | 1.6「動的な分解が合う場面」、「「最初に」と聞かれたら、1 段目の「構造の把握」を選ぶ」、確認問題 12、20、1.6「原因の分からない調査は、分かったことで計画を組み替える」、確認問題 31 |
| 1.7 | 名前付きのセッションを、`--resume <名前>` で再開する | Manage sessions、CLI reference | 1.7 の要点 |
| 1.7 | 共有の分析を土台に、`fork_session` で独立した分岐を作り、別々のやり方を試す | Work with sessions、Manage sessions（Branch a session）、Run parallel sessions with worktrees、Sandboxing、Checkpointing | 1.7 の要点、「同時に 2 つのやり方を試すなら、ファイルも分ける」、図 13、確認問題 2・26 |
| 1.7 | コードが変わったあとに再開するときは、前に分析したファイルの変更を伝え、対象を絞って分析し直させる | Work with sessions（セッションが保存するのは会話で、ファイルではない）。変更を伝えて対象を絞る、という手順そのものは見つけていない | 1.7 の要点、確認問題 1 |
| 1.7 | 文脈がおおむね有効なら再開、ツールの結果が古いなら要約を渡して新しく始める。古い結果のまま再開するより、要約で新しく始める方が信頼性が高い | Work with sessions（セッションには、ツールの結果も含めた履歴がすべて保存され、再開すると戻る。別のホストで続ける場面では、必要な結果や判断をアプリケーションの状態として取っておき、新しいセッションのプロンプトに渡す方が、多くの場合より堅牢。古くなった結果の扱いとしては書かれていない） | 1.7 の要点、試験での見分け方、紛らわしいもの、構造化した要約の例、確認問題 16 |

「公式ドキュメントでは見つけていない」の項目は、試験ガイドに書かれている内容を、そのまま説明しています。

## 確認の記録

- Claude Certified Architect – Foundations 試験ガイド（日本語版、Version 1.1、2026 年 11 月。Anthropic Partner Academy で公開）
- [Handle tool calls（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls)
- [Parallel tool use（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use)
- [Stop reasons and fallback（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)
- [Hooks reference（Claude Code Docs）](https://code.claude.com/docs/en/hooks)
- [Intercept and control agent behavior with hooks（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/hooks)（`Stop` は Claude が応答を終えるときに動く。`matcher` に書けるツールの名前、`on_failure`、サブエージェントの中の `agent_id`）
- [How Claude remembers your project（Claude Code Docs）](https://code.claude.com/docs/en/memory)
- [Work with sessions（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/sessions)
- [Manage sessions（Claude Code Docs）](https://code.claude.com/docs/en/sessions#branch-a-session)（Branch a session：fork は会話のコピー。同じセッションを同時に再開するときは `--fork-session`）
- [Run parallel sessions with worktrees（Claude Code Docs）](https://code.claude.com/docs/en/worktrees)
- [Sandboxing（Claude Code Docs）](https://code.claude.com/docs/en/sandboxing)（Read、Edit、Write はサンドボックスの対象外）
- [Checkpointing（Claude Code Docs）](https://code.claude.com/docs/en/checkpointing#external-changes-not-tracked)（戻すと、ほかのセッションの変更を捨てることがある）
- [CLI reference（Claude Code Docs）](https://code.claude.com/docs/en/cli-reference)
- [Settings reference（Claude Code Docs）](https://code.claude.com/docs/en/settings-reference#cleanupperioddays)（`cleanupPeriodDays`）
- [Subagents in the SDK（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/subagents)（AgentDefinition の `description`、Automatic invocation、`subagent_type` を省いたとき）
- [Agent SDK reference - Python（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/python)（`max_turns`、`max_budget_usd`、`AgentDefinition` の `maxTurns`、`HookMatcher` の `on_failure`）
- [Agent SDK reference - TypeScript（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/typescript)（Agent ツールの入力 `AgentInput`、Task は別名）
- [Use Claude Code features in the SDK（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/claude-code-features)
- [Create custom subagents（Claude Code Docs）](https://code.claude.com/docs/en/sub-agents)（フォークと、ほかのサブエージェントの違い。説明は短く、システムプロンプトは動くときだけ読み込まれる。`claude plugin eval` で委任を測る）
- [Tools reference（Claude Code Docs）](https://code.claude.com/docs/en/tools-reference#agent-tool-behavior)（Agent ツールは別の文脈で起動し、結果を親の会話に返す）
- [Prompt caching（Claude Code Docs）](https://code.claude.com/docs/en/prompt-caching#subagents-and-the-cache)（サブエージェントは親のキャッシュを読まない。フォークは読む）
- [Configure permissions（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/permissions)（How permissions are evaluated：フック、deny、ask、権限モード、allow、`canUseTool` の順。Agent は確認を求めないツール）
- [Configure permissions（Claude Code Docs）](https://code.claude.com/docs/en/permissions#bash-rule-limits)（Bash のルールは、コマンドの文字列で照合する）
- [Automate workflows with hooks（Claude Code Docs）](https://code.claude.com/docs/en/hooks-guide#hooks-and-permission-modes)
- [How we built our multi-agent research system（Anthropic）](https://www.anthropic.com/engineering/multi-agent-research-system)
- [Agent SDK overview（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/overview)（Agent SDK、Client SDK、CLI、Managed Agents の違い）
- [Give Claude custom tools（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/custom-tools)（`@tool`、`create_sdk_mcp_server`、Handle errors の `is_error`）
- [How the agent loop works（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/agent-loop#parallel-tool-execution)（Turns and budget、Handle the result：上限の設定、既定は無制限、結果の `subtype`）
- [Prompting best practices（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- [Building effective agents（Anthropic）](https://www.anthropic.com/engineering/building-effective-agents)（2024 年 12 月）
- [Customer support agent（Claude API Docs）](https://platform.claude.com/docs/en/about-claude/use-case-guides/customer-support-chat)
- [Agent SDK overview（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/overview)（エージェントの説明、Claude Code をライブラリとして使う）
- [How Claude Code works（Claude Code Docs）](https://code.claude.com/docs/en/how-claude-code-works)（ローカル、クラウド、SSH、Remote Control）
- [Data usage（Claude Code Docs）](https://code.claude.com/docs/en/data-usage)（Claude Code はローカルで動き、プロンプトとモデルの出力を送る）
- [Claude Code on the web（Claude Code Docs）](https://code.claude.com/docs/en/claude-code-on-the-web)（クラウドのセッションは Anthropic が管理する仮想マシンで動く）
- [Claude Managed Agents overview（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/overview)（エージェント、環境、セッション、イベント。サンドボックスの置き場所。ZDR の対象外）

| 項目 | 内容 |
|---|---|
| 最終確認日 | 2026 年 12 月 17 日 |
| 検証の状況 | 試験ガイドと公式ドキュメントの内容をもとに書いている。セッションの再開と分岐は、手では試していない |
| 追記 | 2026 年 12 月 19 日。1.1 の節（ツールの結果の返し方、図 1・2、確認問題 3）を、試験ガイドの 1.1 と、上の「Handle tool calls」「Parallel tool use」で確かめて足した。並列のツール呼び出しは、手では試していない。2026 年 12 月 20 日。1.4・1.5 の節と確認問題 4 を、試験ガイドの 1.4 と 1.5、上の「Hooks reference」「How Claude remembers your project」で確かめて足した。フックは、手では試していない。同じ日に、1.2 の節と確認問題 5 を、試験ガイドの 1.2 と 2.3、上の「How we built our multi-agent research system」で確かめて足した。複数のエージェントのしくみは、手では試していない。また、1.4・1.5 の「フックで止めて、理由を Claude に返す」と確認問題 6 を、試験ガイドの 1.5 と、上の「Hooks reference」で確かめて足した。終了コードや `permissionDecision` は、試験ガイドには書かれていない。手では試していない。2026 年 12 月 21 日。1.4・1.5 の「複数のエージェントでは、ツールを渡す相手も絞る」と確認問題 7 を、試験ガイドの 1.5 と 2.3、上の「Subagents in the SDK」「Configure permissions」「Automate workflows with hooks」で確かめて足した。手では試していない。同じ日に、1.3 の節と確認問題 8 を、試験ガイドの 1.3 と、上の「Subagents in the SDK」「Use Claude Code features in the SDK」「Create custom subagents」で確かめて足した。例のコードは、手では動かしていない。同じ日に、1.4 の「人に引き継ぐときに渡すもの」と確認問題 9 を、試験ガイドの 1.4 で確かめて足した。上の「Customer support agent」も見たが、人への引き継ぎは、うまく回せているかを測る観点として書かれているだけで、渡す中身は見つけていない。引き継ぎの項目の例は、このサイトで作ったもの。同じ日に、1.3 の「独立した仕事は、1 つの応答でまとめて任せる」と確認問題 10 を、試験ガイドの 1.3 と、上の「Subagents in the SDK」「How the agent loop works」「Prompting best practices」で確かめて足した。並列の起動は、手では試していない。同じ日に、1.1 の「`stop_reason` の値と、それぞれの対処」と確認問題 11 を、試験ガイドの 1.1 と、上の「Stop reasons and fallback」で確かめて足した。手では試していない。同じ日に、1.6 の節と確認問題 12 を、試験ガイドの 1.6 と、上の「Building effective agents」「Prompting best practices」で確かめて足した。コードレビューの流れとプロンプトは、このサイトで作った例で、手では動かしていない。2026 年 12 月 22 日。1.3 の「サブエージェントが受け取るもの、受け取らないもの」と確認問題 13 を、試験ガイドの 1.3 と、上の「Subagents in the SDK」で確かめて足した。手では試していない。同じ日に、1.7 の要点（セッションが保存するのは会話で、ファイルではない）、「セッション ID が無効になるとき」、紛らわしいもの、用語の表（セッション ID、セッションストア）、確認問題 14 を、試験ガイドの 1.7 と、上の「Work with sessions」「Manage sessions」「Settings reference」で確かめて足した。手では試していない。2026 年 12 月 22 日。1.1 の「Agent SDK では、ループの上限を設定で決める」、1.4・1.5 の試験での見分け方と紛らわしいもの（フックが動く時点）、用語の表（ターン、上限、`ResultMessage`）、確認問題 15 を、試験ガイドの 1.1・1.5 と、上の「How the agent loop works」「Intercept and control agent behavior with hooks」で確かめて足した。コードの例は、このサイトで作ったもので、手では試していない。2026 年 12 月 23 日。1.4・1.5 の「止めたあとの次の手と、検査の単位」（図 6・7）、試験での見分け方（5〜8）、紛らわしいもの（2.2 との違い、`tool_choice` の強制）、確認問題 17 を、試験ガイドの 1.4・1.5・2.2 と、上の「Intercept and control agent behavior with hooks」「Prompting best practices」で確かめて足した。1.7 の図の番号を 3 から 5 に直した。コードの例は、このサイトで作ったもので、手では試していない。同じ日に、1.7 の試験での見分け方（用件の中心の値が古くなったとき）、紛らわしいもの（ツールの結果だけを消す、再開してから呼び直す）、構造化した要約の例（状態に時点を付ける）、試験ガイドとの対応の 1.7 の行、確認問題 16 を、試験ガイドの 1.7 と、上の「Work with sessions」「Handle tool calls」で確かめて足した。要約の状態に時点を付ける点は、一般的な実務の話。手では試していない。2026 年 12 月 23 日。1.1 の「試験での見分け方」に、`Stop` フックが引っ掛けの選択肢になりやすいことと、分野 3 の「終わらない実行を止める」へのリンクを足した。同じ日、1.4 の「人に引き継ぐときに渡すもの」から、分野 5 の 5.2 の節へのリンクを足した。同じ日に、1.3 の「どこで落ちたかをたどる」、試験での見分け方の 1 項目、確認問題 18 を、試験ガイドの 1.3・5.6 と、上の「Subagents in the SDK」（fork でないサブエージェントには、ファイルパスなど必要なものを Agent ツールのプロンプトに書く）で確かめて足した。落ちた場所ごとの直し方の表は、このサイトで整理したもの。2026 年 12 月 23 日。1.1 の「ツールの定義と実装は、どこにあるか」（図 3・4、同じところと違うところ）を、上の Handle tool calls、How the agent loop works、Agent SDK overview、Give Claude custom tools で確かめて足した。これに合わせて、それまでの図 3〜5 を図 5〜7 に番号を振り直した。経費の明細の例は、このサイトで作ったもので、手では動かしていない。2026 年 12 月 24 日。1.3 の「並列に任せるときは、依頼の前提を全員に渡す」、見分け方の 1 項目、確認問題 19 を、試験ガイドの 1.3・1.4 と、上の Subagents in the SDK、Building effective agents で確かめて足した。担当に使った前提を返させる案は、一般的な作り方の話。中古マンションと家族旅行の例は、このサイトで作ったもの。同じ日に、1.6 の「オープンエンドな依頼だと気づく手がかり」「「最初に」と聞かれたら、1 段目の「構造の把握」を選ぶ」、見分け方と紛らわしいものの 1 項目ずつ、用語の表（オープンエンド、コードベース、レガシーコード、結合）、確認問題 20 を、試験ガイドの 1.6・2.5 と、上の Building effective agents で確かめて足した。「まず構造を調べる」という手順は、Building effective agents には書かれていない。テストのない古いコードへのテストの足し方は、一般的な作り方の話。同じ日に、1.1 の「止まったあとも、コードで必ず閉じる」、見分け方の 1 項目、確認問題 21 を、試験ガイドの 1.1・1.4・1.5 と、上の How the agent loop works（Handle the result）、Agent SDK の Hooks で確かめて足した。閉じたかどうかを実際の状態で判断すること、二重の引き継ぎを避けることは、一般的な作り方の話。コードの例は、このサイトで作ったもので、手では動かしていない。同じ日に、1.6 の「「最初に」と聞かれたら、1 段目の「構造の把握」を選ぶ」に、分野 2 の 2.5 との探す単位の違いと、そこへのリンクを足した。同じ日に、1.6 の「レビューで、見るファイルを前もって決められないとき」、見分け方の 1 項目、確認問題 22 を、試験ガイドの 1.6・2.5・3.6・4.6 と、Claude Code Docs の Run Claude Code programmatically（`-p`、`--allowedTools`）、CLI reference（`--max-turns`）、Tools reference（Grep と Glob の既定）で確かめて足した。結合テストで守る点は、一般的な作り方の話。配送料と通知の例は、このサイトで作ったもの。2026 年 12 月 24 日、1.3 の「手順ではなく、目的と基準を渡す」、図 5、紛らわしいものの 1 項目、確認問題 23 を、試験ガイドの 1.3 と How we built our multi-agent research system で確かめて足した。これに合わせて、それまでの図 5〜7 を図 6〜8 にした。包装材と文献検索の例は、このサイトで作ったもの。心得を担当の定義に、目的と基準を依頼文に置く分け方は、このサイトの整理。2026 年 12 月 25 日、1.2 の「毎回、全部の担当を通さない」、図 5、見分け方の 1 項目、紛らわしいものの 1 項目、確認問題 24 を、試験ガイドの 1.2・1.3 と、上の Tools reference、Subagents in the SDK、Prompt caching、Create custom subagents で確かめて足した。これに合わせて、それまでの図 5〜8 を図 6〜9 にした。旅行の計画と採用の例は、このサイトで作ったもの。自分で答えるか任せるかの見分け方は、一般的な作り方とこのサイトの分析。同じ日に、1.4・1.5 の「止める時点を、条件が決まる時点に合わせる」、図 9、用語の表の 1 行、見分け方の 1 項目、紛らわしいものの 1 項目、確認問題 25 を、試験ガイドの 1.4・1.5 と、上の Hooks reference、Automate workflows with hooks、Configure permissions で確かめて足した。これに合わせて、それまでの図 9 を図 10 にした。パッケージの公開と社内 wiki の例は、このサイトで作ったもの。CI ゲートは CI の一般的な用語。専用のツールにする直し方は、このサイトの分析。同じ日に、1.7 の「同時に 2 つのやり方を試すなら、ファイルも分ける」、図 11、見分け方 6、紛らわしいものの 1 項目、確認問題 26 を足し、1.7 の要点のチェックポイントの文を、1 つのセッションの編集を戻す用途に直した。試験ガイドの 1.7 と、上の Manage sessions、Run parallel sessions with worktrees、Sandboxing、Checkpointing で確かめた。git worktree とサンドボックスは試験ガイドにはない。API の設計とデータベースの例は、このサイトで作ったもの。2026 年 12 月 25 日、1.1 に「次に呼ぶツールは、結果を読んだ Claude が決める」と確認問題 27 を、試験ガイドの 1.1 で確かめて足した。「エージェントを動かす 4 つの形」（図 12〜16）と確認問題 28、用語 2 つを、上の Agent SDK overview、How Claude Code works、Data usage、Claude Code on the web、Managed Agents overview で確かめて足した。家電の修理の例は、このサイトで作ったもの。Managed Agents は、手では試していない。同じ日に、1.3 に「委任先は、名前と description だけで選ばれる」、図 7、まとめの 1 項目、確認問題 29 を、試験ガイドの 1.3・2.1 と、上の Subagents in the SDK、Agent SDK reference - TypeScript、Create custom subagents で確かめて足した。これに合わせて、それまでの図 7〜16 を図 8〜17 に番号を振り直した（この欄のそれより前の記録の図の番号は、振り直す前のもの）。家電メーカーのサポートと旅行会社の例は、このサイトで作ったもの。委任の動きは、手では試していない。同じ日に、1.4・1.5 に「委任の回数のように、数える決まりはフックで守る（権限の確認の順番）」、図 11、用語の表の 2 行、まとめの 1 項目、確認問題 30 を、試験ガイドの 1.5・1.3 と、上の Configure permissions（Agent SDK）、Hooks reference、Intercept and control agent behavior with hooks、How the agent loop works、Agent SDK reference - Python で確かめて足した。これに合わせて、それまでの図 11〜17 を図 12〜18 に番号を振り直した。調査アシスタントとニュースの要約の例、フックのコードは、このサイトで作ったもので、手では試していない。同じ日に、1.6 に「原因の分からない調査は、分かったことで計画を組み替える」、試験での見分け方の 1 項目、まとめの 1 項目、確認問題 31 を、試験ガイドの 1.6 で確かめて足した。ときどき起きるエラーと二重の請求の例、「いつ」の言葉の読み方は、このサイトで作ったもの |
