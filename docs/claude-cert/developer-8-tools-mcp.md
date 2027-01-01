---
pageClass: sectioned-doc
sectionNumbers: true
outline: [2, 4]
---

# Developer 分野 8：ツールと MCP

[Claude Certified Developer – Foundations](./developer) の出題分野 8「ツールと MCP」の解説です。比重は 10%（採点される 60 問のうち約 6 問）です。

この分野は、[Architect – Foundations の分野 2](./architect-2-mcp) と多くが重なります。重なるところはそちらの節へリンクし、このページでは、Developer の試験で新しく要ることと、選び方をまとめます。

## この出題分野の目標

| 番号 | 出題目標 | 問われること |
|---|---|---|
| 8.1 | ツールの設計とレスポンスの整形 | 正しく呼ばれる定義、必要なだけの結果、エラー、だれが実行するか、承認 |
| 8.2 | MCP サーバーの開発と統合 | リソース、ツール、プロンプトの使い分け。通信方法と認証の選択 |
| 8.3 | 機能の提供手段の選択 | 組み込みのツール、独自のツール、Skills、MCP サーバーのどれにするか |

番号は、このサイトで付けたものです。

## 英語と日本語の用語

| 英語 | このサイトでの日本語 | 意味 |
|---|---|---|
| tool definition | ツールの定義 | 名前、説明、入力の形をまとめたもの |
| JSON Schema | JSON スキーマ | データの形を、JSON で書いた決まり |
| client tool / server tool | クライアントのツール / サーバーのツール | 自分のコードが実行するもの / Anthropic が実行するもの |
| response shaping | レスポンスの整形 | ツールの結果を、Claude に要る形と量に整えること |
| pagination | ページ分け | 結果を、少しずつ分けて返すこと |
| tool search | ツール検索 | 必要なツールの定義だけを、探して読み込むしくみ |
| programmatic tool calling | プログラムによるツール呼び出し | Claude が書いたコードの中から、ツールを呼ぶこと |
| MCP（Model Context Protocol） | MCP | AI のアプリと、外のツールやデータをつなぐ共通の決まり |
| output schema / structured content | 出力スキーマ / 構造化された結果 | MCP のツールが返す形の宣言 / その形に合わせた JSON の値 |
| tool annotations | ツールの注釈 | ツールの振る舞いを、クライアントに伝える任意の情報 |
| resource / prompt | リソース / プロンプト | MCP サーバーが出す、読むためのデータ / 決まった指示文 |
| transport | トランスポート、通信方法 | クライアントとサーバーの間で、メッセージを運ぶ方法 |
| stdio | 標準入出力 | 同じコンピューターで、プログラムを起動して文字でやり取りする方法 |
| Streamable HTTP | Streamable HTTP | ネットワーク越しに、HTTP でやり取りする方法 |
| OAuth | OAuth | パスワードを渡さずに、限られた権限のトークンを渡すしくみ |
| MCP connector | MCP コネクター | Messages API から、直接 MCP サーバーのツールを使う機能 |
| progressive disclosure | 段階的な読み込み | 名前と説明だけを先に見せ、中身は要るときに読ませること |

## 8.1 ツールの設計とレスポンスの整形

### 要点

- **説明が、いちばん効く。** 何をするか、いつ使うか、いつ使わないか、引数の意味、返らないものを、3〜4 文以上で書きます。
- **API をそのまま並べない。** 人の仕事の単位でまとめ、数を絞ります。
- **結果は、次の判断に要るものだけ。** 全部を返すと、文脈を使い、見落としも増えます。

説明の書き方と、似たツールの取り違えは、[Architect 2.1 ツールの説明と境界](./architect-2-mcp#_2-1-ツールの説明と境界) にあります。

### 定義の例

```json
{
  "name": "orders_search",
  "description": "注文を、顧客 ID と期間で探す。注文の状況や、最近の注文を聞かれたときに使う。返金の状況は含まない（refunds_get を使う）。新しい順に、最大 20 件の番号、日付、状況、合計額を返す。",
  "input_schema": {
    "type": "object",
    "properties": {
      "customer_id": {
        "type": "string",
        "description": "C- で始まる顧客 ID。例：C-10293"
      },
      "status": {
        "type": "string",
        "enum": ["open", "shipped", "cancelled"]
      },
      "page": { "type": "integer" }
    },
    "required": ["customer_id"],
    "additionalProperties": false
  },
  "strict": true
}
```

- 引数の名前は、`user` より `customer_id` のように、中身が分かるものにする。
- 選択肢が決まっているなら、`enum` で絞る。
- `strict: true` で、入力の形をスキーマに合わせる。正しい値を選ぶことまでは、保証しない。
- 形が複雑なら、`input_examples` で例を付ける。

### ツールの集まりを整える

| 困りごと | 直し方 |
|---|---|
| 似たツールが多く、選び間違える | まとめる。使う場面の違いを、説明に書く |
| いつも 3 つを続けて呼ぶ | 1 つのツールにまとめる |
| サービスが増え、名前がぶつかる | `github_`、`slack_` のような前置きを付ける |
| 数十個あり、定義だけで大きい | ツール検索で、必要なものだけ読み込む |

公式ドキュメントによると、使えるツールが 30〜50 個を超えると、正しく選ぶ力が落ちます。ツール検索では、`defer_loading: true` を付けた定義は、見つかるまで文脈に入りません。

### 結果の整え方

- **項目を絞る。** データベースの行を、そのまま返さない。
- **意味の分かる名前を返す。** 記号だけの内部の番号より、名前や、次の呼び出しに使える安定した ID。
- **量を抑える。** ページ分け、絞り込み、件数の上限を、既定で付ける。
- **切ったら、切ったと書く。** 「250 件のうち 20 件。期間で絞ると減らせます」のように、次の手を示す。
- **詳しさを選ばせる。** `concise` と `detailed` を引数で選べるようにする方法もある。
- **0 件は、成功として返す。** 失敗と区別がつかないと、Claude は要らないやり直しをします。

### エラーの返し方

`is_error`（MCP では `isError`）を付け、**何が悪く、どう直せばよいか**を書きます。

| 種類 | 返し方 |
|---|---|
| 入力の誤り | 「日付は YYYY-MM-DD で。受け取った値：12/3」 |
| 一時的な失敗 | ツールの中で、間を空けてやり直す。それでもだめなら、一時的だと書いて返す |
| 権限がない | やり直しても無駄だと書く。別の道（人に頼む）を示す |

内部の情報（スタックトレース、接続の文字列など）は返しません。詳しくは [Architect 2.2 構造化したエラー](./architect-2-mcp#_2-2-構造化したエラー) にあります。

#### 例外を捕まえたときも、結果を Claude に返す {#tool-failure-result}

##### 何が起きて困るのか

例外をログに書くだけにすると、**ツール 1 つの失敗で、エージェント全体が止まります**。ほかのツールの結果は取れているのに、Claude に届きません。利用者は、答えをもらえません。

<figure class="fig" id="fig-tool-failure" style="scroll-margin-top:140px">
<svg viewBox="0 0 360 384" role="img" aria-labelledby="fig-tool-failure-title" style="min-width:0;max-width:460px">
<title id="fig-tool-failure-title">2 つの山小屋の積雪を調べるときの流れ。Claude が 2 つの積雪を頼み、アプリが実行すると、北の小屋は 120 cm、南の小屋は時間切れになる。直す前は、北の小屋の結果だけを送るので、API が 400 エラーで断り、利用者に答えが出ない。直した後は、南の小屋の失敗も結果として送るので、Claude が失敗を知り、呼び直すか、残りの結果で答える</title>
<g class="fig-purple"><rect x="70" y="8" width="220" height="52" rx="8"/><text class="fig-th" x="180" y="25" text-anchor="middle" dominant-baseline="central">Claude が頼む</text><text class="fig-ts" x="180" y="43" text-anchor="middle" dominant-baseline="central">2 つの小屋の積雪</text></g>
<line class="fig-arr" x1="180" y1="60" x2="180" y2="80"/><path class="fig-head" d="M175 76 L180 84 L185 76"/>
<g class="fig-teal"><rect x="70" y="84" width="220" height="70" rx="8"/><text class="fig-th" x="180" y="101" text-anchor="middle" dominant-baseline="central">アプリが実行する</text><text class="fig-ts" x="180" y="119" text-anchor="middle" dominant-baseline="central">北の小屋：120 cm</text><text class="fig-ts" x="180" y="137" text-anchor="middle" dominant-baseline="central">南の小屋：時間切れ</text></g>
<line class="fig-arr" x1="92" y1="154" x2="92" y2="196"/><path class="fig-head" d="M87 192 L92 200 L97 192"/>
<line class="fig-arr" x1="268" y1="154" x2="268" y2="196"/><path class="fig-head" d="M263 192 L268 200 L273 192"/>
<text class="fig-ts" x="82" y="177" text-anchor="end" dominant-baseline="central">直す前</text>
<text class="fig-ts" x="278" y="177" text-anchor="start" dominant-baseline="central">直した後</text>
<g class="fig-amber"><rect x="8" y="200" width="168" height="52" rx="8"/><text class="fig-th" x="92" y="217" text-anchor="middle" dominant-baseline="central">足りない結果を送る</text><text class="fig-ts" x="92" y="235" text-anchor="middle" dominant-baseline="central">北の小屋だけ</text></g>
<g class="fig-teal"><rect x="184" y="200" width="168" height="52" rx="8"/><text class="fig-th" x="268" y="217" text-anchor="middle" dominant-baseline="central">失敗の結果も送る</text><text class="fig-ts" x="268" y="235" text-anchor="middle" dominant-baseline="central">北の小屋と、南の小屋</text></g>
<line class="fig-arr" x1="92" y1="252" x2="92" y2="272"/><path class="fig-head" d="M87 268 L92 276 L97 268"/>
<line class="fig-arr" x1="268" y1="252" x2="268" y2="272"/><path class="fig-head" d="M263 268 L268 276 L273 268"/>
<g class="fig-gray"><rect x="8" y="276" width="168" height="100" rx="8"/><text class="fig-th" x="92" y="299" text-anchor="middle" dominant-baseline="central">API が断る</text><text class="fig-ts" x="92" y="317" text-anchor="middle" dominant-baseline="central">400 エラー</text><text class="fig-ts" x="92" y="335" text-anchor="middle" dominant-baseline="central">利用者に</text><text class="fig-ts" x="92" y="353" text-anchor="middle" dominant-baseline="central">答えが出ない</text></g>
<g class="fig-purple"><rect x="184" y="276" width="168" height="100" rx="8"/><text class="fig-th" x="268" y="299" text-anchor="middle" dominant-baseline="central">Claude が選ぶ</text><text class="fig-ts" x="268" y="317" text-anchor="middle" dominant-baseline="central">呼び直すか、</text><text class="fig-ts" x="268" y="335" text-anchor="middle" dominant-baseline="central">取れないと断って、</text><text class="fig-ts" x="268" y="353" text-anchor="middle" dominant-baseline="central">残りの結果で答える</text></g>
</svg>
<figcaption>図 1　直す前と、直した後の流れ。違いは、失敗の結果も送るかどうか。</figcaption>
</figure>

##### だれが、だれに返すか

ツールが失敗したら、**アプリ**が「失敗した」という内容の `tool_result` を作り、次のリクエストで **Claude に**送ります。失敗したツールに、何かを返すのではありません。

履歴に足す 2 つのメッセージは、役割が違います。

- **`assistant`**：Claude の頼み（`tool_use`）です。返ってきた `content` を、変えずに足します。
- **`user`**：アプリが Claude に送るものです。ここに、結果（`tool_result`）を入れます。利用者の画面に表示するためのものではありません。

**なぜ、失敗の分も要るか**：Claude が出した `tool_use` 1 つにつき、成功でも失敗でも、`tool_result` が 1 つ要ります。例外をログに書くだけだと、その分が欠け、次のリクエストが 400 エラーになります。エラーの文には、`tool_use` ids were found without `tool_result` blocks immediately after とあります。

図の例を、コードで書きます。`get_snow_depth` は、山小屋の積雪を調べる、自分で書く関数です。`res` は、Claude の応答です。

##### 直す前：ログに書くだけ

```python
results = []
for block in res.content:
    if block.type != "tool_use":
        continue
    try:
        depth = get_snow_depth(
            **block.input
        )
        results.append({
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": depth,
        })
    except TimeoutError:
        # ログに書くだけ
        logging.exception("積雪の取得")
```

`tool_use` は 2 つなのに、`results` には 1 つしか入りません。

##### 直した後：失敗も `tool_result` にする

```python
results = []
for block in res.content:
    if block.type != "tool_use":
        continue
    try:
        depth = get_snow_depth(
            **block.input
        )
        results.append({
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": depth,
        })
    except TimeoutError:
        logging.exception("積雪の取得")
        # 失敗も、結果として Claude に返す
        results.append({
            "type": "tool_result",
            "tool_use_id": block.id,
            "is_error": True,
            "content":
                "時間切れで、積雪を"
                "取得できませんでした。"
                "1 回だけ呼び直せます。",
        })
```

`results` は 2 つになります。このあと、応答の `content` を変えずに `assistant` として足し、`results` を 1 つの `user` メッセージにまとめて送ります。

- **`tool_use_id`**：どの呼び出しの結果かを示します。失敗した呼び出しの `id` を入れます。
- **`is_error`**：失敗したことを示します。
- **`content`**：何が起きたかと、次にどうすればよいかを書きます。

**失敗したツールが、直るわけではありません。** Claude が失敗を知り、次のどちらかを選べるようになります。

- 同じツールを、呼び直す。
- 「南の小屋の値は取れなかった」と断って、残りの結果で答える。

想定していない例外でも、欠けると同じエラーになります。どの失敗でも、必ず 1 つ返るようにします。

##### 代わりにならない方法 {#tool-failure-non-fixes}

- **失敗した `tool_use` を、履歴から取り除く**：数は合いますが、応答の `content` を変えずに足すという公式の決まりに反します。Claude は失敗を知らないので、値がないことに触れずに答えるおそれがあります。
- **失敗を、文章で知らせる**：`text` は `tool_result` の代わりになりません。数は欠けたままです。
- **制限時間を延ばす**：時間切れの回数は減ります。失敗したときに結果が欠けるのは、同じです。

##### 呼び直しに、上限を付ける

失敗を受け取った Claude は、同じツールをもう一度呼ぶことがあります。失敗が続くと、くり返しが終わりません。**ループの回数に、コードで上限を付けます**。`content` に「1 回だけ」と書いても、必ず守られるとは限りません。

### だれが実行するか

| 種類 | スキーマを書くのは | 実行するのは | 例 |
|---|---|---|---|
| 自分で定義するツール | 自分 | 自分のコード | 注文の検索 |
| Anthropic が形を決めたツール | Anthropic | 自分のコード | `bash`、`text_editor`、`memory`、`computer` |
| サーバーのツール | Anthropic | Anthropic | [`web_search`](#web-search-domains)、`web_fetch`、`code_execution` |

**Claude 自身は、何も実行しません。** 出すのは、頼む内容（`tool_use`）だけです。自分のコードが実行するなら、入力の検査と権限の確認も、自分のコードの責任です。

### プログラムによるツール呼び出し {#programmatic-tool-calling}

**Claude が 1 回ずつツールを呼ぶ代わりに、Claude が書いたコードの中から、ツールを呼ばせる方法**です。用語の意味は、[用語集の「コードからのツール呼び出し」](./developer-glossary#code-execution-tool)にあります。

レンタサイクルの貸出所 50 か所について、先月の貸出記録を調べ、貸出の多い 3 か所を答えさせる場合で比べます。

<figure class="fig">
<svg viewBox="0 0 680 240" role="img" aria-labelledby="fig-direct-title">
<title id="fig-direct-title">直接呼ぶ構成。Anthropic の側にある Claude が、あなたのアプリにツールの呼び出しを頼む。アプリがツールを実行し、結果を全部返す。Claude のコンテキストには、質問と、結果 1 から結果 50 までの全部が入る</title>
<g class="fig-gray"><rect x="10" y="12" width="300" height="216" rx="10"/><text class="fig-th" x="26" y="32" dominant-baseline="central">Anthropic の側</text></g>
<g class="fig-purple"><rect x="40" y="50" width="240" height="164" rx="8"/><text class="fig-th" x="160" y="74" text-anchor="middle" dominant-baseline="central">Claude</text><text class="fig-ts" x="160" y="102" text-anchor="middle" dominant-baseline="central">コンテキストに入るもの</text><text class="fig-ts" x="160" y="124" text-anchor="middle" dominant-baseline="central">質問</text><text class="fig-ts" x="160" y="146" text-anchor="middle" dominant-baseline="central">結果 1 の全部</text><text class="fig-ts" x="160" y="168" text-anchor="middle" dominant-baseline="central">…</text><text class="fig-ts" x="160" y="190" text-anchor="middle" dominant-baseline="central">結果 50 の全部</text></g>
<g class="fig-teal"><rect x="520" y="84" width="144" height="82" rx="8"/><text class="fig-th" x="592" y="108" text-anchor="middle" dominant-baseline="central">あなたのアプリ</text><text class="fig-ts" x="592" y="136" text-anchor="middle" dominant-baseline="central">ツールを実行する</text></g>
<line class="fig-arr" x1="280" y1="108" x2="514" y2="108"/><path class="fig-head" d="M509 103 L518 108 L509 113"/>
<text class="fig-ts" x="415" y="94" text-anchor="middle" dominant-baseline="central">ツールを呼ぶ</text>
<line class="fig-arr" x1="520" y1="142" x2="286" y2="142"/><path class="fig-head" d="M291 137 L282 142 L291 147"/>
<text class="fig-ts" x="415" y="158" text-anchor="middle" dominant-baseline="central">結果を全部返す</text>
</svg>
<figcaption>図 2　直接呼ぶ構成。ツールの結果は、すべて Claude のコンテキストに入る。</figcaption>
</figure>

直接呼ぶと、50 か所分の記録が、すべて Claude のコンテキストに入ります。答えに要るのは、貸出所ごとの件数だけです。

<figure class="fig">
<svg viewBox="0 0 680 240" role="img" aria-labelledby="fig-ptc-title">
<title id="fig-ptc-title">コードから呼ぶ構成。Anthropic の側に、Claude と、コード実行のコンテナがある。Claude はコンテナにコードを渡す。コンテナのコードが、あなたのアプリにツールの呼び出しを頼む。アプリがツールを実行し、結果を全部コンテナに返す。コンテナのコードが結果を絞り込み、絞った結果だけを Claude に渡す。Claude のコンテキストには、質問、書いたコード、絞った結果だけが入る</title>
<g class="fig-gray"><rect x="10" y="12" width="442" height="216" rx="10"/><text class="fig-th" x="26" y="32" dominant-baseline="central">Anthropic の側</text></g>
<g class="fig-purple"><rect x="22" y="50" width="152" height="164" rx="8"/><text class="fig-th" x="98" y="74" text-anchor="middle" dominant-baseline="central">Claude</text><text class="fig-ts" x="98" y="102" text-anchor="middle" dominant-baseline="central">コンテキストに入るもの</text><text class="fig-ts" x="98" y="124" text-anchor="middle" dominant-baseline="central">質問</text><text class="fig-ts" x="98" y="146" text-anchor="middle" dominant-baseline="central">自分が書いたコード</text><text class="fig-ts" x="98" y="168" text-anchor="middle" dominant-baseline="central">絞った結果</text></g>
<g class="fig-gray"><rect x="274" y="50" width="164" height="164" rx="8"/><text class="fig-th" x="356" y="74" text-anchor="middle" dominant-baseline="central">コード実行のコンテナ</text><text class="fig-ts" x="356" y="102" text-anchor="middle" dominant-baseline="central">結果を全部受け取る</text><text class="fig-ts" x="356" y="124" text-anchor="middle" dominant-baseline="central">↓</text><text class="fig-ts" x="356" y="146" text-anchor="middle" dominant-baseline="central">コードで絞り込む</text></g>
<g class="fig-teal"><rect x="540" y="84" width="130" height="82" rx="8"/><text class="fig-th" x="605" y="108" text-anchor="middle" dominant-baseline="central">あなたのアプリ</text><text class="fig-ts" x="605" y="136" text-anchor="middle" dominant-baseline="central">ツールを実行する</text></g>
<line class="fig-arr" x1="174" y1="108" x2="268" y2="108"/><path class="fig-head" d="M263 103 L272 108 L263 113"/>
<text class="fig-ts" x="224" y="94" text-anchor="middle" dominant-baseline="central">コードを渡す</text>
<line class="fig-arr" x1="274" y1="142" x2="180" y2="142"/><path class="fig-head" d="M185 137 L176 142 L185 147"/>
<text class="fig-ts" x="224" y="158" text-anchor="middle" dominant-baseline="central">絞った結果だけ</text>
<line class="fig-arr" x1="438" y1="108" x2="534" y2="108"/><path class="fig-head" d="M529 103 L538 108 L529 113"/>
<text class="fig-ts" x="496" y="94" text-anchor="middle" dominant-baseline="central">ツールを呼ぶ</text>
<line class="fig-arr" x1="540" y1="142" x2="444" y2="142"/><path class="fig-head" d="M449 137 L440 142 L449 147"/>
<text class="fig-ts" x="496" y="158" text-anchor="middle" dominant-baseline="central">結果を全部</text>
</svg>
<figcaption>図 3　コードから呼ぶ構成。結果は、コンテナのコードが受け取る。ツールを実行する場所は、図 2 と同じく自分のアプリ。</figcaption>
</figure>

コードから呼ぶと、記録はコンテナの中のコードが受け取ります。コードが件数を数え、多い順の 3 か所だけを Claude に渡します。**コードが受け取った途中の結果は、Claude の入力トークンにも数えられません。**

#### 処理の流れ

<figure class="fig">
<svg viewBox="0 0 680 446" role="img" aria-labelledby="fig-ptcflow-title">
<title id="fig-ptcflow-title">コードからツールを呼ぶ処理の流れ。時間は上から下へ進む。1、Claude がコンテナにコードを渡す。2、コンテナのコードがアプリにツールの呼び出しを頼む。3、アプリがツールを実行する。4、アプリがコンテナに結果を返す。2 から 4 は、必要な回数だけくり返す。5、コンテナのコードが結果を絞り込む。6、絞り込んだ結果だけが Claude に渡る。7、Claude の回答がアプリに届く</title>
<line class="fig-life" x1="90" y1="52" x2="90" y2="436"/><line class="fig-life" x1="330" y1="52" x2="330" y2="436"/><line class="fig-life" x1="570" y1="52" x2="570" y2="436"/>
<rect class="fig-life" x="246" y="112" width="418" height="148" rx="8" fill="none"/>
<g class="fig-purple"><rect x="20" y="14" width="140" height="38" rx="8"/><text class="fig-th" x="90" y="33" text-anchor="middle" dominant-baseline="central">Claude</text></g>
<g class="fig-gray"><rect x="240" y="14" width="180" height="38" rx="8"/><text class="fig-th" x="330" y="33" text-anchor="middle" dominant-baseline="central">コード実行のコンテナ</text></g>
<g class="fig-teal"><rect x="500" y="14" width="140" height="38" rx="8"/><text class="fig-th" x="570" y="33" text-anchor="middle" dominant-baseline="central">あなたのアプリ</text></g>
<line class="fig-arr" x1="90" y1="92" x2="324" y2="92"/><path class="fig-head" d="M319 87 L328 92 L319 97"/>
<text class="fig-ts" x="210" y="78" text-anchor="middle" dominant-baseline="central">① コードを渡す</text>
<text class="fig-ts" x="450" y="126" text-anchor="middle" dominant-baseline="central">必要な回数だけ、くり返す</text>
<line class="fig-arr" x1="330" y1="166" x2="564" y2="166"/><path class="fig-head" d="M559 161 L568 166 L559 171"/>
<text class="fig-ts" x="450" y="152" text-anchor="middle" dominant-baseline="central">② ツールを呼ぶ（tool_use）</text>
<g class="fig-teal"><rect x="510" y="178" width="120" height="28" rx="8"/><text class="fig-ts" x="570" y="192" text-anchor="middle" dominant-baseline="central">③ 実行する</text></g>
<line class="fig-arr" x1="570" y1="242" x2="336" y2="242"/><path class="fig-head" d="M341 237 L332 242 L341 247"/>
<text class="fig-ts" x="450" y="228" text-anchor="middle" dominant-baseline="central">④ 結果を返す（tool_result）</text>
<g class="fig-gray"><rect x="270" y="282" width="120" height="30" rx="8"/><text class="fig-ts" x="330" y="297" text-anchor="middle" dominant-baseline="central">⑤ 絞り込む</text></g>
<line class="fig-arr" x1="330" y1="350" x2="96" y2="350"/><path class="fig-head" d="M101 345 L92 350 L101 355"/>
<text class="fig-ts" x="210" y="336" text-anchor="middle" dominant-baseline="central">⑥ 絞り込んだ結果だけ</text>
<line class="fig-arr" x1="90" y1="406" x2="564" y2="406"/><path class="fig-head" d="M559 401 L568 406 L559 411"/>
<text class="fig-ts" x="210" y="392" text-anchor="middle" dominant-baseline="central">⑦ 回答</text>
</svg>
<figcaption>図 4　処理の流れ。②〜④ の間、Claude は動かず、結果はコンテキストに入らない。</figcaption>
</figure>

- コードがツールを呼ぶと、コードは一時停止し、API が `tool_use` を返します。
- **ツールを実行するのは、今までどおり自分のアプリです。** コンテナが、自分のデータベースなどに直接つながるのではありません。
- `tool_result` を送ると、コードが続きから動きます。減るのは、**Claude が結果を読んで次を考える回数**です。アプリと API のやり取りがなくなるのではありません。

#### 書き方

リクエストに、コード実行ツールを加え、コードから呼ばせたいツールに `allowed_callers` を付けます。

```python
tools = [
    {"type": "code_execution_20260120", "name": "code_execution"},
    {
        "name": "get_rentals",
        "description": (
            "貸出所 1 か所の、先月の貸出記録を返す。"
            "結果は JSON の配列。各要素は date（YYYY-MM-DD）と"
            " minutes（貸した分数、整数）を持つ。"
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "station_id": {
                    "type": "string",
                    "description": "貸出所の ID。例：S01",
                }
            },
            "required": ["station_id"],
        },
        "allowed_callers": ["code_execution_20260120"],
    },
]
```

`description` に、**結果の形**を詳しく書きます。Claude は、これを読んで、結果を処理するコードを書くからです。

| `allowed_callers` の値 | 意味 |
|---|---|
| `["direct"]` | Claude が直接呼ぶ。**書かないときは、これになる** |
| `["code_execution_20260120"]` | コードの中からだけ呼ぶように、Claude を導く |
| `["direct", "code_execution_20260120"]` | どちらでも呼べる |

公式ドキュメントは、両方を書くより、**ツールごとにどちらか一方を選ぶ**ことを勧めています。どう使うツールかが、Claude にはっきり伝わるからです。

Claude が書くコードは、たとえば次の形です。自分で書くのではなく、コンテナの中で動くものです。

```python
import asyncio
import json


async def count(station_id):
    rows = json.loads(await get_rentals({"station_id": station_id}))
    return station_id, len(rows)


stations = [f"S{n:02}" for n in range(1, 51)]
totals = await asyncio.gather(*[count(s) for s in stations])
top = sorted(totals, key=lambda x: x[1], reverse=True)[:3]
print(top)
```

最後の `print` で出したものだけが、Claude に渡ります。

アプリの側は、`stop_reason` が `tool_use` の間、ツールを実行して結果を返します。

```python
messages = [
    {"role": "user", "content": "S01 から S50 の貸出所のうち、先月の貸出が多い 3 か所は？"}
]
params = {"model": "claude-opus-5-6", "max_tokens": 4096, "tools": tools}
response = client.messages.create(messages=messages, **params)

while response.stop_reason == "tool_use":
    results = [
        {
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": get_rentals(**block.input),  # 自分のアプリの関数
        }
        for block in response.content
        if block.type == "tool_use"
    ]
    messages.append({"role": "assistant", "content": response.content})
    messages.append({"role": "user", "content": results})
    if response.container:
        params["container"] = response.container.id
    response = client.messages.create(messages=messages, **params)
```

- **`container` に、前のレスポンスのコンテナの ID を入れます。** コードが結果を待っているときは必須で、ないとリクエストが拒否されます。
- 結果を返すメッセージには、**`tool_result` だけ**を入れます。文章を足すとエラーになります。待っている呼び出しがいくつもあれば、全部の結果を 1 つのメッセージで返します。
- `tools` は、最初と同じものを送ります。
- `tool_result` の中身は、文字列か `text` のブロックにします。画像や書類は返せません。

#### 向く場面と、向かない場面

| 向く | 向かない |
|---|---|
| 多くの対象に、同じ照会をする（20 件の検索、50 か所の確認など） | **前の結果を Claude が読んで考えないと、次の呼び出しが決まらない** |
| 大きな結果を、絞り込む、数える、合計する | 呼び出しが少なく、結果も小さい |
| 検索をくり返し、結果をふるい分ける | 呼び出しと呼び出しの間に、利用者の確認が要る |

コンテナの起動と、コードを書く分の手間がかかるので、減らせる量が小さいと、かえって費用が増えることがあります。迷うときは、実際のリクエストの一部で、`allowed_callers` がある場合とない場合の入力トークンを比べます。比べ方は、[下の例](#run-ptc)で示します。

「前の結果で次が変わる」だけなら、向かないとは限りません。「在庫が 0 なら次の店を調べる」のように、**コードの `if` で書ける判断**は、コードの中で済みます。向かないのは、Claude が内容を読んで考える必要がある場合です。

#### 直接呼ぶ場合と、コードから呼ぶ場合を、動かして比べる {#run-ptc}

図書室の棚 1〜8 について、先月の貸出の記録を調べ、貸出の件数が最も多い棚を答えさせます。記録は、貸出 1 件が 1 要素の JSON で、8 つの棚の合計は 708 件、23,364 文字です。正しい答えは、棚 4 の 118 件です。

同じ質問を、2 つの方法で実際の API に送りました。モデルは、どちらも `claude-haiku-5-5` です。Claude Haiku 4.5 は、コードからのツール呼び出しに対応していません。

##### 2 つのコードの違いは、2 か所 {#run-ptc-code}

**直接呼ぶ場合**（`direct.py`）の全体です。

```python
import json

import anthropic

QUESTION = (
    "棚 1 から棚 8 のうち、先月の貸出の件数が最も多い棚はどれですか。"
    "8 つの棚を同時に調べて、棚の番号と件数だけを短く答えてください。"
)

# 棚ごとの貸出の件数。この件数分の記録を作る
COUNTS = {1: 83, 2: 97, 3: 71, 4: 118, 5: 64, 6: 109, 7: 90, 8: 76}

# Claude に渡すツールの説明
FIND_LOANS = {
    "name": "get_loans",
    "description": (
        "棚 1 つ分の、先月の貸出の記録を返す。結果は JSON の配列で、"
        "1 つの要素が貸出 1 件。各要素は book_id（文字列）と days（貸した日数、整数）を持つ。"
    ),
    "input_schema": {
        "type": "object",
        "properties": {"shelf": {"type": "integer", "description": "棚の番号。1 から 8"}},
        "required": ["shelf"],
    },
}

client = anthropic.Anthropic()


# ツールの本体：棚 1 つ分の貸出の記録を返す
def get_loans(shelf):
    rows = [
        {"book_id": f"B{shelf}{i:03}", "days": i * 7 % 14 + 1} for i in range(COUNTS[shelf])
    ]
    return json.dumps(rows)


def run(tools):
    messages = [{"role": "user", "content": QUESTION}]
    extra = {}
    total_in = total_out = 0

    for number in range(1, 13):  # 送信は最大 12 回
        response = client.messages.create(
            model="claude-haiku-5-5", max_tokens=4000, tools=tools, messages=messages, **extra
        )
        usage = response.usage
        total_in += usage.input_tokens
        total_out += usage.output_tokens
        print(f"--- 送信 {number} 回目：入力 {usage.input_tokens}、出力 {usage.output_tokens}")

        results = []
        for b in response.content:
            if b.type == "server_tool_use":
                print("Claude が書いたコード:")
                print(b.input.get("code", b.input))
            elif b.type == "code_execution_tool_result":
                print("コードが Claude に渡した結果:", getattr(b.content, "stdout", b.content))
            elif b.type == "tool_use":
                content = get_loans(**b.input)  # ツールを動かすのは、どちらの方法でも自分のアプリ
                caller = b.caller.type if b.caller else "direct"
                print(f"呼び出し: 棚 {b.input['shelf']}（呼んだのは {caller}）→ {len(content)} 文字")
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": content})
            elif b.type == "text":
                print("Claude の文章:", b.text)

        if response.stop_reason != "tool_use":
            print("stop_reason:", response.stop_reason)
            break
        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": results})
        if response.container:
            extra["container"] = response.container.id  # 同じコンテナで続きを動かす

    best = max(COUNTS, key=COUNTS.get)
    print(f"正しい答え: 棚 {best}、{COUNTS[best]} 件")
    print("入力の合計:", total_in)
    print("出力の合計:", total_out)
    # Haiku 5.5 の料金（100 万トークンあたり）：入力 0.1、出力 0.5 ドル
    print(f"費用の計算（ドル）: {(total_in * 0.1 + total_out * 0.5) / 1_000_000:.6f}")


if __name__ == "__main__":
    run([FIND_LOANS])
```

**コードから呼ぶ場合**（`from_code.py`）は、`tools` だけを変えます。コード実行ツールを足し、`get_loans` に `allowed_callers` を付けます。質問、ツールの本体、送信の処理は同じです。

```python
from direct import FIND_LOANS, run  # 質問、ツールの本体、送信の処理は direct.py と同じ

TOOLS = [
    # 【違い 1】コード実行ツールを足す
    {"type": "code_execution_20260120", "name": "code_execution"},
    # 【違い 2】get_loans を、コードの中から呼ぶように指定する
    {**FIND_LOANS, "allowed_callers": ["code_execution_20260120"]},
]

if __name__ == "__main__":
    run(TOOLS)
```

##### 実行した結果 {#run-ptc-output}

直接呼ぶ場合：

```text
--- 送信 1 回目：入力 524、出力 379
呼び出し: 棚 1（呼んだのは direct）→ 2739 文字
呼び出し: 棚 2（呼んだのは direct）→ 3201 文字
呼び出し: 棚 3（呼んだのは direct）→ 2343 文字
呼び出し: 棚 4（呼んだのは direct）→ 3894 文字
呼び出し: 棚 5（呼んだのは direct）→ 2112 文字
呼び出し: 棚 6（呼んだのは direct）→ 3597 文字
呼び出し: 棚 7（呼んだのは direct）→ 2970 文字
呼び出し: 棚 8（呼んだのは direct）→ 2508 文字
--- 送信 2 回目：入力 13869、出力 386
Claude の文章: **棚 4** が最も多く、貸出件数は **118 件**です。
stop_reason: end_turn
正しい答え: 棚 4、118 件
入力の合計: 14393
出力の合計: 765
費用の計算（ドル）: 0.001822
```

コードから呼ぶ場合：

```text
--- 送信 1 回目：入力 4262、出力 150
Claude が書いたコード:
import json, asyncio
async def main():
    res = await asyncio.gather(*[get_loans({"shelf": i}) for i in range(1, 9)])
    counts = {}
    for i, r in enumerate(res, 1):
        counts[i] = len(json.loads(r))
    print(counts)
await main()
呼び出し: 棚 6（呼んだのは code_execution_20260120）→ 3597 文字
呼び出し: 棚 7（呼んだのは code_execution_20260120）→ 2970 文字
呼び出し: 棚 5（呼んだのは code_execution_20260120）→ 2112 文字
呼び出し: 棚 3（呼んだのは code_execution_20260120）→ 2343 文字
呼び出し: 棚 4（呼んだのは code_execution_20260120）→ 3894 文字
呼び出し: 棚 1（呼んだのは code_execution_20260120）→ 2739 文字
呼び出し: 棚 2（呼んだのは code_execution_20260120）→ 3201 文字
呼び出し: 棚 8（呼んだのは code_execution_20260120）→ 2508 文字
--- 送信 2 回目：入力 4476、出力 28
コードが Claude に渡した結果: {1: 83, 2: 97, 3: 71, 4: 118, 5: 64, 6: 109, 7: 90, 8: 76}

Claude の文章: 棚 4 が最も多く、先月の貸出件数は 118 件です。
stop_reason: end_turn
正しい答え: 棚 4、118 件
入力の合計: 8738
出力の合計: 178
費用の計算（ドル）: 0.000963
```

どちらも、正しい答えを返しました。送信の回数も、どちらも 2 回です。

##### 記録の届け先が違う {#run-ptc-destination}

`get_loans` を動かしたのは、どちらも自分のアプリです。返した記録も同じです。違うのは、**記録がどこへ届くか**です。

- **直接呼ぶ場合**：8 つの棚の記録が、すべて Claude の入力に入ります。Claude が記録を読んで、件数を数えます。
- **コードから呼ぶ場合**：記録は、コンテナの中のコードに渡ります。Claude に渡ったのは、コードが出力した `{1: 83, 2: 97, …}` の 1 行だけです。

##### トークンと費用を比べる {#run-ptc-cost}

| | 直接呼ぶ | コードから呼ぶ |
|---|---|---|
| 送信 1 回目の入力 | **524** | 4,262 |
| 送信 2 回目の入力 | 13,869 | **4,476** |
| 入力の合計 | 14,393 | **8,738** |
| 出力の合計 | 765 | **178** |
| 費用（ドル） | 0.001822 | **0.000963** |

- **1 回目の入力は、コードから呼ぶほうが 3,738 多くなりました。** コード実行ツールと `allowed_callers` を加えた分です。
- **2 回目の送信で増えた入力は、13,345 と 214 です。** 直接呼ぶ場合は、ここで記録が全部入ります。
- **この題材と、この記録の量では、入力の合計は約 39%、費用は約 47% 減りました。** 減る割合は、記録の量や呼び出しの数で変わります。

コードから呼ぶ場合は、もう 1 回実行しました。Claude が書いたコードは 1 回目と違い、入力の合計は 8,769、出力の合計は 209、費用は 0.000981 ドルでした。答えは同じです。

費用は、Claude Haiku 5.5 の料金（100 万トークンあたり、入力 0.1 ドル、出力 0.5 ドル）で計算した値で、コンテナの利用時間は含みません。

ツールの結果が小さければ、1 回目に増える分を取り戻せず、コードから呼ぶほうが高くなることがあります。これは公式の説明と上の数字からの見立てで、小さい結果での比較は実行していません。

#### 制限

- **MCP コネクターのツールは、コードから呼べません。**
- **`strict: true` のツールには使えません。**
- **`tool_choice` で、コードからの呼び出しを強制することはできません。** `allowed_callers` に `direct` がないツールを `tool_choice` で名指しすると、400 エラーになります。
- **`allowed_callers` は、安全の境界ではありません。** Claude を導く指定で、直接の呼び出しを API が必ず止めるものではありません。アプリは、直接の呼び出しが来ても正しく扱えるようにし、権限と承認の確認は、ツールを実行するコードで行います。
- **コードが結果を待つのは、約 4 分までです。** 過ぎると、コードの中で `TimeoutError` になります。時間のかかる処理は、小さく分けます。レスポンスの `expires_at` は、この期限ではありません。

#### 似た方法との見分け方

| 方法 | すること | ツールの結果とコンテキスト |
|---|---|---|
| 並列のツール呼び出し | 1 回の応答で、複数のツールを頼む | 往復は減る。**結果は全部入る** |
| MCP | ツールを提供し、共有するための決まり | つなぎ方が変わるだけで、**結果の量は変わらない** |
| ツールの結果の消去（コンテキスト編集、ベータ） | 会話が長くなったとき、古い結果を取り除く | 一度入り、Claude が**読んだあとで消す** |
| プログラムによるツール呼び出し | コードが結果を受け取り、処理する | Claude が**読む前に絞り込む** |

ツールの側で結果を小さくできるなら、それが先です（「結果の整え方」）。たとえば、貸出の件数だけを返すツールを作れば、コードで数える必要はありません。プログラムによる呼び出しは、いろいろな絞り方が要るときや、ツールを変えられないときに使います。

### 承認の入れ方

- 読むだけのツールは、そのまま実行する。
- 取り消せないもの、外に出るものは、実行の前に人へ見せ、許可を待つ。**実際の引数**（金額、宛先）を見せる。
- 断られたら、その理由を `tool_result` で返す。結果を返さないと、次のリクエストがエラーになる。
- 「下書きを作る」と「送る」を、別のツールに分ける方法もある。

「このツールの前に、必ず確認してください」と説明に書くだけでは、承認になりません。実行する側のコードで止めます。

### 試験での見分け方

1. 「違うツールを呼ぶ」→ まず説明。モデルを替えるのは、そのあと。
2. 「結果が大きすぎる」→ ツールの側で減らす。大きな窓のモデルではない。
3. 「エラーのあと、同じ呼び出しをくり返す」→ エラーの文に、直し方がない。「ツールが失敗した次のリクエストで 400 になる」→ [失敗の分の `tool_result` が欠けている](#tool-failure-result)。
4. 「承認が必ず要る」→ 実行するコードで止める選択肢。
5. 「多くの対象を照会し、要るのは集計だけ」→ プログラムによるツール呼び出し。「1 つ読んでから、次を考える」→ 直接呼ぶ。

### 紛らわしいもの

- **`strict` と `tool_choice`**：`strict` は入力の形、`tool_choice` は呼ぶかどうか、どれを呼ぶかを決めます（[Architect 2.3](./architect-2-mcp#_2-3-ツールの振り分けと-tool-choice)）。
- **エラーと、0 件**：0 件は、正しく調べた結果です。

## 8.2 MCP サーバーの開発と統合

### 要点

- **3 つの出し方は、だれが使うかを決めるかで選ぶ。** ツールは Claude、リソースはアプリ、プロンプトは利用者です。
- **同じコンピューターなら stdio、離れた場所や大勢なら HTTP。**
- **認証は、通信方法で変わる。** HTTP は OAuth、stdio は環境変数です。

### ツール、リソース、プロンプト

| | ツール | リソース | プロンプト |
|---|---|---|---|
| 使うと決めるのは | Claude | アプリ | 利用者 |
| 向いているもの | 操作、条件で変わる検索 | 決まった資料、一覧、表の定義 | よく使う指示文 |
| 例 | チケットを作る | 製品の一覧 | 「この障害の報告書を書く」 |

作って確かめる手順は、[Architect 分野 2 の「MCP の 3 つの基本要素」](./architect-2-mcp#mcp-の-3-つの基本要素) と、そのページの「実際にやってみる」にあります。

### ツールの結果を、プログラムにも読める形で返す {#structured-tool-result}

MCP のツールの結果は、Claude が読むだけとは限りません。画面に表を出すアプリのように、プログラムが値を取り出すこともあります。文章だけの結果では、書き方が少し変わるだけで、値を取り出せなくなります。

そこで、**返す形を前もって宣言し、その形の JSON を返します。**

#### 5 つの項目の役割 {#structured-result-terms}

ツールの定義に書くもの：

- **`inputSchema`**：ツールが**受け取る**引数の形です。
- **`outputSchema`**：ツールが**返す**値の形の宣言です。書くかどうかは任意です。

ツールの結果に入るもの：

- **`content`**：文章や画像などのブロックの並びです。
- **`structuredContent`**：JSON の値です。プログラムが、項目の名前で取り出せます。
- **`isError`**：ツールの実行が失敗したことを表す印です。`true` なら失敗です。

#### 宣言したら、守ること {#output-schema-rules}

- **サーバーは、宣言した形に合う `structuredContent` を返さなければなりません**（仕様の MUST）。
- クライアントは、受け取った値が宣言に合うかを検証することが勧められています（SHOULD）。
- `structuredContent` を返すツールは、同じ JSON を文字列にして、`content` にも入れることが勧められています（SHOULD）。`structuredContent` を読まない、前からあるクライアントのためです。

#### 直す前と、直した後 {#structured-before-after}

港の名前から、次の満潮を調べるツールで比べます。`outputSchema` では、`port` と `time` が文字列、`height_cm` が整数で、3 つとも必須だと宣言しています。

直す前（宣言に合わない）：

```json
{
  "content": [
    { "type": "text", "text": "みさき港の次の満潮は14時20分、潮位は182cmです" }
  ],
  "isError": false
}
```

直した後：

```json
{
  "content": [
    {
      "type": "text",
      "text": "{\"port\":\"みさき港\",\"time\":\"14:20\",\"height_cm\":182}"
    }
  ],
  "structuredContent": {
    "port": "みさき港",
    "time": "14:20",
    "height_cm": 182
  },
  "isError": false
}
```

直す前は、文章としては正しくても、`structuredContent` がないので決まりに反します。`content` の文章を JSON に変えるだけでも足りません。

#### 必須なのに、エラーにならないことがある {#output-schema-not-checked}

直す前のような結果を返しても、何のエラーも出ないことがあります。

仕様の MUST は、**サーバーを作る人が守る決まり**です。書いてあるだけでは、違反は止まりません。違反が見つかるのは、サーバーの側か受け取る側のプログラムが、結果を宣言と照らして検証したときです。受け取る側の検証は SHOULD（勧められている）なので、検証しない相手には、そのまま通ります。

原因と、見え方を分けて考えます。

- **不具合の原因は、人のミスです。** 宣言（`outputSchema`）だけを書き、そのとおりに返すコード（`structuredContent`）を書いていません。
- **気づけないのは、決まりだけではミスを止められないからです。** 検証しない相手では、不具合が見えないまま残ります。エラーが出ないことは、正しく返している証拠にはなりません。
- **防ぐには、1 つの型から、宣言と結果の両方を SDK に作らせます。** 別々に書かないので、片方だけを書き忘れることがなくなります。次の書き方です。

#### 戻り値に型を付けると、SDK が作る {#typed-tool-result}

Python の SDK では、戻り値に Pydantic の型を付けます。Pydantic は、データの形をクラスで書き、値が合うかを確かめるライブラリです。

```python
from mcp.server import MCPServer
from pydantic import BaseModel, Field

mcp = MCPServer("tide-info")


class HighTide(BaseModel):
    port: str = Field(description="港の名前")
    time: str = Field(description="満潮の時刻（HH:MM）")
    height_cm: int = Field(description="潮位（cm）")


@mcp.tool()
def get_high_tide(port: str) -> HighTide:
    """港の名前から、今日の次の満潮の時刻と潮位を調べる。"""
    return HighTide(port=port, time="14:20", height_cm=182)


if __name__ == "__main__":
    mcp.run()
```

`-> HighTide` が、返す形の宣言です。SDK は、ここから次の 3 つを作ります。

1. ツールの定義の `outputSchema`
2. 結果の `structuredContent`
3. 同じ JSON を文字列にした `content`

値は、説明のための固定の値です。SDK の 1.x では、`MCPServer` の代わりに `mcp.server.fastmcp` の `FastMCP` を使います。

#### 合わない結果を返すと、どうなるか {#output-schema-mismatch}

宣言はそのままで、返す結果だけを変えて動かしました。止まる場所は、SDK の版で違います。

**型を付けたツール**

- どちらの版でも、`structuredContent` と `content` の両方が返りました。

**文章だけを返したとき**

- **2.4.1 の `MCPServer`**：サーバーの側で止まりました。クライアントに届いたのは、`isError: true` と「Error executing tool get_high_tide」です。
- **1.30.0 のクライアント**（低レベルのサーバーから、検証せずに返した結果を受け取る）：クライアントの側で例外になりました。

```text
Tool get_high_tide has an output schema but did not return structured content
```

**`height_cm` に「高い」という文字列を入れたとき**

- **2.4.1 の `MCPServer`**：文章だけのときと同じ結果でした。詳しい理由は、サーバーの記録にだけ出ました。
- **1.30.0 のクライアント**：例外になりました。

```text
Invalid structured content returned by tool get_high_tide: '高い' is not of type 'integer'
```

検証で分かるのは、形が合うかどうかだけです。潮位の 182 が正しいかは、分かりません。

#### Claude Code と Agent SDK での扱い {#structured-content-support}

`structuredContent` を返しても、Claude に何が届くかは、つなぐ側で変わります。

- **Claude Code**：MCP サーバーが返した `structuredContent` を受け取れます。
- **Agent SDK の TypeScript の `tool()`**：`structuredContent` を返せます。**そのとき、`content` の文章は Claude に届きません。** 届くのは、`structuredContent` の JSON と、`content` の画像とリソースです。Claude に読ませたい説明は、JSON の項目に入れます。
- **Agent SDK の Python の `@tool`**：`structuredContent` を渡せません。渡るのは `content` と `is_error` だけです。必要なら、独立した MCP サーバーとして作り、つなぎます。

#### 名前の似た 3 つを見分ける {#similar-structured-names}

- **`output_config.format`**：**Claude が書く答え**の形を指定します。Messages API のリクエストに書きます。
- **`structured_output`**：**Agent SDK と `claude -p` の結果**が入る場所です。検証を通った、エージェントの最後の答えが入ります。
- **`structuredContent`**：**MCP サーバーのツールの結果**が入る場所です。作るのは Claude ではなく、サーバーのコードです。

どれか 1 つを設定しても、ほかの形は決まりません。はじめの 2 つが何を保証するかは、[分野 2 の「形の指定は、どこまで結果を保証するか」](./developer-2-integration#schema-guarantee)にあります。

### ツールの一覧が変わったことを、クライアントに知らせる {#tools-list-changed}

MCP サーバーのツールは、動いている間に増えたり減ったりすることがあります。クライアントは、前に受け取った一覧を使い続けるので、サーバーが変化を知らせ、クライアントが一覧を取り直します。以下は、仕様の 2026 年 7 月 28 日の版の決まりです。

#### 流れ {#list-changed-flow}

<figure class="fig" id="fig-list-changed" style="scroll-margin-top:140px">
<svg viewBox="0 0 360 560" role="img" aria-labelledby="fig-list-changed-title" style="min-width:0;max-width:460px">
<title id="fig-list-changed-title">ツールの一覧が変わったときの流れ。時間は上から下へ進む。1、クライアントが server/discover を送る。2、サーバーが listChanged が true だと答える。3、クライアントが tools/list を送る。4、サーバーが今のツールの一覧を返す。5、クライアントが subscriptions/listen を送り、知らせを受け取る接続を開く。6、サーバーが受け付けたと返す。7、サーバーでツールが増える。8、サーバーが一覧が変わったという通知を送る。9、クライアントが tools/list を送り直す。10、サーバーが新しい一覧を返す</title>
<line class="fig-life" x1="80" y1="50" x2="80" y2="548"/><line class="fig-life" x1="280" y1="50" x2="280" y2="548"/>
<g class="fig-purple"><rect x="10" y="12" width="140" height="38" rx="8"/><text class="fig-th" x="80" y="31" text-anchor="middle" dominant-baseline="central">クライアント</text></g>
<g class="fig-teal"><rect x="210" y="12" width="140" height="38" rx="8"/><text class="fig-th" x="280" y="31" text-anchor="middle" dominant-baseline="central">MCP サーバー</text></g>
<line class="fig-arr" x1="84" y1="92" x2="270" y2="92"/><path class="fig-head" d="M265 87 L274 92 L265 97"/>
<text class="fig-ts" x="180" y="78" text-anchor="middle" dominant-baseline="central">① server/discover</text>
<line class="fig-arr" x1="276" y1="136" x2="90" y2="136"/><path class="fig-head" d="M95 131 L86 136 L95 141"/>
<text class="fig-ts" x="180" y="122" text-anchor="middle" dominant-baseline="central">② listChanged: true</text>
<line class="fig-arr" x1="84" y1="188" x2="270" y2="188"/><path class="fig-head" d="M265 183 L274 188 L265 193"/>
<text class="fig-ts" x="180" y="174" text-anchor="middle" dominant-baseline="central">③ tools/list</text>
<line class="fig-arr" x1="276" y1="232" x2="90" y2="232"/><path class="fig-head" d="M95 227 L86 232 L95 237"/>
<text class="fig-ts" x="180" y="218" text-anchor="middle" dominant-baseline="central">④ 今の一覧</text>
<line class="fig-arr" x1="84" y1="284" x2="270" y2="284"/><path class="fig-head" d="M265 279 L274 284 L265 289"/>
<text class="fig-ts" x="180" y="270" text-anchor="middle" dominant-baseline="central">⑤ subscriptions/listen</text>
<line class="fig-arr" x1="276" y1="328" x2="90" y2="328"/><path class="fig-head" d="M95 323 L86 328 L95 333"/>
<text class="fig-ts" x="180" y="314" text-anchor="middle" dominant-baseline="central">⑥ 受け付けた</text>
<g class="fig-amber"><rect x="210" y="350" width="140" height="30" rx="8"/><text class="fig-ts" x="280" y="365" text-anchor="middle" dominant-baseline="central">⑦ ツールが増える</text></g>
<line class="fig-arr" x1="276" y1="424" x2="90" y2="424"/><path class="fig-head" d="M95 419 L86 424 L95 429"/>
<text class="fig-ts" x="180" y="410" text-anchor="middle" dominant-baseline="central">⑧ 一覧が変わった（通知）</text>
<line class="fig-arr" x1="84" y1="476" x2="270" y2="476"/><path class="fig-head" d="M265 471 L274 476 L265 481"/>
<text class="fig-ts" x="180" y="462" text-anchor="middle" dominant-baseline="central">⑨ tools/list を送り直す</text>
<line class="fig-arr" x1="276" y1="520" x2="90" y2="520"/><path class="fig-head" d="M95 515 L86 520 L95 525"/>
<text class="fig-ts" x="180" y="506" text-anchor="middle" dominant-baseline="central">⑩ 新しい一覧</text>
</svg>
<figcaption>図 5　ツールの一覧が変わったときの流れ。通知は「変わった」と知らせるだけで、新しい一覧は、クライアントが取りに行く。</figcaption>
</figure>

- **①②**：クライアントが、`server/discover` で、サーバーにできることを聞きます。サーバーは、答えの `tools` の中に `"listChanged": true` と書きます。
- **③④**：クライアントは、`tools/list` で一覧を取ります。
- **⑤⑥**：クライアントは、`subscriptions/listen` で、知らせを受け取るための接続を開きます。`"toolsListChanged": true` と書いて、欲しい知らせの種類を指定します。サーバーは、頼まれていない種類の通知を送ってはいけません。
- **⑦⑧**：一覧が変わると、サーバーは `notifications/tools/list_changed` を送ります。
- **⑨⑩**：クライアントは、`tools/list` を送り直して、新しい一覧を受け取ります。

#### 宣言と通知は、役割が違う {#declare-and-notify}

- **宣言（`listChanged: true`）**：「変わったら知らせる機能がある」という、前もっての約束です。書いただけでは、いつ変わったかは伝わりません。
- **通知（`notifications/tools/list_changed`）**：「今、変わった」という知らせです。**新しいツールの定義は入っていません。**

どちらか一方では足りません。仕様は、宣言したサーバーが、接続を開いているクライアントに通知を送ることを、「すべき（SHOULD）」としています。「しなければならない（MUST）」ではないので、使うサーバーが実際に送るかは、別に確かめます。

#### 通知の代わりにならない方法 {#list-changed-wrong-ways}

- **通知に、新しいツールの定義を入れる**：決まりにない項目なので、クライアントが読むとは限りません。定義を渡すのは、`tools/list` の役目です。
- **接続ごとに、`tools/list` の結果を変える**：仕様で禁止されています（MUST NOT）。ただし、リクエストに付いた認可の内容によって変えるのは、認められています。例は、権限のあるツールだけを返すことです。
- **`Mcp-Session-Id` を発行し直して、つなぎ直させる**：この版では、通信のセッションといっしょに、このヘッダーも廃止されました。

#### `ttlMs` との関係 {#list-ttl}

`tools/list` の応答には、`ttlMs` が付きます。受け取ってから何ミリ秒の間、その一覧を新しいとみなしてよいかという、サーバーからの目安です。その間に変わらないという保証ではありません。

- **`ttlMs`**：期間が過ぎたら、次に使うときに取り直します。通知を送らないサーバーでも使えます。
- **通知**：期間の途中でも、変わったことがすぐに分かります。**通知が届いたら、`ttlMs` の期間が残っていても、手元の一覧は古いものとして扱います。**

2 つは補い合うもので、両方を使えます。

#### Python の SDK で書く {#list-changed-code}

SDK（2.4.1）の `MCPServer` は、`listChanged` の宣言と、`subscriptions/listen` の受け付けを、自動で行います。自分で書くのは、**ツールを足したあとに知らせる 1 行**です。`add_tool` を呼ぶだけでは、通知は送られません。

次は、流星群のデータの準備ができたら、それを調べるツールを足すサーバーです。

```python
from mcp.server.mcpserver import MCPServer
from mcp.server.subscriptions import InMemorySubscriptionBus, ToolsListChanged

bus = InMemorySubscriptionBus()  # 知らせを、開いている接続へ配る
mcp = MCPServer("observatory", subscriptions=bus)


@mcp.tool()
def moon_phase(date: str) -> str:
    """指定した日の、月の満ち欠けを返す。"""
    return "満月"


def meteor_shower(month: int) -> str:
    """指定した月に見られる、流星群の名前を返す。"""
    return "ふたご座流星群"


# 流星群のデータの準備ができたときに、サーバーの中の処理から呼ぶ
async def on_meteor_data_ready() -> None:
    mcp.add_tool(meteor_shower)
    await bus.publish(ToolsListChanged())  # この 1 行で通知が届く
```

- **`bus`**：知らせを配る部品です。リクエストの処理の外から知らせるために、自分で作って渡します。リクエストの処理の中なら、`await ctx.notify_tools_changed()` でも同じ知らせを送れます。
- **足すきっかけ**：仕様は、同じ接続のほかのリクエストの副作用で、一覧を変えることも禁止しています。この例では、ツールの呼び出しではなく、データの準備ができたことをきっかけにしています。

このサーバーに、同じプログラムの中のクライアントをつないで確かめました。

- `bus.publish` の行がないと：2 秒待っても、通知は届きませんでした。
- `bus.publish` の行があると：通知が届き、取り直した一覧に `meteor_shower` が入っていました。

HTTP での接続と、Claude からの接続では、動かしていません。

サーバーを何台も並べるときは、注意が要ります。`InMemorySubscriptionBus` が知らせを配るのは、同じプロセスの中だけです。別のサーバーにつながったクライアントにも届けるには、共有の置き場を通す部品を、自分で作って渡します。

#### Claude Code と Agent SDK での扱い {#list-changed-claude-code}

- **対話で使う Claude Code**：通知が届くと、そのサーバーの一覧を取り直します。つなぎ直す必要はありません。
- **`claude -p` と Agent SDK**：通知で更新するのは、ツールの一覧だけです。プロンプトとリソースの一覧は、更新しません。

取り直しに失敗したときは、次に成功するまで、前の一覧を使い続けます。

### ツールの注釈と、並列の実行 {#tool-annotations}

Agent SDK で自作したツールは、**デフォルトでは 1 つずつ実行されます**。Claude が 1 回の応答で複数のツールを頼んでも、同じです。読むだけのツールに `readOnlyHint: true` を付けると、同時に実行できます。

#### 4 つの目印 {#annotation-hints}

**ツールの注釈**（tool annotations）は、ツールがどう振る舞うかを、クライアントに伝える任意の情報です。クライアントは、MCP サーバーにつなぐ側のプログラムで、Agent SDK もその 1 つです。振る舞いを表す次の 4 つは、どれも真偽値です。

`destructiveHint` と `idempotentHint` は、MCP の仕様では、`readOnlyHint` が `false` のときだけ意味を持ちます。**Agent SDK で、同時に実行できるかを決めるのは `readOnlyHint` です。** ほかの 3 つを変えても、そこは変わりません。

##### `readOnlyHint`：環境を変えないか {#read-only-hint}

- **`true`**：環境を変えません。ほかの読み取り専用のツールと、同時に実行できます。
- **`false`（デフォルト）**：環境を変えることがあります。1 つずつ実行されます。

##### `destructiveHint`：壊す変更をするか {#destructive-hint}

- **`true`（デフォルト）**：消す、上書きするといった、破壊的な変更をすることがあります。
- **`false`**：変更は、追加だけです。**「変更しない」ではありません。**

Agent SDK では、**承認を求める相手**が変わる場面があります。TypeScript では、自作のツールに `permission_policy: "always_ask"`（常に承認を求める）を指定できます。このツールを `auto` モードで使うときの違いです。`auto` モードは、分類器（呼び出しが安全かを判定するモデル）が、人の代わりに承認を判断するモードです。

- **`true` と書く**：呼び出しは、承認のために用意した自分の関数 `canUseTool` に届きます。
- **`false`、または書かない**：分類器が承認し、`canUseTool` に届かないことがあります。

**この場面では、書かないと `false` として扱われます。** 仕様のデフォルトの `true` とは違うので、必ず人に見せたいツールには `destructiveHint: true` と書きます。

##### `idempotentHint`：くり返しても影響が増えないか {#idempotent-hint}

- **`true`**：同じ引数で呼び直しても、環境への影響は増えません。
- **`false`（デフォルト）**：呼び直すと、影響が重なるおそれがあります。

違いが出るのは、**結果が届く前に接続が切れたとき**です。ツールがもう動いたのかどうか、クライアントには分かりません。MCP の仕様は、信頼できるサーバーなら、この注釈と `readOnlyHint` を、呼び直しても安全かの判断に使えるとしています。

Claude Code も、HTTP の MCP サーバーと claude.ai のコネクターで、この 2 つを使います。どちらかが `true` なら、新しい接続で 1 回だけ呼び直すことがあります。呼び直さなければ、その呼び出しは失敗することがあります。

##### `openWorldHint`：外部とやり取りするか {#open-world-hint}

- **`true`（デフォルト）**：ウェブの検索のように、外部の相手とやり取りすることがあると伝えます。
- **`false`**：メモを保存するツールのように、閉じた範囲だけで動くと伝えます。

この値で Agent SDK や Claude Code の動きが変わるという説明は、公式ドキュメントに見つかりませんでした。

#### 書き方 {#annotation-code}

温室の気温を読むツールの例です。Python では、`@tool` の `annotations` に渡します。

```python
import asyncio
from claude_agent_sdk import tool, ToolAnnotations


@tool(
    "read_greenhouse",
    "温室の番号を受け取り、今の気温を返す",
    {"house": str},
    annotations=ToolAnnotations(
        readOnlyHint=True
    ),
)
async def read_greenhouse(args):
    # センサーの応答を待つ時間の代わり
    await asyncio.sleep(1)
    return {"content": [{"type": "text", "text": "22 度"}]}
```

TypeScript では、`tool()` の 5 番目の引数に渡します。

```typescript
tool(
  "read_greenhouse",
  "温室の番号を受け取り、今の気温を返す",
  { house: z.string() },
  async (args) => ({
    content: [{ type: "text", text: "22 度" }],
  }),
  { annotations: { readOnlyHint: true } }
);
```

#### 注釈を変えて、かかる時間を比べる {#annotation-timing}

Python の Agent SDK 0.2.205 を、まねた応答を返す手元のサーバーにつなぎました。1 秒待つツール 3 つを、1 回の応答で頼ませています。本物の API では動かしていません。

| 3 つのツールに付けた注釈 | 終わるまで |
|---|---|
| なし | 3.0 秒 |
| `destructiveHint=False` | 3.0 秒 |
| `idempotentHint=True` | 3.0 秒 |
| `openWorldHint=False` | 3.0 秒 |
| `readOnlyHint=True` | **1.0 秒** |

2 つだけに `readOnlyHint=True` を付けると、**頼まれた順番**で変わりました。

- **2 つが続いている**：2.0 秒。続いた 2 つが同時に動き、残りの 1 つは別に動きました。
- **間に、注釈のないツールが入る**：3.0 秒。3 つとも順番に動きました。

**関数の中の待ち方も、関係します。** 3 つとも `readOnlyHint=True` のまま、`await asyncio.sleep(1)` を `time.sleep(1)` に変えると、3.0 秒に戻りました。`time.sleep` は、待つ間、同じスレッドのほかの処理も止めるからです。Python では、`await` で待てる書き方にします。

#### 注釈は宣言で、強制ではない {#annotation-not-enforced}

- **書き込むツールに、`readOnlyHint: true` を付けません。** 付けても、書き込みは止まりません。同時に動いて、変更がぶつかるおそれがあります。
- **信頼できないサーバーの注釈を、判断の根拠にしません。** 中身と合っている保証がないからです。MCP の仕様も、そう定めています。

#### 複数のツールの実行が遅いとき {#slow-tools-steps}

次の順に調べます。

1. **Claude が、1 回の応答でまとめて頼んでいるか。** 1 つずつ頼んでいるなら、注釈では変わりません。まとめて頼ませる指示は、[Architect 1 の「独立した仕事は、1 つの応答でまとめて任せる」](./architect-1-agents#独立した仕事は、1-つの応答でまとめて任せる)にあります。
2. **まとめて頼んだのに、順番に実行されていないか。** 読むだけのツールなら、`readOnlyHint` を付けます。
3. **同時に実行しても遅いなら、ツールの処理そのものを見る。** 待ち方や、外への問い合わせにかかる時間です。

### 通信方法の選び方

| | stdio | Streamable HTTP |
|---|---|---|
| 動く場所 | クライアントと同じコンピューター。クライアントが起動する | 独立したサーバー |
| 使う人の数 | 1 人（1 つのクライアント） | 大勢が同時に |
| 向いているもの | 手元のファイル、個人の道具、開発中の試し | チームの共有、公開、一か所での更新 |
| 認証 | 環境変数などから、鍵を受け取る | OAuth 2.1 に基づく決まり |
| 気をつけること | **標準出力（stdout）に、記録を書かない**。記録は標準エラー（stderr）へ | `Origin` の検査、認証、HTTPS |

- **SSE の通信方法は、非推奨です。** 新しく作るなら、Streamable HTTP にします。Claude Code の設定では、`type` を `http` と書きます。
- stdio のサーバーで `print` を使うと、メッセージの中に余計な文字が混ざり、通信が壊れます。

### 認証で守ること

- **自分あてに発行されたトークンだけを受け取る。** ほかのサービスのトークンを受け付けません。
- **受け取ったトークンを、その先の API にそのまま渡さない**（トークンの素通しは、禁止されています）。先の API には、別のトークンを使います。
- トークンを、URL に入れない。
- 範囲は、必要なものだけにする。

### つなぎ方

| つなぐ側 | 方法 | できること、制限 |
|---|---|---|
| Messages API | **MCP コネクター**：`mcp_servers` と、`tools` の中の `mcp_toolset` | クライアントを書かなくてよい。使えるのは**ツールだけ**。インターネットに公開された HTTP のサーバーだけで、stdio は使えない |
| Agent SDK | `mcp_servers` のオプション | stdio、HTTP、同じプログラムの中のサーバー |
| Claude Code | `.mcp.json`（チーム）、`claude mcp add` | stdio、HTTP |
| 自分のアプリ | MCP の SDK で、クライアントを書く | リソースとプロンプトも使える |

コネクターでは、`authorization_token` に、取得しておいたトークンを渡します。使うツールは、許可リストで絞れます。

Claude Code での組み込みは、[Architect 2.4 MCP サーバーの組み込み](./architect-2-mcp#_2-4-mcp-サーバーの組み込み) にあります。

### 仕様の新しい版で変わったこと

MCP の仕様は、日付で版を表します。2026 年 7 月 28 日の版では、次が変わりました。

- 最初のあいさつ（`initialize`）と、通信のセッションがなくなり、**1 回ごとのリクエストが独立**しました。
- 呼び出しをまたぐ状態が要るときは、サーバーが番号を発行し、ふつうの引数として渡します。
- サーバーから利用者のモデルを使う機能（Sampling）、Roots、Logging は、非推奨になりました。

古い版の説明では、最初に `initialize` を送ります。使う SDK とクライアントが、どの版に対応しているかを確かめます。

### 試験での見分け方

1. 「Messages API から直接」と「手元の stdio のサーバー」が並んだら、つながらない。HTTP で公開するか、自分でクライアントを書く。
2. 「大勢」「一か所で更新」→ HTTP。「手元のファイル」「1 人」→ stdio。
3. 「Claude が何度も一覧を探りに行く」→ 一覧をリソースで見せる。
4. 認証の選択肢では、トークンの素通しと、設定ファイルへの直書きを外す。
5. 「`outputSchema` を宣言したのに、クライアントが結果を受け付けない」→ `structuredContent` があるか、形が合うかを見る（[ツールの結果を、プログラムにも読める形で返す](#structured-tool-result)）。
6. 「ツールを足したのに、つなぎ直すまで現れない」→ `listChanged` の宣言だけでなく、変わったときの通知を送っているかを見る（[ツールの一覧が変わったことを、クライアントに知らせる](#tools-list-changed)）。
7. 「Agent SDK の自作のツールが、まとめて頼まれても 1 つずつ動く」→ 読むだけのツールに `readOnlyHint` を付ける。`destructiveHint: false` や `idempotentHint: true` では変わらない（[ツールの注釈と、並列の実行](#tool-annotations)）。

### 紛らわしいもの

- **MCP は、安全の仕組みではない。** つなぎ方の決まりです。信頼できないサーバーは、つないだだけで危険になりえます。
- **ツールの `readOnlyHint` のような[目印](#annotation-not-enforced)は、守りではない。** 実際に書けないようにするのは、サーバーの側の権限です。

## 8.3 機能の提供手段の選択

### 要点

- **「知識や手順」か「操作やデータ」かで、最初に分ける。** 前者は Skills、後者はツールか MCP です。
- **使う場所が 1 つか、いくつもかを見る。** 1 つのアプリだけなら独自のツール、いくつものアプリで使うなら MCP サーバーです。
- **すでにあるもので足りるなら、作らない。**

### 比べる

| | 組み込みのツール | 独自のツール | Skills | MCP サーバー |
|---|---|---|---|---|
| 渡すもの | 一般的な操作 | 自分のアプリの操作 | 手順、知識、スクリプト | 外のシステムの操作とデータ |
| 置き場所 | Claude の側、または製品の中 | アプリのコード | フォルダー（`SKILL.md`） | 独立したサーバー、またはプログラム |
| 保守するのは | Anthropic | アプリのチーム | 手順をよく知る人 | そのシステムのチーム |
| Claude が見つける手がかり | 定義が最初から入る | 定義が最初から入る | 名前と説明だけが入り、合うときに本文を読む | ツールの定義（ツール検索なら、必要なとき） |
| ほかのアプリで使えるか | 製品による | そのままでは使えない | 場所ごとに入れ直す | 使える |
| 向いている例 | ウェブの検索、ファイルの編集 | このアプリの予約を変更する | 報告書の書き方、確認の手順 | 顧客管理、チケットの管理 |

### 選ぶ順番

1. 組み込みのツールで足りるか。→ 使う。
2. 足りないのは、**やり方の知識**か。→ Skills。
3. 足りないのは、**外のシステムへの接続**か。
   - すでに、信頼できる MCP サーバーがある → つなぐ。
   - いくつものアプリやチームで使う → MCP サーバーを作る。
   - このアプリだけで使う → 独自のツール。
4. **必ず**起きる必要があるか。→ どれでもなく、フックやコードで行う。

**組み合わせる**こともよくあります。MCP サーバーが売上のデータを渡し、Skill が「四半期の報告書は、この順番と計算で作る」を教えます。

### スキルとコード実行ツールの関係 {#skill-and-code-execution}

この 2 つは、どちらかを選ぶものではなく、**役割が違います**。

| | 中身 | 実行する場所 |
|---|---|---|
| スキル | 手順（`SKILL.md`）と、スクリプトなどのファイル | **持たない** |
| [コード実行ツール](./developer-glossary#code-execution-tool) | コードやコマンドを実行する、Anthropic の側のツール | Anthropic の側のコンテナ |

<figure class="fig">
<svg viewBox="0 0 680 262" role="img" aria-labelledby="fig-skillexec-title">
<title id="fig-skillexec-title">スキルとコード実行ツールの関係。左のスキルは、SKILL.md とスクリプトのファイルで、コンテナに写される。右のデータのファイルは、Files API で上げ、container_upload でコンテナに渡す。中央の、コード実行ツールのコンテナが、Anthropic の側でコードを実行する。下に、計算の結果と、作ったファイルが出る</title>
<g class="fig-purple"><rect x="10" y="30" width="170" height="110" rx="8"/><text class="fig-th" x="95" y="56" text-anchor="middle" dominant-baseline="central">スキル</text><text class="fig-ts" x="95" y="86" text-anchor="middle" dominant-baseline="central">SKILL.md（手順）</text><text class="fig-ts" x="95" y="108" text-anchor="middle" dominant-baseline="central">スクリプト</text></g>
<g class="fig-teal"><rect x="250" y="16" width="180" height="138" rx="8"/><text class="fig-th" x="340" y="42" text-anchor="middle" dominant-baseline="central">コンテナ</text><text class="fig-ts" x="340" y="68" text-anchor="middle" dominant-baseline="central">コード実行ツール</text><text class="fig-ts" x="340" y="90" text-anchor="middle" dominant-baseline="central">Anthropic の側で実行</text><text class="fig-ts" x="340" y="114" text-anchor="middle" dominant-baseline="central">インターネットには</text><text class="fig-ts" x="340" y="132" text-anchor="middle" dominant-baseline="central">つながらない</text></g>
<g class="fig-gray"><rect x="500" y="30" width="170" height="110" rx="8"/><text class="fig-th" x="585" y="56" text-anchor="middle" dominant-baseline="central">データのファイル</text><text class="fig-ts" x="585" y="86" text-anchor="middle" dominant-baseline="central">Files API で上げる</text><text class="fig-ts" x="585" y="108" text-anchor="middle" dominant-baseline="central">CSV、Excel など</text></g>
<line class="fig-arr" x1="180" y1="85" x2="244" y2="85"/><path class="fig-head" d="M239 80 L248 85 L239 90"/>
<text class="fig-ts" x="215" y="71" text-anchor="middle" dominant-baseline="central">写す</text>
<line class="fig-arr" x1="500" y1="85" x2="436" y2="85"/><path class="fig-head" d="M441 80 L432 85 L441 90"/>
<text class="fig-ts" x="465" y="71" text-anchor="middle" dominant-baseline="central">渡す</text>
<line class="fig-arr" x1="340" y1="154" x2="340" y2="196"/><path class="fig-head" d="M335 191 L340 200 L345 191"/>
<g class="fig-gray"><rect x="235" y="202" width="210" height="44" rx="8"/><text class="fig-ts" x="340" y="224" text-anchor="middle" dominant-baseline="central">計算の結果、作ったファイル</text></g>
</svg>
<figcaption>図 6　スキルは、手順とスクリプトのファイル。実行するのは、コード実行ツールのコンテナ。</figcaption>
</figure>

**Messages API でスキルを使うには、コード実行ツールが必須です。** `container` でスキルを、`tools` でコード実行ツールを、同じリクエストに指定します。次は、川の水位の記録（CSV）から、決まった形の月報を作らせる例です。

```python
uploaded = client.files.upload(file=Path("water_level.csv"))

response = client.messages.create(
    model="claude-opus-5-6",
    max_tokens=4096,
    container={
        "skills": [
            {
                "type": "custom",
                "skill_id": "skill_01AbCdEfGhIjKlMnOpQrStUv",
                "version": "latest",
            }
        ]
    },
    tools=[{"type": "code_execution_20250825", "name": "code_execution"}],
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "この記録から、水位の月報を作ってください。"},
                {"type": "container_upload", "file_id": uploaded.id},
            ],
        }
    ],
)
```

| 書くもの | 意味 |
|---|---|
| `"type": "custom"` | 自分で登録したスキル。Anthropic が用意したスキル（`xlsx`、`pptx` など）なら `"anthropic"` |
| `skill_id` | 使うスキルの ID |
| `version` | スキルの版。`"latest"` は最新。本番では、版の ID を書いて固定すると、スキルの更新で動きが変わらない |
| `container_upload` | Files API で上げたファイルを、コンテナに渡すブロック |

- コンテナは、インターネットにつながりません。外の API は呼べず、ライブラリも追加できないので、**初めから入っているもの**（pandas、matplotlib、openpyxl など）だけを使います。
- コンテナで作られたファイルは、結果に入る `file_id` を使い、Files API で取り出します。

#### 要件から選ぶ

| 要件 | 選ぶもの |
|---|---|
| 正確な計算、グラフやファイルの作成 | コード実行ツール |
| 毎回同じ手順や書式を守らせる | スキル |
| 計算も、同じ手順や書式も要る | **両方**。スクリプトを入れたスキルと、コード実行ツール |
| 計算を、自分のサーバーの中で行いたい | 独自のツール（自分のアプリが実行する関数） |
| 複数のクライアントで共有する、外のシステムにつなぐ | MCP サーバー |

手順を文章で書いただけのスキルでは、計算を実行する場所がありません。反対に、コード実行ツールだけでも計算はできますが、毎回同じ手順で行うとは限りません。

### web 検索ツールで、調べる先を絞る {#web-search-domains}

**web 検索ツール**（`web_search`）は、`tools` に書くだけで使えるサーバーのツールです。いつ検索するかは Claude が決め、検索は Anthropic の側で行います。答えには、出典の引用が付きます。

調べる先を絞るのも、設定の項目を 1 つ足すだけです。

検索のツールを自分で作り、その中で調べる先を絞る方法でも、同じことはできます。ただし、組み込みの設定で足りるなら、作る手間と保守の分だけ不利です。**自分で作るのは、組み込みの設定では足りない条件があるとき**です。

```json
{
  "type": "web_search_20250305",
  "name": "web_search",
  "max_uses": 3,
  "allowed_domains": [
    "docs.example.com",
    "example.org/guide"
  ]
}
```

#### 設定の働き {#web-search-settings}

- **`allowed_domains`**：書いたドメインの結果**だけ**を含めます。
- **`blocked_domains`**：書いたドメインの結果を**除きます**。`allowed_domains` と両方を書くと、400 エラーになります。
- **`max_uses`**：1 ターンに検索できる回数の上限です。
- **`user_location`**：利用者の所在地に合わせた結果にします。

#### ドメインの書き方 {#web-search-domain-format}

- `https://` は付けません。
- `example.com` と書くと、`docs.example.com` のような**サブドメインも含みます**。
- `docs.example.com` と書くと、**そこだけ**になります。`example.com` や `api.example.com` は含みません。
- `*` は、ドメインの中では使えません（`*.example.com` は 400 エラー）。パスの部分では使えます（`example.com/*/articles`）。

組織の管理者は、Claude Console で、組織全体の検索先を制限できます。リクエストの `allowed_domains` は、その範囲の中から選びます。外のドメインを書くと、エラーになります。

#### 似ているが、代わりにならない方法 {#web-search-wrong-ways}

- **システムプロンプトで「公式のサイトだけを使う」と頼む**：Claude への指示です。ほかのサイトが、検索結果から除かれるわけではありません。
- **`web_fetch` に替える**：指定された URL の中身を取得するツールで、検索はしません。また、**システムプロンプトにだけ書いた URL は取得できません**。利用者のメッセージにも書きます。

調べる先を絞っても、そのページの内容が古いことや、Claude が読み誤ることまでは防げません。これは公式の記載ではなく、このサイトで整理したものです。

### 試験での見分け方

1. 「手順書を何度も貼り付けている」→ Skills。
2. 「3 つのアプリに、同じ接続のコードがある」→ MCP サーバー。
3. 「1 つのアプリの中の、1 つの関数」に、MCP サーバーを立てるのは大がかりすぎる。
4. 「専門のチームが、一か所で更新したい」→ HTTP の MCP サーバー。
5. 「正確に計算したい」「グラフやファイルを作りたい」→ コードの実行。スキルだけの選択肢は、実行する場所があるかを確かめる。
6. 「決まったサイトの結果だけを使わせたい」→ [`web_search` の `allowed_domains`](#web-search-domains)。プロンプトで頼むだけでは、除かれない。検索のツールを自作する案は、組み込みの設定で足りるなら選ばない。

### 紛らわしいもの

- **Skills は、接続ではない。** Skill に API の説明を書いても、通信の権限や道具がなければ呼べません。Claude API で動く Skill は、外のネットワークに出られません（[分野 2](./developer-2-integration)）。
- **Skill の説明は、ツールの説明と同じくらい大事。** 「何をするか」と「いつ使うか」がないと、選ばれません。

## 確認問題

すべて自作の問題です。

<QuizQuestion
  :number="1"
  question="在庫を調べるツールが、商品 1 つにつき 90 項目、最大 5,000 件をまとめて返します。Claude が使うのは、商品名、在庫数、倉庫の 3 項目です。会話はすぐに長くなり、答えの誤りも増えています。最も適切な直し方はどれですか。"
  :choices="['コンテキストウィンドウの大きいモデルに替える', '必要な 3 項目だけを、件数の上限と絞り込みの引数付きで返す', 'システムプロンプトに、ほかの項目を無視するように書く', 'ツールの結果を、2 回に分けて全部返す']"
  answer="B"
>

- **A（誤り）**：入る量は増えますが、要らない情報が残ります。
- **B（正解）**：文脈に入る前に、ツールの側で減らします。
- **C（誤り）**：無視しても、トークンは使われます。
- **D（誤り）**：合計の量は同じです。

</QuizQuestion>

<QuizQuestion
  :number="2"
  question="Messages API の MCP コネクターで、開発者のパソコンで動く stdio の MCP サーバーのツールを使おうとしています。うまくつながりません。理由として正しいものはどれですか。"
  :choices="['コネクターは、インターネットに公開された HTTP のサーバーにだけつながる', 'コネクターは、リソースだけに対応していて、ツールは使えない', 'stdio のサーバーには、OAuth の設定が必ず要る', 'コネクターは、Claude Code の中でしか使えない']"
  answer="A"
>

- **A（正解）**：コネクターでは、Anthropic のサーバーから MCP サーバーへつなぎます。手元のプログラムには届きません。HTTP で公開するか、自分のアプリに MCP のクライアントを書きます。
- **B（誤り）**：逆です。使えるのは、ツールだけです。
- **C（誤り）**：stdio では、環境から鍵を受け取ります。
- **D（誤り）**：Messages API の機能です。

</QuizQuestion>

<QuizQuestion
  :number="3"
  question="あるチームは、障害の報告書を作るとき、毎回 2 ページの手順書と見本を会話に貼り付けています。必要なデータは、すでにつないだツールで取れます。最も適切な手段はどれですか。"
  :choices="['手順書を返す MCP サーバーを作る', '手順書と見本を、Skill にする', '手順書の全文を、すべてのツールの説明に入れる', '報告書を作るサブエージェントを、手順書なしで定義する']"
  answer="B"
>

- **A（誤り）**：できますが、サーバーの運用が増えます。足りないのは、接続ではありません。
- **B（正解）**：足りないのは、やり方の知識です。合うときだけ読み込まれ、見本も一緒に置けます。
- **C（誤り）**：関係のないときも、毎回読み込まれます。
- **D（誤り）**：手順が伝わりません。

</QuizQuestion>

<QuizQuestion
  :number="4"
  question="顧客管理のシステムを、3 つのチームが、それぞれのアプリから Claude に使わせたいと考えています。接続のコードは、システムを担当するチームが一か所で保守し、利用者ごとの権限で動かす必要があります。最も適切な構成はどれですか。"
  :choices="['各アプリに、同じ独自のツールを書き写す', '接続のしかたを書いた Skill を、3 つのチームに配る', 'Streamable HTTP の MCP サーバーを作り、OAuth で利用者を確かめる', 'stdio の MCP サーバーに、共通の管理者の鍵を入れて配る']"
  answer="C"
>

- **A（誤り）**：保守の場所が 3 つになります。
- **B（誤り）**：Skill は手順を伝えるもので、接続や権限は持ちません。
- **C（正解）**：一か所で更新でき、利用者ごとの権限も分けられます。
- **D（誤り）**：全員が、管理者の権限で動くことになります。

</QuizQuestion>

<QuizQuestion
  :number="5"
  question="自作の stdio の MCP サーバーが、記録のために print を足したあと、クライアントで「正しくないメッセージ」のエラーになりました。最も適切な直し方はどれですか。"
  :choices="['print の内容を、英語だけにする', '記録を、標準エラー（stderr）かファイルに出す', 'クライアントの制限時間を延ばす', 'ツールの説明に、記録が混ざることを書く']"
  answer="B"
>

- **A・D（誤り）**：言葉や説明を変えても、MCP のメッセージではない文字が混ざります。
- **B（正解）**：stdio では、標準出力に MCP のメッセージだけを書く決まりです。
- **C（誤り）**：時間切れではありません。

</QuizQuestion>

<QuizQuestion
  :number="6"
  question="送金の予約をするツールで、担当者の承認を必ず取る必要があります。適切なものを 2 つ選んでください。"
  :choices="['ツールの説明に、必ず承認を取ってから呼ぶことと書き、それだけで実行する', '実行する側のコードで、承認が記録されるまで送金の処理を呼ばない', '担当者が断ったとき、断られたことを tool_result で Claude に返す', '担当者には、詳しい内容を見せずに、許可のボタンだけを出す']"
  answer="B,C"
>

- **A（誤り）**：Claude が守るとは限りません。
- **B（正解）**：Claude がどう判断しても、承認なしでは実行されません。
- **C（正解）**：すべての `tool_use` に結果を返す必要があり、Claude も次の手を考えられます。
- **D（誤り）**：金額と宛先を見なければ、確認になりません。

</QuizQuestion>

<QuizQuestion
  :number="7"
  question="フリーマーケットの運営を助けるアプリがあります。出店者 80 人の売上の明細を 1 人ずつ返すツールがあり、Claude は、並列の呼び出しでまとめて頼んでいます。質問は毎回違い、合計の多い 5 人や、雨の日だけの平均などを聞かれます。答えに明細そのものは要りませんが、80 人分の明細がコンテキストに入り、費用が増えています。明細がコンテキストに入る前に減らす方法として、最も適切なものはどれですか。"
  :choices="['並列の呼び出しをやめ、1 人ずつ順番に呼ばせる', 'コード実行ツールを加え、明細のツールの allowed_callers に code_execution_20260120 を指定する', 'コンテキスト編集を使い、古いツールの結果を消す', '明細のツールを MCP サーバーに移し、MCP コネクターで呼ぶ']"
  answer="B"
>

- **A（誤り）**：往復が増え、明細も全部入ります。
- **B（正解）**：コードが明細を受け取り、質問に合わせて集計します。Claude に渡るのは、集計した結果だけです。
- **C（誤り）**：消えるのは、一度コンテキストに入ったあとです。
- **D（誤り）**：提供のしかたが変わるだけで、明細の量は同じです。MCP コネクターのツールは、コードからも呼べません。

</QuizQuestion>

<QuizQuestion
  :number="8"
  question="市民農園の収穫量をまとめる機能を、Messages API で作ります。利用者が Excel のファイルを上げると、区画ごとの平均と前年との差を正確に計算し、決まった並び順と色のグラフを付けた報告書を、毎回同じ形で返します。計算を行う場所に条件はなく、外のシステムにはつなぎません。最も適切な構成はどれですか。"
  :choices="['計算の手順をシステムプロンプトに詳しく書き、Claude に暗算で答えさせる', '計算と書式の手順を書いたスキルだけを指定し、tools は空にする', '計算を行う MCP サーバーを作り、インターネットに公開する', 'スクリプトを入れたスキルとコード実行ツールを一緒に指定し、ファイルは container_upload で渡す']"
  answer="D"
>

要件は 2 つあります。正確な計算とグラフ（コードの実行）と、毎回同じ形（手順）です。

- **A（誤り）**：コードを実行しないので、正確な計算もグラフのファイルも保証できません。
- **B（誤り）**：Messages API のスキルには、コード実行ツールが必須です。スキルは、実行する場所を持ちません。
- **C（誤り）**：動かせますが、共有も接続も要らないので、作って保守する手間だけが増えます。
- **D（正解）**：コンテナがコードを実行し、スキルが手順と書式をそろえます。

</QuizQuestion>

<QuizQuestion
  :number="9"
  question="天体観測のアプリのために、月の出の時刻を返す MCP のツールを作りました。outputSchema で、時刻と方角を必須の文字列として宣言しています。ツールは「今夜の月の出は19時5分、東北東です」という文章を content に入れて返します。クライアントは、構造化された結果がないというエラーを出しました。outputSchema を残したまま直す方法として、最も適切なものはどれですか。"
  :choices="['時刻と方角を structuredContent に JSON で入れ、同じ JSON を content の文章にも入れる', 'isError を true にして、同じ文章を返す', 'inputSchema に、時刻と方角を必須の項目として加える', 'Claude へのリクエストに output_config.format を加え、同じスキーマを指定する']"
  answer="A"
>

- **A（正解）**：宣言した形の値を `structuredContent` で返すのは、必須の決まりです。`content` にも入れると、前からあるクライアントも読めます。
- **B（誤り）**：`isError` は、失敗の印です。成功した結果が、失敗として伝わります。
- **C（誤り）**：`inputSchema` は、受け取る引数の形です。返す形は変わりません。
- **D（誤り）**：Claude の答えの形を決める機能です。MCP サーバーが返す結果は変わりません。

</QuizQuestion>

<QuizQuestion
  :number="10"
  question="水族館の案内に使う MCP サーバーは、特別展が始まると、展示を調べるツールを自分で足します。サーバーは listChanged を true と宣言し、クライアントは toolsListChanged を true にして subscriptions/listen を開いています。ところが、足したツールは、クライアントをつなぎ直すまで現れません。仕様の 2026-07-28 の版に沿った直し方として、最も適切なものはどれですか。"
  :choices="['足したあとに一覧の変更の通知を送り、クライアントが tools/list を送り直す', '通知に新しいツールの定義を入れ、クライアントが tools/list を省けるようにする', 'tools/list の応答の ttlMs を長くして、一覧を長く使えるようにする', 'Mcp-Session-Id を発行し直し、クライアントに新しい一覧だと伝える']"
  answer="A"
>

- **A（正解）**：宣言は「知らせる機能がある」という約束です。変わったときには、別に通知を送ります。
- **B（誤り）**：この通知は、定義を運びません。定義は `tools/list` で渡します。
- **C（誤り）**：古い一覧を、さらに長く使わせることになります。
- **D（誤り）**：このヘッダーは、この版で廃止されています。

</QuizQuestion>

<QuizQuestion
  :number="11"
  question="Agent SDK で、植物園の温室ごとに湿度を読む自作のツールを作りました。Claude は 1 回の応答で 6 つの温室をまとめて頼んでいますが、記録を見ると、1 つ終わってから次が始まっています。ツールは値を読むだけで、関数の中は await で待つ書き方です。待ち時間を短くする変更として、最も適切なものはどれですか。"
  :choices="['destructiveHint を false にする', 'idempotentHint を true にする', 'readOnlyHint を true にする', 'システムプロンプトに、ツールをまとめて頼むように書く']"
  answer="C"
>

自作のツールは、デフォルトでは 1 つずつ実行されます。

- **A（誤り）**：「追加だけをする」という意味です。変更しないことは伝わりません。
- **B（誤り）**：くり返しても影響が増えないという意味です。同時に実行してよいかは決まりません。
- **C（正解）**：読むだけだと宣言すると、同時に実行できます。
- **D（誤り）**：Claude は、もうまとめて頼んでいます。順番になっているのは、実行する側です。

</QuizQuestion>

<QuizQuestion
  :number="12"
  question="登山道の通行止めを答えるアプリは、Messages API の web 検索ツールを使います。答えの根拠は、山の管理者が更新する trail.example.com の結果だけにします。同じ example.com の下には、だれでも書き込める board.example.com もあり、こちらは検索結果に含めてはいけません。最も適切な方法はどれですか。"
  :choices="['allowed_domains に example.com を書く', 'システムプロンプトに、trail.example.com だけを根拠にするように書く', 'allowed_domains に trail.example.com を、blocked_domains に board.example.com を書く', 'allowed_domains に trail.example.com だけを書く']"
  answer="D"
>

- **A（誤り）**：サブドメインも含むので、`board.example.com` の結果も入ります。
- **B（誤り）**：Claude への指示だけでは、ほかのサイトが検索結果から除かれません。
- **C（誤り）**：2 つを同じリクエストに書くと、400 エラーになります。
- **D（正解）**：サブドメインまで書くと、そのサブドメインの結果だけになります。

</QuizQuestion>

<QuizQuestion
  :number="13"
  question="陶芸教室の窯の温度を答えるアプリを、Messages API で作りました。Claude が 1 回の応答で 3 つの窯の温度を頼むと、アプリは 3 つの tool_use を含む応答を、変えずに assistant として履歴に足します。窯の 1 つが通信エラーになったときは、例外をログに書き、残り 2 つの tool_result だけを送っています。すると、次のリクエストが 400 エラーになります。エラーをなくし、通信できなかったことを Claude に伝えて、残りの窯の温度も答えさせるには、どう直しますか。"
  :choices="['履歴の assistant のメッセージから、失敗した窯の tool_use を取り除いて送る', '2 つの tool_result のあとに、1 つの窯は通信できなかったという text を足して送る', '通信の制限時間を延ばし、例外の処理は今のままにする', '失敗した tool_use の id を付けた tool_result を作り、is_error を true にして、起きたことを書いて送る']"
  answer="D"
>

`tool_use` は 3 つなので、`tool_result` も 3 つ要ります。

- **A（誤り）**：応答の `content` を変えずに足すという決まりに反します。通信できなかったことも、Claude に伝わりません。
- **B（誤り）**：`text` は `tool_result` の代わりになりません。1 つ欠けたままなので、400 エラーは残ります。
- **C（誤り）**：失敗の回数は減るかもしれませんが、失敗したときは、また 1 つ欠けます。
- **D（正解）**：3 つそろうのでエラーがなくなり、Claude は、失敗した窯と残りの 2 つの温度を分けて答えられます。

</QuizQuestion>

## まとめ

- ツールは、説明を詳しく、数を少なく、結果を小さく。エラーには、直し方を書く。
- ツールが失敗しても、`tool_use` 1 つにつき `tool_result` を 1 つ、Claude に返す。例外をログに書くだけだと、次のリクエストが 400 になる。
- Claude は頼むだけで、実行するのは自分のコードか Anthropic。検査と承認は、実行する側で行う。
- 多くの照会や大きな結果は、コードから呼ばせると、Claude が読む前に絞り込める。ツールを実行するのは、自分のアプリのまま。
- MCP のツールは Claude、リソースはアプリ、プロンプトは利用者が使うと決める。
- `outputSchema` を宣言したら、合う形の `structuredContent` を必ず返す。同じ JSON を `content` にも入れる。検証しない相手には違反も通るので、1 つの型から宣言と結果を作らせる。
- ツールの一覧が変わったら、`listChanged` の宣言に加えて通知を送る。通知に定義は入らず、クライアントが `tools/list` を送り直す。
- Agent SDK の自作のツールは、デフォルトでは 1 つずつ動く。読むだけのツールに `readOnlyHint: true` を付けると、同時に動かせる。注釈は宣言で、書き込みを防ぐ力はない。
- 手元は stdio、共有は Streamable HTTP。HTTP の認証は OAuth で、トークンを素通ししない。
- 知識や手順は Skills、1 つのアプリの操作は独自のツール、いくつものアプリで使う接続は MCP サーバー。
- スキルは手順とファイルで、実行する場所を持たない。Messages API では、コード実行ツールと一緒に指定する。
- web 検索の対象は、`allowed_domains` か `blocked_domains` のどちらかで絞る。サブドメインまで書くと、そこだけになる。

## 確認の記録

- [Claude Certified Developer – Foundations 試験ガイド（日本語版、Version 1.1、2026 年 12 月 7 日発効）](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946795/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7_Japanese.pdf)：分野 8 の出題目標
- [Define tools（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools)、[Handle tool calls（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls)（失敗も `tool_result` で返すこと、`is_error`、呼び直しの上限、エラーの文）、[Parallel tool use（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use)（実行しなかった呼び出しの返し方）、[Claude API errors（Claude API Docs）](https://platform.claude.com/docs/en/api/errors)（400 `invalid_request_error` の意味）、[How tool use works（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works)、[Tool search tool（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool)
- [Programmatic tool calling（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling)（流れ、`allowed_callers`、対応するモデル、向く場面、制限）、[Claude Haiku 5.5（Claude API Docs）](https://platform.claude.com/docs/en/models/haiku-5-5/overview)（料金）、[Code execution tool（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/code-execution-tool)（コンテナ、ネットワーク、入っているライブラリ）、[Using Agent Skills with the API（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/skills-guide)（コード実行ツールが必須であること、`container` の書き方、版の固定）、[Context editing（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/context-editing)（ツールの結果の消去）
- [Web search tool（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool)（設定の働き、引用、管理者の制限）、[Server tools（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/server-tools)（ドメインの書き方、組織の設定との関係）、[Web fetch tool（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-fetch-tool)（取得できる URL）
- [Writing effective tools for agents（Anthropic Engineering）](https://www.anthropic.com/engineering/writing-tools-for-agents)（まとめ方、名前の付け方、結果の量、エラーの文）
- [MCP connector（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/mcp-connector)（ツールだけに対応すること、HTTP で公開したサーバーだけにつながること）
- [MCP の仕様（2026-07-28 の版）](https://modelcontextprotocol.io/specification/2026-07-28)の [Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)（`outputSchema`、`structuredContent`、構造化出力との違い、`listChanged`、一覧を変えてよい条件、応答が失われたときの呼び直し）、[Subscriptions](https://modelcontextprotocol.io/specification/2026-07-28/basic/patterns/subscriptions)（知らせを受け取る接続）、[Caching](https://modelcontextprotocol.io/specification/2026-07-28/server/utilities/caching)（`ttlMs` と通知の関係）、[Schema Reference](https://modelcontextprotocol.io/specification/2026-07-28/schema#toolannotations)（4 つの注釈の意味とデフォルト、信頼できないサーバーの注釈）、[Transports](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports)、[Authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)、[Key Changes](https://modelcontextprotocol.io/specification/2026-07-28/changelog)
- [Agent Skills（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)（段階的な読み込み）
- [Give Claude custom tools（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/custom-tools#return-structured-data)（`structuredContent` を返せる言語と、Claude に届くもの、注釈の書き方）、[How the agent loop works（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/agent-loop)（自作のツールが、デフォルトで 1 つずつ実行されること）、[Agent SDK reference - TypeScript](https://code.claude.com/docs/en/agent-sdk/typescript#permission-modes-that-can-approve-an-always_ask-call)（`always_ask` と `destructiveHint`）、[Changelog（Claude Code Docs）](https://code.claude.com/docs/en/changelog)（Claude Code が `structuredContent` に対応したこと）
- [Extend Claude Code（Claude Code Docs）](https://code.claude.com/docs/en/features-overview) と [Connect Claude Code to tools via MCP（Claude Code Docs）](https://code.claude.com/docs/en/mcp)（SSE が非推奨であること、一覧の変更の通知が届いたときの動き、接続が切れたときの呼び直し）
- [Subscriptions（MCP Python SDK）](https://py.sdk.modelcontextprotocol.io/handlers/subscriptions/)（リクエストの外から知らせる方法、サーバーを何台も並べるとき）

| 項目 | 内容 |
|---|---|
| 最終確認日 | 2027 年 1 月 1 日 |
| 検証の状況 | 試験ガイドの出題目標と、公式ドキュメントの内容をもとに書いている。定義の例は、実際の API では動かしていない。積雪の例は、用意した応答で動かし、`results` の数を確かめた。エラーの文は、ツールの結果の返し方の公式ページ（Handle tool calls）による。400 がリクエストの形式や内容の誤りを表すことは、エラーの公式ページ（Claude API errors）による。結果が欠けたときに 400 になることは、この 2 つからの判断で、実際の API では確かめていない。「直接呼ぶ場合と、コードから呼ぶ場合を、動かして比べる」は、実際の API（`claude-haiku-5-5`、Python の SDK 2.25.0）で動かした結果で、直接呼ぶ場合を 1 回、コードから呼ぶ場合を 2 回実行した。レンタサイクルの例の、アプリの側のコードと、スキルを指定する例は、Python の SDK（2.20.0）に、通信しない模擬の応答を返して、送る内容を確かめた。満潮のツールは、MCP の Python の SDK（2.4.1 と 1.30.0）で、サーバーとクライアントを同じプログラムの中でつないで動かした結果。Claude からは呼んでいない。流星群のツールを足す例も、2.4.1 で同じように動かした。注釈ごとの時間は、Python の Agent SDK 0.2.205 を、まねた応答を返す手元のサーバーにつなぎ、それぞれ 1 回ずつ測った結果。TypeScript の例と、`always_ask` との組み合わせ、接続が切れたときの呼び直しは、公式ドキュメントの説明で、動かしていない |
| 確かめていない内容 | 「Claude Code と Agent SDK での扱い」（2 か所）は、公式の説明によるもので、動かしてはいない。「似た方法との見分け方」と「要件から選ぶ」の表は、公式の説明をもとにこのサイトで整理したもの。「web 検索ツールで、調べる先を絞る」の設定は、実際の API では動かしていない。「複数のツールの実行が遅いとき」の順番も、このサイトで整理したもの。同時に動くのが、続けて頼まれたツールだけであることは、測った結果で、公式ドキュメントには説明が見つからなかった。レンタサイクルの例で Claude が書くコードは、公式の例と同じ書き方で作ったもので、Claude が実際に書いたものではない。試験が、MCP の仕様のどの版をもとにしているかは分からない。提供手段を比べる表の「保守するのは」の行と、選ぶ順番は、公式の説明をもとにこのサイトで整理したもの |
