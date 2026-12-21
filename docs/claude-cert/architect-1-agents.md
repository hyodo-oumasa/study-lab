# Architect 分野 1：エージェントの設計と協調

[Claude Certified Architect – Foundations](./architect) の出題分野 1「エージェントの設計と協調（Agentic Architecture & Orchestration）」の解説です。比重は 27%（60 問のうち約 16 問）で、5 つの出題分野の中でいちばん大きい分野です。

このページは、課題 1.1 の一部（ツールの結果の返し方）、課題 1.2 の一部（足りないところを調べ直す流れ）、課題 1.4 と 1.5 の一部（手順を仕組みで守る、人への引き継ぎで渡すもの）、課題 1.7（セッションの状態、再開、分岐）を書いています。ほかの課題は、問題演習で出てきたものから順に足します。

## この出題分野の課題

| 課題 | 内容 | 関係するページ |
|---|---|---|
| 1.1 | エージェントループを設計して、実装する | このページ（一部） |
| 1.2 | 調整役とサブエージェントで、複数のエージェントを協調させる | このページ（一部） |
| 1.3 | サブエージェントの呼び出し、情報の渡し方、起動の設定をする | このページ（一部） |
| 1.4 | 手順の強制と、人への引き継ぎを組み込んだ、複数手順のワークフローを作る | このページ（一部） |
| 1.5 | Agent SDK のフックで、ツールの呼び出しの横取りと、データの整形を行う | このページ（一部） |
| 1.6 | 複雑なワークフローのために、作業の分け方の方針を決める | 準備中 |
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
| message / `role` | メッセージ / 役割 | 会話の 1 回分の発言。`role` が `user`（アプリケーションの側）か `assistant`（Claude）かで、だれの発言かを表す |
| content block | ブロック | 1 つのメッセージの中身（`content`）に並ぶ部品。`text`、`tool_use`、`tool_result` などがある |
| `stop_reason` | （止まった理由） | Claude の応答が止まった理由。`"tool_use"` はツールの実行を頼んで止まったこと、`"end_turn"` は答えが終わったことを表す |
| `tool_use` / `tool_result` | （ツールを使う依頼 / ツールの結果） | `tool_use` は Claude の「このツールを、この引数で呼んで」という依頼。`tool_result` は、アプリケーションが実行した結果 |
| `tool_use_id` | （依頼の番号） | `tool_result` に書く、対応する `tool_use` の `id`。どの依頼への結果かを結び付ける |
| parallel tool use | 並列のツール呼び出し | Claude が 1 つの応答で、複数の `tool_use` を返すこと |
| Agent tool（Task tool） | Agent ツール | 調整役が、サブエージェントを起動して仕事を任せるためのツール。以前は Task という名前だった |
| `AgentDefinition` | （サブエージェントの定義） | サブエージェントごとの `description`（いつ任せるか）、プロンプト、使えるツールなどをまとめた設定 |
| hook | フック | ツールの実行の前や後など、決まった時点で自動的に動く処理。Claude の判断とは関係なく動く |
| `PreToolUse` / `PostToolUse` | （実行前のフック / 実行後のフック） | `PreToolUse` はツールが動く前、`PostToolUse` は動いた後に動く |
| prerequisite gate | 前提条件のゲート | 先に済ませるべき手順が終わるまで、次のツールを通さない仕組み |
| escalation / handoff | エスカレーション / 引き継ぎ | エージェントが自分では対応できない件を、人の担当者に回すこと / 回すときに、それまでに分かったことを渡すこと |
| deterministic / probabilistic | 決定論的 / 確率的 | いつも必ず同じように守られるか、たいていは守られるが外れることもあるか |
| session | セッション | 1 つの会話の流れ。やり取りの履歴は、ツールの結果も含めて保存され、あとで続きから始められる |
| session ID | セッション ID | セッションを見分けるための番号。再開や分岐のときに指定する |
| continue | （直近の続き） | 今のフォルダで、いちばん新しいセッションを続けること。ID は要らない |
| resume | 再開 | ID や名前を指定して、そのセッションを続けること。履歴をすべて持ったまま始まる |
| fork（`fork_session`） | 分岐 | 元のセッションの履歴をコピーして、新しいセッションを作ること。元のセッションはそのまま残る |
| tool result | ツールの結果（観測結果） | ツールを実行して得た結果。実行した時点のデータの写しで、あとでデータが変わっても自動では変わらない |
| structured summary | 構造化した要約 | 新しいセッションに渡す、項目の決まったメモ。有効な判断、捨てた判断、確かめ直すものなどを分けて書く |
| corpus | コーパス | 調べる対象として集めた文書の全体 |
| index / re-index | インデックス / 再インデックス | どの文書に何が書いてあるかを、検索しやすい形にまとめた表。再インデックスは、その表を作り直すこと。作り直すと、同じ検索でも結果が変わることがある |

## 1.1 エージェントループ（ツールの結果の返し方）

この節は、課題 1.1 のうち、ツールの結果を会話の履歴に足す方法だけを扱います。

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

緑はアプリケーションが送る `user` のメッセージ、紫は Claude が返す `assistant` のメッセージです。アプリケーションと Claude の往復の全体は、分野 2 の[図 1](./architect-2-mcp#図で見る-ツールの往復と-tool-choice) を見てください。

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

## 1.2 足りないところを、調整役が調べ直させる

この節は、課題 1.2 のうち、「集まった結果に抜けがあるとき」の進め方だけを扱います。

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

### 紛らわしいもの

- **最初の依頼の範囲が狭すぎるのは、別の原因。** 調整役が仕事を狭く分けすぎると、どの担当もうまくいったのに、話題の一部がまるごと抜けることがあります。この場合は、仕事の分け方を直します。問題文の原因が「分け方」なのか「結果を見て戻していないこと」なのかで、選ぶ対策が変わります。
- **レポートに限界を書くことは、間違いではない。** 調べ直しても見つからなかったときに行うことです。世の中に情報がない場合もあるので、くり返しには終わりを決めておき、最後に、分からなかった点を書きます。
- **統合の担当に、役割の外のツールを渡してよい場合もある。** 簡単な事実の確認のように、何度も必要になる小さな用事なら、用途を絞ったツールを渡します。検索の仕事をまるごと任せるのとは違います。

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

- **`bypassPermissions` は、任せる相手を増やさない。** すべての確認をなくすモードです。Bash やファイルの書き込みまで、確認なしで通ります。必要なツールだけを許すほうが安全です（[1.4・1.5](#_1-4・1-5-手順を仕組みで守る) の「ツールを渡す相手も絞る」）。
- **`tool_choice` は、仕事をするエージェントを変えない。** 呼ぶツールを決めるだけです。抽出のツールを強制すると、調整役が自分で抽出する形を、かえって固めます。
- **サブエージェントは、調整役の会話を引き継がない。** 任せるときは、必要な情報をプロンプトに書いて渡します。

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

### 試験での見分け方

1. 問題文に「確実に」「必ず」「強制する」「保証する」「確定的に」があるか。あれば、プロンプトを直す選択肢は外す。
2. すでに指示しているのに守られていない、と書かれているか。書かれていれば、指示を強くする選択肢は、効かなかった方法の続きなので外す。
3. 残った選択肢は、**実行の前**に止めているか。実行の後に見つけるものは、止めたことにならない。

### 紛らわしいもの

- **`PostToolUse` が役に立たないわけではない。** 結果の形をそろえる（日付の書き方を統一するなど）、実行の記録を残す、といった用途に使います。順番を守らせる用途に合わないだけです。
- **プロンプトの指示が不要になるわけではない。** 好みや目安のように、たまに外れても困らないことは、プロンプトで伝えれば足ります。
- **ツールを使えなくすることと、順番を守らせることは違う。** 1 つのエージェントからツールを外すと、先の手順が済んだあとも使えません。複数のエージェントで、確認を受け持つ役にだけ残すのは、これとは別です。確認が済めば、その役が呼べます。
- **「確定的に」は、Claude の判断を通らない仕組みのこと。** ツールを渡すかどうかと、フックがこれに当たります。プロンプトの指示は、どれだけ詳しくても、Claude への依頼です。

## 1.4 人に引き継ぐときに渡すもの

この節は、課題 1.4 のうち、処理の途中で人の担当者に引き継ぐときに、**何を渡すか**を扱います。いつ人に回すかは、分野 5 の課題 5.2 の内容です（このサイトでは準備中）。

### 要点

- **受け取る人は、エージェントとの会話を見られないことがある。** 見られない相手には、判断に必要な要点を、引き継ぎの中に書いて渡します。サブエージェントに仕事を任せるときと同じ考え方です（[1.3 の紛らわしいもの](#_1-3-サブエージェントに仕事を任せる前提)）。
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

## 1.7 セッションの状態、再開、分岐

### 要点

- **セッションには、ツールの結果も含めた履歴が残る。** 続きから始めると、その履歴がそのまま Claude の文脈（コンテキスト。Claude が読む内容）に戻ります。
- **続きを始める方法は 3 つある。** 3 つとも、過去の履歴をまるごと持ち込みます。
  - **continue**：今のフォルダで、いちばん新しいセッションを続けます。会話を 1 つずつ進めるアプリに向きます。
  - **resume**：ID を指定して、そのセッションを続けます。利用者ごとにセッションがあるときや、いちばん新しいもの以外に戻るときに使います。
  - **fork**：履歴をコピーした、新しいセッションを作ります。新しい ID が付き、元のセッションの ID と履歴は変わりません。元を残したまま、別の方向を試すときに使います。
- **resume が向く場面**（Agent SDK のドキュメントの例）
  - 終わった作業の続き。エージェントが既に分析したものを、ファイルを読み直さずに使って、次の作業をさせる。
  - 上限で止まった実行の続き。ターン数（`error_max_turns`）や予算（`error_max_budget_usd`）の上限で止まった実行を、上限を上げて再開する。
  - プロセスを再起動したあと、会話を元に戻す。
- **fork が分けるのは会話の履歴だけで、ファイルは分けない。** fork した側がファイルを書き換えると、同じフォルダで動くほかのセッションからも、その変更が見えます。ファイルの変更を分けて元に戻したいときは、ファイルのチェックポイントの機能を使います。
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
<figcaption>図 3　昨日のセッションから続ける 3 つの方法。resume と fork は、古くなった観測結果も持ち込む。データが変わったあとは、緑の方法で、有効な判断だけを渡し、観測結果は取り直す。</figcaption>
</figure>

### 試験での見分け方

前のセッションの続きをどう始めるかを問う問題は、次の順に考えます。

1. 前のセッションのあとに、何が変わったかを書き出す。
2. その変化で古くなったのは、観測結果（ツールの結果）か、判断（結論やメモ）かを分ける。
3. 変わったのが一部か、土台全体かを見る。
   - 一部（たとえば、40 のファイルのうち 2 つ）なら、resume して、変わったところを伝える。
   - 土台全体（たとえば、検索の対象の再インデックス）なら、新しいセッションを始めて、構造化した要約を渡す。
4. 土台全体が変わったときは、2 つの手がそろっているかを確かめる。
   - 古い観測結果を、文脈に入れない手（新しいセッションと要約）
   - 新しい観測結果を、取り直す手（データを読みに行くツールやサブエージェントを、実行し直す）
5. 同じ土台から、2 つのやり方を比べたい場面なら、fork を選ぶ。

### 紛らわしいもの

- **「古い結果は無視して」と指示するのは、古い結果を消すことにならない。** resume すれば、古い結果は履歴として文脈に戻ります。指示は、その上に 1 文足すだけです。試験では、指示で抑える選択肢より、最初から文脈に入れない選択肢が選ばれます。
- **fork も、古い結果をコピーする。** fork は、元を残したまま別の方向を試すための機能で、土台の履歴がまだ正しいことが前提です。
- **実行し直すのは、データを読みに行く側だけ。** 調査の流れが、検索・分析 → 統合 → レポート生成のとき、データが変わって直接古くなるのは、検索と分析の出力です。統合とレポート生成は、新しい観測結果がそろったあとで動かします。統合の判断のうち、有効なものは要約で引き継ぎます。
- **continue と resume の違いは、どのセッションを選ぶか。** continue は、今のフォルダの、いちばん新しいセッションです。セッションが複数あるときや、いちばん新しいもの以外に戻るときは、ID を指定して resume します。

### 構造化した要約の例

新しいセッションの最初に渡す要約の、項目の例です。

- 目的：何を調べ、何を作るか
- 有効な判断：確認の担当者が、引き続き有効と認めたもの
- 取り下げた判断：使わないと決めたものと、その理由
- 確かめ直す情報源：更新された文書など
- まだ分かっていないこと

項目を分けて書くのは、何を引き継ぎ、何を捨てたかを、アプリケーションの側で選び、あとから確かめられるようにするためです。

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

## まとめ

- エージェントループは、`stop_reason` が `"tool_use"` なら続け、`"end_turn"` なら終える。
- ツールの結果は、`tool_use` を含む応答を履歴に残し、その直後の 1 つの `user` メッセージに、`tool_use_id` で対応付けた `tool_result` を先頭から並べて返す。文章を添えるなら後ろに置く。
- 調整役は、統合の結果に抜けがないかを評価する。抜けがあれば、そこに絞って調べ直させ、統合をやり直させる。十分になるまでくり返し、それでも分からない点はレポートに書く。
- 調整役が仕事を任せるには、手段（`allowedTools` に `Agent`。試験ガイドでは `Task`）と、任せる相手（`agents` か `.claude/agents/` の定義）の 2 つが要る。相手は `description` で選ばれる。
- 必ず守らせたい順番は、プロンプトではなく仕組みで守る。`PreToolUse` のフックで止めるか、専用のツールで先の手順の結果を必須にする。`PostToolUse` は実行の後なので、止められない。
- 複数のエージェントでは、危ない操作のツールを、確認を受け持つ役にだけ渡す（`tools`、`disallowedTools`）。渡されていないツールは、呼べない。フックと組み合わせると守りが 2 重になる。
- `PreToolUse` でも、拒否を返さなければ止まらない。終了コード 2 か、JSON の `permissionDecision: "deny"` で拒否し、理由を添えて Claude に伝える。終了コード 1 では、ふつう止まらない。
- 会話の記録を見られない人に、処理の途中で引き継ぐときは、顧客の詳細、原因、金額、勧める対応とその根拠を、決まった項目で渡す。最初のメッセージだけや、記録の置き場所だけでは足りない。
- セッションの続きを始める方法は、continue（直近）、resume（ID や名前を指定）、fork（履歴をコピーして分岐）の 3 つ。どれも過去の履歴をまるごと持ち込む。
- 以前の文脈がおおむね有効なら resume し、変わったファイルを伝える。
- 以前のツールの結果が古いなら、構造化した要約を渡して新しいセッションを始め、データを読みに行くツールを実行し直す。
- 同じ土台から 2 つのやり方を比べるなら fork。fork が分けるのは会話だけで、ファイルは分けない。
- 「古い結果は無視して」という指示では、古い結果は文脈から消えない。

## 試験ガイドとの対応

試験ガイドが、課題ごとに挙げている「知っておくこと」と「できること」の項目を、このサイトで要約し、確かめた公式ドキュメントと、このページで扱った節を並べました。

| 課題 | 試験ガイドの項目（要約） | 確かめた公式ドキュメント | このページの節 |
|---|---|---|---|
| 1.1 | エージェントループの 1 周（リクエストの送信、`stop_reason` の確認、ツールの実行、結果の返却）。`"tool_use"` なら続け、`"end_turn"` なら終える | Handle tool calls | 1.1 の要点 |
| 1.1 | Claude が次の手を推論できるように、ツールの結果を会話の履歴に足す | Handle tool calls、Parallel tool use | 1.1 の要点、図 1・2、確認問題 3 |
| 1.1 | 終わりの判断に、文章の言葉の読み取り、回数の上限（主な止め方として）、文章の有無を使わない | （公式ドキュメントでは見つけていない） | 1.1 の紛らわしいもの |
| 1.2 | 調整役は、仕事の分割、依頼、結果の集約を受け持ち、担当どうしのやり取りも調整役を通す | How we built our multi-agent research system（分割、依頼、集約。担当の成果物を別の場所に保存し、参照だけを返す方法も紹介している） | 1.2 の要点 |
| 1.2 | 仕事の分け方が狭すぎると、広い話題を網羅しきれない | （公式ドキュメントでは見つけていない） | 1.2 の紛らわしいもの |
| 1.2 | 統合の結果の抜けを評価し、絞った依頼で調べ直させ、十分になるまで統合をやり直す | How we built our multi-agent research system | 1.2 の要点、試験での見分け方、確認問題 5 |
| 1.3 | サブエージェントを起動する仕組みとしての Task ツール。調整役が呼び出すには、allowedTools に "Task" を入れる | Subagents in the SDK、Choose the right feature（`agents` と `allowedTools: ["Agent"]`）、Restrict which subagents can be spawned（2.1.63 で Task から Agent へ改名） | 1.3 の要点、試験での見分け方 |
| 1.3 | サブエージェントごとの説明、システムプロンプト、ツールの制限を含む AgentDefinition の設定 | Subagents in the SDK | 1.3 の例、確認問題 8 |
| 1.4 | プログラムによる強制（フック、前提条件のゲート）と、プロンプトによる案内の違い。必ず守る必要があるときは、プロンプトだけでは失敗が 0 にならない | Memory | 1.4・1.5 の要点 |
| 1.4 | 先の手順が終わるまで、あとのツールの呼び出しを止める | Hooks reference | 1.4・1.5 の「順番を守らせる 2 つの作り方」、確認問題 4 |
| 1.4 | 処理の途中で人に引き継ぐための、構造化された引き継ぎの手順（顧客の詳細、根本原因の分析、推奨されるアクション） | （公式ドキュメントでは見つけていない） | 1.4「人に引き継ぐときに渡すもの」の要点、確認問題 9 |
| 1.4 | 会話の記録を見られない人に引き継ぐときの、構造化した要約（顧客 ID、根本原因、返金額、推奨されるアクション） | （公式ドキュメントでは見つけていない） | 1.4「人に引き継ぐときに渡すもの」の例、試験での見分け方 |
| 1.5 | ツールの呼び出しを実行前に横取りして、決まりに反するものを止める | Hooks reference | 1.4・1.5 の要点、「フックで止めて、理由を Claude に返す」、確認問題 6 |
| 1.5 | 必ず守らせるにはフック、たいてい守られればよいならプロンプト | Memory、Hooks reference | 1.4・1.5 の紛らわしいもの |
| 1.5（2.3 にも関係） | 決まりに反する呼び出しを、実行前に止める。エージェントごとに、役割に必要なツールだけを渡す | Agent SDK の Subagents（`tools`、`disallowedTools`）、Configure permissions（フックは権限の評価より先に動く）、Automate workflows with hooks（`bypassPermissions` でも拒否は効く） | 1.4・1.5 の「複数のエージェントでは、ツールを渡す相手も絞る」、確認問題 7 |
| 1.7 | 名前付きのセッションを、`--resume <名前>` で再開する | Manage sessions、CLI reference | 1.7 の要点 |
| 1.7 | 共有の分析を土台に、`fork_session` で独立した分岐を作り、別々のやり方を試す | Work with sessions | 1.7 の要点、確認問題 2 |
| 1.7 | コードが変わったあとに再開するときは、前に分析したファイルの変更を伝え、対象を絞って分析し直させる | （公式ドキュメントでは見つけていない） | 1.7 の要点、確認問題 1 |
| 1.7 | 文脈がおおむね有効なら再開、ツールの結果が古いなら要約を渡して新しく始める。古い結果のまま再開するより、要約で新しく始める方が信頼性が高い | （公式ドキュメントでは見つけていない） | 1.7 の要点、試験での見分け方 |

「公式ドキュメントでは見つけていない」の項目は、試験ガイドに書かれている内容を、そのまま説明しています。

## 確認の記録

- Claude Certified Architect – Foundations 試験ガイド（日本語版、Version 1.1、2026 年 11 月。Anthropic Partner Academy で公開）
- [Handle tool calls（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls)
- [Parallel tool use（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use)
- [Hooks reference（Claude Code Docs）](https://code.claude.com/docs/en/hooks)
- [How Claude remembers your project（Claude Code Docs）](https://code.claude.com/docs/en/memory)
- [Work with sessions（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/sessions)
- [Manage sessions（Claude Code Docs）](https://code.claude.com/docs/en/sessions)
- [CLI reference（Claude Code Docs）](https://code.claude.com/docs/en/cli-reference)
- [Subagents in the SDK（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/subagents)
- [Use Claude Code features in the SDK（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/claude-code-features)
- [Create custom subagents（Claude Code Docs）](https://code.claude.com/docs/en/sub-agents)
- [Configure permissions（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/permissions)
- [Automate workflows with hooks（Claude Code Docs）](https://code.claude.com/docs/en/hooks-guide#hooks-and-permission-modes)
- [How we built our multi-agent research system（Anthropic）](https://www.anthropic.com/engineering/multi-agent-research-system)
- [Customer support agent（Claude API Docs）](https://platform.claude.com/docs/en/about-claude/use-case-guides/customer-support-chat)

| 項目 | 内容 |
|---|---|
| 最終確認日 | 2026 年 12 月 17 日 |
| 検証の状況 | 試験ガイドと公式ドキュメントの内容をもとに書いている。セッションの再開と分岐は、手では試していない |
| 追記 | 2026 年 12 月 19 日。1.1 の節（ツールの結果の返し方、図 1・2、確認問題 3）を、試験ガイドの 1.1 と、上の「Handle tool calls」「Parallel tool use」で確かめて足した。並列のツール呼び出しは、手では試していない。2026 年 12 月 20 日。1.4・1.5 の節と確認問題 4 を、試験ガイドの 1.4 と 1.5、上の「Hooks reference」「How Claude remembers your project」で確かめて足した。フックは、手では試していない。同じ日に、1.2 の節と確認問題 5 を、試験ガイドの 1.2 と 2.3、上の「How we built our multi-agent research system」で確かめて足した。複数のエージェントのしくみは、手では試していない。また、1.4・1.5 の「フックで止めて、理由を Claude に返す」と確認問題 6 を、試験ガイドの 1.5 と、上の「Hooks reference」で確かめて足した。終了コードや `permissionDecision` は、試験ガイドには書かれていない。手では試していない。2026 年 12 月 21 日。1.4・1.5 の「複数のエージェントでは、ツールを渡す相手も絞る」と確認問題 7 を、試験ガイドの 1.5 と 2.3、上の「Subagents in the SDK」「Configure permissions」「Automate workflows with hooks」で確かめて足した。手では試していない。同じ日に、1.3 の節と確認問題 8 を、試験ガイドの 1.3 と、上の「Subagents in the SDK」「Use Claude Code features in the SDK」「Create custom subagents」で確かめて足した。例のコードは、手では動かしていない。同じ日に、1.4 の「人に引き継ぐときに渡すもの」と確認問題 9 を、試験ガイドの 1.4 で確かめて足した。上の「Customer support agent」も見たが、人への引き継ぎは、うまく回せているかを測る観点として書かれているだけで、渡す中身は見つけていない。引き継ぎの項目の例は、このサイトで作ったもの |
