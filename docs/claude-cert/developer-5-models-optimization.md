---
pageClass: sectioned-doc
sectionNumbers: true
outline: [2, 4]
---

# Developer 分野 5：モデルの選択と最適化

[Claude Certified Developer – Foundations](./developer) の出題分野 5「モデルの選択と最適化」の解説です。比重は 12%（採点される 60 問のうち約 7 問）です。

料金とモデルの一覧は変わります。このページの数字は、2026 年 12 月 26 日に公式ドキュメントで確かめたものです。試験のためには、値段そのものより、**倍率と、費用が決まるしくみ**を覚えます。

## この出題分野の目標

| 番号 | 出題目標 | 問われること |
|---|---|---|
| 5.1 | 生成の仕組みとモデルのオプション | 見えている動作は、どのしくみや設定から来ているか |
| 5.2 | モデルティアの選択とリリース計画 | どの段のモデルを、何を根拠に選ぶか。更新にどう備えるか |
| 5.3 | コストの診断と最適化 | 使用量のどこが費用の中心か。どの対策が、どれだけ効くか |

番号は、このサイトで付けたものです。

## 英語と日本語の用語

| 英語 | このサイトでの日本語 | 意味 |
|---|---|---|
| token | トークン | Claude が文章を扱う単位。単語、または単語の一部。料金と上限は、この数で決まる |
| tokenizer | トークナイザー | 文章をトークンに分けるしくみ。モデルの世代で違う |
| context window | コンテキストウィンドウ | Claude が 1 回に扱える、入力と出力の合計の上限 |
| sampling | サンプリング | 次のトークンを、確率に従って選ぶこと |
| non-determinism | 非決定性、揺らぎ | 同じ入力でも、出力が毎回同じとは限らないこと |
| adaptive thinking | 適応思考 | 答える前に考えるかどうか、どれだけ考えるかを、Claude がリクエストごとに決めるしくみ |
| effort | エフォート | Claude がどれだけトークンを使って取り組むかを決める設定。`low`、`medium`、`high`、`xhigh`、`max` |
| model tier | モデルティア、モデルの段 | 能力と価格で分けた、モデルの段階（Haiku、Sonnet、Opus、Fable） |
| latency | レイテンシ、待ち時間 | 頼んでから返ってくるまでの時間 |
| TTFT（time to first token） | 最初のトークンまでの時間 | 頼んでから、最初の文字が届くまでの時間 |
| prompt caching | プロンプトキャッシュ | 前と同じ先頭部分の処理を使い回し、料金と待ち時間を下げるしくみ |
| prefix | プレフィックス、先頭部分 | リクエストの先頭から、ある場所までの並び |
| cache breakpoint | ブレークポイント | 「ここまでをキャッシュする」と示す印（`cache_control`） |
| TTL（time to live） | 寿命 | キャッシュが残る時間。5 分か 1 時間 |
| task budget | タスク予算、タスクバジェット | 作業全体で使えるトークンの目安を、Claude に伝える設定 |
| canary release | カナリアリリース | 変更を、先に一部だけへ期間を決めて出し、問題がないかを評価する方法 |
| deprecation / retirement | 非推奨 / 廃止 | 非推奨はまだ動くが勧められない状態、廃止は使えない状態 |

## 5.1 生成の仕組みとモデルのオプション

### 要点

- **Claude は、トークンを 1 つずつ選んで書く。** だから、長い出力ほど時間がかかり、出力の料金は入力より高くなります（今のモデルでは 5 倍）。
- **同じ入力でも、出力は毎回同じとは限らない。** `temperature`（ばらつきを決める設定）を 0 にしても、完全には同じになりません。今の API では、この設定そのものが使えません（下で説明）。
- **コンテキストウィンドウは、入力と出力と思考の合計。** 大きければ良いわけではなく、長くなるほど、中の情報を正確に思い出しにくくなります。
- **考える深さは、エフォートで決める。** 思考は出力として課金され、`max_tokens` にも数えられます。

### トークンの数え方で気をつけること

- Claude 4.7 以降のモデルは、新しいトークナイザーを使います。**同じ文章でも、前の世代より約 30% 多く数えられます。** モデルを移るときは、前の数字を使い回さず、移る先のモデルで数え直します。
- 送る前の数は、トークンを数える API（`count_tokens`）で分かります。推定なので、実際と少し違うことがあります。
- 応答の `usage` が、実際に使った数です。

### 上限に当たったときの動き

| 起きたこと | 返ってくるもの |
|---|---|
| 入力だけで、コンテキストウィンドウを超えている | 400 エラー（`prompt is too long`） |
| 書いている途中で、コンテキストウィンドウが一杯になった | 200 と、停止理由 `model_context_window_exceeded`（Claude 4.5 以降） |
| 書いている途中で、`max_tokens` に達した | 200 と、停止理由 `max_tokens` |

### 場所、出力の上限、料金を分けて考える {#window-output-price}

トークンの数には、3 つの別々の見方があります。1 つが小さくても、ほかの 2 つも小さいとは限りません。

- **場所**：コンテキストウィンドウに入るか
- **出力の上限**：1 回の答えを、どこまで書けるか（`max_tokens`）
- **料金**：いくらかかるか

#### それぞれに、何を数えるか {#what-counts}

- **場所**：リクエストの全部と、そのターンの出力です。
  - リクエスト：システムプロンプト、`messages`（ツールの結果、画像、書類も含む）、ツールの定義
  - 出力：思考と、文章
  - 入力の数は、`input_tokens`、`cache_read_input_tokens`、`cache_creation_input_tokens` の **3 つの合計**です。
- **出力の上限**：そのリクエストの、思考と文章の合計です。入力は数えません。
- **料金**：種類ごとに単価が違います。キャッシュから読んだ入力は安く、思考は出力の単価です。倍率は、[`usage` の読み方](#usage-の読み方)にあります。

**キャッシュが変えるのは、料金です。場所は変わりません。** レート制限での扱いは、[5.3 の「紛らわしいもの」](#cache-lookalikes)にあります。

<figure class="fig" id="fig-window-fill" style="scroll-margin-top:140px">
<svg viewBox="0 0 360 226" style="min-width:0;max-width:460px" role="img" aria-labelledby="fig-window-fill-title">
<title id="fig-window-fill-title">コンテキストウィンドウの中身。会話が短いときは、キャッシュの読み取り、キャッシュへの書き込み、残りの入力、思考、文章のあとに、空きがある。会話が長くなると、キャッシュの読み取りが増え、空きがほとんどなくなる</title>
<text class="fig-th" x="8" y="16" dominant-baseline="central">会話が短いとき</text>
<g class="fig-teal"><rect x="8" y="32" width="64" height="44"/><text class="fig-ts" x="40" y="54" text-anchor="middle" dominant-baseline="central">読み取り</text></g>
<g class="fig-amber"><rect x="72" y="32" width="56" height="44"/><text class="fig-ts" x="100" y="54" text-anchor="middle" dominant-baseline="central">書き込み</text></g>
<g class="fig-gray"><rect x="128" y="32" width="48" height="44"/><text class="fig-ts" x="152" y="54" text-anchor="middle" dominant-baseline="central">残り</text></g>
<g class="fig-purple"><rect x="176" y="32" width="44" height="44"/><text class="fig-ts" x="198" y="54" text-anchor="middle" dominant-baseline="central">思考</text></g>
<g class="fig-purple"><rect x="220" y="32" width="44" height="44"/><text class="fig-ts" x="242" y="54" text-anchor="middle" dominant-baseline="central">文章</text></g>
<rect class="fig-box" x="264" y="32" width="88" height="44" stroke-dasharray="4 3"/><text class="fig-ts" x="308" y="54" text-anchor="middle" dominant-baseline="central">空き</text>
<line class="fig-arr" x1="10" y1="84" x2="174" y2="84"/><text class="fig-ts" x="92" y="98" text-anchor="middle" dominant-baseline="central">入力（3 つとも数える）</text>
<line class="fig-arr" x1="178" y1="84" x2="262" y2="84"/><text class="fig-ts" x="220" y="98" text-anchor="middle" dominant-baseline="central">出力</text>
<text class="fig-th" x="8" y="132" dominant-baseline="central">会話が長くなったとき</text>
<g class="fig-teal"><rect x="8" y="148" width="148" height="44"/><text class="fig-ts" x="82" y="170" text-anchor="middle" dominant-baseline="central">キャッシュの読み取り</text></g>
<g class="fig-amber"><rect x="156" y="148" width="56" height="44"/><text class="fig-ts" x="184" y="170" text-anchor="middle" dominant-baseline="central">書き込み</text></g>
<g class="fig-gray"><rect x="212" y="148" width="48" height="44"/><text class="fig-ts" x="236" y="170" text-anchor="middle" dominant-baseline="central">残り</text></g>
<g class="fig-purple"><rect x="260" y="148" width="44" height="44"/><text class="fig-ts" x="282" y="170" text-anchor="middle" dominant-baseline="central">思考</text></g>
<g class="fig-purple"><rect x="304" y="148" width="44" height="44"/><text class="fig-ts" x="326" y="170" text-anchor="middle" dominant-baseline="central">文章</text></g>
<rect class="fig-box" x="348" y="148" width="4" height="44" stroke-dasharray="4 3"/>
<line class="fig-arr" x1="10" y1="200" x2="258" y2="200"/><text class="fig-ts" x="134" y="214" text-anchor="middle" dominant-baseline="central">入力</text>
<line class="fig-arr" x1="262" y1="200" x2="346" y2="200"/><text class="fig-ts" x="304" y="214" text-anchor="middle" dominant-baseline="central">出力</text>
</svg>
<figcaption>図 1　横幅の全体が、コンテキストウィンドウ。会話が長くなると、安く読める分（緑）が増え、空きが減る。幅は説明用で、実際の割合ではない。</figcaption>
</figure>

#### 数字で見る {#window-example}

コンテキストウィンドウが 200,000 トークンのモデルで、`max_tokens` を 32,000 にしたとします。入力の数は、次のとおりでした。

- `input_tokens`：500
- `cache_creation_input_tokens`：2,000
- `cache_read_input_tokens`：180,000

`input_tokens` は 500 だけですが、場所は 500 + 2,000 + 180,000 = **182,500 トークン**を使っています。出力に使える残りは 17,500 です。`max_tokens` に 32,000 と書いても、その手前で窓が一杯になります。

このとき `max_tokens` を上げても、書ける量は増えません。履歴を短くするか、要らないツールの結果を外します。どの上限に当たったかは、停止理由で分かります（[上限に当たったときの動き](#上限に当たったときの動き)）。

#### 前のターンの思考が残るかは、モデルで違う {#kept-thinking}

思考ブロックは、応答をそのまま履歴に入れて送り返します。前のターンの分をどう扱うかは、モデルごとのデフォルトで決まります。

- **残るモデル**：Opus 4.5 以降、Sonnet 4.6 以降、Haiku 5.5、Fable 5 以降、Mythos
  - 後のリクエストの入力になります。場所を取り、入力の料金もかかります。
  - 思考の文章が表示されていなくても、元の思考の長さで数えます。
- **残らないモデル**：それより前の Opus と Sonnet、Haiku 4.5 まで
  - 送り返しても、API が取り除きます。自分で消す必要はありません。取り除かれた分は、場所を取らず、料金もかかりません。
  - ただし、ツールの結果を返している途中のターンの思考は残ります。

思考 1 回分の数え方を並べると、次のようになります。

- **思考したリクエスト**：`max_tokens` に数える。場所を取る。出力の料金
- **後のターン、残るモデル**：`max_tokens` には数えない。場所を取る。入力の料金
- **後のターン、残らないモデル**：どれにも数えない

デフォルトは、思考ブロックの消去（thinking block clearing）の設定で変えられます（[分野 6 の「古い思考とツールの結果を、API に消させる」](./developer-6-prompt-context#context-editing)）。残しておくと、会話の間でキャッシュが当たりやすくなりますが、場所は多く使います。

### 揺らぎとの付き合い方

- API のバージョン `2026-10-21` 以降は、`temperature`、`top_p`、`top_k` を送ると 400 エラーです。**「temperature を 0 にして出力をそろえる」という方法は、使えません。**
- 形をそろえたいなら構造化出力、判断をそろえたいなら基準と例をプロンプトに書きます。
- 評価では、1 回の結果で決めず、同じ問題を何回か試して割合を見ます。

### 思考とエフォート

**適応思考**は、リクエストごとに、考えるかどうかと深さを Claude が決めるしくみです。簡単な質問では、考えないこともあります。**エフォート**は、その程度を調整する、いちばんの手段です。

| エフォート | 向いている仕事 |
|---|---|
| `low` | 簡単で、速さと安さが大事な仕事。サブエージェントなど |
| `medium` | 速さ、費用、質の釣り合いを取りたい仕事 |
| `high` | 複雑な推論、難しいコード |
| `xhigh` | 30 分を超えるような、長いエージェントの作業 |
| `max` | 費用を気にせず、最も深く考えさせたい、まれな仕事 |

- エフォートは、思考だけでなく、**文章の長さやツールの呼び出しの数にも効きます**。
- 既定の値は、モデルで違います。Opus 5.6、Sonnet 5.6、Haiku 5.5 は `medium`、Fable 5.2 は `high` です。同じ名前の段でも、モデルが変わると考える量が変わるので、移るたびに試し直します。
- 思考を切れないモデルがあります（Fable 5.2、Opus 5.6、Sonnet 5.6）。`thinking: {"type": "disabled"}` は 400 エラーになります。費用を下げたいなら、エフォートを下げます。
- 思考の文章は、既定では表示されません。隠しても、料金は同じです。

#### モデルを替えただけで、考える量が変わることがある {#effort-default-change}

エフォートは、リクエストの `output_config.effort` で指定します。書かなければ、モデルごとの既定値になります。そのため、モデルの ID だけを替えたつもりでも、コードに書いていない設定が一緒に変わることがあります。

たとえば、Claude Opus 5 までの Opus の既定は `high`、Claude Opus 5.5 の既定は `medium` です。`effort` を省いたリクエストは、**1 段低く動きます**。

##### 症状から、原因を選ぶ {#effort-symptoms}

| モデルを替えたあとの症状 | 先に確かめること |
|---|---|
| `stop_reason` が `max_tokens` で、答えが途中で切れる | `max_tokens` が足りているか |
| `stop_reason` は `end_turn` なのに、複雑な問題の正解率が下がり、思考の量も減った | `effort` を省いていないか。既定値が変わっていないか |

`end_turn` は、Claude が答えを自分で書き終えたという意味です。上限で切られてはいないので、`max_tokens` を上げても直りません。

##### 直し方：`effort` を書く {#set-effort-explicitly}

替える前（Opus 5。`effort` を省いているので、既定の `high`）：

```python
response = client.messages.create(
    model="claude-opus-5",
    max_tokens=16000,
    messages=messages,
)
```

ID だけを替えた後（Opus 5.5。既定の `medium` に変わる）：

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    messages=messages,
)
```

`effort` を書いた後：

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    output_config={"effort": "high"},  # 既定値に任せない
    messages=messages,
)
```

**元の段に戻して、終わりにはしません。** 同じ `high` でも、モデルが変わると考える量は同じではありません。自分の評価で `medium`、`high`、`xhigh` などを比べ、質と費用の釣り合う段を選びます。

##### 直す順番 {#effort-fix-order}

1. `stop_reason` を見て、途中で切れたのか、書き終えたのかを分ける。
2. 設定で直せる原因（`max_tokens`、`effort`）を直し、評価をやり直す。
3. それでも質が足りなければ、上のティアのモデルを検討する。

先に上のティアへ替えると、単価が上がるうえ、設定が原因だったのかどうかも分からないままになります。この順番は、公式の説明をもとに整理したものです。

### 量を抑える 3 つの設定の違い

| 設定 | はたらき | Claude は知っているか | 上限として確実か |
|---|---|---|---|
| `max_tokens` | 1 回のリクエストの、思考と文章の合計を止める | 知らない。途中で切れる | 確実 |
| エフォート | どれだけ丁寧に取り組むかの指示 | 従う | 確実ではない |
| タスク予算（`task_budget`、ベータ） | ツールの往復を含む作業全体の残りを、Claude に見せる | 知っていて、まとめに入れる | 確実ではない。目安 |

### タスクバジェットで、尽きる前にまとめさせる {#task-budget}

タスクバジェット（task budget）は、**1 つの作業全体で使えるトークンの目安を、Claude に伝える設定**です。Claude は残りを見ながら進み、少なくなると、分かったことをまとめて終えようとします。Messages API の機能で、ベータです。公式の日本語ページは「タスク予算」とも呼びます。

**試験ガイドとの対応**：分野 5 の「コストの診断と最適化」は、費用の要因に合う対策を選ぶことを求めています。その例に、プロンプトキャッシュ、バッチ処理と並んで「**トークン予算**」があります。

「トークン予算」と「タスクバジェット」は、同じ言葉ではありません。タスクバジェットは機能の名前で、日本語版の試験ガイドには出てきません。ガイドは「トークン予算」が何を指すかも説明していないので、このページでは、トークンの量に予算を決める対策と読み、それに使える機能の 1 つとしてタスクバジェットを扱います。

#### 回数で打ち切る場合との違い {#budget-or-round-limit}

違いは、**Claude が残りを知っているかどうか**です。

<figure class="fig" id="fig-task-budget" style="scroll-margin-top:140px">
<svg viewBox="0 0 360 264" style="min-width:0;max-width:460px" role="img" aria-labelledby="fig-task-budget-title">
<title id="fig-task-budget-title">止まり方の違い。回数で打ち切る場合、Claude は残りを知らないまま確認を続け、30 回目で打ち切られて、まとめが残らない。タスクバジェットの場合、Claude は残りの量を見ながら調べ、残りが少なくなると、分かったことをまとめて終える</title>
<text class="fig-th" x="8" y="14" text-anchor="start" dominant-baseline="central">回数で打ち切る（30 回まで）</text>
<text class="fig-ts" x="8" y="34" text-anchor="start" dominant-baseline="central">数えるのはアプリ。Claude は残りを知らない</text>
<g class="fig-gray"><rect x="8" y="48" width="80" height="50" rx="6"/><text class="fig-ts" x="48" y="65" text-anchor="middle" dominant-baseline="central">調べる</text><text class="fig-ts" x="48" y="83" text-anchor="middle" dominant-baseline="central">10 回目</text></g>
<g class="fig-gray"><rect x="96" y="48" width="80" height="50" rx="6"/><text class="fig-ts" x="136" y="65" text-anchor="middle" dominant-baseline="central">原因を発見</text><text class="fig-ts" x="136" y="83" text-anchor="middle" dominant-baseline="central">20 回目</text></g>
<g class="fig-gray"><rect x="184" y="48" width="80" height="50" rx="6"/><text class="fig-ts" x="224" y="65" text-anchor="middle" dominant-baseline="central">確認を続ける</text><text class="fig-ts" x="224" y="83" text-anchor="middle" dominant-baseline="central">29 回目</text></g>
<g class="fig-amber"><rect x="272" y="48" width="80" height="50" rx="6"/><text class="fig-ts" x="312" y="65" text-anchor="middle" dominant-baseline="central">打ち切り</text><text class="fig-ts" x="312" y="83" text-anchor="middle" dominant-baseline="central">30 回目</text></g>
<text class="fig-ts" x="8" y="114" text-anchor="start" dominant-baseline="central">残るのは、確認の途中の応答。まとめはない</text>
<text class="fig-th" x="8" y="152" text-anchor="start" dominant-baseline="central">タスクバジェット（20 万トークン）</text>
<text class="fig-ts" x="8" y="172" text-anchor="start" dominant-baseline="central">残りの量が、Claude に見える</text>
<g class="fig-gray"><rect x="8" y="186" width="80" height="50" rx="6"/><text class="fig-ts" x="48" y="203" text-anchor="middle" dominant-baseline="central">調べる</text><text class="fig-ts" x="48" y="221" text-anchor="middle" dominant-baseline="central">残り 14 万</text></g>
<g class="fig-gray"><rect x="96" y="186" width="80" height="50" rx="6"/><text class="fig-ts" x="136" y="203" text-anchor="middle" dominant-baseline="central">原因を発見</text><text class="fig-ts" x="136" y="221" text-anchor="middle" dominant-baseline="central">残り 7 万</text></g>
<g class="fig-gray"><rect x="184" y="186" width="80" height="50" rx="6"/><text class="fig-ts" x="224" y="203" text-anchor="middle" dominant-baseline="central">少し確認する</text><text class="fig-ts" x="224" y="221" text-anchor="middle" dominant-baseline="central">残り 3 万</text></g>
<g class="fig-teal"><rect x="272" y="186" width="80" height="50" rx="6"/><text class="fig-ts" x="312" y="203" text-anchor="middle" dominant-baseline="central">まとめる</text><text class="fig-ts" x="312" y="221" text-anchor="middle" dominant-baseline="central">残り 1 万</text></g>
<text class="fig-ts" x="8" y="252" text-anchor="start" dominant-baseline="central">そこまでに分かったことが、報告として届く</text>
</svg>
<figcaption>図 2　止まり方の違い。数字は説明用。タスクバジェットは目安なので、いつもこのとおりに終わるとは限らない。</figcaption>
</figure>

#### 何を数えるか {#what-task-budget-counts}

数えるのは、1 つの**エージェントループ**の全体です。エージェントループは、利用者の依頼を受けてから、ツールの呼び出しをくり返し、答え終わるまでです。いくつものリクエストにまたがることがあります。

- **数えるもの**：思考、ツールの呼び出し、ツールの結果、文章
- **二重に数えないもの**：送り直した履歴。数えるのは、新しく増えた分だけです。
- **残りが見えるのは、Claude だけです。** 応答の `usage` には出ません。

たとえば、Claude が思考とツールの呼び出しに 6,000 トークン、次にツールの結果が 3,000 トークン、最後の報告が 4,000 トークンなら、使ったのは 13,000 です。2 回目のリクエストで履歴を全部送り直しても、最初の 6,000 は、もう一度は数えません。

#### 書き方 {#set-task-budget}

野鳥の観察記録の食い違いを、ツールで調べるエージェントの例です。

```python
MAX_REQUESTS = 40  # アプリの側の、確実な上限


def investigate(client, tools, run_tool, question):
    messages = [{"role": "user", "content": question}]
    for _ in range(MAX_REQUESTS):
        response = client.beta.messages.create(
            model="claude-opus-5-6",
            max_tokens=16000,
            output_config={
                "effort": "high",
                "task_budget": {"type": "tokens", "total": 200000},
            },
            tools=tools,
            messages=messages,
            betas=["task-budgets-2026-03-13"],
        )
        if response.stop_reason != "tool_use":
            return response

        messages.append({"role": "assistant", "content": response.content})
        messages.append({
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": run_tool(block.name, block.input),
                }
                for block in response.content
                if block.type == "tool_use"
            ],
        })
    raise RuntimeError("リクエストの回数が上限に達しました")
```

- **`type`**：いつも `"tokens"` です。
- **`total`**：ループ全体で使えるトークン数です。最小は 20,000 で、それより小さいと 400 エラーになります。
- **`betas`**：ベータの機能なので、ベータヘッダー `task-budgets-2026-03-13` を付けます。

**毎回同じ値を送ります。** 残りは、サーバーの側で数えられます。

#### 確実に止める仕組みではない {#budget-is-advisory}

タスクバジェットは目安です。使い切っても、API は止めません。作業の切りが悪ければ、超えることもあります。

- **`max_tokens`**：1 回のリクエストの出力を、確実に止めます。ループ全体の上限ではありません。
- **アプリの側の上限**：リクエストの回数や、使ったトークンの合計を自分で数えて止めます。上のコードでは `MAX_REQUESTS` です。

タスクバジェットでまとめさせ、それでも止まらないときのためにアプリの上限を置きます。アプリの上限を重ねるのは、このサイトで足した設計上の補足です。

#### 値の決め方 {#choose-task-budget}

1. **まず、予算を付けずに測ります。** 代表的な作業をいくつも動かし、作業ごとに、全リクエストの `usage.output_tokens` と、ツールの結果のトークン数を足します。
2. **99 パーセンタイルの値から始めます。** 99% の作業が、その値以下で終わる量です。
3. 動きを見て、上げ下げします。

小さすぎると、Claude が作業を断ったり、範囲を大きく狭めたり、途中で終えたりすることがあります。予算を付けたあとにそうなったら、まず予算を上げます。

**`remaining`（残り）を、毎回減らして送りません。** 履歴を送り直しながら `remaining` も減らすと、Claude には実際より少なく見え、早く終わります。値が変わるので、キャッシュも一致しなくなります。`remaining` を使うのは、自分のコードで履歴を要約して置き換えたときです。

#### 演習：バジェットなしと、ありを比べる {#run-task-budget}

架空のカフェの感想文 40 件を、Claude がツールで 1 件ずつ読み、多い不満を報告します。依頼文と感想文は同じにして、次の 2 つを `claude-haiku-5-5` で 1 回ずつ動かしました。

- **バジェットなし**：プログラムが、12 件読んだところで打ち切ります。Claude には、上限を知らせません。
- **バジェットあり**：Claude に、目安の 40,000 トークンを伝えます。

##### 2 つに共通の動き {#budget-run-loop}

1. プログラムが、依頼とこれまでのやり取りを Claude に送る。
2. Claude が「次の感想文を読みたい」と頼む。
3. プログラムが感想文を 1 件返し、1 に戻る。

終わり方は 2 通りです。Claude が頼むのをやめて報告を書くか、上限に達してプログラムが打ち切るかです。

##### コードの違い {#budget-run-code}

違うのは、読む回数の上限と、目安を伝える行の 2 か所です。

バジェットなし：

```python
MAX_READS = 12  # 読む回数の上限。Claude は、この数を知らない
```

バジェットあり：

```python
MAX_READS = 25  # Claude が読むのをやめないときの備え

# リクエストに足す引数
output_config={"task_budget": {"type": "tokens", "total": 40000}},  # 目安を伝える
```

`MAX_READS` は、プログラムの中だけの数です。Claude には送りません。`task_budget` は、Claude に伝わります。

##### 実行した結果 {#budget-run-output}

<figure class="fig" id="fig-run-task-budget" style="scroll-margin-top:140px">
<svg viewBox="0 0 360 398" style="min-width:0;max-width:460px" role="img" aria-labelledby="fig-run-task-budget-title">
<title id="fig-run-task-budget-title">バジェットなしと、バジェットありの比較。なしの場合、プログラムが 12 件で打ち切るが、Claude には知らせない。Claude は残りを知らないまま読み続け、13 件目を頼んだところでプログラムが打ち切る。stop_reason は tool_use で、報告は届かない。ありの場合、プログラムが 40,000 トークンの目安を伝える。Claude は残りの量を見ながら読み、14 件読んだところで自分で報告を書いて終える。stop_reason は end_turn で、14 件にもとづく報告が届く</title>
<g class="fig-teal"><rect x="8" y="8" width="164" height="76" rx="8"/><text class="fig-th" x="90" y="28" text-anchor="middle" dominant-baseline="central">バジェットなし</text><text class="fig-ts" x="90" y="46" text-anchor="middle" dominant-baseline="central">上限は 12 件</text><text class="fig-ts" x="90" y="64" text-anchor="middle" dominant-baseline="central">Claude に知らせない</text></g>
<line class="fig-arr" x1="90" y1="86" x2="90" y2="126"/><path class="fig-head" d="M85 121 L90 130 L95 121"/>
<text class="fig-ts" x="100" y="106" text-anchor="start" dominant-baseline="central">依頼</text>
<g class="fig-purple"><rect x="8" y="134" width="164" height="58" rx="8"/><text class="fig-th" x="90" y="154" text-anchor="middle" dominant-baseline="central">Claude が読む</text><text class="fig-ts" x="90" y="172" text-anchor="middle" dominant-baseline="central">残りを知らない</text></g>
<line class="fig-arr" x1="90" y1="194" x2="90" y2="234"/><path class="fig-head" d="M85 229 L90 238 L95 229"/>
<text class="fig-ts" x="100" y="214" text-anchor="start" dominant-baseline="central">13 件目を頼む</text>
<g class="fig-teal"><rect x="8" y="242" width="164" height="58" rx="8"/><text class="fig-th" x="90" y="262" text-anchor="middle" dominant-baseline="central">12 件で打ち切る</text><text class="fig-ts" x="90" y="280" text-anchor="middle" dominant-baseline="central">stop_reason: tool_use</text></g>
<line class="fig-arr" x1="90" y1="302" x2="90" y2="342"/><path class="fig-head" d="M85 337 L90 346 L95 337"/>
<text class="fig-ts" x="100" y="322" text-anchor="start" dominant-baseline="central"></text>
<g class="fig-gray"><rect x="8" y="350" width="164" height="40" rx="8"/><text class="fig-th" x="90" y="370" text-anchor="middle" dominant-baseline="central">報告は届かない</text></g>
<g class="fig-teal"><rect x="188" y="8" width="164" height="76" rx="8"/><text class="fig-th" x="270" y="28" text-anchor="middle" dominant-baseline="central">バジェットあり</text><text class="fig-ts" x="270" y="46" text-anchor="middle" dominant-baseline="central">目安は 40,000 トークン</text><text class="fig-ts" x="270" y="64" text-anchor="middle" dominant-baseline="central">Claude に伝える</text></g>
<line class="fig-arr" x1="270" y1="86" x2="270" y2="126"/><path class="fig-head" d="M265 121 L270 130 L275 121"/>
<text class="fig-ts" x="280" y="106" text-anchor="start" dominant-baseline="central">依頼と目安</text>
<g class="fig-purple"><rect x="188" y="134" width="164" height="58" rx="8"/><text class="fig-th" x="270" y="154" text-anchor="middle" dominant-baseline="central">Claude が読む</text><text class="fig-ts" x="270" y="172" text-anchor="middle" dominant-baseline="central">残りの量が見える</text></g>
<line class="fig-arr" x1="270" y1="194" x2="270" y2="234"/><path class="fig-head" d="M265 229 L270 238 L275 229"/>
<text class="fig-ts" x="280" y="214" text-anchor="start" dominant-baseline="central">14 件でやめる</text>
<g class="fig-purple"><rect x="188" y="242" width="164" height="58" rx="8"/><text class="fig-th" x="270" y="262" text-anchor="middle" dominant-baseline="central">自分で終える</text><text class="fig-ts" x="270" y="280" text-anchor="middle" dominant-baseline="central">stop_reason: end_turn</text></g>
<line class="fig-arr" x1="270" y1="302" x2="270" y2="342"/><path class="fig-head" d="M265 337 L270 346 L275 337"/>
<text class="fig-ts" x="280" y="322" text-anchor="start" dominant-baseline="central"></text>
<g class="fig-gray"><rect x="188" y="350" width="164" height="40" rx="8"/><text class="fig-th" x="270" y="370" text-anchor="middle" dominant-baseline="central">報告が届く</text></g>
</svg>
<figcaption>図 3　2 つの動きの違い。緑がプログラム、紫が Claude。各 1 回の記録。</figcaption>
</figure>

- **バジェットなし**：12 件読み、13 件目を頼んだところで打ち切られました。最後の応答の `stop_reason`（応答が止まった理由）は、ツールを頼んだことを表す `tool_use` です。報告は届きませんでした。
- **バジェットあり**：14 件読み、Claude が自分で終えました。`stop_reason` は、答え終えたことを表す `end_turn` です。「いちばん多い不満は待ち時間」という報告が届きました。40 件全体でも、いちばん多いのは待ち時間です。報告には、読んだのは 14 件だけで、残りは未読だとも書いてありました。

##### 結果から分かること {#budget-run-findings}

残りの量を伝えたときは、Claude が自分で切り上げて報告しました。知らせずに打ち切ったときは、読んだ分の報告も残りませんでした。

- **目安が小さすぎると、早く切り上げます。** 20,000 にすると 5 件で終え、多い不満が何かは分かりませんでした。
- **いつも同じ件数で終えるとは限りません。** それぞれ、1 回だけの結果です。

#### どのサービスで使えるか {#task-budget-support}

本体は Messages API の機能です。Agent SDK からも、同じ機能を使えます。

- **Messages API**：使えます。`output_config.task_budget` とベータヘッダーを、自分で書きます。対応するモデルだけです（Opus 5.6、Sonnet 5.6、Haiku 5.5 など）。
- **Agent SDK**：使えます。オプションに `{"total": 50000}` のように渡します。
  - Python は `task_budget` です。SDK が、`output_config.task_budget` とベータヘッダーを付けて送ります。
  - TypeScript は `taskBudget` で、アルファ版と書かれています。
- **Claude Code、Cowork**：使えません。
- **Managed Agents**：使えません。代わりに、セッション予算（session budgets）があります。

#### 似た機能を、2 つに分ける {#pace-or-stop}

**Claude に残りを伝えて、まとめさせるもの**

- タスクバジェット

**外から止めるもの**（まとめさせる機能ではない）

- **`max_tokens`**：1 回のリクエストの出力の量
- **`max_turns`（TypeScript は `maxTurns`）**：Agent SDK の、往復の回数。`claude -p` では `--max-turns`
- **`max_budget_usd`（TypeScript は `maxBudgetUsd`）**：Agent SDK の、費用の見積もり。`claude -p` では `--max-budget-usd`
- **セッション予算**：Managed Agents の、1 つのセッションの金額。達すると、次のリクエストの前で一時停止し、`stop_reason` は `budget_reached` になります。セッションは消えず、予算を上げるか外すと続きます。

金額の上限は、どちらも少し超えることがあります。上限に届いたときのリクエストは、最後まで終わるためです。

### 試験での見分け方

1. 「簡単な質問なのに、時間と費用がかかる」→ エフォートが高すぎる。
2. 「難しい問題で、答えが浅い」→ エフォートを上げる。文章で「よく考えて」と足すのは、その次。
3. 「思考を有効にしたら、答えが途中で切れる」→ 思考が `max_tokens` を使っている。上限を上げるか、エフォートを下げる。
4. 「モデルを替えたら、同じ文章なのにトークン数が増えた」→ トークナイザーの違い。
5. 「`input_tokens` は小さいのに、窓が一杯になった」→ キャッシュの読み取りと書き込みも足す。`max_tokens` を上げても直らない。
6. 「長い調査が、まとめのないまま打ち切られる」→ タスクバジェット。「絶対に超えさせない」なら、アプリの側でも止める。

### 紛らわしいもの

- **思考の表示を消しても、費用は下がらない。** 下げるのは、エフォートです。
- **コンテキストウィンドウが大きいモデルに替えても、長い会話の質は戻らない。** 入る量は増えますが、長くなるほど思い出しにくくなる性質は残ります。

## 5.2 モデルティアの選択とリリース計画

### 要点

- **まず、必ず守る条件で絞る。** 待てる時間、データの保存の決まり、使えるクラウド、必要な機能。残った中で、質、速さ、費用を比べます。
- **選んだ根拠は、自分の仕事の評価で示す。** 一般の順位表ではなく、実際のプロンプトとデータで測ります。
- **費用は、1 回あたりではなく「成功した仕事 1 件あたり」で比べる。** 失敗したやり直しの分も払うからです。

### 今のモデルの段

| モデル | 向いている仕事 | 入力 / 出力（100 万トークン） | 速さ |
|---|---|---|---|
| Claude Haiku 5.5 | 分類、抽出、振り分けなど、量が多く急ぐ仕事 | 0.10 / 0.50 ドルから | 最も速い |
| Claude Sonnet 5.6 | 範囲のはっきりしたコード、分析、ツールを使う仕事 | 2 / 10 ドル | 速い |
| Claude Opus 5.6 | 長く動くコーディングのエージェント、大きな作り直し | 4 / 20 ドル | 中くらい |
| Claude Fable 5.2 | 最も難しい推論、何時間も続く作業 | 8 / 40 ドル | 中くらい |

Haiku 5.5 は、入力が 10 万トークンを超えると、そのリクエストの全体が 5 倍の料金（0.50 / 2.50 ドル）になります。

### 2 つの始め方

| 始め方 | 向いている場面 | 進め方 |
|---|---|---|
| 安いモデルから始める | 量が多い、急ぐ、単純、試作 | 評価で足りないところが見つかったときだけ、上の段に上げる |
| 力のあるモデルから始める | 難しい推論、正確さが費用より大事 | 質を確かめてから、エフォートを下げるか、下の段を試す |

- 同じモデルでエフォートを変えるほうが、モデルを替えるよりうまくいくことが多い、と公式ドキュメントは書いています。
- **組み合わせる方法**もあります。安いモデルが仕事を進め、難しい判断だけを上のモデルに相談する形と、上のモデルが仕事を分け、安いモデルに量の多い作業を任せる形です。

### 例：成功 1 件あたりの費用で比べる

説明のために作った数字です。

| モデル | 1 回の費用 | 成功の割合 | 成功 1 件あたり |
|---|---|---|---|
| A | 0.020 ドル | 50% | 0.020 ÷ 0.50 = 0.040 ドル |
| B | 0.030 ドル | 95% | 0.030 ÷ 0.95 = 約 0.032 ドル |

1 回の費用は A が安くても、仕事として見ると B が安くなります。

### モデルの更新に備える計画

1. **ID を固定する。** 分野 2 の[モデルの固定](./developer-2-integration#モデルの固定)のとおりです。日付のない ID を変える必要があるかは、[世代で決まります](./developer-2-integration#pin-request)。
2. **回帰評価を用意しておく。** 今のモデルで合格している問題の集まりです。新しいモデルで、できていたことが壊れていないかを確かめます。
3. **変わる点を、移行ガイドで調べる。** 使えなくなった設定（400 エラーになる）、既定のエフォート、トークンの数え方など。`effort` を省いているときは、[考える量が変わることがあります](#effort-default-change)。
4. **新旧を、同じ問題で比べる。** 質、待ち時間、成功 1 件あたりの費用。
5. **プロンプトとエフォートを調整し直す。** 前のモデルのための工夫が、要らなくなることがあります。
6. **一部の通信から切り替え、問題があれば戻す。** モデルの ID を設定で持つと、すぐに戻せます（[進め方](#canary-model-switch)）。

#### モデルの 4 つの状態 {#model-lifecycle}

- **アクティブ**（Active）：使うことが勧められる状態です。
- **レガシー**（Legacy）：動きますが、今後は更新されません。非推奨になる可能性があります。
- **非推奨**（Deprecated）：**まだ動きますが、勧められません。** 後継のモデルと、廃止日が示されます。アクティブなモデルより、信頼性が低くなる可能性があります。
- **廃止済み**（Retired）：**使えません。** リクエストは失敗し、Messages API は 404（`not_found_error`）を返します。

廃止のあと、後継のモデルへ自動で振り替えられるわけではありません。廃止日より前に、自分で ID を変えて移します。

#### 別名に替えても、廃止は避けられない {#alias-retires-too}

日付のない ID は、「いつも最新のモデルを指す名前」ではありません。

- **Claude 4.5 の世代**：`claude-opus-4-5` は、日付の付いた `claude-opus-4-5-20251101` を指す別名です。指す先が廃止されると、別名も使えなくなります。公式ページでは、この 2 つがまとめて、2026 年 11 月 23 日に非推奨になり、2027 年 1 月 22 日に廃止される予定です（2027 年 1 月 1 日に確認）。
- **Claude 4.6 の世代から**：`claude-opus-4-6` のような日付のない ID は、別名ではなく、それ自体が固定された版です。ID ごとに、廃止の予定があります。

どちらも、後継のモデルの ID に変える必要があります。

#### 廃止日と、使っている場所を確かめる {#audit-model-usage}

Anthropic は、公開したモデルを廃止する **60 日以上前**に知らせます。

- **メールに頼らない。** メールが届くのは、Claude API でそのモデルを使っている場合です。クラウド経由で使っているなら、自分で廃止日を確かめます。Amazon Bedrock や、Google が運用する Google Cloud の Claude は、日程も別に決まるので、そのサービスのモデルの表を見ます。ほかは[公式の一覧](https://platform.claude.com/docs/en/about-claude/model-deprecations)の日付です。
- **使っている場所を、使用量の記録で調べる。** Claude Console の[使用量のページ](https://platform.claude.com/spending/api-usage)で「Export」を押し、CSV をダウンロードします。API キーとモデルごとの使用量が分かるので、古いモデルを呼んでいるキーが見つかります。

#### 評価の穴を直すことと、一部から切り替えること {#canary-model-switch}

評価と、一部からの切り替え（**カナリアリリース**）は、直すものが違います。片方は、もう片方の代わりになりません。

- **回帰評価**：誤りの**原因**への対策です。切り替えの前に、評価に入れてある種類の問題を見つけて直します。入れていない種類の問題は、見つかりません。
- **カナリアリリース**：誤りの**影響の広さ**への対策です。評価から漏れた問題が本番で出たときに、影響を一部の利用者にとどめ、早く元に戻せるようにします。その一部の利用者に誤りが届くことは、防げません。

##### 先に評価の穴を直し、必要なら一部から始める {#canary-when}

**先に直すのは、評価の穴です。** 分かっている種類の問題は、利用者に届く前に見つけられます。試験ガイドが挙げているのも、回帰評価です（[根拠](#canary-sources)）。

一部からの切り替えは、いつも要るわけではありません。次の分け方は公式の記載ではなく、このサイトで整理したものです。

- **価値が大きい**：入力が多様で、評価に用意しきれない。または、間違いの影響が大きい。
- **手間に見合わないことがある**：入力の種類が決まっていて評価で確かめきれ、間違えてもすぐ直せる。

##### 順番の例 {#canary-steps}

1. 見つかっている穴を、ゴールデンセット（正解や良い答えの条件を付けて管理する、試験の集まり）に足す。
2. 新しいモデルで、回帰評価をする。
3. 一部の利用者だけを新しいモデルに切り替え、**同じ期間**の、今のモデルの結果と比べる。
4. 悪くなっていれば元に戻し、問題がなければ少しずつ広げる。
5. 本番で見つかった事例を、ゴールデンセットに足す。次の切り替えでは、評価で見つけられます。

##### 一部の選び方 {#canary-selection}

- **以前に問題が出た種類の入力を、含める。** 安全のためにと外すと、確かめられないまま全体に広がります。
- **さまざまな入力が通るだけの、量と期間を取る。** 数件だけで終えると、たまにしか来ない種類の入力を確かめられません。

##### 何を根拠にしているか {#canary-sources}

- **試験ガイド**：分野 5 に書かれているのは、回帰評価を使って、動作の変化に備えた計画を立てるところまでです。一部からの切り替えは出てきません。
- **Google の SRE の資料**：一部に、期間を限って変更を出し、評価することをカナリアと呼び、量と期間の決め方や、同時に比べる理由を説明しています。モデルの切り替えに限った話ではありません。
- **Anthropic の資料**：モデルを選ぶときは、良い評価の集まりを持つことが最も大事だとしています。一方で、自動の評価は、実際の使われ方と合わないと、誤った安心を生むことがあると書いています。本番の監視や A/B テストなどと組み合わせることも勧めています。

順番の例と、以前に問題が出た入力を含めることは、これらをもとに、このサイトで整理したものです。

### 試験での見分け方

1. 「200 ミリ秒以内」「データを保存しない契約」のような**必須の条件**を先に探し、満たさない選択肢を外す。
2. 「最も賢いモデルにする」だけの選択肢は、質の不足が評価で示されていなければ外す。
3. 「新しいモデルに、すぐ全体を切り替える」も、「ずっと古いモデルを使い続ける」も外す。評価してから、段階的に移す。
4. 「公開されている順位表で決める」より、「自分のデータで評価する」を選ぶ。
5. 「非推奨になったので、日付のない ID に替える」は外す。[別名も、一緒に廃止される](#alias-retires-too)。
6. 評価とモデルの切り替えの問題では、**「評価をどう直すか」と「どう切り替えるか」のどちらを聞いているか**を見分ける。評価の直し方なら、足りない種類の事例を足す。切り替え方で、すべての入力は用意しきれないとあれば、全員を一度に切り替える案を外し、[一部から始める](#canary-model-switch)。両方を含む選択肢があれば、それを選ぶ。

### 紛らわしいもの

- **モデルを替えると、キャッシュは引き継がれない。** キャッシュはモデルごとです。会話の途中で安いモデルに替えると、履歴の全体を書き直すことになり、かえって高くつくことがあります。
- **回帰評価と、能力を測る評価は別。** 回帰評価は「できていたことが壊れていないか」を見るもので、合格の割合はほぼ 100% のはずです。

## 5.3 コストの診断と最適化

### 要点

- **先に、費用の中心を見つける。** `usage` の 4 つの数字に単価を掛けて、どれが大きいかを見ます。対策は、その要因に合うものを選びます。
- **質を変えない対策から始める。** キャッシュ、要らない入力を減らすこと、バッチです。モデルの段とエフォートは、質と引き換えの対策なので、評価と組で行います。
- **キャッシュは、先頭からの完全な一致でしか効かない。** 変わらないものを前に、変わるものを後ろに置き、その境目に印を付けます。

### `usage` の読み方

| 項目 | 意味 | 入力の単価に対する倍率 |
|---|---|---|
| `input_tokens` | 最後のブレークポイント**より後ろ**の入力 | 1 倍 |
| `cache_creation_input_tokens` | 今回、キャッシュに書いた分 | 5 分なら 1.25 倍、1 時間なら 2 倍 |
| `cache_read_input_tokens` | キャッシュから読んだ分 | 0.1 倍（新しいモデルは、さらに安い。Opus 5.6 と Sonnet 5.6 は 0.05 倍、Fable 5.2 は 0.025 倍） |
| `output_tokens` | 出力。思考も含む | 出力の単価 |

入力の全体は、上の 3 つの合計です。**`input_tokens` だけを見て「入力が少ない」と判断しません。**

### 費用の中心から、対策を選ぶ

| 見えている数字 | 主な要因 | 合う対策 |
|---|---|---|
| `input_tokens` が毎回大きく、内容の大半は同じ | 同じ先頭部分を、毎回定価で払っている | プロンプトキャッシュ |
| 書き込みが毎回大きく、読み取りが 0 | 先頭が毎回違う。または、次のリクエストまでの間隔が、寿命より長い | [原因を 2 つに分けて](#writes-without-reads)、印の位置か、寿命を直す |
| 会話が進むほど、入力が増える | 履歴とツールの結果の積み重なり | 会話のキャッシュ。古いツールの結果の削除、圧縮（分野 6） |
| 出力が大きく、その多くが思考 | エフォートが高い | エフォートを下げる |
| 出力の文章が長い | 長さの指定がない | 長さと形を、プロンプトで決める |
| 急がない処理を、その場で呼んでいる | 呼び方 | バッチ（50%） |
| 一部の作業だけが、極端に高い | ツールの往復が止まらない | 回数の上限、タスク予算、利用額の上限 |

### プロンプトキャッシュ {#prompt-cache}

同じ内容の読み直しを安くするしくみと、効かないときの調べ方です。

#### プロンプトキャッシュのしくみ

リクエストは、**`tools` → `system` → `messages`** の順に並びます。ブレークポイントを付けると、先頭からそこまでが、1 つのかたまりとして保存されます。次のリクエストで、同じ場所までが 1 文字も違わなければ、読み取りになります。

<figure class="fig">
<svg viewBox="0 0 680 300" role="img" aria-labelledby="fig-tier-title">
<title id="fig-tier-title">変わる頻度の順に並べ、境目ごとにブレークポイントを置く。ツールの定義とシステムプロンプトのあとに 1 つ目、1 日に 1 回変わる商品の一覧のあとに 2 つ目、伸びていく会話の最後に 3 つ目を置く</title>
<text class="fig-ts" x="40" y="24" dominant-baseline="central">先頭（変わりにくい）</text>
<text class="fig-ts" x="640" y="24" text-anchor="end" dominant-baseline="central">末尾（変わりやすい）</text>
<g class="fig-teal"><rect x="40" y="50" width="210" height="70" rx="8"/><text class="fig-th" x="145" y="75" text-anchor="middle" dominant-baseline="central">ツールとシステム</text><text class="fig-ts" x="145" y="98" text-anchor="middle" dominant-baseline="central">公開のときだけ変わる</text></g>
<g class="fig-purple"><rect x="256" y="50" width="180" height="70" rx="8"/><text class="fig-th" x="346" y="75" text-anchor="middle" dominant-baseline="central">商品の一覧</text><text class="fig-ts" x="346" y="98" text-anchor="middle" dominant-baseline="central">1 日に 1 回変わる</text></g>
<g class="fig-gray"><rect x="442" y="50" width="198" height="70" rx="8"/><text class="fig-th" x="541" y="75" text-anchor="middle" dominant-baseline="central">会話</text><text class="fig-ts" x="541" y="98" text-anchor="middle" dominant-baseline="central">毎回伸びる</text></g>
<line class="fig-arr" x1="250" y1="124" x2="250" y2="160"/><text class="fig-ts" x="250" y="174" text-anchor="middle" dominant-baseline="central">印 1</text>
<line class="fig-arr" x1="436" y1="124" x2="436" y2="160"/><text class="fig-ts" x="436" y="174" text-anchor="middle" dominant-baseline="central">印 2</text>
<line class="fig-arr" x1="636" y1="124" x2="636" y2="160"/><text class="fig-ts" x="630" y="174" text-anchor="middle" dominant-baseline="central">印 3</text>
<text class="fig-ts" x="40" y="212" dominant-baseline="central">商品の一覧が変わった日</text>
<g class="fig-teal"><rect x="256" y="198" width="100" height="28" rx="4"/><text class="fig-ts" x="306" y="212" text-anchor="middle" dominant-baseline="central">印 1 まで読む</text></g>
<g class="fig-gray"><rect x="362" y="198" width="278" height="28" rx="4"/><text class="fig-ts" x="501" y="212" text-anchor="middle" dominant-baseline="central">一覧から後ろは書き直す</text></g>
<text class="fig-ts" x="40" y="258" dominant-baseline="central">会話の次の質問</text>
<g class="fig-teal"><rect x="256" y="244" width="270" height="28" rx="4"/><text class="fig-ts" x="391" y="258" text-anchor="middle" dominant-baseline="central">前回の会話の終わりまで読む</text></g>
<g class="fig-gray"><rect x="532" y="244" width="108" height="28" rx="4"/><text class="fig-ts" x="586" y="258" text-anchor="middle" dominant-baseline="central">増えた分だけ</text></g>
</svg>
<figcaption>図 4　変わる頻度の順に並べ、境目ごとに印（ブレークポイント）を置く。緑は安く読める部分、灰色は書き込みか定価になる部分。</figcaption>
</figure>

#### 何が、いつまで残るか {#what-is-cached}

- **残るのは、文章そのものではありません。** モデルが先頭部分を読んで計算した、途中の結果です。公式ドキュメントでは、KV（キーバリュー）キャッシュ表現と呼びます。一致を調べるためのハッシュ（内容から計算した短い値）と一緒に、**メモリにだけ**置かれます。
- **選べる寿命は、5 分と 1 時間の 2 つです。** 作ってからの時間ではなく、**最後に使ってから**の時間です。寿命が切れる前に使われ続ければ、5 分の寿命でも、5 分を超えて残ります。
- **寿命が過ぎると、速やかに削除されます。** ただし、過ぎた瞬間に消えるとは限りません。
- **消えて失われるのは、割引と、処理が速くなる効果だけです。** 内容は、アプリが毎回送っています。次のリクエストでは、送った内容を読み直し、また保存します。答えに要る情報は欠けません。

#### 向く場面と、向かない場面 {#when-to-cache}

分かれ目は、**同じ先頭部分が、寿命のうちにまた使われるか**です。

**向く場面**
- ツールをくり返し呼ぶエージェント
- 間を空けずに続くチャット
- 共通の長い指示を、多くの利用者のリクエストで使うサービス
- 同じ文書への、続けての質問

**向かない場面**
- 1 日に数回しか使わない
- 先頭から、毎回違う
- 1 回で終わる
- 共通の部分が短い

読み取りが起きなければ、**書き込みの割増しの分だけ、キャッシュなしより高くなります。** 短すぎる場合だけは別で、保存されないので、割増しもありません。

#### 同じ文章を 2 回送り、使用量を比べる {#run-cache-example}

300 冊の本の置き場所の一覧を、質問だけを変えて 2 回送ります。一覧の終わりにブレークポイントを置いたので、保存されるのは一覧の部分です。

<figure class="fig" id="fig-cache-run" style="scroll-margin-top:140px">
<svg viewBox="0 0 360 300" style="min-width:0;max-width:460px" role="img" aria-labelledby="fig-cache-run-title">
<title id="fig-cache-run-title">2 回のリクエストは、どちらも一覧 6,600 トークンと、質問など 41 トークンでできていて、一覧の終わりにブレークポイントがある。1 回目は一覧をキャッシュに書き込み、費用は 0.008331 ドル。2 回目は一覧をキャッシュから読み、費用は 0.000741 ドル</title>
<text class="fig-ts" x="14" y="16" dominant-baseline="central">1 回目</text>
<g class="fig-amber"><rect x="14" y="30" width="216" height="54" rx="8"/><text class="fig-th" x="122" y="48" text-anchor="middle" dominant-baseline="central">一覧 6,600 トークン</text><text class="fig-ts" x="122" y="68" text-anchor="middle" dominant-baseline="central">キャッシュに書き込む（1.25 倍）</text></g>
<g class="fig-gray"><rect x="238" y="30" width="108" height="54" rx="8"/><text class="fig-th" x="292" y="48" text-anchor="middle" dominant-baseline="central">質問など 41</text><text class="fig-ts" x="292" y="68" text-anchor="middle" dominant-baseline="central">ふつうの入力</text></g>
<line class="fig-arr" x1="234" y1="104" x2="234" y2="88"/>
<text class="fig-ts" x="234" y="114" text-anchor="middle" dominant-baseline="central">ブレークポイント（cache_control）</text>
<text class="fig-ts" x="14" y="134" dominant-baseline="central">費用：0.008331 ドル</text>
<text class="fig-ts" x="14" y="170" dominant-baseline="central">2 回目：質問だけが違う</text>
<g class="fig-teal"><rect x="14" y="184" width="216" height="54" rx="8"/><text class="fig-th" x="122" y="202" text-anchor="middle" dominant-baseline="central">一覧 6,600 トークン</text><text class="fig-ts" x="122" y="222" text-anchor="middle" dominant-baseline="central">キャッシュから読む（0.1 倍）</text></g>
<g class="fig-gray"><rect x="238" y="184" width="108" height="54" rx="8"/><text class="fig-th" x="292" y="202" text-anchor="middle" dominant-baseline="central">質問など 41</text><text class="fig-ts" x="292" y="222" text-anchor="middle" dominant-baseline="central">ふつうの入力</text></g>
<line class="fig-arr" x1="234" y1="258" x2="234" y2="242"/>
<text class="fig-ts" x="234" y="268" text-anchor="middle" dominant-baseline="central">ブレークポイント（cache_control）</text>
<text class="fig-ts" x="14" y="288" dominant-baseline="central">費用：0.000741 ドル</text>
</svg>
<figcaption>図 5　2 回のリクエストの中身。黄色は書き込み、緑は読み取り、灰色はキャッシュを使わない入力。</figcaption>
</figure>

##### コード {#cache-run-code}

Python の `anthropic` パッケージと、環境変数 `ANTHROPIC_API_KEY` に入れた API キーが必要です。

```python
# プロンプトキャッシュ 1：同じ長い文章を 2 回送り、使用量を比べる
import anthropic

# 長い文章：300 冊の本の置き場所の一覧
BOOKS = "\n".join(
    f"商品番号 {1000 + i} の本は、棚 {i % 40 + 1} にあります。" for i in range(1, 301)
)

client = anthropic.Anthropic()


def ask(question):
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=50,
        system=[
            {
                "type": "text",
                "text": BOOKS,
                "cache_control": {"type": "ephemeral"},  # ここまでをキャッシュに保存する
            }
        ],
        messages=[{"role": "user", "content": question}],
    )
    usage = response.usage
    write = usage.cache_creation_input_tokens  # キャッシュに書き込んだ量
    read = usage.cache_read_input_tokens       # キャッシュから読んだ量
    # Haiku 4.5 の料金（100 万トークンあたり）：入力 1、書き込み 1.25、読み取り 0.1、出力 5 ドル
    cost = (usage.input_tokens + write * 1.25 + read * 0.1 + usage.output_tokens * 5) / 1_000_000

    print("質問:", question)
    print("答え:", response.content[0].text)
    print("  キャッシュへの書き込み:", write)
    print("  キャッシュからの読み取り:", read)
    print("  キャッシュ以外の入力:", usage.input_tokens)
    print("  出力:", usage.output_tokens)
    print(f"  費用の計算（ドル）: {cost:.6f}")


if __name__ == "__main__":
    ask("商品番号 1005 の本は、どの棚にありますか。棚の番号だけ答えてください。")
    ask("商品番号 1120 の本は、どの棚にありますか。棚の番号だけ答えてください。")
```

##### 実行結果 {#cache-run-output}

```text
質問: 商品番号 1005 の本は、どの棚にありますか。棚の番号だけ答えてください。
答え: 棚 6
  キャッシュへの書き込み: 6600
  キャッシュからの読み取り: 0
  キャッシュ以外の入力: 41
  出力: 8
  費用の計算（ドル）: 0.008331
質問: 商品番号 1120 の本は、どの棚にありますか。棚の番号だけ答えてください。
答え: 棚 1
  キャッシュへの書き込み: 0
  キャッシュからの読み取り: 6600
  キャッシュ以外の入力: 41
  出力: 8
  費用の計算（ドル）: 0.000741
```

##### 結果から分かること {#cache-run-findings}

- **1 回目は書き込み、2 回目は読み取りになりました。** 質問は違いますが、保存する範囲より後ろにあります。一覧の部分は 1 文字も変わっていないので、保存したものを使えます。
- **`input_tokens` の 41 は、入力の全体ではありません。** キャッシュを使わなかった分だけです。入力の全体は、書き込み、読み取り、`input_tokens` の合計で、2 回とも 6,641 トークンです。

##### 費用を比べる {#cache-run-cost}

「使う」は、実行した使用量に単価を掛けた金額です。「使わない」は、同じトークン数で計算しただけで、実行はしていません。

| | 使う（ドル） | 使わない（ドル） |
|---|---|---|
| 1 回目 | 0.008331 | 0.006681 |
| 2 回目 | 0.000741 | 0.006681 |
| 合計 | **0.009072** | 0.013362 |

- **1 回だけなら、キャッシュを使うほうが高くなります。** 書き込みは、ふつうの入力の 1.25 倍だからです。
- **2 回の合計では、約 32% 安くなります。** 2 回目の一覧が、0.1 倍で済むからです。

##### 自分で動かすときの注意 {#cache-run-notes}

- 前の実行から 5 分以内にもう一度動かすと、1 回目も読み取りになります。
- 一覧を短くすると、キャッシュに保存されないことがあります。Haiku 4.5 で保存できるのは、4,096 トークンからです。

#### 先頭に時刻を入れると、どうなるか {#run-cache-miss}

[1 つ前の例](#run-cache-example)で、一覧の前に「現在の時刻」を 1 行足します。ほかは同じです。

##### 変えた行 {#cache-miss-code}

ファイルの先頭に、読み込みを 1 行足します。

```python
from datetime import datetime
```

`system` の `text` を、次のように変えます。

```python
# 変える前
"text": BOOKS,

# 変えた後
"text": f"現在の時刻: {datetime.now()}\n{BOOKS}",  # 先頭が毎回変わる
```

##### 実行結果 {#cache-miss-output}

```text
質問: 商品番号 1005 の本は、どの棚にありますか。棚の番号だけ答えてください。
答え: 棚 6
  キャッシュへの書き込み: 6624
  キャッシュからの読み取り: 0
  キャッシュ以外の入力: 41
  出力: 8
  費用の計算（ドル）: 0.008361
質問: 商品番号 1120 の本は、どの棚にありますか。棚の番号だけ答えてください。
答え: 棚 1
  キャッシュへの書き込み: 6624
  キャッシュからの読み取り: 0
  キャッシュ以外の入力: 41
  出力: 8
  費用の計算（ドル）: 0.008361
```

##### 結果から分かること {#cache-miss-findings}

- **2 回目も、読み取りは 0 でした。** 保存したものを使えるのは、先頭から `cache_control` の場所までが、すべて同じときだけです。後ろの一覧が同じでも、先頭の時刻が違うので使えません。
- **書き込みは、6,600 から 6,624 に増えました。** 時刻の行も、保存する範囲に入ったからです。
- **エラーは出ず、答えも 2 回とも正しいままです。** 効いていないことは、`usage` で見つけます。読み取りが 0 のまま、毎回書き込んでいるのが目印です。

##### 費用を比べる {#cache-miss-cost}

2 回の合計です。

| | 2 回の合計（ドル） |
|---|---|
| 時刻なし（1 つ前の例） | 0.009072 |
| キャッシュを使わない | 0.013410 |
| 先頭に時刻あり | **0.016722** |

「キャッシュを使わない」は、時刻ありと同じトークン数で計算しただけで、実行はしていません。

**先頭に時刻を入れると、使わない場合より約 25% 高くなりました。** 読み取りの割引がないまま、書き込みの 1.25 倍を毎回払うからです。

時刻が必要なら、`cache_control` の場所より後ろ、たとえば質問と一緒に入れます。[次の例](#run-cache-fixed)で、そのとおりに直して動かします。ほかの原因は、[キャッシュが効かないときに見るところ](#キャッシュが効かないときに見るところ)にまとめています。

#### 時刻を質問の側へ移すと、どうなるか {#run-cache-fixed}

[1 つ前の例](#run-cache-miss)の時刻を、一覧の前から、質問の前へ移します。`cache_control` の場所より後ろになります。

##### 変えた行 {#cache-fixed-code}

`system` の `text` と `messages` を、次のように変えます。

```python
# 変える前
"text": f"現在の時刻: {datetime.now()}\n{BOOKS}",
messages=[{"role": "user", "content": question}],

# 変えた後
"text": BOOKS,  # 毎回同じ
messages=[{"role": "user", "content": f"現在の時刻: {datetime.now()}\n{question}"}],
```

##### 実行結果 {#cache-fixed-output}

```text
質問: 商品番号 1005 の本は、どの棚にありますか。棚の番号だけ答えてください。
答え: 6
  キャッシュへの書き込み: 6600
  キャッシュからの読み取り: 0
  キャッシュ以外の入力: 65
  出力: 5
  費用の計算（ドル）: 0.008340
質問: 商品番号 1120 の本は、どの棚にありますか。棚の番号だけ答えてください。
答え: 棚 1
  キャッシュへの書き込み: 0
  キャッシュからの読み取り: 6600
  キャッシュ以外の入力: 65
  出力: 8
  費用の計算（ドル）: 0.000765
```

2 回目は、一覧の 6,600 トークンが読み取りになりました。答えは、2 回とも正しい棚です。

##### 直す前と後で、何が違うか {#cache-fixed-difference}

違うのは、毎回変わる時刻の**場所**だけです。送る順に並べると、次のようになります。時刻 A と時刻 B は、1 回目と 2 回目の時刻です。

<figure class="fig" id="fig-cache-fixed" style="scroll-margin-top:140px">
<svg viewBox="0 0 360 500" style="min-width:0;max-width:460px" role="img" aria-labelledby="fig-cache-fixed-title">
<title id="fig-cache-fixed-title">直す前は、時刻、一覧、印、質問の順に並ぶ。印までの 6,624 トークンが、2 回とも書き込みになる。直した後は、一覧、印、時刻、質問の順に並ぶ。印までの 6,600 トークンが、1 回目は書き込み、2 回目は読み取りになる</title>
<text class="fig-th" x="14" y="14" dominant-baseline="central">直す前：時刻が、印より前</text>
<text class="fig-ts" x="14" y="40" dominant-baseline="central">1 回目：印まで 6,624、印の後ろ 41</text>
<g class="fig-amber"><rect x="14" y="52" width="70" height="50" rx="6"/><text class="fig-th" x="49" y="69" text-anchor="middle" dominant-baseline="central">時刻 A</text><text class="fig-ts" x="49" y="88" text-anchor="middle" dominant-baseline="central">24</text></g>
<g class="fig-amber"><rect x="88" y="52" width="150" height="50" rx="6"/><text class="fig-th" x="163" y="69" text-anchor="middle" dominant-baseline="central">一覧 6,600</text><text class="fig-ts" x="163" y="88" text-anchor="middle" dominant-baseline="central">書き込み</text></g>
<g class="fig-gray"><rect x="246" y="52" width="100" height="50" rx="6"/><text class="fig-th" x="296" y="69" text-anchor="middle" dominant-baseline="central">質問など</text><text class="fig-ts" x="296" y="88" text-anchor="middle" dominant-baseline="central">41</text></g>
<line class="fig-arr" x1="242" y1="120" x2="242" y2="106"/><text class="fig-ts" x="242" y="129" text-anchor="middle" dominant-baseline="central">印</text>
<text class="fig-ts" x="14" y="148" dominant-baseline="central">2 回目：印まで 6,624、印の後ろ 41</text>
<g class="fig-amber"><rect x="14" y="160" width="70" height="50" rx="6"/><text class="fig-th" x="49" y="177" text-anchor="middle" dominant-baseline="central">時刻 B</text><text class="fig-ts" x="49" y="196" text-anchor="middle" dominant-baseline="central">24</text></g>
<g class="fig-amber"><rect x="88" y="160" width="150" height="50" rx="6"/><text class="fig-th" x="163" y="177" text-anchor="middle" dominant-baseline="central">一覧 6,600</text><text class="fig-ts" x="163" y="196" text-anchor="middle" dominant-baseline="central">書き込み</text></g>
<g class="fig-gray"><rect x="246" y="160" width="100" height="50" rx="6"/><text class="fig-th" x="296" y="177" text-anchor="middle" dominant-baseline="central">質問など</text><text class="fig-ts" x="296" y="196" text-anchor="middle" dominant-baseline="central">41</text></g>
<line class="fig-arr" x1="242" y1="228" x2="242" y2="214"/><text class="fig-ts" x="242" y="237" text-anchor="middle" dominant-baseline="central">印</text>
<text class="fig-th" x="14" y="268" dominant-baseline="central">直した後：時刻が、印より後ろ</text>
<text class="fig-ts" x="14" y="294" dominant-baseline="central">1 回目：印まで 6,600、印の後ろ 65</text>
<g class="fig-amber"><rect x="14" y="306" width="150" height="50" rx="6"/><text class="fig-th" x="89" y="323" text-anchor="middle" dominant-baseline="central">一覧 6,600</text><text class="fig-ts" x="89" y="342" text-anchor="middle" dominant-baseline="central">書き込み</text></g>
<g class="fig-gray"><rect x="172" y="306" width="70" height="50" rx="6"/><text class="fig-th" x="207" y="323" text-anchor="middle" dominant-baseline="central">時刻 A</text><text class="fig-ts" x="207" y="342" text-anchor="middle" dominant-baseline="central">24</text></g>
<g class="fig-gray"><rect x="246" y="306" width="100" height="50" rx="6"/><text class="fig-th" x="296" y="323" text-anchor="middle" dominant-baseline="central">質問など</text><text class="fig-ts" x="296" y="342" text-anchor="middle" dominant-baseline="central">41</text></g>
<line class="fig-arr" x1="168" y1="374" x2="168" y2="360"/><text class="fig-ts" x="168" y="383" text-anchor="middle" dominant-baseline="central">印</text>
<text class="fig-ts" x="14" y="402" dominant-baseline="central">2 回目：印まで 6,600、印の後ろ 65</text>
<g class="fig-teal"><rect x="14" y="414" width="150" height="50" rx="6"/><text class="fig-th" x="89" y="431" text-anchor="middle" dominant-baseline="central">一覧 6,600</text><text class="fig-ts" x="89" y="450" text-anchor="middle" dominant-baseline="central">読み取り</text></g>
<g class="fig-gray"><rect x="172" y="414" width="70" height="50" rx="6"/><text class="fig-th" x="207" y="431" text-anchor="middle" dominant-baseline="central">時刻 B</text><text class="fig-ts" x="207" y="450" text-anchor="middle" dominant-baseline="central">24</text></g>
<g class="fig-gray"><rect x="246" y="414" width="100" height="50" rx="6"/><text class="fig-th" x="296" y="431" text-anchor="middle" dominant-baseline="central">質問など</text><text class="fig-ts" x="296" y="450" text-anchor="middle" dominant-baseline="central">41</text></g>
<line class="fig-arr" x1="168" y1="482" x2="168" y2="468"/><text class="fig-ts" x="168" y="491" text-anchor="middle" dominant-baseline="central">印</text>
</svg>
<figcaption>図 6　送る順に並べた、リクエストの中身。数字はトークン数。印は <code>cache_control</code> の場所。黄色は書き込み、緑は読み取り、灰色はキャッシュを使わない入力。</figcaption>
</figure>

- **直す前**：保存されるのは、「時刻 A と一覧」のひとまとまりです。2 回目に送るのは「時刻 B と一覧」なので、一致しません。**一覧の部分だけを取り出して使うことは、できません。**
- **直した後**：保存されるのは、「一覧」だけです。2 回目も同じ一覧なので、一致します。時刻は違いますが、印より後ろなので、比べる範囲に入りません。
- **時刻の 24 トークンは、消えていません。** 数えられる場所が、書き込みの側（6,624）から、キャッシュ以外の入力（65）へ移りました。入力の合計は、どちらも 6,665 トークンです。

##### 費用を比べる {#cache-fixed-cost}

| | 直す前（ドル） | 直した後（ドル） |
|---|---|---|
| 1 回目 | 0.008361 | 0.008340 |
| 2 回目 | 0.008361 | **0.000765** |
| 合計 | 0.016722 | **0.009105** |

- **差が出るのは、2 回目です。** 1 回目は、どちらも書き込みなので、ほぼ同じです。2 回目は、約 11 分の 1 になりました。
- **2 回の合計では、直す前より約 46% 安くなりました。**
- **キャッシュを使わない場合は、0.013395 ドルです。** 直した後と同じトークン数で計算しただけで、実行はしていません。直した後は、これより約 32% 安くなります。

#### ブレークポイントの置き方 3 種類 {#breakpoint-placement}

| 置き方 | 形 | 合う場面 |
|---|---|---|
| 単一 | 変わらない部分の終わりに 1 つ | 同じ指示で、別々の質問に答える |
| 階層型 | 変わる頻度の境目ごとに置く（最大 4 つ） | 指示、日替わりの資料、質問のように、変わる速さが違う |
| ローリング | 会話の最後のブロックに置き、進むたびに後ろへ動かす | 続いていく会話、エージェントのループ |

- **自動キャッシュ**は、リクエストの一番上に `cache_control` を 1 つ書くと、最後のブロックに印を付けてくれます。ローリングを自動で行う形です。最後が毎回まったく違うリクエスト（別々の質問など）では効かないので、変わらない部分の終わりに、自分で印を置きます。
- **さかのぼって探すのは、20 か所まで。** 印の場所に一致がなければ、1 ブロックずつ前へ戻って、**前に書かれた保存**を探します。1 回のやり取りで 20 ブロック以上増えると、前の保存に届きません。長いエージェントの作業では、途中にも印を置きます（中継点、チェックポイント）。
- 印を増やしても、料金は増えません。書いた分と読んだ分だけを払います。

#### キャッシュが効かないときに見るところ

1. **印より前に、毎回変わるものがないか。** 日時、利用者の名前、リクエストの番号、並び順の変わる JSON など。
2. **短すぎないか。** 最小の長さはモデルで違います（Opus 5.6、Sonnet 5.6、Haiku 5.5、Fable 5.2 は 512 トークン、Haiku 4.5 は 4,096 トークン）。足りなくても、エラーは出ません。書き込みも読み取りも 0 になります。
3. **前のリクエストから、5 分を過ぎていないか。** 寿命は、使うたびに延びます。応答が終わった時ではなく、リクエストが始まった時から数えます。
4. **同時に送っていないか。** 保存は、最初の応答が始まってから使えます。並列に送るなら、1 つ目の応答が始まるのを待ちます。
5. **設定を変えていないか。** 次の表のとおりです。

| 変えたもの | ツール | システム | 会話 |
|---|---|---|---|
| ツールの定義 | 無効 | 無効 | 無効 |
| システムプロンプト | 有効 | 無効 | 無効 |
| `tool_choice`、画像の追加や削除 | 有効 | 有効 | 無効 |
| 思考の設定、エフォート | モデルによる | モデルによる | 無効 |
| モデル | 無効 | 無効 | 無効 |

キャッシュは、出力の内容を変えません。質を落とさずに費用を下げられるのは、このためです。

#### 書き込みばかりで、読み取りが 0 のとき {#writes-without-reads}

`cache_creation_input_tokens` は毎回大きいのに、`cache_read_input_tokens` は 0 のままなら、保存はできています。短すぎることは、原因から外れます。残る主な原因は 2 つで、**直し方が違います**。

- **先頭から印までの内容が、毎回違う**
  - 印より前に変わるものがあるか、変わる内容の後ろに印を置いています。
  - 直し方：変わるものを後ろへ動かし、変わらない部分の終わりに印を置きます。
  - 寿命を延ばしても、一致しないので読まれません。
- **内容は同じで、次のリクエストまでの間隔が、寿命より長い**
  - 読む前に、保存が期限切れになっています。
  - 直し方：`"ttl": "1h"` を付けて、寿命を 1 時間にします。
  - 印を動かしても、期限切れは防げません。

**見分ける順番**：先に、先頭から印までが同じかを確かめます。同じなら、リクエストの間隔を見ます。間隔が寿命より短いのに読まれないなら、上の一覧の「同時に送っていないか」と、[さかのぼる範囲の 20 か所](#breakpoint-placement)を確かめます。

同じかどうかは、**キャッシュ診断**（cache diagnostics）でも調べられます。前の応答の `id` を渡すと、API が 2 つのリクエストを比べ、どこから違うかを返す機能です。違いが見つからず（`diagnostics` が `null`）、読み取りも 0 なら、期限切れか、短すぎることが原因です。比べるための記録は短い間しか残らないので、診断は、間を空けずに送った 2 つのリクエストで行います。

#### 5 分と 1 時間の選び方

- 書き込みは、5 分が 1.25 倍、1 時間が 2 倍です。**5 分は 1 回読めば、1 時間は 2 回読めば元が取れます。**
- 数秒おきに続くなら、5 分で足ります。人の返事を待つ会話のように、5 分から 1 時間の間が空くことが 20 回に 1 回ほどあれば、1 時間が候補になります。
- バッチは処理に 5 分以上かかることがあるので、共通の部分には 1 時間を考えます。

##### 1 時間にする書き方と、確かめ方 {#one-hour-ttl}

`cache_control` に、`ttl`（寿命）を足します。書かなければ 5 分です。

```json
"cache_control": {
  "type": "ephemeral",
  "ttl": "1h"
}
```

- **1 時間で保存されたか**：`usage.cache_creation.ephemeral_1h_input_tokens` に、1 時間の寿命で書いた量が出ます。5 分で書いた量は、`ephemeral_5m_input_tokens` です。
- **あとで読まれたか**：次のリクエストの `cache_read_input_tokens` が、0 より大きくなります。
- **2 つの寿命を混ぜるとき**：1 時間の印を、5 分の印より**前**に置きます。

##### 間隔が 5 分を超え、1 時間以内のとき {#compare-ttl-cost}

毎回この間隔で送る場合の、共通部分の入力の費用を比べます。共通部分 1 回分の定価を 1、リクエストの回数を n、読み取りの倍率を r とします。

- **5 分のキャッシュ**：毎回、期限が切れて書き直すので、1.25 × n
- **1 時間のキャッシュ**：1 回書いて、残りは読むので、2 + r × (n − 1)
- **キャッシュなし**：n

r が 0.05 のモデル（Opus 5.6、Sonnet 5.6）では、次のようになります。

| 回数 | 5 分 | 1 時間 | なし |
|---|---|---|---|
| 1 回 | 1.25 | 2.00 | 1 |
| 2 回 | 2.50 | 2.05 | 2 |
| 3 回 | 3.75 | 2.10 | 3 |
| 10 回 | 12.50 | 2.45 | 10 |

- **5 分のキャッシュは、キャッシュなしより、いつも高くなります。** 書き込みの割増しだけを払い、一度も読まないからです。
- **1 時間のキャッシュは、3 回目から、キャッシュなしより安くなります。**

公式の倍率から、このサイトで計算したものです。実行はしていません。

#### 例：効果を計算する

Sonnet 5.6 で、10,000 トークンの共通の指示、200 トークンの質問、300 トークンの答え（思考を含む）を、1 時間に 1,000 回続けて処理するとします。間は 5 分空きません。

| 方法 | 入力 | 出力 | 合計 |
|---|---|---|---|
| そのまま | 10,200 × 1,000 = 1,020 万 → 20.40 ドル | 30 万 → 3.00 ドル | 23.40 ドル |
| キャッシュ | 書き込み 1 万 → 0.025 ドル<br>読み取り 999 万 → 約 1.00 ドル<br>質問 20 万 → 0.40 ドル | 3.00 ドル | 約 4.42 ドル（約 81% 減） |
| バッチだけ | 10.20 ドル | 1.50 ドル | 11.70 ドル（50% 減） |

#### バッチにキャッシュを重ねる {#batch-with-cache}

バッチの 50% 引きと、キャッシュの割引は、重なります。たとえば、30,000 トークンの植物図鑑を全部のリクエストに入れ、4,000 件の観察メモに、1 件ずつ解説を付けるとします。図鑑の部分は、どのリクエストでも同じです。

**共通部分の終わりに、全部のリクエストで同じ `cache_control` を付けます。**

```python
requests = [
    {
        "custom_id": f"memo-{number}",
        "params": {
            "model": "claude-opus-5-6",
            "max_tokens": 2000,
            "system": [
                {
                    "type": "text",
                    "text": plant_guide,  # 全部のリクエストで同じ図鑑
                    "cache_control": {"type": "ephemeral", "ttl": "1h"},
                }
            ],
            "messages": [{"role": "user", "content": memo}],  # 1 件ずつ違う
        },
    }
    for number, memo in enumerate(memos)
]
batch = client.messages.batches.create(requests=requests)
```

- **`custom_id`**：結果を、元のメモと対応させる名前です。結果は、送った順に返るとは限りません。
- **`params`**：ふだんの `messages.create` に渡すものと同じです。
- **`cache_control`**：図鑑の終わりに置きます。メモは印より後ろなので、違っていても図鑑の部分は一致します。

##### 必ず当たるとは限らない {#batch-cache-hit-rate}

バッチのリクエストは、並行して、決まらない順番で処理されます。前の書き込みが使えるようになる前に、次のリクエストが始まることもあります。公式ドキュメントは、**当たる割合の目安を 30〜98%** としています。処理が 5 分より長くかかることがあるので、1 時間の寿命を検討することも勧めています。

当たる割合で、図鑑の部分の費用がどれだけ変わるかを計算します。合計は 30,000 × 4,000 = 1 億 2,000 万トークンです。Opus 5.6 のバッチの入力は 100 万トークンあたり 2 ドルなので、キャッシュなしなら **240 ドル**です。

- **5 分の寿命**（書き込み 2.50 ドル、読み取り 0.10 ドル）
  - 98% が当たる：17.76 ドル
  - 30% が当たる：213.60 ドル
- **1 時間の寿命**（書き込み 4 ドル、読み取り 0.10 ドル）
  - 98% が当たる：21.36 ドル
  - 30% が当たる：**339.60 ドル（キャッシュなしより高い）**

メモと答えの費用は、含めていません。当たらなかった分は、すべて書き込みになるとして計算しています。

**損得の境目**も計算できます。読み取りが 0.05 倍のモデルでは、当たる割合が次の値を下回ると、キャッシュなしより高くなります。

- 5 分の寿命：約 21%
- 1 時間の寿命：約 51%

この境目は、公式の倍率からこのサイトで計算したものです。1 時間のほうが、当たる割合は上がりやすく、外れたときの費用は大きくなります。全部を流す前に一部を流し、結果の `usage` で `cache_read_input_tokens` と `cache_creation_input_tokens` を比べて、寿命を選びます。

##### ファイルの ID で渡しても、入力の料金は減らない {#file-id-not-cheaper}

図鑑を Files API に保存し、`file_id` で参照する方法もあります。減るのは、**送るデータの大きさと、アップロードの手間**です。中身は、使うたびに入力トークンとして数えます。4,000 件で参照すれば、4,000 件分の入力です。

料金を下げるのは、キャッシュの役目です。`file_id` を使うときも、共通部分の終わりに `cache_control` を付けます。

`system` に入れられるのは、文章のブロックだけです。`file_id` は、`messages` の `document` などのブロックに書きます。使い方は、[分野 2 の「Files API の全体像」](./developer-2-integration#files-overview)にあります。

### 試験での見分け方

1. まず、数字のどれが大きいかを見る。入力が中心なのに、出力を減らす選択肢は外す。
2. 「モデルの動作を変えずに」という条件があれば、モデルの段、エフォート、プロンプトを短くする選択肢を外し、キャッシュかバッチから選ぶ。
3. 「利用者が待っている」なら、バッチを外す。急がず、共通部分が大きいなら、バッチとキャッシュを重ねる（[バッチにキャッシュを重ねる](#batch-with-cache)）。
4. 「読み取りが 0」なら、寿命を延ばすより先に、一致しているかを疑う。一度も一致しないものは、長く残しても読まれない。「先頭は毎回同じ」と書かれていて、間隔が 5 分を超えるなら、寿命を 1 時間にする。
5. 効果を問われたら、「対策が効く部分の割合 × 割引」で考える。入力が全体の 20% しかなければ、入力をゼロにしても、減るのは 20% まで。

### 紛らわしいもの {#cache-lookalikes}

- **キャッシュは、レート制限にも効く。** 1 分あたりの入力の上限（ITPM）には、多くの場合、キャッシュから読んだ分が数えられません。
- **キャッシュは、コンテキストウィンドウを節約しない。** 読み取った分も、窓を占めます（[場所、出力の上限、料金を分けて考える](#window-output-price)）。
- **キャッシュは、ワークスペースごとに分かれる。** 同じ指示でも、別のワークスペースのキーでは当たりません。
- **`max_tokens` を下げても、ふつうは費用の対策にならない。** 必要な答えが途中で切れるだけです。長さは、プロンプトとエフォートで決めます。

## 確認問題

すべて自作の問題です。

<QuizQuestion
  :number="1"
  question="求人票を分類するサービスで、プロンプトキャッシュを設定しました。リクエストは 10 秒おきに続いています。どの応答の usage も、cache_creation_input_tokens が約 18,000、cache_read_input_tokens が 0、input_tokens が約 250 です。最も可能性の高い原因はどれですか。"
  :choices="['キャッシュの寿命が 5 分と短いので、次のリクエストの前に消えている', '印より前に、リクエストごとに変わる文字がある', '共通の部分が短すぎて、キャッシュの対象にならない', '出力が長すぎて、キャッシュが上書きされている']"
  answer="B"
>

書き込みは毎回あるのに、一度も読まれていません。前と同じ先頭部分が、見つかっていないということです。

- **A（誤り）**：10 秒おきなので、5 分の寿命で足ります。
- **B（正解）**：たとえば、システムプロンプトの始めに今の時刻があると、毎回、別のものとして書かれます。
- **C（誤り）**：短すぎるなら、書き込みも 0 になります。
- **D（誤り）**：出力は、キャッシュの一致に影響しません。

</QuizQuestion>

<QuizQuestion
  :number="2"
  question="毎晩 2 時に、その日のレビュー 5 万件を感情ごとに分類しています。結果は朝 9 時の会議までにあればよく、分類の質は今のままで満足しています。費用の大半は、1 件ごとに違うレビューの本文です。費用を下げる変更として、最も適切なものはどれですか。"
  :choices="['レビューの本文の終わりに、キャッシュの印を置く', 'Message Batches API で送る', 'エフォートを max に上げて、やり直しを減らす', 'ストリーミングに切り替える']"
  answer="B"
>

- **A（誤り）**：本文は 1 件ごとに違うので、次のリクエストと一致しません。書き込みの分だけ高くなります。
- **B（正解）**：待っている人がいないので、50% の割引を使えます。同じモデルなので、質も変わりません。24 時間以内という条件にも、多くは 1 時間以内に終わることと、7 時間の余裕で対応できます。間に合わないときの備えは要ります。
- **C（誤り）**：質には満足していて、出力の費用が増えます。
- **D（誤り）**：ストリーミングでは、料金は変わりません。

</QuizQuestion>

<QuizQuestion
  :number="3"
  question="契約書から条項を取り出す仕事で、2 つのモデルを比べました。モデル P は 1 件 0.01 ドルで 40% が合格、モデル Q は 1 件 0.02 ドルで 96% が合格です。不合格の分は、合格するまで同じモデルでやり直します。どちらのモデルも、待ち時間の条件は満たしています。最も適切な判断はどれですか。"
  :choices="['1 件の費用が半分なので、P を選ぶ', '成功 1 件あたりでは Q のほうが安いので、Q を選ぶ', '合格の割合が違うので、費用では比べられない', '公開されている順位表で、上にあるほうを選ぶ']"
  answer="B"
>

成功 1 件あたりの費用は、P が 0.01 ÷ 0.40 = 0.025 ドル、Q が 0.02 ÷ 0.96 = 約 0.021 ドルです。

- **A（誤り）**：やり直しの分が入っていません。
- **B（正解）**：費用でも、質でも、Q が上です。
- **C（誤り）**：成功 1 件あたりにそろえれば、比べられます。
- **D（誤り）**：手元に、自分の仕事で測った結果があります。

</QuizQuestion>

<QuizQuestion
  :number="4"
  question="問い合わせに答えるサービスを、Opus 5.6 の high のエフォートで動かしています。使用量を調べると、出力トークンの 85% が思考でした。質問の多くは、営業時間のような簡単なものです。思考の文章は、画面に表示していません。最初に試す変更として、最も適切なものはどれですか。"
  :choices="['思考の表示を消す設定にして、課金を避ける', 'thinking に disabled を指定して、思考を切る', 'エフォートを下げ、評価で質が保たれるかを確かめる', 'max_tokens を小さくして、思考を途中で止める']"
  answer="C"
>

- **A（誤り）**：表示してもしなくても、思考の料金は同じです。
- **B（誤り）**：Opus 5.6 は思考を切れず、400 エラーになります。
- **C（正解）**：エフォートが、考える量を決めるいちばんの手段です。質と引き換えなので、評価で確かめます。
- **D（誤り）**：思考が上限を使い切ると、答えが出る前に切れます。

</QuizQuestion>

<QuizQuestion
  :number="5"
  question="今使っているモデルが非推奨になり、3 か月後に廃止されると発表されました。後継のモデルへ移る計画として、適切なものを 2 つ選んでください。"
  :choices="['今のモデルで合格している問題の集まりを、後継のモデルでも解かせて、壊れた項目を探す', '廃止の日に、すべての通信を一度に切り替える', '移行ガイドで使えなくなった設定を調べ、トークン数を後継のモデルで数え直す', '後継のモデルは上位互換なので、プロンプトとエフォートはそのまま固定する']"
  answer="A,C"
>

- **A（正解）**：できていたことが壊れていないかを、回帰評価で確かめます。
- **B（誤り）**：問題が見つかっても、戻る先がありません。
- **C（正解）**：400 エラーになる設定や、費用の変化を、先に見つけられます。
- **D（誤り）**：同じエフォートの名前でも、考える量はモデルで変わります。

</QuizQuestion>

<QuizQuestion
  :number="6"
  question="長く動くコーディングのエージェントが、会話の最後のブロックに毎回キャッシュの印を置いています。ふだんは読み取りが多いのに、1 回のやり取りで短い文章のブロックを 30 個足したときだけ、直後の読み取りが、システムプロンプトの分だけに減りました。寿命は切れておらず、設定も変えていません。最も適切な対策はどれですか。"
  :choices="['やり取りの途中にも印を置き、前の保存から 20 ブロック以上離れないようにする', 'キャッシュの寿命を 1 時間に延ばす', 'システムプロンプトの印を外す', '1 回ごとに、新しい会話を始める']"
  answer="A"
>

印の場所から前へさかのぼって探すのは、20 か所までです。30 ブロック増えると、前回の保存に届きません。

- **A（正解）**：途中の印が、前の保存を見つける足がかりになります。
- **B（誤り）**：寿命は切れていません。
- **C（誤り）**：今読めている部分まで、読めなくなります。
- **D（誤り）**：作業の履歴を失います。

</QuizQuestion>

<QuizQuestion
  :number="7"
  question="論理パズルの解説を作るアプリで、モデルの ID だけを Claude Opus 5 から Claude Opus 5.5 に替えました。やさしい問題の正解率は同じですが、難しい問題の正解率が下がりました。stop_reason はすべて end_turn で、出力のトークン数は減っています。リクエストに output_config は書いていません。最初に行うことはどれですか。"
  :choices="['max_tokens を 2 倍にする', 'さらに上のティアのモデルに替える', 'effort を明示し、いくつかの段を自分の評価で比べる', 'temperature を 0 にして、答えをそろえる']"
  answer="C"
>

`effort` を省くと、モデルごとの既定値になります。Opus 5 は `high`、Opus 5.5 は `medium` なので、ID を替えただけで 1 段下がっています。

- **A（誤り）**：`end_turn` は、書き終えたという意味です。上限で切れてはいません。
- **B（誤り）**：設定で直せる原因を、まだ確かめていません。
- **C（正解）**：段を自分で決めれば、既定値の違いに左右されません。モデルが変わると同じ段でも考える量が違うので、評価で選びます。
- **D（誤り）**：今の API では、`temperature` を送ると 400 エラーになります。

</QuizQuestion>

<QuizQuestion
  :number="8"
  question="長い物語を一緒に作るアプリで、答えが途中で切れるようになりました。コンテキストウィンドウが 200,000 トークンのモデルで、max_tokens は 20,000 です。usage は input_tokens が 400、cache_creation_input_tokens が 1,600、cache_read_input_tokens が 186,000 で、stop_reason は model_context_window_exceeded でした。原因と対策の組み合わせとして、正しいのはどれですか。"
  :choices="['入力は 400 しかないので、max_tokens が足りない。max_tokens を 40,000 に上げる', 'キャッシュの読み取りは場所を取らないので、書き込みが多すぎる。キャッシュをやめる', '入力は合わせて 188,000 で、出力に使える残りが 12,000 しかない。古いやり取りを短くまとめる', 'キャッシュの寿命が切れている。寿命を 1 時間に延ばす']"
  answer="C"
>

場所は、3 つの入力の合計と、出力で数えます。400 + 1,600 + 186,000 = 188,000 です。

- **A（誤り）**：`max_tokens` を上げても、窓の残りは 12,000 のままです。
- **B（誤り）**：読み取りも場所を取ります。キャッシュをやめても、同じ内容を送る限り、場所は変わらず、料金が上がります。
- **C（正解）**：履歴を短くすると、窓に空きができます。
- **D（誤り）**：186,000 を読めているので、寿命は切れていません。延ばしても、場所は変わりません。

</QuizQuestion>

<QuizQuestion
  :number="9"
  question="20,000 トークンの星座の資料をもとに、5,000 件の観測メモへ解説を付けます。結果は翌朝までにそろえば十分で、モデルは変えません。入力の費用の大半は、毎回同じ資料です。入力の費用を下げる方法として、最も適切なのはどれですか。"
  :choices="['資料を Files API に保存し、file_id で参照するだけにする', 'その場で 1 件ずつ送り、max_tokens を下げる', 'バッチで送り、資料はメモより後ろに置いて、メモの終わりに cache_control を付ける', 'バッチで送り、全部のリクエストで資料の終わりに同じ cache_control を付け、一部を流して usage で当たり方を確かめる']"
  answer="D"
>

急がないのでバッチが使え、共通部分が大きいのでキャッシュも効きます。2 つの割引は重なります。

- **A（誤り）**：`file_id` で参照しても、資料の中身は 1 件ごとに入力トークンになります。
- **B（誤り）**：`max_tokens` は出力の上限です。入力の費用は変わりません。
- **C（誤り）**：メモは 1 件ずつ違うので、先頭から一致せず、資料の部分は読み取りになりません。
- **D（正解）**：バッチでは必ず当たるとは限らないので、当たり方を見てから全部を流します。

</QuizQuestion>

<QuizQuestion
  :number="10"
  question="古地図の地名を、いくつもの資料で確かめるエージェントを、Messages API で作りました。アプリは、リクエストが 25 回になると打ち切ります。難しい地名では、有力な候補が見つかっていても、報告のないまま終わることがあります。使う量の目安を守りながら、そこまでに分かったことを報告させるには、どうするのが最も適切ですか。"
  :choices="['max_tokens を 25 分の 1 に下げる', '回数の上限をなくし、Claude が終わるまで待つ', 'task_budget で作業全体の目安を伝え、アプリの上限は、万一のために広めに残す', 'task_budget を付け、リクエストのたびに remaining を自分で減らして送る']"
  answer="C"
>

足りないのは、残りが少ないことを Claude に知らせる手段です。

- **A（誤り）**：`max_tokens` は、1 回ごとの出力を途中で切るだけです。まとめは増えません。
- **B（誤り）**：使う量に歯止めがなくなります。
- **C（正解）**：Claude は残りを見て、まとめに入れます。目安なので、確実に止める役はアプリに残します。
- **D（誤り）**：実際より残りが少なく見え、早く終わります。キャッシュも一致しなくなります。

</QuizQuestion>

<QuizQuestion
  :number="11"
  question="海岸の観測所の潮位を、20 分ごとに 1 回ずつ Claude に要約させています。毎回、約 15,000 トークンの観測の手引きを最初に置き、その終わりに {type: ephemeral} の印を付け、後ろに新しい測定値を続けます。印までの内容は、毎回まったく同じだと確かめました。usage は、毎回 cache_creation_input_tokens が約 15,000、cache_read_input_tokens が 0 です。入力の費用を下げる変更として、最も適切なものはどれですか。"
  :choices="['印に ttl: 1h を付ける', '印を、測定値の後ろへ動かす', '手引きを 2 つに分け、それぞれに 5 分の印を付ける', '手引きを測定値の後ろへ移す']"
  answer="A"
>

先頭は同じなので、残る原因は間隔です。20 分は、5 分の寿命より長く、1 時間より短い間隔です。

- **A（正解）**：次のリクエストまで保存が残り、手引きを読み取りの単価で使えます。
- **B（誤り）**：測定値は毎回違うので、印までの内容が一致しなくなります。
- **C（誤り）**：どちらの印も、5 分で期限が切れます。
- **D（誤り）**：毎回変わる測定値が前に来るので、手引きまで一致しなくなります。

</QuizQuestion>

<QuizQuestion
  :number="12"
  question="俳句の季語を調べるアプリが、Claude API で claude-opus-4-5-20251101 を使っています。このモデルが非推奨になり、廃止日が発表されました。チームの 1 人が「日付のない claude-opus-4-5 に替えれば、廃止のあとも新しい版につながる」と提案しました。この提案への判断として、最も適切なものはどれですか。"
  :choices="['採用する。日付のない ID は、いつも最新の Opus を指す', '採用しない。別名も一緒に廃止されるので、後継のモデルを評価して、廃止日までに ID を変える', '採用しない。廃止のあとは、API が後継のモデルに自動で振り替えるので、何も変えなくてよい', '採用しない。非推奨になった時点でリクエストは失敗するので、評価を省いてすぐ移る']"
  answer="B"
>

- **A（誤り）**：この別名が指すのは Opus 4.5 の版で、後の世代のモデルにはつながりません。
- **B（正解）**：指す先のモデルが廃止されると、別名も使えません。廃止日までは動くので、その間に評価して移ります。
- **C（誤り）**：自動では振り替えられません。リクエストは 404 で失敗します。
- **D（誤り）**：非推奨のモデルは、廃止日までは動きます。失敗するのは、廃止のあとです。

</QuizQuestion>

<QuizQuestion
  :number="13"
  question="編み図の読み方を教えるアプリで、前にモデルを替えたとき、左利き向けの説明だけが崩れました。この種類の質問は、評価に入っていませんでした。利用者の質問は多様で、すべての種類を前もって集めることはできません。今回、さらに新しいモデルへ替えます。分かっている穴を直し、評価から漏れた問題が出ても影響を小さくする進め方として、最も適切なものはどれですか。"
  :choices="['左利き向けの質問を評価に足し、合格したら、全員を一度に切り替える', '評価はせずに、一部の利用者から切り替え、苦情が来なければ広げる', '左利き向けの質問を評価に足して合格を確かめ、左利きの利用者も含む一部から切り替え、今のモデルと比べて広げる', '左利き向けの質問を評価に足して合格を確かめ、左利きの利用者を除いた一部から切り替えて広げる']"
  answer="C"
>

- **A（誤り）**：前回の穴は直ります。ただし、すべての種類は集められないので、ほかの種類が漏れていれば、問題が全員に及びます。
- **B（誤り）**：分かっている穴が直りません。評価すれば見つけられる問題まで、一部の利用者に届きます。
- **C（正解）**：分かっている穴は評価で、まだ分からない問題は一部からの切り替えで受け止めます。
- **D（誤り）**：前に崩れた種類の質問を、本番の一部で確かめないまま、全体に広げることになります。

</QuizQuestion>

## まとめ

- 出力は揺らぐ。`temperature` は今の API では使えない。形は構造化出力、判断は基準と例、深さはエフォートで整える。
- `max_tokens` は切る、エフォートは力の入れ方、タスク予算は残りを見せる。
- タスクバジェットは、ループ全体の目安。尽きる前にまとめさせるが、API は止めない。確実な上限は、アプリの側にも置く。
- 場所、出力の上限、料金は、別々に数える。キャッシュは料金を下げるが、場所は減らさない。前のターンの思考が残るかは、モデルで違う。
- モデルは、必須の条件で絞り、自分の評価で、成功 1 件あたりの費用を比べて選ぶ。更新は、回帰評価をしてから少しずつ。先に評価の穴を直す。一部からの切り替えは、評価から漏れた問題の影響を小さくする。
- 非推奨のモデルはまだ動くが、廃止のあとはリクエストが失敗する。別名に替えても避けられない。廃止日までに、後継のモデルの ID に変える。
- `effort` は省かずに書く。省くと、モデルを替えたときに、既定値と一緒に考える量が変わることがある。
- 費用は、`usage` の 4 つの数字から中心を見つける。質を変えない対策（キャッシュ、バッチ）を先に使う。2 つは重ねられるが、バッチの中でキャッシュが必ず当たるとは限らない。
- キャッシュは、先頭からの完全な一致。変わらないものを前に置き、変わる頻度の境目に印を置く。印は最大 4 つ、さかのぼるのは 20 か所まで。
- 書き込みばかりで読み取りが 0 なら、まず先頭が同じかを確かめる。違えば印の位置や並びを、同じで間隔が寿命より長ければ寿命を直す。

## 確認の記録

- [Claude Certified Developer – Foundations 試験ガイド（日本語版、Version 1.1、2026 年 12 月 7 日発効）](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946795/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7_Japanese.pdf)：分野 5 の出題目標
- [Prompt caching（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)（倍率、最小の長さ、20 か所の範囲、無効になる変更、自動キャッシュ、1 時間の寿命の書き方と `usage`、残るものと削除の時期、向く場面、寿命を混ぜるときの順番）と [Cache diagnostics（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/cache-diagnostics)（2 つのリクエストの比べ方、結果の読み方、記録が残る時間）
- [Pricing（Claude API Docs）](https://platform.claude.com/docs/en/about-claude/pricing)（単価、元が取れる回数、トークナイザー）
- [Batch processing（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/batch-processing)（割引の重なり、当たる割合の目安、1 時間の寿命の勧め）、[Files API（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/files)（ファイルの中身が入力トークンになること）
- [Optimizing for cost and intelligence（Claude API Docs）](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)（質を変えない対策と引き換えの対策、寿命の選び方、成功 1 件あたりの費用）
- [Choosing the right model（Claude API Docs）](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model) と [Models overview（Claude API Docs）](https://platform.claude.com/docs/en/models/overview)
- [Model deprecations（Claude API Docs）](https://platform.claude.com/docs/en/about-claude/model-deprecations)（モデルの 4 つの状態、廃止の予定、別名の廃止、60 日前の知らせ、メールが届く範囲、使用量の調べ方）、[Model IDs and versioning（Claude API Docs）](https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions)（別名と、固定された ID の違い）
- [Handling stop reasons（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)（`end_turn` と `max_tokens` の意味）
- [Effort（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/effort)、[Adaptive thinking（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/thinking/adaptive)、[Thinking pricing（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/thinking/pricing)
- [Task budgets（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/task-budgets)（数えるもの、最小の値、目安であること、値の決め方、`remaining`、使えない場所）と [タスクバジェット（日本語版）](https://platform.claude.com/docs/ja/build-with-claude/task-budgets)（呼び方）
- [Agent SDK reference - Python](https://code.claude.com/docs/en/agent-sdk/python)（`task_budget`、`max_turns`、`max_budget_usd`）と [TypeScript](https://code.claude.com/docs/en/agent-sdk/typescript)（`taskBudget`、`maxTurns`、`maxBudgetUsd`）
- [CLI reference（Claude Code Docs）](https://code.claude.com/docs/en/cli-reference)（`--max-turns`、`--max-budget-usd`）
- [Session budgets（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/budgets)（金額の上限、`budget_reached`、再開）
- [Context windows（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/context-windows)（場所に数えるもの、前のターンの思考）、[Thinking context and caching（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/thinking/reference/context-and-caching)（思考が残るモデル、数え方と料金）と [Token counting（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/token-counting)
- [Glossary（Claude API Docs）](https://platform.claude.com/docs/en/about-claude/glossary)（`temperature` を 0 にしても、完全には決まらないこと）
- [Using the Messages API（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/working-with-messages)（`temperature` などが 400 エラーになること）
- [Rate limits（Claude API Docs）](https://platform.claude.com/docs/en/api/rate-limits)（キャッシュから読んだ分と ITPM）
- [Canarying Releases（Google、The Site Reliability Workbook）](https://sre.google/workbook/canarying-releases/)（カナリアの定義、量と期間、同時に比べること）、[Demystifying evals for AI agents（Anthropic Engineering）](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)（自動の評価の弱点、ほかの方法との組み合わせ）

| 項目 | 内容 |
|---|---|
| 最終確認日 | 2027 年 1 月 1 日 |
| 検証の状況 | 試験ガイドの出題目標と、公式ドキュメントの内容をもとに書いている。同じ文章を 2 回送る例と、先頭に時刻を入れる例は、2026 年 12 月 28 日に、`anthropic` 2.25.0 と `claude-haiku-4-5` で実行した結果。時刻を質問の側へ移す例は、12 月 29 日に、同じ環境で 1 回（送信は 2 回）実行した結果。これらの費用は、使用量と公式の単価から計算した。バッチにキャッシュを重ねるコードは、Python の SDK（0.125.0）に模擬の応答を返し、送る形だけを確かめた。1 時間の寿命とキャッシュ診断は、公式ドキュメントの説明で、動かしていない。KV キャッシュ表現が「計算した途中の結果」であることは、一般的な用語の意味で補った。向かない場面は、寿命と倍率からこのサイトで整理した。タスクバジェットの「書き方」のコードは、Python の SDK（0.125.0）に模擬の応答を返し、送る形とくり返しだけを確かめた。「バジェットなしと、ありを比べる」は、12 月 31 日に `claude-haiku-5-5` で、それぞれ 1 回実行した結果。ほかの費用の例は、公式の単価から計算したもので、実際には流していない |
| 確かめていない内容 | 「チェックポイント」という言葉の使い方は、試験ガイドにだけある。公式ドキュメントでは、途中に 2 つ目のブレークポイントを置く説明があるので、それと同じ意味と読んでいる。試験が、`temperature` を今の API のとおりに扱うか、前のモデルの説明で扱うかは分からない |
