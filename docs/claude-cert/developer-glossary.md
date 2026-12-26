# Developer 用語集

[Claude Certified Developer – Foundations](./developer) のページを読むときに出てくる用語の説明です。分野ごとのページより先に読むページとして作っています。

上から順に読めるように、前に説明した用語だけを使って、次の用語を説明します。用語ごとに、次のことを書きます。

- 正確な意味
- 日常の言葉と意味が違うときは、その違い
- 何のためにあるか
- コードに書くものは、実際の書き方と、各項目の意味

コードの例は Python です。

## 読む前に：API の基本の言葉

### API とリクエスト、レスポンス

**API** は、プログラムから別のサービスの機能を呼び出すための、決められた方法です。Claude の API を使うと、自分のプログラムから Claude に文章を送り、答えを受け取れます。

プログラムが API へ送る 1 回分の内容を**リクエスト**、API から返ってくる内容を**レスポンス**と呼びます。1 つのリクエストに、1 つのレスポンスが返ります。

### JSON

**JSON** は、データを文字で書き表す形式です。リクエストとレスポンスの中身は、JSON で書かれます。

```json
{
  "name": "report.pdf",
  "size": 1024,
  "tags": ["draft", "2026"]
}
```

- `{ }` は、「名前: 値」の組を集めたものです。**オブジェクト**と呼びます。
- `[ ]` は、値を順番に並べたものです。**配列**と呼びます。

### SDK

**SDK** は、API を呼び出すためのコードを、使いやすい形にまとめたライブラリです。Anthropic は、Python や TypeScript などの SDK を配っています。SDK を使うと、通信の細かい処理を自分で書かずに済みます。

このページの `client` は、Python の SDK で作った、API を呼び出すためのオブジェクトです。

## Console とアカウントの単位

### Claude Console

**意味**：開発者が Claude の API を使うための管理画面です。ブラウザーで `platform.claude.com` を開いて使います。

**日常の言葉との違い**：「コンソール」は、文字のコマンドを打つ黒い画面を指すこともあります。Claude Console は、それとは別の、ウェブの管理画面です。

**claude.ai との違い**：claude.ai は、Claude と会話するための画面です。Claude Console は、API を使うプログラムのための設定をする画面で、別のものです。

**何のためにあるか**：主に、次のことを行います。

- API を使うための鍵（あとで説明する API キー）を発行する
- 支払いの方法と、利用額の上限を設定する
- どれだけ使ったかを確かめる
- いっしょに使うメンバーを管理する

### 組織（organization）

**意味**：Claude Console で、**請求とメンバーをまとめて管理する単位**です。API の利用料金は、組織ごとにまとめて請求されます。

**日常の言葉との違い**：ここでの「組織」は、部署や組織図のことではありません。Console の中に作られる、管理のための単位の名前です。

- **現実の団体と 1 対 1 とは限りません。** 1 人が複数の組織に入ることも、1 つの団体が複数の組織を持つこともできます。
- **1 人で使う場合にも作れます。** 個人の Console アカウントでは、設定の画面（Organization settings）から組織を設定できます。

**何のためにあるか**：何人もで API を使うときに、支払いを 1 つにまとめ、だれが何をしてよいかを役割で決めるためです。すべての操作ができる管理者（admin）や、API を使う開発者（developer）などの役割があります。

### ワークスペース（workspace）

**意味**：**1 つの組織の中を、用途ごとに分けた区切り**です。プロジェクト、環境（開発用と本番用など）、チームなどで分けます。

**日常の言葉との違い**：「作業場所」や「画面の配置」という意味ではありません。API で使うデータと権限の、範囲を決める区切りです。

**何のためにあるか**：請求は組織でまとめたまま、次のものを分けるためです。

| ワークスペースごとに分かれるもの | 組織でまとまるもの |
|---|---|
| 使えるメンバーと、その役割 | 請求 |
| API で保存したデータ | 組織のメンバーの一覧 |
| 利用額の上限、一定の時間に送れる量の上限 | 組織全体の上限 |

- どの組織にも、初めから**デフォルトワークスペース**（default workspace）が 1 つあります。名前の変更も、削除もできません。
- ワークスペースには、`wrkspc_` で始まる ID が付きます。
- ワークスペースの上限を決めても、組織全体の上限を超えて使えるようにはなりません。
- あるワークスペースに保存したデータは、別のワークスペースからは使えません。保存したファイルのほか、まとめて処理する依頼（Message Batches）、手順をまとめた Skills、プロンプトキャッシュ（同じ内容の処理結果を再利用するしくみ）も分かれます。

### API キー（API key）

**意味**：Claude Console で発行し、**リクエストのたびに送る、秘密の文字列**です。API は、この文字列を見て、だれからのリクエストか、何を許してよいかを決めます。

**日常の言葉との違い**：キーボードのキーでも、データを探すための「キー」（JSON の名前の部分）でもありません。知っている人はだれでも使えてしまうので、パスワードと同じように秘密にします。

**何のためにあるか**：許可された利用者だけが API を使えるようにし、使った分を正しい組織に請求するためです。

**どのワークスペースで使えるか**：キーには、使える範囲があります。

| キーの範囲 | 使えるワークスペース | リクエストでの指定 |
|---|---|---|
| 1 つのワークスペースに限定 | そのワークスペースだけ | 要らない |
| 組織を範囲とする | 持ち主が使える、複数のワークスペース | リクエストごとに、どのワークスペースかを必ず指定する（書き方は[HTTP ヘッダー](#http-header)で説明） |

どちらのキーでも、**1 つのリクエストが動くのは、1 つのワークスペースの中**です。

**書き方**：

```python
import os
from anthropic import Anthropic

client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
```

- `Anthropic(...)`：API を呼び出すためのオブジェクトを作ります。
- `api_key`：使う API キーです。
- `os.environ["ANTHROPIC_API_KEY"]`：**環境変数**から値を読みます。環境変数は、プログラムのコードの外（動かすコンピューターの側）で設定しておく値です。

`api_key` を省いて `Anthropic()` と書いても、SDK が環境変数 `ANTHROPIC_API_KEY` を読みます。

**コードにキーを直接書いてはいけません。** コードを共有したときに、キーもいっしょに渡ってしまうからです。扱い方は、[分野 7 の「API キーと認証情報の取り扱い」](./developer-7-security#_7-3-api-キーと認証情報の取り扱い)にあります。

### ワークスペースのキー（key scoped to one workspace） {#workspace-key}

**意味**：**使える範囲を、1 つのワークスペースに限定した API キー**です。「開発用のワークスペースのキー」と書いてあれば、範囲を開発用のワークスペースに限定したキーを指します。

**間違えやすい点**：API キーとは別の種類の文字列、という意味ではありません。どちらも API キーです。Claude Console でキーを発行するときに、範囲（Scope）として、1 つのワークスペースか、組織かを選びます。

**何のためにあるか**：キーを使うプログラムが、決めたワークスペースの外のデータに触れないようにするためです。キーが漏れたときに、影響が及ぶ範囲も狭くなります。

**範囲を限定すると、決まること**：

- そのキーで送ったリクエストは、必ずそのワークスペースで処理されます。
- API でデータを保存すると、そのワークスペースに保存されます。読み出せるのも、そのワークスペースのデータだけです。
- キーを替えても、同じワークスペースに限定したキーなら、同じデータを使えます。1 つのワークスペースに、キーは複数発行できます。

**書き方**：コードの書き方は、前の「API キー」と同じです。どのワークスペースかは、キーで決まっているので、コードには書きません。

```python
# 環境変数に、開発用のワークスペースに限定したキーを設定しておく
client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
```

組織を範囲とするキーでは、リクエストごとに、`anthropic-workspace-id` という項目でワークスペースを指定します。指定がないと、[エラー](#error)（400 `invalid_request_error`）になります。書き方は、[HTTP ヘッダー](#http-header)で説明します。

**名前の似た、別のもの**：

| 名前 | どういうものか |
|---|---|
| 1 つのワークスペースに限定したキー | 持ち主がいるキー。持ち主は、個人か、サービスアカウント（人ではなく、プログラムのために組織に作るアカウント） |
| Workspace key (legacy) | 持ち主と結び付かない、古い種類のキー。発行したワークスペースだけで使える。発行した人が組織を離れても使え続けるので、新しい用途には、上の種類が勧められている |
| 管理者キー（Admin API key） | メンバーやワークスペースなど、**組織を管理する**ための API に使うキー。Claude を呼び出すことはできない |

## リクエストの書き方

### Messages API

**意味**：Claude にメッセージを送り、答えを受け取るための API です。送り先は `POST /v1/messages` です。

- `/v1/messages` は、送り先の場所を表す文字です。このような送り先を**エンドポイント**と呼びます。
- `POST` は、データを送って処理を頼むときに使う、通信の種類です。

**日常の言葉との違い**：人どうしのメッセージアプリとは関係ありません。また、API は前の会話を覚えていません。会話を続けるときは、それまでのやり取りを、毎回すべて送ります。

**何のためにあるか**：自分のプログラムから、Claude に文章の作成、要約、質問への回答などをさせるためです。

**書き方**：

```python
response = client.messages.create(
    model="claude-opus-5-6",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "富士山の高さを教えてください。"}
    ],
)

print(response.content[0].text)
```

| 項目 | 意味 |
|---|---|
| `model` | 使う Claude のモデルの名前 |
| `max_tokens` | 答えとして作ってよい量の上限。単位は**トークン**（モデルが文章を扱うときの、文字のまとまり）。上限に達すると、答えは途中で切れる |
| `messages` | 会話のやり取りを、古い順に並べた配列 |
| `role` | だれの発言か。`user` は利用者の側、`assistant` は Claude の側 |
| `content` | 発言の内容 |

レスポンスには、次のような項目が入ります。

| 項目 | 意味 |
|---|---|
| `content` | Claude の答え。次に説明するコンテンツブロックの配列 |
| `stop_reason` | 答えが終わった理由。`end_turn` は言い終えたこと、`max_tokens` は上限で切れたことを表す |
| `usage` | 使ったトークンの数 |

### コンテンツブロック（content block）

**意味**：`content` の配列に入る、**`type` を持つオブジェクトの 1 つ 1 つ**です。`type` が、その内容の種類を表します。

**日常の言葉との違い**：「ブロックする（止める）」という意味ではありません。1 つの発言に含まれる内容を、種類ごとに分けた単位です。

**何のためにあるか**：1 つの発言の中で、文章、書類、画像のような種類の違う内容を、いっしょに送るためです。文章だけのときは、`content` に文字をそのまま書けます。それは、`text` のブロックを 1 つ書くのと同じ意味です。

**書き方**：次は、書類と質問を 1 つの発言で送る例です。

```python
messages=[
    {
        "role": "user",
        "content": [
            {
                "type": "document",
                "source": {"type": "file", "file_id": "file_011CNha8iCJcU1wXNR6q4V8w"},
            },
            {"type": "text", "text": "この書類を 3 行で要約してください。"},
        ],
    }
]
```

`content` の配列に、ブロックが 2 つ入っています。`source` は、中身をどこから取るかを表します。`file_id` は、次の項目で説明します。

**種類と使い分け**：保存したファイルを使うときは、ファイルの種類でブロックを選びます。

| `type` | 入れるもの | 書き方 |
|---|---|---|
| `text` | 文章 | `{"type": "text", "text": "…"}` |
| `document` | PDF、文字だけのファイル | `{"type": "document", "source": {…}}` |
| `image` | 画像（JPEG、PNG、GIF、WebP） | `{"type": "image", "source": {…}}` |
| `container_upload` | 表のデータなど、コードで処理するファイル | `{"type": "container_upload", "file_id": "…"}` |

- `document` と `image` では、`file_id` を `source` の**中**に書きます。`container_upload` では、`source` を使わず、**直接**書きます。
- `container_upload` は、Claude がコードを書いて動かす機能（コード実行ツール）に、ファイルを渡すためのブロックです。`document` と違い、Claude が中身を直接読むのではなく、コードから読みます。
- ファイルの種類とブロックの種類が合わないと、エラーになります。たとえば、画像を `document` に入れた場合です。

Claude の答えの `content` も、コンテンツブロックの配列です。前の例の `response.content[0].text` は、「最初のブロックの文章」という意味です。

### Files API と `file_id`

**意味**：**Files API** は、ファイルを Anthropic の側に保存し、あとから何度も使えるようにする API です。**`file_id`** は、保存したファイルに付く ID です。`file_` で始まります。

**日常の言葉との違い**：`file_id` は、ファイルの名前でも、手元のコンピューターでの場所でもありません。同じ名前のファイルを 2 回保存すると、別の `file_id` が付きます。

**何のためにあるか**：同じファイルを何度も使うときに、毎回送り直さずに済むようにするためです。

**書き方**：保存と利用の、2 つの段階に分かれます。

```python
# 1. 保存して、file_id を受け取る
uploaded = client.files.upload(
    file=("report.pdf", open("report.pdf", "rb"), "application/pdf"),
)

# 2. file_id で、保存したファイルを使う
response = client.messages.create(
    model="claude-opus-5-6",
    max_tokens=1024,
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "document",
                    "source": {"type": "file", "file_id": uploaded.id},
                },
                {"type": "text", "text": "この書類を 3 行で要約してください。"},
            ],
        }
    ],
)
```

- `file=(名前, 中身, 種類)`：保存するファイルです。`"rb"` は、ファイルの中身をそのままの形で読む指定です。`application/pdf` は、PDF であることを表します。
- `uploaded.id`：保存したファイルの `file_id` です。
- `"source": {"type": "file", ...}`：保存したファイルを使う、という指定です。

**気をつけること**：

- **ファイルは、保存したリクエストが動いたワークスペースに属します。** 同じワークスペースを使えるキーなら、だれのキーでもそのファイルを使えます。別のワークスペースからは使えません。
- 保存したファイルは、消すか、決めた期限が来るまで残ります。
- Files API は正式版です。試験的な機能を使うための、特別な指定（次の HTTP ヘッダーで説明するベータのヘッダー）は要りません。

### 組織、ワークスペース、API キー、ファイルの関係

ここまでの 4 つの用語の関係を、図にまとめます。

<figure class="fig">
<svg viewBox="0 0 680 370" role="img" aria-labelledby="fig-scope-title">
<title id="fig-scope-title">1 つの組織の中に、組織を範囲とする API キーと、2 つのワークスペースがある。それぞれのワークスペースの中に、そのワークスペースに限定した API キーと、ファイルがある。限定したキーは、同じワークスペースのファイルだけを使える。組織を範囲とするキーは、リクエストごとにワークスペースを 1 つ指定する</title>
<g class="fig-gray"><rect x="20" y="16" width="640" height="338" rx="10"/><text class="fig-th" x="40" y="40" dominant-baseline="central">組織（請求とメンバーをまとめる）</text></g>
<g class="fig-purple"><rect x="140" y="62" width="400" height="58" rx="8"/><text class="fig-th" x="340" y="81" text-anchor="middle" dominant-baseline="central">組織を範囲とする API キー</text><text class="fig-ts" x="340" y="102" text-anchor="middle" dominant-baseline="central">リクエストごとに、ワークスペースを 1 つ指定する</text></g>
<g class="fig-teal"><rect x="40" y="140" width="290" height="196" rx="8"/><text class="fig-th" x="185" y="163" text-anchor="middle" dominant-baseline="central">デフォルトワークスペース</text></g>
<g class="fig-teal"><rect x="350" y="140" width="290" height="196" rx="8"/><text class="fig-th" x="495" y="163" text-anchor="middle" dominant-baseline="central">追加したワークスペース</text></g>
<g class="fig-purple"><rect x="60" y="186" width="250" height="52" rx="6"/><text class="fig-ts" x="185" y="212" text-anchor="middle" dominant-baseline="central">ここに限定した API キー</text></g>
<g class="fig-purple"><rect x="370" y="186" width="250" height="52" rx="6"/><text class="fig-ts" x="495" y="212" text-anchor="middle" dominant-baseline="central">ここに限定した API キー</text></g>
<g class="fig-gray"><rect x="60" y="268" width="250" height="52" rx="6"/><text class="fig-ts" x="185" y="294" text-anchor="middle" dominant-baseline="central">ファイル（file_id）</text></g>
<g class="fig-gray"><rect x="370" y="268" width="250" height="52" rx="6"/><text class="fig-ts" x="495" y="294" text-anchor="middle" dominant-baseline="central">ファイル（file_id）</text></g>
<line class="fig-arr" x1="185" y1="238" x2="185" y2="260"/><path class="fig-head" d="M180 258 L185 267 L190 258"/><text class="fig-ts" x="197" y="253" dominant-baseline="central">使える</text>
<line class="fig-arr" x1="495" y1="238" x2="495" y2="260"/><path class="fig-head" d="M490 258 L495 267 L500 258"/><text class="fig-ts" x="507" y="253" dominant-baseline="central">使える</text>
</svg>
<figcaption>図 1　組織の中にワークスペースがあり、ワークスペースの中にファイルがある。1 つのワークスペースに限定したキーで使えるのは、同じワークスペースのファイルだけ。</figcaption>
</figure>

- ファイルが属するのは、**ワークスペース**です。キーに属するのではありません。同じワークスペースの別のキーに替えても、ファイルは使えます。
- 左のワークスペースに限定したキーで、右のワークスペースのファイルの `file_id` を指定すると、「見つからない」というエラーになります。

### HTTP ヘッダー（HTTP header） {#http-header}

**意味**：リクエストやレスポンスで、**本文とは別に送る「名前: 値」の形の情報**です。**HTTP** は、ウェブや API の通信に使われる決まりです。**本文**は、`model` や `messages` を書いた JSON の部分です。

**日常の言葉との違い**：書類のページの上に印刷する「ヘッダー」とは違います。画面には出ず、通信のときに、本文に添えて送られます。

**何のためにあるか**：Claude に渡す内容ではなく、**リクエストの扱い方**を伝えるためです。だれのリクエストか、どの版の API を使うか、などです。

**書き方**：SDK を使わずに送ると、次の形になります。空の行までがヘッダーで、そのあとが本文です。

```http
POST /v1/messages
Authorization: Bearer YOUR_API_KEY
anthropic-version: 2026-10-21
content-type: application/json

{"model": "claude-opus-5-6", "max_tokens": 1024, "messages": [...]}
```

| ヘッダー | 意味 | SDK を使うとき |
|---|---|---|
| `Authorization` | API キー。古い書き方の `x-api-key` でも送れる | SDK が付ける |
| `anthropic-version` | 使う API の版 | SDK が付ける |
| `content-type` | 本文の形式。`application/json` は JSON | SDK が付ける |
| `anthropic-workspace-id` | どのワークスペースで動かすか。組織を範囲とするキーでは、必ず付ける | 自分で指定する |
| `anthropic-beta` | 試験的な機能（**ベータ**）を使う、という指定。値は、機能の名前 | `betas` で指定すると、SDK が付ける |

SDK でワークスペースを指定するときは、次のように書きます。

```python
client = Anthropic(
    default_headers={"anthropic-workspace-id": "wrkspc_01AbCdEfGhJkLmNpQrStUvWx"},
)
```

`default_headers` は、この `client` から送るすべてのリクエストに付けるヘッダーです。1 回だけ付けるときは、`client.messages.create(...)` に `extra_headers` を書きます。

## エラーとやり直し

### エラー（error） {#error}

**意味**：リクエストを処理できなかったときに返ってくるレスポンスです。**ステータスコード**（結果の種類を表す 3 桁の数字）と、理由を書いた JSON が返ります。

**日常の言葉との違い**：「プログラムが壊れた」という意味とは限りません。送った内容の誤り、権限の不足、一時的な混雑も、すべてエラーとして返ります。

**何のためにあるか**：何が原因かを伝え、次にどうすればよいかを、プログラムが決められるようにするためです。

**読み方**：

```json
{
  "type": "error",
  "error": {
    "type": "not_found_error",
    "message": "The requested resource could not be found."
  },
  "request_id": "req_011CSHoEeqs5C35K2UUqR7Fy"
}
```

| 項目 | 意味 |
|---|---|
| 外側の `type` | `error` なら、このレスポンスがエラーであること |
| `error` の中の `type` | エラーの種類。プログラムでの判断に使う |
| `error` の中の `message` | 人が読むための説明 |
| `request_id` | このリクエストの番号。問い合わせのときに使う |

**主な種類**：

| コードと種類 | 意味 | すること |
|---|---|---|
| 400 `invalid_request_error` | リクエストの形や内容に誤りがある | 内容を直す |
| 401 `authentication_error` | API キーが誤っている、期限が切れているなど | キーを確かめる |
| 403 `permission_error` | そのキーに、許可がない | 権限の設定を確かめる |
| 404 `not_found_error` | 指定したものが見つからない | ID と、ワークスペースを確かめる |
| 429 `rate_limit_error` | 一定の時間に送れる量の上限などに達した | 時間を空けて、やり直す |
| 500 `api_error` | Anthropic の側の、予期しない問題 | 時間を空けて、やり直す |
| 529 `overloaded_error` | API 全体が、一時的に混み合っている | 時間を空けて、やり直す |

- **Files API の 404 には、2 つの場合があります。** その `file_id` が存在しない場合と、存在しても、そのリクエストからは使えない場合です。別のワークスペースのファイルを指定したときも、404 です。403 ではありません。
- **429 と 529 は、原因の場所が違います。** 429 は自分の組織やワークスペースの使用量、529 は API 全体の混雑です。
- 429 には、待ってもすぐには直らないものもあります。月ごとの利用額の上限に達した場合です。利用が再開されるまで、同じエラーが続きます。

### 指数バックオフ（exponential backoff）

**意味**：エラーのあとに送り直すとき、**失敗するたびに、待ち時間を 2 倍、4 倍のように延ばしていく方法**です。たとえば、0.5 秒、1 秒、2 秒、4 秒と待ちます。

**言葉の意味**：「指数」は、同じ数を掛けて増えていくことを表します。「バックオフ」は、間を空けることです。

**何のためにあるか**：混み合っているときに、すぐに何度も送り直すと、混雑が続き、また失敗します。間を空けることで、混雑が収まってから成功しやすくなります。

**使うエラー、使わないエラー**：

| エラー | 効くか | 理由 |
|---|---|---|
| 429、500、529 | 効くことが多い | 時間がたつと、状況が変わる |
| 400、401、403、404 | 効かない | リクエストやキー、設定を直さない限り、同じ結果になる |

**SDK での動き**：SDK は、初めから自動で送り直します。

```python
client = Anthropic(max_retries=5)
```

- `max_retries`：送り直す回数の上限です。書かないときは **2** で、最初の 1 回と合わせて、最大 3 回送ります。`0` にすると、送り直しません。
- レスポンスに `retry-after` というヘッダーがあれば、そこに書かれた時間だけ待ちます。なければ、0.5 秒から 8 秒の間で、指数バックオフを使います。
- SDK が送り直すのは、接続の失敗、時間切れ、408、409、429、500 以上のエラーです。レスポンスの `x-should-retry` というヘッダーに指定があれば、それに従います。

SDK が送り直しているところに、自分のコードでも送り直しを重ねると、回数が掛け算で増えます。どちらか一方で行います。

## 確認の記録

すべて Claude API Docs のページです。

- [Get started with Claude](https://platform.claude.com/docs/en/get-started) と [API overview](https://platform.claude.com/docs/en/api/overview)（Console、必要なヘッダー、SDK が付けるもの）
- [Workspaces](https://platform.claude.com/docs/en/manage-claude/workspaces)（組織とワークスペース、分かれるもの、上限）
- [Admin API](https://platform.claude.com/docs/en/manage-claude/admin-api)（個人のアカウントと組織）
- [Developer API keys](https://platform.claude.com/docs/en/manage-claude/api-keys)（キーの範囲と種類、`anthropic-workspace-id` の書き方）、[Authentication](https://platform.claude.com/docs/en/manage-claude/authentication)（管理者キーとの違い）
- [Using the Messages API](https://platform.claude.com/docs/en/build-with-claude/working-with-messages)
- [Files API](https://platform.claude.com/docs/en/build-with-claude/files)（保存と利用、ブロックの種類、404 の意味）
- [Beta headers](https://platform.claude.com/docs/en/api/beta-headers)
- [Claude API errors](https://platform.claude.com/docs/en/api/errors)（エラーの種類と形、SDK の送り直し）

| 項目 | 内容 |
|---|---|
| 最終確認日 | 2026 年 12 月 26 日 |
| 検証の状況 | 公式ドキュメントの内容をもとに書いている。コードの例は、実際には動かしていない |
| 確かめていない内容 | 個人で Console に登録した直後に、組織がどう表示されるかは確かめていない。「日常の言葉との違い」と、API、JSON、環境変数、指数バックオフの基本の説明は、一般的な知識で書いている |
