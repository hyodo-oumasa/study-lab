---
pageClass: sectioned-doc
sectionNumbers: true
outline: [2, 4]
---

# Developer 分野 1：エージェントとワークフロー

[Claude Certified Developer – Foundations](./developer) の出題分野 1「エージェントとワークフロー」の解説です。比重は 17%（採点される 60 問のうち約 10 問）です。

この分野は、[Architect – Foundations の分野 1](./architect-1-agents) と多くが重なります。重なるところはそちらの節へリンクし、このページでは、Developer の試験で新しく要ることと、見分け方をまとめます。

## この出題分野の目標

| 番号 | 出題目標 | 問われること |
|---|---|---|
| 1.1 | アーキテクチャとランタイムの選択 | ワークフローか、エージェントか。担当をどう分けるか。どこで動かすか |
| 1.2 | Agent SDK による構築とフック | エージェントの定義、ループ、フックの設定を、正しく書けるか、直せるか |
| 1.3 | エージェントパターンの診断 | 記録から、欠けている設計や、使い方の誤りを見つけられるか |

番号は、このサイトで付けたものです。

## 英語と日本語の用語

| 英語 | このサイトでの日本語 | 意味 |
|---|---|---|
| workflow | ワークフロー | Claude とツールを、自分のコードが決めた順番で動かす形 |
| agent | エージェント | 次に何をするかを、Claude が自分で決めながら進む形 |
| orchestrator / subagent | 調整役 / サブエージェント | 仕事を分けてまとめる役と、分けられた仕事をする役 |
| harness | ハーネス | Claude のまわりでループを回し、ツールを動かし、履歴を管理するプログラム |
| agent framework | エージェントフレームワーク | モデルの呼び出し、ツールの実行、ステップのつなぎ方など、エージェント作りの共通の部分をまとめたものの総称 |
| runtime | ランタイム、実行環境 | エージェントが実際に動く場所 |
| self-hosted | セルフホスト | 自分のサーバーで動かすこと |
| Managed Agents | マネージドエージェント | ループとサンドボックスを、Anthropic に動かしてもらうサービス（ベータ） |
| Agent SDK | Agent SDK | Claude Code と同じループとツールを、Python や TypeScript から使うライブラリ |
| audit trail | 監査の記録 | だれが、いつ、何をしたかを、あとから確かめられる記録 |
| callback | コールバック関数 | SDK に渡しておき、決まった時点で SDK が呼ぶ関数 |
| server tool / client tool | サーバーツール / クライアントツール | Anthropic のサーバーが実行するツールと、自分のアプリが実行するツール |
| matcher | マッチャー | どのツールや始まり方のときに、フックを動かすかの条件 |
| compaction | 圧縮 | 長くなった会話を、要約に置き換えること |

## 1.1 アーキテクチャとランタイムの選択

### 要点

- **いちばん単純な形から始める。** 1 回の呼び出しで足りるなら、ワークフローもエージェントも要りません。
- **手順を先に書けるなら、ワークフロー。** 書けないなら、エージェントです。
- **誤りの代償と監査の条件が厳しいほど、コードが決める部分を増やす。** 全体をどちらかに決める必要はなく、危ない工程だけをコードで固定できます。

### ワークフローとエージェントを、条件で選ぶ

| 条件 | ワークフロー寄り | エージェント寄り |
|---|---|---|
| 手順 | 前もって決められる | 進めてみないと分からない |
| 入力の種類 | そろっている | ばらばらで、予想できない |
| 誤りの代償 | 大きい。取り返しがつかない | 小さい。やり直せる、あとで確かめられる |
| 監査 | 決めた順番で行ったと示す必要がある | 行動の記録が残れば足りる |
| 費用と時間 | 見積もりたい | 幅があってもよい |

エージェントは、費用と時間を多く使う代わりに、難しい仕事をこなします。間違いが次の判断に積み重なるので、隔離した環境での試験と、上限が要ります。

**組み合わせる例**：経費の申請の処理で、領収書の読み取りと規程の確認は Claude に任せ、「金額が上限以下か」「支払いの前に承認があるか」はコードで決めます。

ワークフローの 5 つの型は、次のとおりです。

| 型 | すること | 合う場面 |
|---|---|---|
| プロンプトチェーン | 決めた順に、前の結果を次へ渡す | 工程がはっきり分かれる |
| [ルーティング](#routing-diagnosis) | 種類を判定し、専用の処理へ送る | 種類ごとに、扱いが違う |
| 並列化 | 分けて同時に行う。または、同じことを何回かして多数決 | 独立した仕事、判断の確かさ |
| 調整役と担当 | 調整役が、入力を見てから仕事を分ける | 分け方を、前もって決められない |
| 評価と改良のくり返し | 一方が作り、もう一方が評価して直させる | 基準がはっきりしていて、直すほど良くなる |

決まった手順と動的な分解の選び方は、[Architect 1.6 作業の分け方を選ぶ](./architect-1-agents#_1-6-作業の分け方を選ぶ-決まった手順か、動的な分解か) で詳しく説明しています。

### フレームワークを使うか、API を直接呼ぶか {#framework-or-api}

決まった順番の短い処理で、送る内容を自分で把握したいなら、**Messages API を直接呼びます**。フレームワークを使うなら、中で何をしているかを理解し、送られた内容を確かめられるようにします。

#### エージェントフレームワークとは {#what-is-agent-framework}

モデルの呼び出し、ツールの実行、ステップのつなぎ方など、**エージェント作りの共通の部分をまとめたライブラリなどの総称**です。1 つの製品の名前ではありません。たとえば、次のものがあります。

- **Claude Agent SDK**（Anthropic）：Claude Code のループ、ツール、コンテキストの管理を、プログラムから使う。
- **Strands Agents SDK**（AWS）：エージェントを作って動かす、オープンソースの SDK。
- **LangGraph**（LangChain）：長く続く処理の、状態とステップのつながりを管理する。

#### 得られることと、注意 {#framework-tradeoffs}

- **得られること**：共通の部分を書かずに済むので、始めるのが簡単になります。
- **注意**：層が増えると、モデルに送られたプロンプトと、返ってきた応答が見えにくくなり、原因を調べにくくなることがあります。

どのフレームワークも中身を隠す、という意味ではありません。実行の記録を見るしくみを用意しているものもあります。

Anthropic の記事は、まず LLM の API を直接使うことを勧めています。多くの型は、数行のコードで書けるからです。この記事は 2024 年 12 月のもので、冒頭に、周辺のツールの状況は大きく変わったという注記があります。

#### 2 つのステップを、API を直接呼んで書く {#two-steps-with-api}

昔話から出来事を抜き出し、紙しばいの場面に分ける例です。順番は、コードで決めています。

```python
import json
import logging
from pathlib import Path

import anthropic

logging.basicConfig(
    filename="steps.log",
    encoding="utf-8",
    level=logging.INFO,
)
client = anthropic.Anthropic()


def run_step(name, prompt):
    request = {
        "model": "claude-opus-5-6",
        "max_tokens": 4096,
        "messages": [{
            "role": "user",
            "content": prompt,
        }],
    }
    # 送る内容を記録する
    sent = json.dumps(
        request, ensure_ascii=False
    )
    logging.info("%s 送信 %s",
                 name, sent)

    res = client.messages.create(
        **request
    )

    # 返ってきた応答を記録する
    got = res.model_dump_json()
    logging.info("%s 応答 %s",
                 name, got)

    reason = res.stop_reason
    if reason != "end_turn":
        raise RuntimeError(reason)
    return "".join(
        b.text for b in res.content
        if b.type == "text"
    )


story = Path("story.txt").read_text(
    encoding="utf-8"
)

events = run_step(
    "1 抜き出し",
    "次の昔話の出来事を、"
    "順に箇条書きにして。\n\n"
    + story,
)
scenes = run_step(
    "2 場面分け",
    "次の出来事を、紙しばいの"
    " 6 つの場面に分けて。\n\n"
    + events,
)
print(scenes)
```

- **`run_step`**：1 つのステップで、Claude を 1 回呼びます。
- **`送信` の記録**：API に渡した `model`、`max_tokens`、`messages` の全部が残ります。
- **`応答` の記録**：答えの文章のほか、`stop_reason` とトークンの数も残ります。
- **`events`**：1 つ目の答えを、2 つ目のプロンプトに入れます。結果がおかしいときは、記録を見て、どちらのステップで崩れたかを調べられます。

記録には、入力の内容がそのまま残ります。個人の情報を扱うなら、残す項目と、記録を見られる人を絞ります。

**直接呼んでも、出力のばらつきが必ずなくなるわけではありません。** 送った内容と応答が分かるので、原因を調べて直せるようになります。

#### Claude Agent SDK が、自動で足すもの {#agent-sdk-adds}

Claude Agent SDK では、自分が書いた文のほかにも、モデルに送られるものがあります。

- **システムプロンプト**：`system_prompt` を書かないと、公式のいう最小限のデフォルトになります。`claude_code` プリセットを選ぶと、Claude Code のシステムプロンプトが入ります。
- **組み込みツールの定義**：ツールの名前、説明、入力の形です。
- **環境の情報**：作業フォルダーや OS などです。会話の側（`messages`）に入ります。
- **設定ファイルと `CLAUDE.md`**：デフォルトで読み込まれます。`CLAUDE.md` の中身も、会話の側に入ります。

##### 減らす設定

```python
options = ClaudeAgentOptions(
    system_prompt="自分で書いた文",
    tools=[],
    setting_sources=[],
)
```

- `system_prompt`：デフォルトの代わりに、自分の文を使います。
- `tools=[]`：組み込みツールを、すべて外します。
- `setting_sources=[]`：ユーザー、プロジェクト、ローカルの設定と、`CLAUDE.md` を読み込みません。

**全部は消えません。** 組織が管理する設定や自動メモリのように、`setting_sources` に関係なく読み込まれるものもあります。

次の数は、送られたリクエストを手元のサーバーで受け取って数えた、この版での結果です（claude-agent-sdk 0.2.205、Claude Code 2.1.358、各 1 回）。版や環境で変わります。

- **何も指定しない**：システムプロンプトは 135 字、ツールは 12 個、`messages` は約 1 万字。
- **上の 3 つを指定**：ツールは 0 個。自分の文のほかに、SDK の名乗りの 1 文と、環境の情報など約 1,300 字が残った。
- **`claude_code` プリセット**：システムプロンプトは 9,808 字、ツールは 12 個。

公式ページは、自分の文を書いた場合を「書いたものだけを送る」と説明しています。この版では、上のとおり、ほかの文も残りました。

##### 送った内容を確かめる設定

環境変数 `OTEL_LOG_RAW_API_BODIES` を使うと、Messages API のリクエストと応答の JSON を記録できます。**デフォルトは無効**です。

```python
env = {
    "CLAUDE_CODE_ENABLE_TELEMETRY":
        "1",
    "OTEL_LOGS_EXPORTER": "otlp",
    "OTEL_EXPORTER_OTLP_ENDPOINT":
        "http://localhost:4318",
    "OTEL_EXPORTER_OTLP_PROTOCOL":
        "http/protobuf",
    "OTEL_LOG_RAW_API_BODIES":
        "file:./api-bodies",
}
options = ClaudeAgentOptions(env=env)
```

- `CLAUDE_CODE_ENABLE_TELEMETRY`：テレメトリ（動作の記録を外へ送るしくみ）を有効にします。
- `OTEL_LOGS_EXPORTER` と、`OTEL_EXPORTER_OTLP_` で始まる 2 つ：ログの送り方と、送り先です。`console` は、SDK がやり取りに使う標準出力に書くので、使いません。
- `OTEL_LOG_RAW_API_BODIES`：`file:` のあとに、保存するフォルダーを書きます。`1` にすると、ログの中に直接入りますが、長いものは途中で切れます。

（設定の書き方を示す例です。送り先は、自分の環境に合わせて変えます。）

上の版で、保存されたリクエストのシステムプロンプトは、サーバーに届いたものと同じでした。

**会話の全文が残ります。** 保存する場所、見られる人、消す時期を決めてから使います。

##### どちらを選ぶか

- **送る文を 1 字ずつ決めたい、短い処理**：Messages API。
- **ツールを使うくり返しや、フック、許可のしくみが要る**：Agent SDK。

### サブエージェントに分けるか

| 分ける理由になる | 分けなくてよい |
|---|---|
| 大量に読むが、要るのは結論だけ | 数回のツールの呼び出しで終わる |
| 互いに関係のない仕事を、同時に進めたい | 前の結果を、次がすべて使う |
| 役割ごとに、使えるツールを絞りたい | 同じ情報を、全員が必要とする |
| 作った本人とは別の目で、見直したい | 担当の間で、何度も相談が要る |

分けるほど、引き継ぎで情報が落ち、費用も増えます。前提は [Architect 1.3 サブエージェントに仕事を任せる前提](./architect-1-agents#_1-3-サブエージェントに仕事を任せる前提) にあります。

#### 工程が互いに依存するなら、分けない {#dependent-steps}

上の表で迷ったら、次の問いで見分けます。

> その仕事は、**ほかの担当の結果を待たずに、最後まで進められるか。**

- **進められる**：分けて、並列に動かせます。例：10 種類の植物の育て方を、1 種類ずつ調べる。
- **進められない**：1 つのエージェントで進めます。例：庭の設計で、花壇の配置、植える植物、水やりの配管を決める。配置を変えると日当たりが変わり、植物も配管も決め直しになる。

次のどれかに当てはまるなら、分けないほうが向いています。

- 1 つを変えると、ほかの工程も変わる
- 全員が、いつも最新の前提を知っている必要がある
- 前の工程に、何度も戻る

**理由**：サブエージェントは、別々のコンテキストで動きます。始めたあとに前提が変わっても、ほかの担当には自動で伝わりません。庭の例では、配管の担当が古い配置のまま進め、まとめる段階で食い違います。

**途中の結果を、担当の間で共有させると**：相手の結果を待つ時間が増え、並列にした利点が減ります。やり取りのための呼び出しと、トークンも増えます。

**固定の順番のワークフロー（プロンプトチェーン）にすると**：順番が決まっていて、戻りがない作業には向きます。1 回ずつ流すだけでは、後の工程で分かったことを、前の工程に戻せません。

**費用の目安**：Anthropic の 2025 年の記事は、同社のデータで、チャットに比べてエージェントは約 4 倍、マルチエージェントは約 15 倍のトークンを使う、としています。同じ記事は、全員が同じ文脈を共有する必要がある分野や、担当の間の依存が多い分野は、マルチエージェントに向かないとも書いています。

### どこで動かすか

形の違いの全体は、[エージェントを動かす 4 つの形](./architect-1-agents#エージェントを動かす-4-つの形) の図で見られます。ここでは、選び方をまとめます。

| | Messages API で自作 | Agent SDK | Managed Agents |
|---|---|---|---|
| ループを書くのは | 自分（SDK のツールランナーも使える） | SDK | Anthropic |
| ループが動く場所 | 自分のサーバー | 自分のサーバー | Anthropic |
| ツールが動く場所 | 自分のサーバー | 自分のサーバー | Anthropic のサンドボックス、または自分のサンドボックス |
| 会話の記録の置き場所 | 自分で決める | 自分のディスク | Anthropic（自分で消すまで残る） |
| 自分で用意するもの | すべて | サーバー、隔離、記録の保存 | ほとんどない |
| 合う場面 | 細かく制御したい、独自のループが要る | Claude Code の道具を、自分の環境で使いたい | 何分も何時間も続く仕事を、運用の手間なく動かしたい |

選ぶときは、次の順に見ます。

1. **データの保存の条件。** Managed Agents は、会話の記録をサーバーに残すしくみなので、ゼロデータ保持（ZDR、やり取りを残さない契約）や HIPAA（アメリカの医療情報の法律）の対象に、原則としてなりません。
2. **届く必要があるもの。** 公開されていない内部のシステムに触れるなら、ツールを自分の環境で動かします。
3. **運用にかけられる手間。** 隔離、拡張、更新を引き受けられるか。
4. 条件がなければ、手間の少ないものから試します。

**セルフホストのサンドボックス**は、Managed Agents のツールの実行だけを、自分の環境に移す形です。ファイルは手元に残りますが、**ツールの結果と会話の記録は、Anthropic に届きます**。記録の保存の条件は、変わりません。ループを含むサービスの全体を自分で動かす形（self-hosted Claude Managed Agents）は別のもので、利用には申し込みが要ります。

#### 任せられるものは 3 つ {#three-things-to-run}

エージェントを動かすには、Claude を呼ぶコードのほかに、次の 3 つが要ります。どれをだれが受け持つかで見ると、上の表の違いがつかめます。

- **ループ**：Claude の返事を受け取り、頼まれたツールを動かし、結果を返すことを、仕事が終わるまでくり返す部分です。
- **隔離された実行環境（サンドボックス）**：コマンドやファイルの操作を、ほかのシステムから切り離して行う場所です。
- **会話の履歴とファイルの保存**：続きから再開したり、成果物を取り出したりするための置き場所です。

選ぶ形によって、自分に残るものが違います。

- **Messages API で自作**：3 つとも、自分で用意します。
- **Agent SDK**：ループは SDK が持っています。隔離と保存は、自分で用意します。
- **Claude Code の `claude -p`**：Agent SDK と同じです。
- **Managed Agents のクラウド環境**：3 つとも、Anthropic に任せます。
- **Managed Agents のセルフホストのサンドボックス**：ループと会話の履歴は Anthropic に任せ、隔離された実行環境と、その中のファイルは自分で受け持ちます。

初めの 3 つは、書くコードの量は違っても、ループとツールが動くのは**自分が用意したマシン**です。「Agent SDK にすれば、サーバーの運用も任せられる」とは考えないようにします。

#### `claude -p` で動かす場合 {#claude-p-runtime}

`claude -p "依頼"` は、Claude Code を、対話の画面を出さずに動かすコマンドです。依頼を 1 つ渡すと、終わるまでツールを使って進め、結果を出力して終了します。スクリプトや CI から呼ぶときに使います。公式ドキュメントは、これを「Agent SDK を、コマンドラインから使う形」と説明しています。

- **付いてくるもの**：ループと、ファイルの読み書きやコマンドの実行などの、Claude Code のツール。
- **自分で用意するもの**：動かすマシン、隔離、保存。会話の記録は、そのマシンのディスクに残ります。`--continue` や `--resume` で続きを頼めますが、使い捨てのコンテナなら、記録もいっしょに消えます。

`-p` が省くのは画面でのやり取りで、マシンの用意ではありません。終わるまで、そのマシンを動かしておく必要があります。CI での使い方は、[Developer 分野 2 の「CI への組み込み」](./developer-2-integration#ci-への組み込み) にあります。

#### 問題文の条件を読み分ける {#read-runtime-conditions}

- **「結果は後でよい」「翌日までにあればよい」**：その場で返事を待たなくてよい（非同期でよい）、という意味です。**夜間に自分のマシンで動かす、という指定ではありません。** 動かす場所は、ほかの条件で決めます。
- **「数分から数時間かかる」「ツールを何度も使う」**：公式ドキュメントが、Managed Agents の向く場面に挙げているものです。
- **「基盤を持ちたくない」「サーバーの運用に人を割けない」**：3 つとも任せられる、Managed Agents のクラウド環境に寄ります。
- **「既存のアプリケーションに組み込む」「Claude Code と同じ組み込みツール、権限、フックを使う」**：Agent SDK に寄ります。自分が動かすプロセスの中で、Claude Code の機能を使う形です。サーバーの運用は、自分に残ります。
- **「内部のネットワークからしか届かないシステムを使う」**：ツールを動かす場所で決まります（[次の項](#reach-internal-systems)）。
- **「毎週決まった時刻に動かす」**：これだけでは決まりません。自分のマシンの定期実行でも、Managed Agents の定期実行（scheduled deployments）でもできます。
- **「ZDR が必須」「HIPAA の対象のデータを扱う」**：上の「選ぶときの順」の 1 番目です。ほかの条件が Managed Agents に向いていても、原則として外します。セルフホストのサンドボックスにしても、対象にはなりません。ZDR の例外は、サービスの全体を自分で動かす形です。HIPAA には、この例外の記載がありません。

#### 内部のシステムに、ツールが届くか {#reach-internal-systems}

インターネットに公開していないデータベースや API を使うなら、**そのツールが、どこから接続するか**を見ます。

- **Agent SDK**：カスタムツールと `Bash` は自分のマシンで動きます。そのマシンから届くシステムなら、使えます。
- **Messages API で自作したツール**：実行するのは自分のコードなので、同じです。
- **Messages API の `web_fetch`**：届きません。サーバーツールといって、取得するのは Anthropic の側です。Agent SDK の `WebFetch` は、名前の似た別のツールです。こちらも、`localhost` や、名前に「.」のないホストの取得は断ります。公式ドキュメントは、`Bash` から `curl` で取る方法を案内しています。
- **Managed Agents のクラウド環境**：そのままでは届きません。ツールは、Anthropic が動かすサンドボックスで動きます。

運用を Anthropic に任せながら、内部のシステムにも届かせる方法は、2 つあります。

- **セルフホストのサンドボックス**：Managed Agents のツールの実行を、自分の環境に移します。`web_fetch` と `web_search` は、この形でも Anthropic の側で動きます。
- **MCP トンネル**：内部の MCP サーバーへの通り道を作ります。接続は内側から始めるので、外からの通信を受け入れる設定は要りません。Claude Platform ではリサーチプレビューで、利用には申し込みが要ります。

そのため、「内部のシステムに届く必要がある」だけでは、Agent SDK には決まりません。「既存のアプリケーションに組み込む」「運用できる人がいる」などの、ほかの条件と合わせて選びます。

#### Managed Agents で、1 件の仕事を動かす流れ {#managed-agents-flow}

Managed Agents は、次の 4 つの要素でできています。

- **エージェント（agent）**：モデル、システムプロンプト、使えるツールなどの設定。
- **環境（environment）**：ツールとコードが動く場所の設定。`cloud` なら、Anthropic が動かすサンドボックスです。
- **セッション（session）**：エージェントを環境の中で動かす、1 件分の実行。会話の履歴と、専用のサンドボックスを持ちます。
- **イベント（event）**：自分のアプリケーションとエージェントの間で送り合う、依頼、結果、状態の知らせ。

エージェントと環境は、一度作れば ID で使い回せます。依頼ごとに作るのは、セッションだけです。

##### 画面で試してから、コードで使う {#console-to-code}

エージェントは、Claude Console（API を管理する Web の画面）でも作れます。公式ドキュメントが案内している進め方は、次のとおりです。

1. Console の画面で、エージェントを設定する。
2. 同じ画面でセッションを試しに動かし、システムプロンプトとツールの選び方が、期待どおりに働くかを見る。
3. 期待どおりになったら、エージェントの ID と環境の ID を写し、自分のコードの `sessions.create` に渡す。

画面でできることと、コードが要ることは、次のように分かれます。

- **画面で決められる**：モデル、システムプロンプト、組み込みのツール、MCP サーバー、Skills。
- **コードが要る**：自分のアプリケーションから自動で仕事を頼むこと、結果を別のしくみに渡すこと、カスタムツールの実行。カスタムツールは自分で定義するツールで、Claude は「この引数で使いたい」と求めるだけです。実行して結果を返すのは、自分のコードです。

##### 呼び出しの順番と、コードの例 {#managed-agents-code}

コードだけで行うときの流れは、次のとおりです。**1 と 2 は初めに 1 回だけ**行います。画面で作ったものを使うなら、省けます。**3 から 5 は、依頼のたびに**行います。

1. `agents.create` で、エージェントを作る。
2. `environments.create` で、環境を作る。
3. `sessions.create` で、セッションを作る。`initial_events` に依頼を入れると、**作成と開始が 1 回の呼び出しで済みます**。入れなければ、セッションができるだけで、仕事は始まりません。
4. 終わったことを確かめる。
5. エージェントが `/mnt/session/outputs/` に書いたファイルを、Files API で一覧にして、取り出す。

次は、1 年分の日の出の時刻を計算させ、CSV とグラフを受け取る例です。

```python
import time

import anthropic

client = anthropic.Anthropic()

# 1. エージェントを作る（初めに 1 回）
agent = client.beta.agents.create(
    name="sunrise-chart",
    model="claude-opus-5-6",
    system="計算は Python で行い、成果物は /mnt/session/outputs/ に保存する。",
    tools=[{"type": "agent_toolset_20260401"}],
)

# 2. 環境を作る（初めに 1 回）
environment = client.beta.environments.create(
    name="python-cloud",
    config={
        "type": "cloud",
        "networking": {"type": "limited", "allow_package_managers": True},
    },
)

# 3. 依頼ごとにセッションを作り、同時に始める
session = client.beta.sessions.create(
    agent=agent.id,
    environment_id=environment.id,
    initial_events=[
        {
            "type": "user.message",
            "content": [
                {
                    "type": "text",
                    "text": "北緯 35 度、東経 135 度の、2027 年の日の出の時刻を"
                    "毎日分計算し、sunrise.csv と sunrise.png に保存して。",
                }
            ],
        }
    ],
)

# 4. 終わるのを待つ
while session.status in ("running", "rescheduling"):
    time.sleep(10)
    session = client.beta.sessions.retrieve(session.id)
print(session.status)

# 5. 成果物を一覧にして、取り出す
expected = {"sunrise.csv", "sunrise.png"}
for _ in range(6):
    files = list(
        client.beta.files.list(
            scope_id=session.id,
            betas=["managed-agents-2026-04-01"],
        )
    )
    if expected <= {file.filename for file in files}:
        break
    time.sleep(5)  # 一覧に出るまで、数秒かかることがある

for file in files:
    if file.filename in expected:
        client.files.download(file.id).write_to_file(file.filename)
```

- **`agent_toolset_20260401`**：コマンドの実行、ファイルの操作、Web の検索と取得をまとめた、組み込みのツールです。
- **`networking`**：サンドボックスから出られる通信先です。`limited` は、許した相手だけに絞ります。この例では、パッケージの配布元だけを許しています。省くと `unrestricted` になり、ほぼ制限なく外へ出られます。
- **`scope_id`**：セッションの ID を渡すと、そのセッションのファイルに絞れます。この絞り込みにはベータのヘッダーが要るので、`betas` を書きます。`agents`、`environments`、`sessions` の呼び出しでは、SDK が自動で付けます。
- **一覧に出る時期**：ファイルが一覧に出るのは、書き終えた少しあとです。セッションが `idle`（待機中）になってから、数秒かかることもあります。見つからなければ、少し待って一覧を取り直します。

このコードは、本物の API では動かしていません。まねた応答を返すサーバーを手元に用意し、呼び出しの順番と、ファイルを取り出すところまでを確かめました。本物の API で動かした例は、[3 つの頼み方で、Managed Agents を動かす](#run-managed-agents) にあります。

##### 終わったことを知る方法 {#know-when-finished}

- **状態を問い合わせる**：`sessions.retrieve` で、`status` をくり返し見ます。上の例の形です。
- **イベントのストリーミング**：接続を開いたままにして、途中の様子も、止まったことも、起きたときに受け取ります。止まった知らせは `session.status_idle` です。届くのは接続を開いたあとのイベントだけなので、始める前に開きます。`initial_events` で始めたときなどの、開く前のイベントは、`sessions.events.list` で取れます。
- **Webhook**：状態が変わったときに、Anthropic から、登録しておいた自分の URL へ知らせが届くしくみです。止まった知らせは、名前が少し違い、`session.status_idled` です。**届くのはイベントの `type` と `id` で、中身の全体ではありません。** 知らせを受けたら、対象のセッションを `GET` で取り直します。同じ知らせが 2 回以上届くことも、届かずに終わることもあります。

どの方法でも、**`idle` は「成功した」という意味ではありません。** エージェントが止まって、次の入力を待っている状態です。止まった理由は、`session.status_idle` イベントの `stop_reason` の `type` で見分けます。

- `end_turn`：エージェントが自分の番を終えた。または、こちらが中断させた。
- `requires_action`：カスタムツールの結果や、ツールの実行の承認を待っている。返事を送らないと進まない。
- `budget_reached`：セッションに付けた費用の上限（budget）に達した。

`end_turn` でも、成果物の中身が正しいかは、別に確かめます。

##### 必ず守らせたいことは、設定で決める {#enforce-with-settings}

システムプロンプトは、エージェントへの指示です。「外部のサイトに書き込まない」と書いても、できなくなるわけではありません。公式ドキュメントも、モデルのふるまいは安全のための制御ではないとして、通信の設定と、ツールの実行の許可で制限するように書いています。

- **使わせない**：ツールを無効にします（`enabled: False`）。
- **実行の前に、人が承認する**：`permission_policy` を `always_ask` にします。承認するまで、そのツールは動きません。
- **通信できる相手を絞る**：環境の `networking` を `limited` にし、許す相手だけを `allowed_hosts` に書きます。

次は、Web の取得を無効にし、コマンドの実行の前に承認を求める `tools` です。

```python
tools=[
    {
        "type": "agent_toolset_20260401",
        "configs": [
            {"name": "web_fetch", "enabled": False},
            {"name": "bash", "permission_policy": {"type": "always_ask"}},
        ],
    }
]
```

`web_fetch` を無効にしても、`bash` から外部へ要求を送れます。外部との通信を止めたいなら、環境の `networking` もあわせて絞ります。

`permission_policy` には、次の 3 つがあります。

- `always_allow`：確認なしで動く。Claude API では、組み込みのツールとカスタムツールの既定値です。
- `always_ask`：1 回ごとに承認を待つ。Claude API では、MCP サーバーのツールの既定値です。
- `auto`：許すか、断るか、人に聞くかを、Anthropic のサーバーが判断する。

つまり、組み込みのツールは、何も書かなければ確認なしで動きます。承認が要るなら、自分で設定します。

##### 費用 {#managed-agents-cost}

かかるのは、次の 2 つです。

- **トークン**：使ったモデルの、通常の料金です。プロンプトキャッシュの割引も同じように働きます。
- **セッションの実行時間**：1 時間あたり 0.08 ドル。状態が `running` の間だけ数えます。`idle` で返事を待つ時間は、入りません。

ほかに、Web の検索を使えば、1,000 回あたり 10 ドルがかかります。

公式の計算例は、Claude Opus 5.6 で 1 時間動かし、入力 5 万トークン、出力 1.5 万トークンを使う場合です。

- 入力：50,000 × 4 ドル ÷ 1,000,000 ＝ 0.20 ドル
- 出力：15,000 × 20 ドル ÷ 1,000,000 ＝ 0.30 ドル
- 実行時間：1 時間 × 0.08 ドル ＝ 0.08 ドル
- **合計：0.58 ドル**

**Message Batches API の割引は、使えません。** 結果を急がない仕事でも、Managed Agents で動かせば、トークンは通常の料金です。

料金は、2026 年 12 月 31 日に公式ページで確かめたものです。変わることがあるので、使う前に[料金のページ](https://platform.claude.com/docs/en/about-claude/pricing#claude-managed-agents-pricing)を見てください。

#### 3 つの頼み方で、Managed Agents を動かす {#run-managed-agents}

架空の文具店の売上 30 行から、週報を作らせました。30 行には、重複した 2 行と、空欄のある 2 行が入っています。モデルは `claude-haiku-5-5` です。

- **段階 1**：Console の画面から頼む。
- **段階 2**：プログラムから頼み、プログラムはすぐに終わる。
- **段階 3**：段階 2 と同じセッションに、続きを 1 文で頼む。

どの段階でも、Claude は Anthropic の側の環境で Python を動かして集計し、週報を `/mnt/session/outputs/` に保存して、待機中になりました。

##### 頼み方の違い {#run-managed-agents-code}

**段階 1** では、コードを書きません。設定を文章で頼んでエージェントを作り、そのままテスト用のセッションで依頼しました。できた週報は、画面で見ることも、ダウンロードすることもできました。公式ドキュメントは、モデルやツールなどの項目ごとに設定する画面を説明していますが、2027 年 1 月 1 日に使った画面は、文章で頼む形でした。

**段階 2** は、[コードの例](#managed-agents-code)と同じように、`sessions.create` で依頼も渡します。違いは 2 つです。終わりを待つ部分をなくし、次の `budget`（費用の上限）を足しました。

```python
budget={
    "type": "limit",
    "max_list_cost": {
        "amount": "20",  # 20 セント
        "currency": "USD",
    },
},
```

**段階 3** は、同じセッションの ID に、1 文だけを送ります。売上のデータも、前の週報も送りません。

```python
text = (
    "さっきの週報に、"
    "商品別の売上の表を足してください。"
)
client.beta.sessions.events.send(
    session_id,
    events=[{
        "type": "user.message",
        "content": [{
            "type": "text",
            "text": text,
        }],
    }],
)
```

##### 実行した結果 {#run-managed-agents-result}

<figure class="fig" id="fig-run-managed-agents" style="scroll-margin-top:140px">
<svg viewBox="0 0 360 496" role="img" aria-labelledby="fig-run-managed-agents-title" style="min-width:0;max-width:460px">
<title id="fig-run-managed-agents-title">段階 2 と段階 3 の流れ。自分のパソコンのプログラムが依頼とデータを送って終わり、そのあと Anthropic の側で Claude が集計して週報を保存する。会話とファイルが残る。約 40 分後に 1 文だけを送ると、Claude が残っていた内容を使って週報に表を足す。最後に、別のプログラムで週報を受け取る</title>
<g class="fig-teal"><rect x="20" y="8" width="320" height="72" rx="8"/><text class="fig-ts" x="180" y="24" text-anchor="middle" dominant-baseline="central">自分のパソコン</text><text class="fig-th" x="180" y="44" text-anchor="middle" dominant-baseline="central">段階 2：依頼とデータを送って終わる</text><text class="fig-ts" x="180" y="64" text-anchor="middle" dominant-baseline="central">20:25:48</text></g>
<line class="fig-arr" x1="180" y1="80" x2="180" y2="100"/><path class="fig-head" d="M175 96 L180 104 L185 96"/>
<g class="fig-purple"><rect x="20" y="104" width="320" height="72" rx="8"/><text class="fig-ts" x="180" y="120" text-anchor="middle" dominant-baseline="central">Anthropic の側</text><text class="fig-th" x="180" y="140" text-anchor="middle" dominant-baseline="central">Claude が集計し、週報を保存する</text><text class="fig-ts" x="180" y="160" text-anchor="middle" dominant-baseline="central">20:26:01〜20:26:12（プログラムは終了済み）</text></g>
<line class="fig-arr" x1="180" y1="176" x2="180" y2="220"/><path class="fig-head" d="M175 216 L180 224 L185 216"/>
<text class="fig-ts" x="192" y="198" text-anchor="start" dominant-baseline="central">会話とファイルが残る</text>
<g class="fig-teal"><rect x="20" y="224" width="320" height="92" rx="8"/><text class="fig-ts" x="180" y="240" text-anchor="middle" dominant-baseline="central">自分のパソコン</text><text class="fig-th" x="180" y="260" text-anchor="middle" dominant-baseline="central">段階 3：1 文だけを送って終わる</text><text class="fig-ts" x="180" y="280" text-anchor="middle" dominant-baseline="central">21:04:36</text><text class="fig-ts" x="180" y="300" text-anchor="middle" dominant-baseline="central">売上のデータと週報は、送らない</text></g>
<line class="fig-arr" x1="180" y1="316" x2="180" y2="336"/><path class="fig-head" d="M175 332 L180 340 L185 332"/>
<g class="fig-purple"><rect x="20" y="340" width="320" height="72" rx="8"/><text class="fig-ts" x="180" y="356" text-anchor="middle" dominant-baseline="central">Anthropic の側</text><text class="fig-th" x="180" y="376" text-anchor="middle" dominant-baseline="central">残っていた内容を使い、表を足す</text><text class="fig-ts" x="180" y="396" text-anchor="middle" dominant-baseline="central">21:04:42〜21:04:46</text></g>
<line class="fig-arr" x1="180" y1="412" x2="180" y2="432"/><path class="fig-head" d="M175 428 L180 436 L185 428"/>
<g class="fig-teal"><rect x="20" y="436" width="320" height="52" rx="8"/><text class="fig-ts" x="180" y="452" text-anchor="middle" dominant-baseline="central">自分のパソコン</text><text class="fig-th" x="180" y="472" text-anchor="middle" dominant-baseline="central">別のプログラムで、週報を受け取る</text></g>
</svg>
<figcaption>図 1　頼んだプログラムが終わったあとに、Anthropic の側で作業が進む。緑が自分のパソコン、紫が Anthropic の側。</figcaption>
</figure>

- **金額**：3 つとも正しい結果でした（合計 42,890 円）。
- **段階 2**：Claude がツールを使い始めたのは、頼んだプログラムが終わった 13 秒後でした。
- **段階 3**：約 40 分後に頼むと、前の週報に、正しい商品別の表が足されました。
- **止まった理由**：段階 2 と 3 の `stop_reason` は、どちらも `end_turn` でした。
- **費用**：段階 2 と 3 を合わせて 1 セントでした（セント単位に丸めた表示）。

頼んだプログラムが終わっても、作業は Anthropic の側で進みます。会話とファイルも残るので、続きは 1 文で頼めます。**くり返しの処理、作業する場所、会話とファイルの保存を、自分で作る必要はありません。**

##### 使うときの注意 {#run-managed-agents-notes}

- **記録は、消すまで残る**：セッションを削除すると、元に戻せません。エージェントが作ったファイルも消えるので、先に取り出します。
- **費用は、上限を少し超えることがある**：上限に達したときに処理中のリクエストは、最後まで動きます。

それぞれ 1 回ずつ、短い作業を動かした結果です。長い作業は試していません。

### Agent SDK を自分で動かすときの注意

#### 動いているときの構成 {#agent-sdk-processes}

Agent SDK は、`claude` というプログラムを、別のプロセス（動いているプログラム）として起動して使うライブラリです。動いている間、自分のマシンには 2 つのプロセスがあります。

<figure class="fig" id="fig-sdk-processes" style="scroll-margin-top:140px">
<svg viewBox="0 0 360 500" role="img" aria-labelledby="fig-sdk-processes-title" style="min-width:0;max-width:460px">
<title id="fig-sdk-processes-title">Agent SDK が動くときの構成。Anthropic の側にあるのは、モデルの Claude。自分のマシンには、アプリのプロセスと claude のプロセスの 2 つがある。アプリのプロセスには、自分のコードと Agent SDK、カスタムツールがある。claude のプロセスには、ループと組み込みツールがある。Agent SDK が claude のプロセスを起動する。ループは、組み込みツールと、アプリの中のカスタムツールを呼ぶ。カスタムツールは、内部のシステムに届く。ループは、会話とツールの結果を Claude に送り、返事を受け取る</title>
<g class="fig-gray"><rect x="8" y="8" width="344" height="84" rx="10"/><text class="fig-th" x="20" y="26" dominant-baseline="central">Anthropic の側</text></g>
<g class="fig-purple"><rect x="206" y="38" width="138" height="42" rx="8"/><text class="fig-th" x="275" y="59" text-anchor="middle" dominant-baseline="central">Claude（モデル）</text></g>
<g class="fig-gray"><rect x="8" y="156" width="344" height="262" rx="10"/><text class="fig-th" x="20" y="174" dominant-baseline="central">自分のマシン</text></g>
<g class="fig-gray"><rect x="16" y="194" width="148" height="212" rx="10"/><text class="fig-th" x="28" y="212" dominant-baseline="central">アプリのプロセス</text></g>
<g class="fig-gray"><rect x="206" y="194" width="138" height="212" rx="10"/><text class="fig-th" x="218" y="212" dominant-baseline="central">claude のプロセス</text></g>
<g class="fig-teal"><rect x="26" y="232" width="128" height="52" rx="8"/><text class="fig-ts" x="90" y="248" text-anchor="middle" dominant-baseline="central">自分のコード</text><text class="fig-ts" x="90" y="268" text-anchor="middle" dominant-baseline="central">と Agent SDK</text></g>
<g class="fig-teal"><rect x="26" y="352" width="128" height="42" rx="8"/><text class="fig-ts" x="90" y="373" text-anchor="middle" dominant-baseline="central">カスタムツール</text></g>
<g class="fig-amber"><rect x="216" y="232" width="118" height="52" rx="8"/><text class="fig-ts" x="275" y="258" text-anchor="middle" dominant-baseline="central">ループ</text></g>
<g class="fig-amber"><rect x="216" y="352" width="118" height="42" rx="8"/><text class="fig-ts" x="275" y="373" text-anchor="middle" dominant-baseline="central">組み込みツール</text></g>
<line class="fig-arr" x1="154" y1="258" x2="212" y2="258"/><path class="fig-head" d="M207 253 L216 258 L207 263"/>
<text class="fig-ts" x="185" y="246" text-anchor="middle" dominant-baseline="central">起動</text>
<line class="fig-arr" x1="236" y1="284" x2="157" y2="349"/><path class="fig-head" d="M157.6 341.9 L154 351 L163.8 349.6"/>
<text class="fig-ts" x="180" y="310" text-anchor="middle" dominant-baseline="central">呼ぶ</text>
<line class="fig-arr" x1="290" y1="284" x2="290" y2="348"/><path class="fig-head" d="M285 343 L290 352 L295 343"/>
<text class="fig-ts" x="298" y="316" text-anchor="start" dominant-baseline="central">呼ぶ</text>
<line class="fig-arr" x1="246" y1="194" x2="246" y2="84"/><path class="fig-head" d="M241 89 L246 80 L251 89"/>
<text class="fig-ts" x="238" y="124" text-anchor="end" dominant-baseline="central">会話とツールの結果</text>
<line class="fig-arr" x1="308" y1="80" x2="308" y2="190"/><path class="fig-head" d="M303 185 L308 194 L313 185"/>
<text class="fig-ts" x="316" y="124" text-anchor="start" dominant-baseline="central">返事</text>
<line class="fig-arr" x1="90" y1="394" x2="90" y2="446"/><path class="fig-head" d="M85 441 L90 450 L95 441"/>
<g class="fig-gray"><rect x="26" y="450" width="128" height="40" rx="8"/><text class="fig-ts" x="90" y="470" text-anchor="middle" dominant-baseline="central">内部のシステム</text></g>
</svg>
<figcaption>図 2　Agent SDK が動くときの構成。自分のマシンには、2 つのプロセスがある。モデルは、自分のマシンにはない。</figcaption>
</figure>

1. 自分のコードが、SDK の `query` などを呼ぶ。
2. SDK が、`claude` を子プロセスとして起動する。
3. **`claude` のプロセス**が、ループを回す。`Read` や `Bash` などの組み込みツールも、こちらの側で動く。
4. `@tool` で作った**カスタムツールは、アプリのプロセスの中**で動く。自分のアプリの関数なので、アプリの中の変数や、開いているデータベースの接続を使える。
5. ツールの結果は、次のリクエストで Claude に送られる。

**自分のマシンで動くのは、ループとツールです。モデルではありません。** Agent SDK を自分のサーバーに置いても、会話とツールの結果は、モデルを動かしている側に送られます。「データを外に一切出さない」という条件は、Agent SDK を選ぶだけでは満たせません。ツールの結果からは、送ってよい項目だけを返すようにします。

この構成は、Python の Agent SDK（0.2.205）を、まねた応答を返す手元のサーバーにつないで確かめました。本物の API では動かしていません。

- カスタムツールの中で調べたプロセスの番号は、アプリと同じでした。
- アプリの子プロセスとして、`claude` が動いていました。`Bash` のコマンドを起動したのも、この `claude` でした。
- カスタムツールが返した文は、次のリクエストに入っていました。

#### 記録と、作ったファイルの置き場所 {#agent-sdk-local-state}

- 1 つのセッションが、1 つの `claude` のプロセスになります。会話の記録、`CLAUDE.md`、作ったファイルは、**そのサーバーのディスク**にあります。
- コンテナ（中身をまとめて動かす、使い捨ての環境）を作り直すと、消えます。続きから再開したいなら、記録を外に保存します（`SessionStore`）。

### 試験での見分け方

1. 「手順は決まっている」「毎回同じ」→ ワークフロー。「何が必要かは調べてみないと分からない」→ エージェント。
2. 「監査で、承認の前に支払いがないことを示す」→ その部分は、コードで順番を固定する。記録だけでは、防いだことにならない。
3. 「小さなチームで、基盤を持ちたくない」「長時間」→ マネージド。「データを残せない」→ マネージドを外す。
4. 担当を増やす選択肢は、増やす理由が問題文になければ外す。
5. 「既存のアプリケーションの中で」「Claude Code と同じツールとフックで」→ Agent SDK。ただし、モデルは自分のサーバーでは動かない。
6. 「1 つ変えると、ほかも決め直しになる」→ 並列の担当に分けず、1 つのエージェントで進める。
7. 「決まった順番の短い処理」「送る内容を自分で把握したい」→ [Messages API を直接呼ぶ](#framework-or-api)。

### 紛らわしいもの

- **並列化と、調整役と担当は違う。** 並列化は、分け方が前もって決まっています。調整役は、入力を見てから分けます。
- **ワークフローの中でも、Claude を使う。** 違いは、次の工程を決めるのがコードか、Claude かです。

## 1.2 Agent SDK による構築とフック

### 要点

- **ループは SDK が回し、範囲は自分が決める。** 使えるツール、許可、上限、フックを、オプションで渡します。
- **必ず起きてほしいことは、フックに書く。** プロンプトに「必ず記録して」と書くのではなく、`PostToolUse` で記録します。
- **既定の値を知っておく。** Claude Code と同じと思い込むと、違う動きをします。

### エージェントの定義

```python
options = ClaudeAgentOptions(
    system_prompt="あなたは請求の問い合わせの担当です。…",
    tools=["Read", "Grep", "Agent"],
    allowed_tools=["Read", "Grep", "Agent"],
    agents={
        "policy-checker": AgentDefinition(
            description="返金の規程を確かめるときに使う。",
            prompt="規程の文書だけを根拠に答える。…",
            tools=["Read", "Grep"],
            model="haiku",
        )
    },
    hooks={
        "PreToolUse": [
            HookMatcher(matcher="Bash", hooks=[check_command])
        ]
    },
    max_turns=20,
    max_budget_usd=1.0,
)
```

（説明のための例です。`check_command` は、自分で書く関数です。）

| 項目 | はたらき | 間違えやすいところ |
|---|---|---|
| `system_prompt` | 役割と決まり | 書かないと、**最小限**のプロンプトになる。Claude Code と同じにするには、`claude_code` のプリセットを指定する |
| `tools` | 使える組み込みのツールを決める | 書かないと、組み込みのツールが使える状態になる |
| `allowed_tools` | 確認なしで通すツール | **ツールを絞る設定ではない** |
| `disallowed_tools` | 使わせないツール | どの許可モードでも効く |
| `agents` | サブエージェントの定義 | `description` が、Claude が任せる相手を選ぶ手がかりになる |
| `setting_sources` | 読み込む設定ファイルの範囲 | 書かないと、フォルダーの `CLAUDE.md`、設定、フックも読み込む |
| `max_turns`、`max_budget_usd` | 上限 | 既定では、上限がない |

### 演習：エージェントとフックを動かす {#agent-sdk-practice}

小さなエージェントを作り、フックを足して、`updatedInput` の正しい書き方と誤った書き方を比べます。前の演習のコードを、順に書き換えます。

#### 最小のエージェントを動かす {#run-minimal-agent}

フックを付けない、いちばん小さな例です。Claude に、ファイルを 1 つ書かせます。使えるツールは、ファイルを書く `Write` だけにします。

##### 準備

Python 3.10 以上と、Claude Console の API キーが要ります。実行すると、API の利用料がかかります。次は、macOS と Linux での手順です。

作業用のフォルダーと、エージェントがファイルを書くフォルダー（`work`）を作ります。

```bash
mkdir -p agent_sdk_lab/work
```

```bash
cd agent_sdk_lab
```

仮想環境（このフォルダーだけで使う、ライブラリの置き場所）を作り、Agent SDK を入れます。

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install claude-agent-sdk
```

API キーは、環境変数 `ANTHROPIC_API_KEY` で渡します。`your-api-key` を、自分のキーに置き換えます。キーは、コードには書きません。SDK は、`.env` ファイルを自動では読み込みません。

```bash
export ANTHROPIC_API_KEY=your-api-key
```

##### コード

次の内容を、`agent_sdk_lab` の中に `step1.py` という名前で保存します。

```python
import asyncio
from pathlib import Path

from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, query

WORK = Path(__file__).parent / "work"
REPORT = WORK / "report.md"

options = ClaudeAgentOptions(
    model="claude-haiku-4-5",
    cwd=WORK,                 # エージェントの作業フォルダー
    tools=["Write"],          # 使える組み込みのツールは Write だけ
    allowed_tools=["Write"],  # Write は確認なしで実行してよい
    max_turns=4,              # くり返しの回数の上限
    max_budget_usd=0.05,      # 費用の上限の目安（ドル）
    setting_sources=[],       # ふだんの Claude Code の設定とフックを読み込まない
    strict_mcp_config=True,   # ふだんの MCP サーバーを読み込まない
)


async def main():
    REPORT.unlink(missing_ok=True)  # 前回の report.md を消してから始める

    prompt = f"{REPORT} に「こんにちは」とだけ書いてください。"
    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if hasattr(block, "text"):
                    print("Claude の文章:", block.text)
                elif hasattr(block, "name"):
                    print("ツールの呼び出し:", block.name, block.input)
        elif isinstance(message, ResultMessage):
            print("終了:", message.subtype, "/ 費用の見積もり（ドル）:", message.total_cost_usd)

    print("report.md はあるか:", REPORT.exists())


if __name__ == "__main__":
    asyncio.run(main())
```

| 書くもの | はたらき |
|---|---|
| `query(prompt=…, options=…)` | エージェントを始める。ループは SDK が回す |
| `async for message in …` | ループの途中で届くメッセージを、1 つずつ受け取る |
| `AssistantMessage` | Claude の応答。文章か、ツールの呼び出しが入る |
| `ResultMessage` | 最後に届く結果。終わり方と、費用の見積もりが入る |

`async def` は、待ち時間のある処理を扱える関数の書き方です。`asyncio.run(main())` は、その関数を最後まで動かします。くわしくは、[用語集の「非同期処理」](./developer-glossary#async)で説明しています。

##### 実行

```bash
python step1.py
```

次は、実行結果の例です（ファイルの場所は、途中を `...` に省いています）。文章と費用は、実行のたびに変わります。

```text
ツールの呼び出し: Write {'file_path': '/.../agent_sdk_lab/work/report.md', 'content': 'こんにちは'}
Claude の文章: 完了しました。ファイル `/.../agent_sdk_lab/work/report.md` に「こんにちは」と書き込みました。
終了: success / 費用の見積もり（ドル）: 0.0047431999999999995
report.md はあるか: True
```

最初に「claude.ai connectors are disabled」で始まる案内が出ることがあります。API キーで動かすときは、claude.ai へのログインが要る機能を使えないためで、エラーではありません。

##### 結果から分かること

1. **Claude が決めたのは、ツールの名前と入力です。** `file_path` と `content` は、依頼の文章をもとに Claude が作りました。
2. **ファイルを書いたのは、Agent SDK です。** Messages API でループを自作するときと違い、`Write` を実行するコードも、`tool_result` を返すコードも書いていません。
3. **終わり方は `subtype` で見ます。** `success` のほかに、上限に達したときの `error_max_turns` と `error_max_budget_usd` があります。
4. **ツールを使ったターンと、最後の文章のターンを、別に数えます。** `max_turns=1` では、ファイルを書いたあとの文章まで進めません。

`max_budget_usd` は、応答が届いたあとで比べるので、最後の 1 回の応答の分だけ、上限を超えることがあります。`total_cost_usd` は SDK が計算した見積もりで、請求の額ではありません。

`Write` とだけ書いた `allowed_tools` は、**どこに書くかを限りません**。書く場所や内容を、実行の前に調べたり直したりするには、`PreToolUse` のフックを使います（[PreToolUse のフックで、入力を書き換える](#rewrite-tool-input)）。

#### フックを足して、`input_data` を見る {#see-input-data}

前の節のエージェントに、`PreToolUse` のフックを 1 つ足します。このフックは、操作を止めも直しもしません。**いつ呼ばれ、何が渡されるか**を表示するだけです。

フックの関数は、**コールバック関数**です。自分のコードでは呼ばず、SDK に登録しておき、ツールを実行する直前に SDK が呼びます。

##### コード

前の節と同じ `agent_sdk_lab` の中に、`step2.py` という名前で保存します。仮想環境と API キーの準備も、前の節と同じです。

```python
import asyncio
import json
from pathlib import Path

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    HookMatcher,
    ResultMessage,
    query,
)

WORK = Path(__file__).parent / "work"
REPORT = WORK / "report.md"


# フックの関数。自分では呼ばない。SDK が、ツールを実行する直前に呼ぶ
async def show_input(input_data, tool_use_id, context):
    print("--- フックが呼ばれました ---")
    print("この時点で report.md はあるか:", REPORT.exists())
    print(json.dumps(input_data, ensure_ascii=False, indent=2))
    print("--- フックを終わります ---")
    return {}  # 判断なし。ツールは、ふだんどおりに実行される


options = ClaudeAgentOptions(
    model="claude-haiku-4-5",
    cwd=WORK,                 # エージェントの作業フォルダー
    tools=["Write"],          # 使える組み込みのツールは Write だけ
    allowed_tools=["Write"],  # Write は確認なしで実行してよい
    max_turns=4,              # くり返しの回数の上限
    max_budget_usd=0.05,      # 費用の上限の目安（ドル）
    setting_sources=[],       # ふだんの Claude Code の設定とフックを読み込まない
    strict_mcp_config=True,   # ふだんの MCP サーバーを読み込まない
    # Write を実行する直前に show_input を呼ぶよう、SDK に登録する
    hooks={"PreToolUse": [HookMatcher(matcher="Write", hooks=[show_input])]},
)


async def main():
    REPORT.unlink(missing_ok=True)  # 前回の report.md を消してから始める

    prompt = f"{REPORT} に「こんにちは」とだけ書いてください。"
    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if hasattr(block, "text"):
                    print("Claude の文章:", block.text)
                elif hasattr(block, "name"):
                    print("ツールの呼び出し:", block.name, block.input)
        elif isinstance(message, ResultMessage):
            print("終了:", message.subtype, "/ 費用の見積もり（ドル）:", message.total_cost_usd)

    print("report.md はあるか:", REPORT.exists())


if __name__ == "__main__":
    asyncio.run(main())
```

前の節のコードとの違いは、次の 3 つです。

| 足したもの | はたらき |
|---|---|
| `show_input` | フックの関数。渡された `input_data` を表示し、`{}` を返す |
| `HookMatcher(matcher="Write", hooks=[show_input])` | `Write` のときに `show_input` を呼ぶ、という組。`show_input()` ではなく、`()` を付けずに関数そのものを渡す |
| `hooks={"PreToolUse": […]}` | ツールを実行する前、という時点に登録する |

`show_input` を呼ぶ行は、このファイルのどこにもありません。

##### 実行

```bash
python step2.py
```

次は、実行結果の例です。ファイルの場所と ID の値は、`...` に省いています。

```text
ツールの呼び出し: Write {'file_path': '/.../agent_sdk_lab/work/report.md', 'content': 'こんにちは'}
--- フックが呼ばれました ---
この時点で report.md はあるか: False
{
  "session_id": "...",
  "transcript_path": "...",
  "cwd": "/.../agent_sdk_lab/work",
  "prompt_id": "...",
  "permission_mode": "default",
  "model": "claude-haiku-4-5",
  "context_window": {
    "context_window_size": 200000
  },
  "hook_event_name": "PreToolUse",
  "tool_name": "Write",
  "tool_input": {
    "file_path": "/.../agent_sdk_lab/work/report.md",
    "content": "こんにちは"
  },
  "tool_use_id": "..."
}
--- フックを終わります ---
Claude の文章: 完了しました！`/.../agent_sdk_lab/work/report.md` に「こんにちは」と書き込みました。
終了: success / 費用の見積もり（ドル）: 0.004581699999999999
report.md はあるか: True
```

##### 結果から分かること

1. **フックは、ツールの実行の前に動きます。** フックの中では `report.md` がまだなく（`False`）、最後にはあります（`True`）。
2. **`tool_name` と `tool_input` で、これから起きることが分かります。** `tool_name` はツールの名前です。`tool_input` は Claude が決めた入力で、`Write` では `file_path` と `content` が入ります。項目は、ツールごとに違います。
3. **`{}` は「許可」ではなく「判断なし」です。** フックが何も決めなかったので、通常の権限の判定に進みました。この例で `Write` が実行されたのは、`allowed_tools` に `Write` があるからです。

| `input_data` の項目 | 意味 |
|---|---|
| `hook_event_name` | 起きたイベントの名前 |
| `tool_name` | 呼ばれたツールの名前 |
| `tool_input` | そのツールに渡される入力 |
| `tool_use_id` | その呼び出しの ID |
| `cwd` | 作業フォルダー |
| `permission_mode` | 今の許可モード |

用語の 1 つずつの説明は、[用語集の「フックの入力と出力」](./developer-glossary#hook-io)にあります。`{}` の代わりに指示を返して、操作を止めたり直したりする方法は、[PreToolUse のフックで、入力を書き換える](#rewrite-tool-input)で説明します。

#### `updatedInput` の置き場所を間違えると、どうなるか {#misplaced-updated-input}

フックでツールの入力を変えるには、[`updatedInput`](./developer-glossary#updated-input) を返します。正しい置き場所は、`hookSpecificOutput` の**中**です。ここでは、わざと**外側**に置いて、何が起きるかを見ます。

##### コード

`agent_sdk_lab` の中に、`step3.py` という名前で保存します。フックは、書き込み先を `work/report.md` から `work/drafts/report.md` に変えようとします。

```python
import asyncio
from pathlib import Path

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    HookMatcher,
    ResultMessage,
    query,
)

WORK = Path(__file__).parent / "work"
REPORT = WORK / "report.md"            # Claude に頼む書き込み先
DRAFT = WORK / "drafts" / "report.md"  # フックで変えたい書き込み先


# フックの関数。書き込み先を drafts の中に変えようとする
async def redirect(input_data, tool_use_id, context):
    tool_input = input_data["tool_input"]
    print("フックが受け取った書き込み先:", tool_input["file_path"])
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "allow",
        },
        # 誤り：hookSpecificOutput の外側に置いている
        "updatedInput": {**tool_input, "file_path": str(DRAFT)},
    }


options = ClaudeAgentOptions(
    model="claude-haiku-4-5",
    cwd=WORK,                 # エージェントの作業フォルダー
    tools=["Write"],          # 使える組み込みのツールは Write だけ
    allowed_tools=["Write"],  # Write は確認なしで実行してよい
    max_turns=4,              # くり返しの回数の上限
    max_budget_usd=0.05,      # 費用の上限の目安（ドル）
    setting_sources=[],       # ふだんの Claude Code の設定とフックを読み込まない
    strict_mcp_config=True,   # ふだんの MCP サーバーを読み込まない
    # Write を実行する直前に redirect を呼ぶよう、SDK に登録する
    hooks={"PreToolUse": [HookMatcher(matcher="Write", hooks=[redirect])]},
)


async def main():
    REPORT.unlink(missing_ok=True)  # 前回のファイルを消してから始める
    DRAFT.unlink(missing_ok=True)

    prompt = f"{REPORT} に「こんにちは」とだけ書いてください。"
    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if hasattr(block, "text"):
                    print("Claude の文章:", block.text)
                elif hasattr(block, "name"):
                    print("ツールの呼び出し:", block.name, block.input)
        elif isinstance(message, ResultMessage):
            print("終了:", message.subtype, "/ 費用の見積もり（ドル）:", message.total_cost_usd)

    print("work/report.md はあるか:", REPORT.exists())
    print("work/drafts/report.md はあるか:", DRAFT.exists())


if __name__ == "__main__":
    asyncio.run(main())
```

`{**tool_input, "file_path": …}` は、元の入力をすべて写し、`file_path` だけを変えた辞書です。この部分は正しく、誤りは**置き場所だけ**です。

##### 実行

```bash
python step3.py
```

次は、実行結果の例です。ファイルの場所は、`...` に省いています。

```text
ツールの呼び出し: Write {'file_path': '/.../agent_sdk_lab/work/report.md', 'content': 'こんにちは'}
フックが受け取った書き込み先: /.../agent_sdk_lab/work/report.md
Claude の文章: 完了しました！ファイル `/.../agent_sdk_lab/work/report.md` に「こんにちは」と書き込みました。
終了: success / 費用の見積もり（ドル）: 0.0047347
work/report.md はあるか: True
work/drafts/report.md はあるか: False
```

##### 結果から分かること

1. **書き込み先は、変わりませんでした。** 元の `work/report.md` に書かれ、`work/drafts/report.md` はできていません。
2. **エラーは出ません。** フックは呼ばれ、最後は `success` です。この出力のどこにも、書き換えが効かなかったとは書かれていません。
3. **`success` は、フックが思いどおりに働いた証拠になりません。** 書き換えを確かめるには、実際にどこに書かれたかを見ます。

##### コードのどこを見るか

`updatedInput` が、**どのかっこの中にあるか**を見ます。

```python
# 誤り：hookSpecificOutput のかっこが閉じたあとにある
return {
    "hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "allow",
    },
    "updatedInput": {**tool_input, "file_path": str(DRAFT)},
}

# 正しい形：hookSpecificOutput のかっこの中にある
return {
    "hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "allow",
        "updatedInput": {**tool_input, "file_path": str(DRAFT)},
    },
}
```

正しい形を実行した結果は、[次の節](#correct-updated-input)にあります。戻り値の 2 つの層と、ほかの間違え方は、[PreToolUse のフックで、入力を書き換える](#rewrite-tool-input)で説明します。

#### `updatedInput` を正しい場所に置いて、確かめる {#correct-updated-input}

前の節のフックで、`updatedInput` を `hookSpecificOutput` の**中**に移します。変える処理は、これだけです。

##### コード

`step3.py` を写して `step4.py` という名前で保存し、`redirect` を次のものに替えます。ほかの部分は同じです。

```python
# フックの関数。書き込み先を drafts の中に変えようとする
async def redirect(input_data, tool_use_id, context):
    tool_input = input_data["tool_input"]
    print("フックが受け取った書き込み先:", tool_input["file_path"])
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "allow",
            # 正しい：hookSpecificOutput の中に置いている
            "updatedInput": {**tool_input, "file_path": str(DRAFT)},
        },
    }
```

`{**tool_input, …}` で、書き込む中身（`content`）など、変えない項目も含めています。`updatedInput` は、入力の全体を置き換えるからです。

##### 実行

```bash
python step4.py
```

次は、実行結果の例です。ファイルの場所は、`...` に省いています。

```text
ツールの呼び出し: Write {'file_path': '/.../agent_sdk_lab/work/report.md', 'content': 'こんにちは'}
フックが受け取った書き込み先: /.../agent_sdk_lab/work/report.md
Claude の文章: 完了しました。ファイル `/.../agent_sdk_lab/work/report.md` に「こんにちは」と書き込みました。
終了: success / 費用の見積もり（ドル）: 0.0047752
work/report.md はあるか: False
work/drafts/report.md はあるか: True
```

##### 結果から分かること

1. **書き込み先が、変わりました。** `work/report.md` はなく、`work/drafts/report.md` ができました。前の節とは、結果が逆です。
2. **はじめの 2 行に出るのは、置き換える前の入力です。** Claude が決めた入力と、フックが受け取った入力なので、`work/report.md` のままです。
3. **Claude の文章は、実際の書き込み先と違いました。** ツールの結果には `work/drafts/report.md` に作ったと書かれていましたが、Claude は `work/report.md` に書き込んだと答えました。これは 1 回の実行での結果で、いつもこうなるとは限りません。

入力を書き換えたときは、**Claude の文章ではなく、実際のファイルか、ツールの結果で確かめます。**

#### `updatedInput` に、変えない項目を入れないと、どうなるか {#missing-updated-input-field}

今度は、置き場所は正しいまま、`**tool_input` を外します。`updatedInput` に入るのは、`file_path` だけです。

##### コード

`step4.py` を写して `step5.py` という名前で保存し、次の 3 か所を変えます。2 と 3 は、ツールの結果を画面に出すための変更です。

1. `redirect` を、次のものに替えます。

```python
# フックの関数。書き込み先を drafts の中に変えようとする
async def redirect(input_data, tool_use_id, context):
    tool_input = input_data["tool_input"]
    print("フックが受け取った書き込み先:", tool_input["file_path"])
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "allow",
            # 誤り：**tool_input がないので、content がなくなる
            "updatedInput": {"file_path": str(DRAFT)},
        },
    }
```

2. `claude_agent_sdk` から読み込む名前に、`ResultError` と `UserMessage` を足します。

3. `main` を、次のものに替えます。

```python
async def main():
    REPORT.unlink(missing_ok=True)  # 前回のファイルを消してから始める
    DRAFT.unlink(missing_ok=True)

    prompt = f"{REPORT} に「こんにちは」とだけ書いてください。"
    try:
        async for message in query(prompt=prompt, options=options):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if hasattr(block, "text"):
                        print("Claude の文章:", block.text)
                    elif hasattr(block, "name"):
                        print("ツールの呼び出し:", block.name, block.input)
            elif isinstance(message, UserMessage):
                for block in message.content:
                    if hasattr(block, "tool_use_id"):  # ツールの結果（Claude に返る内容）
                        print("ツールの結果:", block.content)
            elif isinstance(message, ResultMessage):
                print("終了:", message.subtype, "/ 費用の見積もり（ドル）:", message.total_cost_usd)
    except ResultError as error:  # Claude がやり直しを続け、回数の上限に達したとき
        print("途中で止まりました:", error)

    print("work/report.md はあるか:", REPORT.exists())
    print("work/drafts/report.md はあるか:", DRAFT.exists())
```

ツールの結果は、`UserMessage` の中のブロックに入っています。

##### 実行

```bash
python step5.py
```

次は、実行結果の例です。ファイルの場所は `...` に省き、くり返しの部分も省いています。

```text
ツールの呼び出し: Write {'file_path': '/.../agent_sdk_lab/work/report.md', 'content': 'こんにちは'}
フックが受け取った書き込み先: /.../agent_sdk_lab/work/report.md
ツールの結果: PreToolUse hook for Write returned updatedInput that failed schema validation: Write failed due to the following issue:
The required parameter `content` is missing
The tool input from the model was valid; the hook's rewrite of it was not.
（同じエラーが、あと 2 回。途中の Claude の文章と合わせて省略）
終了: success / 費用の見積もり（ドル）: 0.02832195
work/report.md はあるか: False
work/drafts/report.md はあるか: False
```

「ツールの結果」の後ろの 2 行は、次の意味です。

- **`The required parameter 'content' is missing`**：必須の項目 `content` がありません。
- **`The tool input from the model was valid; the hook's rewrite of it was not.`**：Claude が決めた入力は正しく、フックの書き換えが正しくありません。

##### 結果から分かること

1. **`updatedInput` は、入力の全体と入れ替わります。** `file_path` だけを返したので、`content` がなくなりました。変えない項目も、`**tool_input` で含めます。
2. **Claude がやり直しても、直りません。** Claude は 3 回とも `content` を付けて呼び出しましたが、フックが毎回外しました。直すのは、プロンプトではなくフックのコードです。
3. **最後の `success` は、ファイルができたという意味ではありません。** エージェントの実行が終わったという意味です。ファイルは、どちらの場所にもできていません。

##### 3 つの実行を比べる

| フックの書き方 | ツールの結果 | 書かれた場所 | 最後の表示 |
|---|---|---|---|
| [`hookSpecificOutput` の外側に置く](#misplaced-updated-input) | エラーなし | 元の場所 | `success` |
| [中に置き、`**tool_input` も入れる](#correct-updated-input) | エラーなし | 変えた場所 | `success` |
| 中に置き、`**tool_input` を入れない | エラー | なし | `success` |

最後の表示は、3 つとも同じです。フックが正しく働いたかは、**実際のファイルか、ツールの結果**で確かめます。

### サブエージェントが受け取るもの

サブエージェントには、**親の会話も、親のシステムプロンプトも届きません**（会話ごと引き継ぐ「フォーク」という形を除きます）。届くのは、自分のプロンプト、任せるときの文章、ツールの定義、プロジェクトの `CLAUDE.md` です。調べたファイルの場所や決まったことは、任せる文章に書きます。

親に戻るのは、最後の報告だけです。詳しくは [サブエージェントが受け取るもの、受け取らないもの](./architect-1-agents#サブエージェントが受け取るもの、受け取らないもの) にあります。

サブエージェントは、さらにサブエージェントを呼べます（既定では 3 段まで）。増えすぎを防ぐには、深さ、同時に動く数、費用の上限を設定します。

### 独自のツール

- Agent SDK では、自分の関数を、同じプログラムの中の MCP サーバーとして渡します。名前は `mcp__<サーバー名>__<ツール名>` になります。`allowed_tools` にも、この形で書きます。
- 失敗したときは、例外で止めず、`isError` を付けて、直し方の分かる文を返します。Claude が読んで、次の手を考えられます。
- 読むだけのツールには `readOnlyHint` を付けると、並列に実行できます。これは**目印**で、書き込みを防ぐ力はありません（[分野 8 の「ツールの注釈と、並列の実行」](./developer-8-tools-mcp#tool-annotations)）。

### フックのしくみ {#hook-mechanism}

フックが動く時点と、入力を書き換えるときの戻り値の形です。

#### フックは、いつ動くか {#when-hooks-run}

フックは、2 段で選びます。

1. **いつ動いてほしいか。** 会話の始まりか、メッセージのたびか、ツールを使うたびか。
2. **何をしたいか。** 止める・変えるのか、情報を足すのか、記録や後始末か。

<figure class="fig">
<svg viewBox="0 0 680 478" role="img" aria-labelledby="fig-hooktime-title">
<title id="fig-hooktime-title">フックが動く時点。上から下へ進む。SessionStart のあと、メッセージごとの枠に入る。枠の中では、UserPromptSubmit、ツールの呼び出しごとの枠、Stop の順に進む。ツールの枠の中では、PreToolUse、ツールの実行、PostToolUse の順に進み、ツールを呼ぶたびにくり返す。メッセージの枠は、送るたびにくり返す。最後に SessionEnd が動く。別に、サブエージェントごとの SubagentStart と SubagentStop、圧縮の前の PreCompact がある</title>
<g class="fig-teal"><rect x="145" y="10" width="170" height="30" rx="8"/><text class="fig-th" x="230" y="25.0" text-anchor="middle" dominant-baseline="central">SessionStart</text></g>
<line class="fig-arr" x1="230" y1="40" x2="230" y2="94"/><path class="fig-head" d="M225 91 L230 99 L235 91"/>
<g class="fig-gray"><rect x="20" y="62" width="420" height="352" rx="10"/><text class="fig-ts" x="34" y="79" dominant-baseline="central">メッセージごとに、くり返す</text></g>
<line class="fig-arr" x1="230" y1="40" x2="230" y2="94"/><path class="fig-head" d="M225 91 L230 99 L235 91"/>
<g class="fig-teal"><rect x="145" y="100" width="170" height="30" rx="8"/><text class="fig-th" x="230" y="115.0" text-anchor="middle" dominant-baseline="central">UserPromptSubmit</text></g>
<g class="fig-purple"><rect x="50" y="154" width="360" height="184" rx="10"/><text class="fig-ts" x="64" y="171" dominant-baseline="central">ツールごとに、くり返す</text></g>
<line class="fig-arr" x1="230" y1="130" x2="230" y2="184"/><path class="fig-head" d="M225 181 L230 189 L235 181"/>
<g class="fig-teal"><rect x="145" y="190" width="170" height="30" rx="8"/><text class="fig-th" x="230" y="205.0" text-anchor="middle" dominant-baseline="central">PreToolUse</text></g>
<line class="fig-arr" x1="230" y1="220" x2="230" y2="234"/><path class="fig-head" d="M225 231 L230 239 L235 231"/>
<g class="fig-gray"><rect x="145" y="240" width="170" height="30" rx="8"/><text class="fig-th" x="230" y="255.0" text-anchor="middle" dominant-baseline="central">ツールの実行</text></g>
<line class="fig-arr" x1="230" y1="270" x2="230" y2="284"/><path class="fig-head" d="M225 281 L230 289 L235 281"/>
<g class="fig-teal"><rect x="145" y="290" width="170" height="30" rx="8"/><text class="fig-th" x="230" y="305.0" text-anchor="middle" dominant-baseline="central">PostToolUse</text></g>
<line class="fig-arr" x1="230" y1="320" x2="230" y2="360"/><path class="fig-head" d="M225 357 L230 365 L235 357"/>
<g class="fig-teal"><rect x="145" y="366" width="170" height="30" rx="8"/><text class="fig-th" x="230" y="381.0" text-anchor="middle" dominant-baseline="central">Stop</text></g>
<line class="fig-arr" x1="230" y1="396" x2="230" y2="430"/><path class="fig-head" d="M225 427 L230 435 L235 427"/>
<g class="fig-teal"><rect x="145" y="436" width="170" height="30" rx="8"/><text class="fig-th" x="230" y="451.0" text-anchor="middle" dominant-baseline="central">SessionEnd</text></g>
<g class="fig-gray"><rect x="470" y="100" width="200" height="122" rx="10"/><text class="fig-ts" x="484" y="117" dominant-baseline="central">サブエージェントごと</text></g>
<g class="fig-teal"><rect x="485" y="132" width="170" height="30" rx="8"/><text class="fig-th" x="570" y="147" text-anchor="middle" dominant-baseline="central">SubagentStart</text></g>
<line class="fig-arr" x1="570" y1="162" x2="570" y2="176"/><path class="fig-head" d="M565 173 L570 181 L575 173"/>
<g class="fig-teal"><rect x="485" y="182" width="170" height="30" rx="8"/><text class="fig-th" x="570" y="197" text-anchor="middle" dominant-baseline="central">SubagentStop</text></g>
<g class="fig-gray"><rect x="470" y="250" width="200" height="78" rx="10"/><text class="fig-ts" x="484" y="267" dominant-baseline="central">会話の圧縮の前</text></g>
<g class="fig-teal"><rect x="485" y="284" width="170" height="30" rx="8"/><text class="fig-th" x="570" y="299" text-anchor="middle" dominant-baseline="central">PreCompact</text></g>
</svg>
<figcaption>図 3　フックが動く時点。枠は、くり返す範囲。緑がフックのイベント。</figcaption>
</figure>

| 動く回数 | イベント | 時点 | できること |
|---|---|---|---|
| セッションごと | `SessionStart` | 始まり、再開など | 情報を足す。**止められない** |
| | `SessionEnd` | セッションの終わり | 記録、後始末だけ |
| メッセージごと | `UserPromptSubmit` | 依頼が Claude に届く前 | 情報を足す、依頼を止める |
| | `Stop` | Claude が応答を終えるたび | 条件を確かめ、足りなければ続けさせる（[書き方](#stop-hook-until-pass)） |
| ツールの呼び出しごと | `PreToolUse` | 実行の**前** | 拒否、入力の変更、許可 |
| | `PostToolUse` | 実行が成功した**後** | 記録、結果の調整、情報を足す。起きたことは取り消せない |
| サブエージェントごと | `SubagentStart` | 始まるとき | サブエージェントに情報を足す。止められない |
| | `SubagentStop` | 終わるとき | 結果を集める、足りなければ続けさせる |
| 圧縮のとき | `PreCompact` | 会話の圧縮の直前 | 記録を保存する、圧縮を止める |

**`Stop` と `SessionEnd` は、名前が似ていますが、時点が違います。** `Stop` は、応答を終えるたびに動きます。10 回やりとりすれば、10 回動きます。会話が終わったときの後始末は、`SessionEnd` に書きます。なお、利用者が途中で中断したときは、`Stop` は動きません。

##### 情報を足す：`additionalContext` の届く先

フックが [`additionalContext`](./developer-glossary#additional-context) を返すと、その文字列が Claude のコンテキストに入ります。入る場所は、イベントで違います。

| イベント | 入る場所 |
|---|---|
| `SessionStart` | 会話の始まり。最初のプロンプトの前 |
| `UserPromptSubmit` | 送ったプロンプトと一緒 |
| `PostToolUse` | ツールの結果と一緒 |
| `SubagentStart` | **サブエージェント**のコンテキストの始まり。親には入らない |

会話の間ずっと変わらない情報なら、`SessionStart` で一度だけ足します。`UserPromptSubmit` で足すと、同じ文字列がメッセージのたびに増えます。反対に、毎回変わる情報は、`UserPromptSubmit` で足します（[書き方](#context-every-prompt)）。いつも同じ決まりなら、フックを使わず `CLAUDE.md` に書きます。

##### `SessionStart` は、始まり方で絞る

`SessionStart` は、新しい会話のほかに、再開や圧縮のあとにも動きます。どれで動いたかは、入力の `source` に入ります。[`matcher`](./developer-glossary#matcher) にも、同じ値を書きます。

| 値 | 動くとき |
|---|---|
| `startup` | 新しいセッション |
| `resume` | 前のセッションの再開 |
| `clear` | `/clear` で会話を消したとき |
| `compact` | 会話の圧縮のとき |
| `fork` | 前のセッションから枝分かれした、新しいセッション |

開始と再開だけに絞るなら、`matcher` を `"startup|resume"` にします。省くと、`clear`、`compact`、`fork` でも動きます。足した情報を圧縮のあとにも入れ直したいなら、`compact` も加えます。

次は、植物園の案内をするエージェントに、今日開いている温室を教える例です（TypeScript）。`loadOpenGreenhouses` は、自分で書く関数です。

```typescript
import {
  query,
  HookCallback,
  SessionStartHookInput,
} from "@anthropic-ai/claude-agent-sdk";

const addOpenGreenhouses: HookCallback = async (input) => {
  const { source } = input as SessionStartHookInput;
  console.log("始まり方:", source); // "startup" か "resume"

  const names = await loadOpenGreenhouses();
  return {
    hookSpecificOutput: {
      hookEventName: "SessionStart",
      additionalContext: `今日開いている温室は、${names.join("、")}です。`,
    },
  };
};

for await (const message of query({
  prompt: "雨の日に回れる順路を考えてください。",
  options: {
    hooks: {
      SessionStart: [{ matcher: "startup|resume", hooks: [addOpenGreenhouses] }],
    },
  },
})) {
  if (message.type === "result") console.log(message);
}
```

##### Python では、`SessionStart` と `SessionEnd` を関数で書けない

この 2 つをコールバック関数として登録できるのは、**TypeScript の SDK だけ**です。Python では、設定ファイルに、シェルコマンドのフックとして書きます。

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|resume",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"${CLAUDE_PROJECT_DIR}\"/.claude/hooks/open_greenhouses.py"
          }
        ]
      }
    ]
  }
}
```

これを `.claude/settings.json` に置き、Python の側で、その設定ファイルを読み込みます。

```python
options = ClaudeAgentOptions(
    setting_sources=["project"],  # .claude/settings.json を読み込む
)
```

- `setting_sources` を省くと、設定ファイルは読み込まれます。`[]` にすると、このフックは動きません。
- `SessionStart` のコマンドが標準出力に書いた文字は、そのままコンテキストに入ります。
- 表のほかの 7 つは、Python でも関数で書けます。

##### フックを直すとき

次を確かめます。

1. **マッチャーの範囲。** `Write|Edit` だけだと、`Bash` でファイルに書く道が残ります。
2. **時点。** 防ぎたいなら `PreToolUse`。
3. **返す値。** 止めるなら `permissionDecision` を `deny` に。理由を書くと、Claude が別のやり方を選べます。
4. **失敗したときの動き。** コマンドのフックは、終了コード 2 で止まり、1 では止まりません（[分野 7](./developer-7-security)）。

例は [フックで止めて、理由を Claude に返す](./architect-1-agents#フックで止めて、理由を-claude-に返す) と [数える決まりはフックで守る](./architect-1-agents#委任の回数のように、数える決まりはフックで守る-権限の確認の順番) にあります。

#### メッセージのたびに、最新の情報を足す {#context-every-prompt}

気温や残り時間のように変わり続ける値を、Claude がいつも知った状態で答えるようにするには、`UserPromptSubmit` のフックで足します。次の順に決めます。

1. **いつ動くか**：イベントを選ぶ。メッセージのたびなら `UserPromptSubmit`。`PostToolUse` は、ツールを使わない会話では 1 回も動きません。
2. **だれに届くか**：返す項目を選ぶ。Claude に届けるなら `additionalContext`。
3. **フックが読み込まれるか**：設定ファイルに書いたフックなら、`setting_sources` を確かめる。

##### 返したものは、だれに届くか {#prompt-hook-recipients}

`UserPromptSubmit` では、次のように分かれます。

- **Claude に届く**
  - `hookSpecificOutput` の中の `additionalContext`：依頼と一緒に届きます。
  - コマンドのフックが標準出力に書いた、ふつうの文（終了コード 0 のとき）：同じように届きます。
- **利用者に届く。Claude には届かない**
  - `systemMessage`：利用者に見せるメッセージです。Agent SDK では、アプリが受け取るメッセージの中に出ることがあります。
  - `decision: "block"` の `reason`：依頼そのものも止まります。`Stop` と `PostToolUse` の `reason` は Claude に届くので、[イベントごとの違い](#block-by-event)に注意します。

**標準出力のふつうの文が、そのまま Claude に届くイベントは 4 つだけです。** `UserPromptSubmit`、`UserPromptExpansion`（コマンドが展開されるとき）、`SessionStart`、`PostModelSwitch`（モデルが切り替わったあと）です。`PostToolUse` などでは、`additionalContext` を入れた JSON を出力します。

##### 書き方は 2 つ {#prompt-hook-code}

次の 2 つは別々の書き方で、**どちらか 1 つだけで動きます**。両方を入れると、同じ情報が 2 回届きます。

磯の観察会を案内するエージェントに、今の潮位を教える例です。`read_tide` は、潮位を読む関数で、自分で書きます。

**1. Python の関数（コールバック）で書く**

```python
from datetime import datetime

async def add_tide(
    input_data, tool_use_id, context
):
    now = datetime.now().strftime("%H:%M")
    tide = read_tide()
    text = f"{now} の潮位は {tide} cm です。"
    return {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": text,
        }
    }

options = ClaudeAgentOptions(
    hooks={
        "UserPromptSubmit": [
            HookMatcher(hooks=[add_tide])
        ]
    },
)
```

**2. 設定ファイルに、コマンドで書く**

`.claude/settings.json` に、動かすコマンドを書きます。

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"${CLAUDE_PROJECT_DIR}\"/.claude/hooks/tide.py"
          }
        ]
      }
    ]
  }
}
```

`tide.py` は、足したい文を `print` で出すだけです。

```python
from datetime import datetime

now = datetime.now().strftime("%H:%M")
print(f"{now} の潮位は {read_tide()} cm です。")
```

##### `setting_sources` が効くのは、コマンドのフックだけ {#prompt-hook-setting-sources}

`setting_sources` は、**どの設定ファイルを読むか**を決めます。設定ファイルに書いたフックは、そのファイルが読まれなければ、ないのと同じです。

- **省く**：設定ファイルのフックも読み込みます。
- **指定する**：フックを書いたファイルを含めます。`.claude/settings.json` なら `"project"` です。
- **`[]`**：設定ファイルのフックは読み込まれず、情報は届きません。エラーにもなりません。

関数のフックは、コードの中で `hooks=` に直接渡します。設定ファイルを通らないので、この指定に関係なく動きます。

##### 動かして確かめる {#prompt-hook-run}

問い合わせのチケットの状態をファイルに入れ、1 通目のあとで「対応中」から「解決済み」に変えます。同じ会話の 2 通目で、同じ質問をします。Claude にはツールを渡さないので、自分でファイルを読むことはできません。

答えは、次のように変わりました（1 通目 → 2 通目）。

- **フックなし**：分からない → 分からない
- **設定ファイルのコマンドだけ、`setting_sources=["project"]`**：対応中 → 解決済み
- **Python の関数だけ、`setting_sources=[]`**：対応中 → 解決済み
- **設定ファイルのコマンドだけ、`setting_sources=[]`**：分からない → 分からない

結果から、次のことが分かります。

- 2 つの書き方は、どちらか 1 つだけで、新しい状態が Claude に届きます。
- 2 番目と 4 番目は、設定ファイルが同じで、`setting_sources` の値だけが違います。`[]` では設定ファイルが読まれず、フックは動きませんでした。エラーも出ません。
- Python の関数は、`hooks` で直接渡しているので、`[]` でも動きます。

Python の Agent SDK 0.2.205 と Claude Haiku 5.5 で、2027-01-01 に 1 回ずつ動かした結果です。

##### 前に足した値も、履歴に残る {#prompt-hook-history}

足した文は、会話の履歴に残ります。潮位が 120 cm から 95 cm に変わると、2 回目のメッセージでは、Claude に**両方**が見えます。

上の例で時刻を文に入れたのは、どちらが新しいかを区別できるようにするためです。これは公式の決まりではなく、両方が届くことを確かめたうえでの、このサイトの助言です。

##### 時間切れのときの動きは、書き方で違う {#prompt-hook-timeout}

`UserPromptSubmit` のフックは、デフォルトでは 30 秒で時間切れになります。

- **コマンドのフック**：情報を捨てて、**依頼は進みます**。Claude は、最新の値を知らないまま答えます。止めたいなら、`onFailure` を `"block"` にします。
- **Agent SDK の関数**：**依頼が止まります**。会話は続けられます。

外部のサービスに値を聞きに行くなら、遅れたときにどちらになるかを決めておきます。

#### PreToolUse のフックで、入力を書き換える {#rewrite-tool-input}

フックは、操作を止めるだけでなく、ツールに渡る**入力を直してから実行させる**こともできます。使う言葉（コールバック関数、`input_data`、`updatedInput` など）は、[用語集の「フックの入力と出力」](./developer-glossary#hook-io)で 1 つずつ説明しています。

<figure class="fig">
<svg viewBox="0 0 680 250" role="img" aria-labelledby="fig-hook-title">
<title id="fig-hook-title">入力を書き換える構成。Anthropic の側に Claude がある。自分のサーバーに、Agent SDK の本体、フックの関数、ツールがある。Claude は SDK に tool_use を返す。SDK はフックの関数に input_data を渡し、関数は updatedInput を返す。SDK は置き換えた入力でツールを実行し、結果を受け取り、tool_result として Claude に渡す</title>
<g class="fig-gray"><rect x="10" y="12" width="170" height="226" rx="10"/><text class="fig-th" x="26" y="32" dominant-baseline="central">Anthropic の側</text></g>
<g class="fig-gray"><rect x="262" y="12" width="408" height="226" rx="10"/><text class="fig-th" x="278" y="32" dominant-baseline="central">自分のサーバー</text></g>
<g class="fig-purple"><rect x="22" y="50" width="146" height="172" rx="8"/><text class="fig-th" x="95" y="122" text-anchor="middle" dominant-baseline="central">Claude</text><text class="fig-ts" x="95" y="150" text-anchor="middle" dominant-baseline="central">ツールと入力を決める</text></g>
<g class="fig-gray"><rect x="278" y="50" width="130" height="172" rx="8"/><text class="fig-th" x="343" y="108" text-anchor="middle" dominant-baseline="central">Agent SDK の本体</text><text class="fig-ts" x="343" y="136" text-anchor="middle" dominant-baseline="central">ループを回す</text><text class="fig-ts" x="343" y="158" text-anchor="middle" dominant-baseline="central">入力を置き換える</text></g>
<g class="fig-teal"><rect x="530" y="50" width="126" height="74" rx="8"/><text class="fig-th" x="593" y="76" text-anchor="middle" dominant-baseline="central">フックの関数</text><text class="fig-ts" x="593" y="102" text-anchor="middle" dominant-baseline="central">自分で書く</text></g>
<g class="fig-gray"><rect x="530" y="148" width="126" height="74" rx="8"/><text class="fig-th" x="593" y="174" text-anchor="middle" dominant-baseline="central">ツール</text><text class="fig-ts" x="593" y="200" text-anchor="middle" dominant-baseline="central">Bash など</text></g>
<line class="fig-arr" x1="168" y1="108" x2="272" y2="108"/><path class="fig-head" d="M267 103 L276 108 L267 113"/>
<text class="fig-ts" x="221" y="94" text-anchor="middle" dominant-baseline="central">tool_use</text>
<line class="fig-arr" x1="278" y1="164" x2="174" y2="164"/><path class="fig-head" d="M179 159 L170 164 L179 169"/>
<text class="fig-ts" x="221" y="180" text-anchor="middle" dominant-baseline="central">tool_result</text>
<line class="fig-arr" x1="408" y1="76" x2="524" y2="76"/><path class="fig-head" d="M519 71 L528 76 L519 81"/>
<text class="fig-ts" x="469" y="62" text-anchor="middle" dominant-baseline="central">input_data</text>
<line class="fig-arr" x1="530" y1="102" x2="414" y2="102"/><path class="fig-head" d="M419 97 L410 102 L419 107"/>
<text class="fig-ts" x="469" y="118" text-anchor="middle" dominant-baseline="central">updatedInput</text>
<line class="fig-arr" x1="408" y1="174" x2="524" y2="174"/><path class="fig-head" d="M519 169 L528 174 L519 179"/>
<text class="fig-ts" x="469" y="160" text-anchor="middle" dominant-baseline="central">置き換えた入力</text>
<line class="fig-arr" x1="530" y1="200" x2="414" y2="200"/><path class="fig-head" d="M419 195 L410 200 L419 205"/>
<text class="fig-ts" x="469" y="214" text-anchor="middle" dominant-baseline="central">結果</text>
</svg>
<figcaption>図 4　構成。フックの関数は、Claude とツールの間で、自分のサーバーの中で動く。</figcaption>
</figure>

<figure class="fig">
<svg viewBox="0 0 680 424" role="img" aria-labelledby="fig-hookflow-title">
<title id="fig-hookflow-title">入力を書き換える処理の流れ。時間は上から下へ進む。1、Claude がツールを呼ぶ。2、SDK がフックの関数に input_data を渡す。3、関数が新しい入力を作る。4、関数が updatedInput を返す。5、SDK が入力を丸ごと置き換える。6、SDK が新しい入力でツールを実行する。7、ツールの結果が SDK に返る。8、SDK が結果を Claude に渡す</title>
<line class="fig-life" x1="80" y1="52" x2="80" y2="414"/><line class="fig-life" x1="260" y1="52" x2="260" y2="414"/><line class="fig-life" x1="440" y1="52" x2="440" y2="414"/><line class="fig-life" x1="600" y1="52" x2="600" y2="414"/>
<g class="fig-purple"><rect x="20" y="14" width="120" height="38" rx="8"/><text class="fig-th" x="80" y="33" text-anchor="middle" dominant-baseline="central">Claude</text></g>
<g class="fig-gray"><rect x="190" y="14" width="140" height="38" rx="8"/><text class="fig-th" x="260" y="33" text-anchor="middle" dominant-baseline="central">Agent SDK の本体</text></g>
<g class="fig-teal"><rect x="375" y="14" width="130" height="38" rx="8"/><text class="fig-th" x="440" y="33" text-anchor="middle" dominant-baseline="central">フックの関数</text></g>
<g class="fig-gray"><rect x="545" y="14" width="110" height="38" rx="8"/><text class="fig-th" x="600" y="33" text-anchor="middle" dominant-baseline="central">ツール</text></g>
<line class="fig-arr" x1="80" y1="92" x2="254" y2="92"/><path class="fig-head" d="M249 87 L258 92 L249 97"/>
<text class="fig-ts" x="170" y="78" text-anchor="middle" dominant-baseline="central">① ツールを呼ぶ</text>
<line class="fig-arr" x1="260" y1="134" x2="434" y2="134"/><path class="fig-head" d="M429 129 L438 134 L429 139"/>
<text class="fig-ts" x="350" y="120" text-anchor="middle" dominant-baseline="central">② input_data を渡す</text>
<g class="fig-teal"><rect x="370" y="148" width="140" height="30" rx="8"/><text class="fig-ts" x="440" y="163" text-anchor="middle" dominant-baseline="central">③ 新しい入力を作る</text></g>
<line class="fig-arr" x1="440" y1="214" x2="266" y2="214"/><path class="fig-head" d="M271 209 L262 214 L271 219"/>
<text class="fig-ts" x="350" y="200" text-anchor="middle" dominant-baseline="central">④ updatedInput を返す</text>
<g class="fig-gray"><rect x="190" y="230" width="140" height="30" rx="8"/><text class="fig-ts" x="260" y="245" text-anchor="middle" dominant-baseline="central">⑤ 丸ごと置き換える</text></g>
<line class="fig-arr" x1="260" y1="302" x2="594" y2="302"/><path class="fig-head" d="M589 297 L598 302 L589 307"/>
<text class="fig-ts" x="350" y="288" text-anchor="middle" dominant-baseline="central">⑥ 新しい入力で実行する</text>
<line class="fig-arr" x1="600" y1="346" x2="266" y2="346"/><path class="fig-head" d="M271 341 L262 346 L271 351"/>
<text class="fig-ts" x="350" y="332" text-anchor="middle" dominant-baseline="central">⑦ 結果を返す</text>
<line class="fig-arr" x1="260" y1="394" x2="86" y2="394"/><path class="fig-head" d="M91 389 L82 394 L91 399"/>
<text class="fig-ts" x="170" y="380" text-anchor="middle" dominant-baseline="central">⑧ 結果を渡す</text>
</svg>
<figcaption>図 5　処理の流れ。permissionDecision を省くと、⑤ と ⑥ の間で、通常の権限の判定が行われる。</figcaption>
</figure>

##### 引数は 3 つ、指示は戻り値で伝える

| 引数 | 中身 |
|---|---|
| `input_data` | 何が起きようとしているか。ツールの名前（`tool_name`）と入力（`tool_input`）が入る |
| `tool_use_id` | その呼び出しの ID。同じ呼び出しの `PreToolUse` と `PostToolUse` を結び付けるときに使う |
| `context` | Python では、将来のために用意された引数で、今は使わない |

SDK への指示は、**戻り値**で伝えます。`input_data` の中身を関数の中で書き換えるのではなく、新しい入力を作って返します。何も指示しないときは `{}` を返します。`{}` は「許可」ではなく「**判断なし**」で、通常の[権限の判定](./architect-1-agents#委任の回数のように、数える決まりはフックで守る-権限の確認の順番)に進みます。

##### 戻り値は 2 層

| 層 | 入れるもの | はたらき |
|---|---|---|
| トップレベル（いちばん外側） | `systemMessage`、`continue_` など | 利用者にメッセージを見せる。`continue_` を `False` にすると、今のターンを終える |
| `hookSpecificOutput` の中 | `hookEventName`、`permissionDecision`、`permissionDecisionReason`、`updatedInput` | **今の操作**を、許可、拒否、変更する |

`continue_` の末尾の `_` は、Python に `continue` という予約語（名前に使えない語）があるために付いています。SDK が `continue` に直して送ります。

これは `PreToolUse` の形です。ほかのイベントの形は、[フックの返し方は、イベントで違う](#hook-return-values)で整理しています。

##### 書き方

Bash ツールの入力は、`{"command": "npm test", "timeout": 600000}` のような形です。`timeout` は、コマンドを打ち切るまでの時間（ミリ秒）です。次のフックは、`timeout` だけを 60 秒に決め、ほかの項目はそのまま残します。

```python
from claude_agent_sdk import ClaudeAgentOptions, HookMatcher


async def set_timeout(input_data, tool_use_id, context):
    tool_input = input_data["tool_input"]
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "updatedInput": {**tool_input, "timeout": 60000},
        }
    }


options = ClaudeAgentOptions(
    hooks={"PreToolUse": [HookMatcher(matcher="Bash", hooks=[set_timeout])]}
)
```

**`updatedInput` は、入力の全体を置き換えます。** 書いた項目だけが上書きされるのではありません。`{**tool_input, "timeout": 60000}` は、元の項目をすべて写してから、`timeout` だけを新しい値にした辞書です。

次の 2 つは、誤った書き方です。

```python
# 誤り 1：トップレベルに置いている
return {
    "updatedInput": {**tool_input, "timeout": 60000},
}
```

書き換えは反映されません。`updatedInput` は、`hookSpecificOutput` の中に置きます。実行すると、[エラーも出ません](#misplaced-updated-input)。

```python
# 誤り 2：変える項目だけを返している
return {
    "hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "updatedInput": {"timeout": 60000},
    }
}
```

入力が `{"timeout": 60000}` だけになり、必須の `command` がなくなります。入力の検証で失敗し、ツールは実行されません。[実行した例](#missing-updated-input-field)では、Claude がやり直しても同じエラーになりました。

##### `permissionDecision` との組み合わせ

| `permissionDecision` | 書き換えた入力の扱い |
|---|---|
| `"allow"` | 自動で承認する |
| `"ask"` | 人に見せて、確認を求める |
| 書かない | 書き換えは有効。通常の権限の判定に進む |
| `"defer"` | **書き換えは捨てられる。** ターンを終え、呼び出しをあとで再開できるようにする |

- 上の `set_timeout` で `permissionDecision` を書いていないのは、`"allow"` にすると、**どのコマンドも確認なしで通す**ことになるからです。直したいのが `timeout` だけなら、許可の判断は通常の判定に任せます。
- `"allow"` を返しても、設定にある拒否と確認のルールは調べられます。調べる対象は、書き換えたあとの入力です。
- 自動モード（操作の安全を分類器が判定する許可モード）では、`permissionDecision` を書かずに入力を変えると、呼び出しが拒否されることがあります。

##### 関数が失敗したとき

フックの関数が例外で止まると、`PreToolUse` では、**既定では操作が先へ進み**、通常の権限の判定に渡ります。`return` を書き忘れて何も返さないときも、失敗と同じ扱いです。

危ない操作を止めるためのフックなら、失敗したときも止まるようにします。`check_command` は、自分で書く、コマンドを調べる関数です。

```python
HookMatcher(matcher="Bash", hooks=[check_command], on_failure="block")
```

- `on_failure="block"` は、Python の Agent SDK 0.2.177 以降で使えます。
- 関数の中で例外を受け止めて `{}` を返すと、失敗とみなされず、操作は先へ進みます。守りのフックでは、例外をそのまま外へ出します。
- 時間切れは別の扱いで、`PreToolUse` では、`on_failure` を書かなくても、そのツールの呼び出しは止まります。

##### 場面から見分ける

| 問題文の手がかり | 見るところ、選ぶもの |
|---|---|
| 書き換えが効かない。元の入力のまま実行される | `updatedInput` の場所。`hookSpecificOutput` の中か。`"defer"` と組み合わせていないか |
| 書き換えたら、検証エラーになる | 残りの項目が欠けていないか |
| 自動で直して、作業を続けさせたい | `updatedInput` |
| 確実に止めたい | `permissionDecision` を `"deny"` に。理由も書く |
| 実行したあとに、記録する、結果を整える | `PostToolUse` |

#### Stop フックで、条件を満たすまで終わらせない {#stop-hook-until-pass}

「テストに合格するまで、作業を終わらせない」のような決まりは、`Stop` フックに書きます。Claude が答え終えようとするたびに自分のコードが動くので、テストを実行するかどうかが、Claude の判断に左右されません。試験ガイドの分野 1 が求める、「必要なアクションを、モデルの裁量ではなく決定論的に実行する」（同じ条件なら、必ず同じように動かす）ことの例です。

##### 流れ

<figure class="fig" id="fig-stop-hook" style="scroll-margin-top:140px">
<svg viewBox="0 0 360 350" role="img" aria-labelledby="fig-stop-hook-title" style="min-width:0;max-width:460px">
<title id="fig-stop-hook-title">Stop フックで終わりを止める流れ。Claude が作業し、答え終えようとすると、Stop フックがテストを実行する。失敗なら decision に block を入れて返し、Claude は作業に戻る。合格なら空の辞書を返し、作業が終わる</title>
<g class="fig-purple"><rect x="50" y="10" width="290" height="48" rx="8"/><text class="fig-th" x="195" y="26" text-anchor="middle" dominant-baseline="central">Claude が作業する</text><text class="fig-ts" x="195" y="44" text-anchor="middle" dominant-baseline="central">ツールを呼んでいる間、Stop フックは動かない</text></g>
<line class="fig-arr" x1="195" y1="58" x2="195" y2="77"/><path class="fig-head" d="M190 74 L195 82 L200 74"/>
<g class="fig-purple"><rect x="50" y="84" width="290" height="32" rx="8"/><text class="fig-th" x="195" y="100" text-anchor="middle" dominant-baseline="central">Claude が答え終えようとする</text></g>
<line class="fig-arr" x1="195" y1="116" x2="195" y2="135"/><path class="fig-head" d="M190 132 L195 140 L200 132"/>
<g class="fig-teal"><rect x="50" y="142" width="290" height="48" rx="8"/><text class="fig-th" x="195" y="158" text-anchor="middle" dominant-baseline="central">Stop フックが、テストを実行する</text><text class="fig-ts" x="195" y="176" text-anchor="middle" dominant-baseline="central">自分のコードなので、Claude の判断によらない</text></g>
<line class="fig-arr" x1="118" y1="190" x2="118" y2="227"/><path class="fig-head" d="M113 224 L118 232 L123 224"/>
<line class="fig-arr" x1="272" y1="190" x2="272" y2="227"/><path class="fig-head" d="M267 224 L272 232 L277 224"/>
<text class="fig-ts" x="130" y="210" dominant-baseline="central">失敗</text><text class="fig-ts" x="284" y="210" dominant-baseline="central">合格</text>
<g class="fig-amber"><rect x="50" y="234" width="136" height="48" rx="8"/><text class="fig-th" x="118" y="250" text-anchor="middle" dominant-baseline="central">decision: "block"</text><text class="fig-ts" x="118" y="268" text-anchor="middle" dominant-baseline="central">reason に失敗の内容</text></g>
<g class="fig-gray"><rect x="204" y="234" width="136" height="48" rx="8"/><text class="fig-th" x="272" y="250" text-anchor="middle" dominant-baseline="central">{} を返す</text><text class="fig-ts" x="272" y="268" text-anchor="middle" dominant-baseline="central">何も指示しない</text></g>
<line class="fig-arr" x1="272" y1="282" x2="272" y2="301"/><path class="fig-head" d="M267 298 L272 306 L277 298"/>
<g class="fig-gray"><rect x="204" y="308" width="136" height="32" rx="8"/><text class="fig-th" x="272" y="324" text-anchor="middle" dominant-baseline="central">作業が終わる</text></g>
<line class="fig-arr" x1="50" y1="258" x2="20" y2="258"/><line class="fig-arr" x1="20" y1="258" x2="20" y2="34"/><line class="fig-arr" x1="20" y1="34" x2="43" y2="34"/><path class="fig-head" d="M40 29 L48 34 L40 39"/>
<text class="fig-ts" x="20" y="300" dominant-baseline="central">終わらずに、作業に戻る</text>
</svg>
<figcaption>図 6　Stop フックで、テストに合格するまで続けさせる流れ。紫が Claude、緑が自分のコード。</figcaption>
</figure>

- **`decision: "block"` が止めるのは、「終わること」です。** 作業を止めるのではなく、逆に続けさせます。`PreToolUse` で `"deny"` を返すと操作が止まるのとは、向きが違います。
- **`reason` は、続ける理由として Claude に届きます。** 失敗したテストの出力を入れると、Claude は、何を直せばよいかが分かります。
- **`{}` は「何も指示しない」です。** そのまま終わります。

##### コードの例：日時計の計算を直させる {#stop-hook-code}

日時計の影の角度を計算するプログラムを、エージェントに直させる場面です。`sundial` は、プログラムとテストを置いたフォルダーです。

```python
import asyncio
from pathlib import Path

from claude_agent_sdk import ClaudeAgentOptions, HookMatcher

PROJECT = Path("sundial")


async def require_passing_tests(input_data, tool_use_id, context):
    process = await asyncio.create_subprocess_exec(
        "python3", "-m", "pytest", "-q",
        cwd=PROJECT,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    output, _ = await process.communicate()

    if process.returncode == 0:
        return {}  # 合格。そのまま終わってよい

    return {
        "decision": "block",
        "reason": "テストが失敗しています。直してから終えてください。\n"
        + output.decode()[-3000:],
    }


options = ClaudeAgentOptions(
    cwd=PROJECT,
    allowed_tools=["Read", "Edit", "Bash"],
    max_turns=40,
    hooks={"Stop": [HookMatcher(hooks=[require_passing_tests], timeout=300)]},
)
```

- **`returncode`**：プログラムの終了コードです。pytest は、すべて合格すると 0、失敗があると 0 以外を返します。
- **`decision` と `reason` の場所**：戻り値の一番外側です。`PreToolUse` の `permissionDecision` のように、`hookSpecificOutput` の中には入れません（[イベントごとの形](#hook-return-values)）。
- **`output.decode()[-3000:]`**：出力の最後の 3000 文字だけを渡し、コンテキストが膨らむのを防ぎます。
- **`timeout=300`**：フックを待つ秒数です。テストにかかる時間より、長くします。
- **`max_turns=40`**：直せないまま作業が続くときの上限です。

フックの関数だけを本物の pytest で動かし、失敗で `"block"`、合格で `{}` が返ることを確かめました。エージェントを通しては動かしていません。

##### ほかの方法との違い

- **`PostToolUse` フック**：ツールが成功するたびに動きます。編集のたびにテストして、結果を早く知らせるのに向きます。終わる時点では動かないので、失敗したまま終わることは防げません。
- **システムプロンプト**：「終える前にテストを実行して」と書いても、従うかどうかは Claude の判断です。
- **`max_turns`**：作業を**終わらせる**ための上限です。テストに合格したかどうかは見ません。

##### Stop フックでも、合格しないまま終わることがある {#stop-hook-limits}

- **続けて止められる回数に、上限があります。** Claude がツールを 1 つも呼ばないまま、フックが 8 回続けて終わりを止めると、Claude Code は次の `"block"` を無視して、終わらせます。ツールを呼ぶと、数え直しになります。上限は、環境変数 `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` で変えられます。
- **フックが時間切れになると、「止めない」と扱われます。** `timeout` を書かないときは、600 秒です。
- **フックの関数が例外で失敗したときも、終わります。** `Stop` では、`on_failure="block"` を書いても無視されます。
- **利用者が中断したときは、動きません。** API のエラーで終わるときも、`Stop` ではなく `StopFailure` という別のイベントになります。
- **`max_turns` などの上限で終わることもあります。** 上限に達したときは、フックが動かない場合があります。

そのため、マージの前などに自動で実行する **CI のテストも残します**。この 1 文は、公式の記述ではなく、上の限界をもとにした設計上の補足です。

##### `stop_hook_active` で、すぐに終わりを許してよいか {#stop-hook-active}

`stop_hook_active` は、`input_data` に入っている項目です。`Stop` フックに止められて、作業を続けている途中なら `True` になります。公式ガイドは、止め続けるのを防ぐために、`true` ならすぐ終わりを許す書き方を紹介しています。Python のフックでは、次の形です。

```python
if input_data["stop_hook_active"]:
    return {}  # テストを実行せずに、終わりを許す
```

この 2 行を関数の最初に置くと、止め続けることはなくなります。しかし、**止めるのは 1 回だけになり、2 回目は、テストが失敗していても終われます**。

ここからは、公式の記述にない補足です。「合格するまで終わらせない」が条件なら、この 2 行は入れず、毎回テストを実行します。止め続ける心配には、上で説明した続けて止められる回数の上限と、`max_turns` で備えます。上限で終わったときは、完了として扱わず、テストの結果を確かめます。

##### 終わらないくり返しは、止められない

ツールを呼び続けている間、`Stop` フックは動きません。くり返しを止めたいときに選ぶものは、[Architect 分野 3 の「`Stop` フックでは、くり返しを止められない」](./architect-3-claude-code#引っ掛けに注意-stop-フックでは、くり返しを止められない)で説明しています。

#### フックの返し方は、イベントで違う {#hook-return-values}

`Stop` では `decision`、`PreToolUse` では `permissionDecision` というように、判断を書く項目の名前と場所は、イベントで決まっています。違うイベントの形で書くと、意図したとおりに伝わりません。

##### 判断を書く場所は 3 通り

**1. いちばん外側の `decision`**：`Stop`、`SubagentStop`、`UserPromptSubmit`、`PostToolUse`、`PreCompact` など

```python
return {"decision": "block", "reason": "理由"}
```

値は `"block"` だけです。進めてよいときは、`"allow"` のような値を書くのではなく、`decision` そのものを書きません。

**2. `hookSpecificOutput` の中の `permissionDecision`**：`PreToolUse`

```python
return {
    "hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": "理由",
    }
}
```

値は `"allow"`、`"deny"`、`"ask"`、`"defer"` の 4 つです。意味は、[用語集の `permissionDecision`](./developer-glossary#permission-decision) にあります。`PreToolUse` でトップレベルの `decision` を使う書き方は、非推奨です。

**3. `hookSpecificOutput` の中の `decision` の `behavior`**：`PermissionRequest`（許可を求める確認が出るときに動くイベント）

```python
return {
    "hookSpecificOutput": {
        "hookEventName": "PermissionRequest",
        "decision": {"behavior": "deny", "message": "理由"},
    }
}
```

値は `"allow"` と `"deny"` の 2 つです。同じ `decision` という名前でも、`"block"` を入れる 1 つ目の `decision` とは、場所も中身も違います。

##### 同じ `"block"` でも、止めるものが違う {#block-by-event}

- **`Stop`**：終わることを止めます。Claude は作業を続けます。
- **`UserPromptSubmit`**：送った依頼を受け付けません。`reason` は利用者に表示され、Claude には渡りません。
- **`PreCompact`**：会話の圧縮を止めます。
- **`PostToolUse`**：何も止めません。ツールは実行し終わっているので、`reason` をツールの結果に添えて、Claude に伝えるだけです。

##### 終了コードで伝えるのは、コマンドのフック {#hook-exit-codes}

設定ファイルに書くコマンドのフックは、別のプログラムとして動くので、**終了コード**（プログラムが終わるときに返す数字）でも結果を伝えます。Agent SDK の関数は、終了コードを使わず、上の形の辞書を返します。

- **0**：成功です。標準出力に JSON を書いていれば、その項目が使われます。
- **2**：止めます。標準エラー出力に書いた文が、理由になります。効くのは、止められるイベントだけです。たとえば `PostToolUse` では、文が Claude に伝わるだけです。`PermissionRequest` では、判断として読まれないので、3 つ目の形の JSON で返します。
- **それ以外**：止めない失敗として扱われ、操作は進みます。例外は 2 つです。形の正しい JSON を出力していれば、JSON の内容で決まります。`onFailure` を `"block"` にしていれば、JSON を出力していても失敗とみなし、操作を止めます（`Stop` のように、この設定が効かないイベントもあります）。

危ない操作を止めるフックでの注意は、[分野 7 の「フックを、守りとして使うときの注意」](./developer-7-security#フックを、守りとして使うときの注意)にあります。

### 自分でループを書くとき

Messages API でループを書くなら、次をすべて自分で行います。

1. `stop_reason` が `tool_use` の間、続ける。
2. Claude の応答を、**そのまま**履歴に足す（思考のブロックも変えない）。
3. すべての `tool_use` に、`tool_use_id` を合わせた `tool_result` を返す。並列なら、**1 つのメッセージ**にまとめる。
4. `end_turn` のほか、`max_tokens`、`refusal`、[`pause_turn`](#pause-turn) も扱う。
5. 回数の上限を付ける。

返し方の図は [Architect 1.1](./architect-1-agents#_1-1-エージェントループ-ツールの結果の返し方)、停止理由の一覧は [`stop_reason` の値と対処](./architect-1-agents#stop-reason-の値と、それぞれの対処) にあります。

#### サーバーツールの一時停止から、続きを進める {#pause-turn}

Web 検索などの**サーバーツール**を使うと、答えの途中で応答が返ることがあります。`stop_reason` が `pause_turn` なら、**完成ではなく、一時停止**です。応答をそのまま返して、続きを頼みます。

##### サーバーツールは、どこで動くか {#server-tool-loop}

- **クライアントツール**：自分のアプリが実行するツール。Claude が `tool_use` で頼み、アプリが `tool_result` を返します。
- **サーバーツール**：Anthropic のサーバーが実行するツール。Web 検索やコード実行などです。アプリは `tools` に書いて使えるようにするだけで、`tool_result` は作りません。

<figure class="fig" id="fig-server-loop" style="scroll-margin-top:140px">
<svg viewBox="0 0 360 446" role="img" aria-labelledby="fig-server-loop-title" style="min-width:0;max-width:460px">
<title id="fig-server-loop-title">サーバーツールの構成。上のアプリには、アプリの処理とクライアントツールがある。アプリは messages と tools をリクエストで送る。下の Anthropic のサーバーでは、Claude が検索を決め、Web 検索を実行し、結果を読み、足りなければ検索に戻る。サーバーは content と stop_reason を応答で返す</title>
<g class="fig-gray"><rect x="8" y="8" width="344" height="98" rx="10"/><text class="fig-th" x="20" y="26" dominant-baseline="central">アプリ</text></g>
<g class="fig-teal"><rect x="20" y="40" width="154" height="52" rx="8"/><text class="fig-th" x="97" y="57" text-anchor="middle" dominant-baseline="central">アプリの処理</text><text class="fig-ts" x="97" y="75" text-anchor="middle" dominant-baseline="central">送る・受け取る</text></g>
<g class="fig-teal"><rect x="186" y="40" width="154" height="52" rx="8"/><text class="fig-th" x="263" y="57" text-anchor="middle" dominant-baseline="central">クライアントツール</text><text class="fig-ts" x="263" y="75" text-anchor="middle" dominant-baseline="central">自分で実行する</text></g>
<line class="fig-arr" x1="66" y1="106" x2="66" y2="174"/><path class="fig-head" d="M61 170 L66 178 L71 170"/>
<text class="fig-ts" x="76" y="134" text-anchor="start" dominant-baseline="central">リクエスト</text>
<text class="fig-ts" x="76" y="152" text-anchor="start" dominant-baseline="central">messages + tools</text>
<line class="fig-arr" x1="216" y1="178" x2="216" y2="110"/><path class="fig-head" d="M211 114 L216 106 L221 114"/>
<text class="fig-ts" x="226" y="134" text-anchor="start" dominant-baseline="central">応答</text>
<text class="fig-ts" x="226" y="152" text-anchor="start" dominant-baseline="central">content + stop_reason</text>
<g class="fig-gray"><rect x="8" y="178" width="344" height="260" rx="10"/><text class="fig-th" x="20" y="196" dominant-baseline="central">Anthropic のサーバー</text></g>
<g class="fig-purple"><rect x="64" y="212" width="210" height="40" rx="8"/><text class="fig-th" x="169" y="232" text-anchor="middle" dominant-baseline="central">Claude が検索を決める</text></g>
<line class="fig-arr" x1="169" y1="252" x2="169" y2="272"/><path class="fig-head" d="M164 268 L169 276 L174 268"/>
<g class="fig-amber"><rect x="64" y="276" width="210" height="40" rx="8"/><text class="fig-th" x="169" y="296" text-anchor="middle" dominant-baseline="central">Web 検索を実行する</text></g>
<line class="fig-arr" x1="169" y1="316" x2="169" y2="336"/><path class="fig-head" d="M164 332 L169 340 L174 332"/>
<g class="fig-purple"><rect x="64" y="340" width="210" height="40" rx="8"/><text class="fig-th" x="169" y="360" text-anchor="middle" dominant-baseline="central">Claude が結果を読む</text></g>
<line class="fig-arr" x1="274" y1="360" x2="312" y2="360"/>
<line class="fig-arr" x1="312" y1="360" x2="312" y2="232"/>
<line class="fig-arr" x1="312" y1="232" x2="278" y2="232"/>
<path class="fig-head" d="M282 227 L274 232 L282 237"/>
<text class="fig-ts" x="169" y="400" text-anchor="middle" dominant-baseline="central">足りなければ、右の矢印で検索に戻る</text>
<text class="fig-ts" x="169" y="420" text-anchor="middle" dominant-baseline="central">1 回のリクエストで、デフォルトは 10 回まで</text>
</svg>
<figcaption>図 7　サーバーツールの構成。検索をくり返すのは、アプリではなく、Anthropic のサーバー。</figcaption>
</figure>

サーバー側のくり返しには、上限があります。上限に来ると、作業の途中でも `pause_turn` で応答が返ります。

##### 一時停止のあとの流れ {#pause-turn-flow}

<figure class="fig" id="fig-pause-turn" style="scroll-margin-top:140px">
<svg viewBox="0 0 360 480" role="img" aria-labelledby="fig-pause-turn-title" style="min-width:0;max-width:460px">
<title id="fig-pause-turn-title">pause_turn の流れ。質問を送り、サーバー側のループが上限に来て一時停止し、pause_turn で応答が返る。そのまま表示すると、途中の内容で終わる。応答をそのまま assistant として足し、同じ tools で送り直すと、続きが進み、end_turn で返り、全部の応答をつないで表示できる</title>
<g class="fig-teal"><rect x="80" y="8" width="200" height="36" rx="8"/><text class="fig-th" x="180" y="26" text-anchor="middle" dominant-baseline="central">質問を送る</text></g>
<line class="fig-arr" x1="180" y1="44" x2="180" y2="64"/><path class="fig-head" d="M175 60 L180 68 L185 60"/>
<g class="fig-purple"><rect x="80" y="68" width="200" height="52" rx="8"/><text class="fig-th" x="180" y="85" text-anchor="middle" dominant-baseline="central">サーバー側のループ</text><text class="fig-ts" x="180" y="103" text-anchor="middle" dominant-baseline="central">上限に来て、一時停止</text></g>
<line class="fig-arr" x1="180" y1="120" x2="180" y2="140"/><path class="fig-head" d="M175 136 L180 144 L185 136"/>
<g class="fig-amber"><rect x="80" y="144" width="200" height="36" rx="8"/><text class="fig-th" x="180" y="162" text-anchor="middle" dominant-baseline="central">pause_turn で返る</text></g>
<line class="fig-arr" x1="84" y1="180" x2="84" y2="222"/><path class="fig-head" d="M79 218 L84 226 L89 218"/>
<line class="fig-arr" x1="256" y1="180" x2="256" y2="222"/><path class="fig-head" d="M251 218 L256 226 L261 218"/>
<text class="fig-ts" x="74" y="202" text-anchor="end" dominant-baseline="central">誤</text>
<text class="fig-ts" x="266" y="202" text-anchor="start" dominant-baseline="central">正</text>
<g class="fig-gray"><rect x="8" y="226" width="152" height="70" rx="8"/><text class="fig-th" x="84" y="243" text-anchor="middle" dominant-baseline="central">そのまま表示</text><text class="fig-ts" x="84" y="261" text-anchor="middle" dominant-baseline="central">途中の内容で</text><text class="fig-ts" x="84" y="279" text-anchor="middle" dominant-baseline="central">終わってしまう</text></g>
<g class="fig-teal"><rect x="172" y="226" width="180" height="70" rx="8"/><text class="fig-th" x="262" y="243" text-anchor="middle" dominant-baseline="central">応答をそのまま足す</text><text class="fig-ts" x="262" y="261" text-anchor="middle" dominant-baseline="central">assistant として足し、</text><text class="fig-ts" x="262" y="279" text-anchor="middle" dominant-baseline="central">同じ tools で送り直す</text></g>
<line class="fig-arr" x1="262" y1="296" x2="262" y2="316"/><path class="fig-head" d="M257 312 L262 320 L267 312"/>
<g class="fig-purple"><rect x="172" y="320" width="180" height="36" rx="8"/><text class="fig-th" x="262" y="338" text-anchor="middle" dominant-baseline="central">続きから進む</text></g>
<line class="fig-arr" x1="262" y1="356" x2="262" y2="376"/><path class="fig-head" d="M257 372 L262 380 L267 372"/>
<g class="fig-amber"><rect x="172" y="380" width="180" height="36" rx="8"/><text class="fig-th" x="262" y="398" text-anchor="middle" dominant-baseline="central">end_turn で返る</text></g>
<line class="fig-arr" x1="262" y1="416" x2="262" y2="432"/><path class="fig-head" d="M257 428 L262 436 L267 428"/>
<g class="fig-teal"><rect x="172" y="436" width="180" height="36" rx="8"/><text class="fig-th" x="262" y="454" text-anchor="middle" dominant-baseline="central">全部つないで表示</text></g>
</svg>
<figcaption>図 8　<code>pause_turn</code> が返ったあとの流れ。送り直した応答が、また <code>pause_turn</code> なら、同じことをくり返す。</figcaption>
</figure>

##### なぜ、`assistant` のメッセージを足すのか {#why-append-paused}

`assistant` のメッセージを足すことが、Claude にくり返しをさせるのではありません。役割は、次のように分かれます。

- **足した応答**：「ここまで進めた」という**記録**です。Messages API は前のリクエストを覚えていないので、毎回、全部を送ります。
- **アプリのくり返し**（下の例では `for` 文）：もう一度**送る**のは、こちらです。

足さずに質問だけを送り直すと、途中までの記録が Claude に届かず、最初からやり直しになります。

##### `stop_reason` ごとに、次にすること {#stop-reason-next-step}

- **`end_turn`**：Claude が答え終えた。答えを使います。
- **`tool_use`**：クライアントツールを頼まれた。**自分で実行して**、`tool_result` を返します。
- **`pause_turn`**：サーバー側のくり返しが上限に来た。**応答をそのまま返して**、続きを頼みます。
- **`max_tokens`**：出力が、長さの上限で切れた。上限を上げてやり直すか、続きを書かせます。

送り直し方の細かい決まりと、ほかの値は、[Architect 1.1 の `stop_reason` の値と対処](./architect-1-agents#stop-reason-の値と、それぞれの対処) にあります。

##### コードの例 {#pause-turn-code}

紙飛行機の記録を Web 検索で調べる例です。使うのはサーバーツールだけなので、`tool_use` の処理は入れていません。

```python
import anthropic

client = anthropic.Anthropic()
TOOLS = [{
    "type": "web_search_20250305",
    "name": "web_search",
}]
MAX_REQUESTS = 5


def ask(question):
    messages = [{
        "role": "user",
        "content": question,
    }]
    texts = []
    container_id = None

    for _ in range(MAX_REQUESTS):
        res = client.messages.create(
            model="claude-opus-5-6",
            max_tokens=4096,
            messages=messages,
            tools=TOOLS,
            container=container_id,
        )
        # 続きには、新しい内容だけが入る
        for block in res.content:
            if block.type == "text":
                texts.append(block.text)

        reason = res.stop_reason
        if reason != "pause_turn":
            break

        # 一時停止：応答をそのまま足す
        messages.append({
            "role": "assistant",
            "content": res.content,
        })
        if res.container:
            container_id = res.container.id

    return reason, "".join(texts)


reason, text = ask(
    "紙飛行機の滞空時間の記録を調べて"
)
if reason == "end_turn":
    print(text)
else:
    print("未完成：", reason)
```

- **`MAX_REQUESTS`**：送る回数の上限。続きも、また一時停止することがあるので、くり返しにして、上限を付けます。
- **`messages.append`**：`pause_turn` の応答を、**すべて、返った順に**残します。前の応答を抜くと、その作業が失われ、400 エラーになることもあります。
- **`texts`**：続きの応答には、新しい内容しか入りません。表示するときは、全部の応答の文章をつなぎます。
- **`container_id`**：応答に `container`（コードを動かす隔離された場所）があれば、その ID も送り返します。送らないと新しい場所で動き、途中で作ったファイルが失われます。
- **最後の `if`**：上限まで送っても `pause_turn` のままなら、完成した答えとして表示しません。

##### 一時停止の続きを、動かして確かめる {#pause-turn-run}

途中までの応答を足すかどうかで、続きが変わるかを比べました。本物の `pause_turn` は起きなかったので、**途中までの応答は、完了した応答をスクリプトで切って用意したもの**です。

- **頼んだこと**：ランダムな合言葉を出す手順を、1 から 14 まで順番に進める。次の手順には、前の手順の合言葉が要る。
- **途中までの応答**：手順 1〜5 の結果と、手順 6 の実行の依頼。
- **使ったもの**：`claude-haiku-5-5` とコード実行ツール。

どちらも、質問、`tools`、コンテナは同じです。違いは、次の行で途中までの応答を足したかどうかだけです。

```python
messages.append({
    "role": "assistant",
    "content": paused,
})
```

- **質問だけを送り直す**：手順 1 からやり直しました。最初の合言葉も、別のものになりました。
- **途中までの応答を足す**：手順 6 から始まり、手順 14 まで進んで `end_turn` で終わりました。手順 6 は、手順 5 の合言葉を受け取っていました。

手順 6 のコマンドは、切った応答の中にすでに書かれていて、サーバーがそれを実行しました。Claude が新しく書いたのは、手順 7 からです。

Messages API は、前のリクエストを覚えていません。Claude が知っているのは、今回の `messages` の中身だけです。**`assistant` として足すのは、途中までの記録を渡すため**です。

それぞれ 1 回ずつの結果です。

**確かめていないこと**：公式ページは、サーバー側のくり返しの上限を、デフォルトで 1 リクエスト 10 回としています。この演習では、1 回のリクエストで 14 手順を進めても、止まりませんでした。理由は分かっていません。何を 1 回と数えるかの説明も、読んだ公式ページでは見つかりませんでした。

### 試験での見分け方

1. 「必ず」「毎回」「例外なく」→ フックかコード。プロンプトの強調は外す。
2. 「実行を防ぐ」→ `PreToolUse`。「記録する」→ `PostToolUse`。「条件を満たすまで終わらせない」→ `Stop`。
3. 「サブエージェントが、前の話を知らない」→ 正常な動き。任せる文章に書く。
4. 「会話の始まりに一度だけ」→ `SessionStart`。「サブエージェントにも伝えたい」→ `SubagentStart`。「メッセージのたびに最新の値を」→ `UserPromptSubmit` の `additionalContext`。
5. 「CLI では動くのに、SDK では動きが違う」→ システムプロンプトの既定の違いを疑う。
6. 「Web 検索を使うと、答えが途中で終わる」→ `stop_reason` を見る。`pause_turn` なら、[応答をそのまま足して送り直す](#pause-turn)。

### 紛らわしいもの

- **`tools` と `allowed_tools`**：前者は、あるかどうか。後者は、聞かずに通すかどうか。
- **`Stop` と `SessionEnd`**：前者は、応答を終えるたび。後者は、セッションの終わり。
- **`canUseTool` と `PreToolUse`**：`canUseTool` は、先に許可された呼び出しでは動きません。すべての呼び出しを調べるのは、フックです。
- **`pause_turn` と `tool_use`**：クライアントツールを呼ぶために止まったときは、`tool_use` です。サーバーツールと一緒に呼ばれたときも同じで、`pause_turn` にはなりません。
- **`pause_turn` と `max_tokens`**：`max_tokens` は、出力の長さの上限です。上げても、サーバー側のくり返しの上限は変わりません。
- **続きの頼み方**：`pause_turn` のあとに、「続けて」のような `user` のメッセージは足しません。
- **`max_uses`**：Web 検索の回数の上限です。一時停止した続きを進める処理の、代わりにはなりません。

## 1.3 エージェントパターンの診断

### 要点

- **記録の中で、最初におかしくなったところを探す。** そのあとの誤りは、結果であることが多いからです。
- **見つけるのは、足りない設計。** Claude の力を疑う前に、終わり方、分け方、覚え方、文脈の量を見ます。

### 症状から、欠けている設計を見つける

| 記録に見えること | 欠けているもの、誤っているもの | 直し方 |
|---|---|---|
| 1 回目のツールの呼び出しのあと、途中の文章で終わる | 終了の判定。文章の有無で終わりとしている | `stop_reason` で判定する |
| 終わりのないくり返し。同じツールを、同じ引数で呼ぶ | 回数の上限、役に立つエラーの文、進み具合の確認 | 上限を付ける。エラーに、直し方を書く |
| 「終わりました」と言うが、できていない | 完了の確認 | テストや最終の状態で確かめる。[`Stop` のフック](#stop-hook-until-pass)で調べる |
| サブエージェントが、的外れなことを調べる | 任せる文章の目的、範囲、前提 | 必要な情報を、すべて書いて渡す |
| 調整役の文脈が、調べた中身で一杯になる | サブエージェントの分離。または、返す形の指定 | 読む仕事を任せ、結論だけを返させる |
| 2 人の担当が、同じことを調べている | 範囲の分け方 | 重ならない範囲を、調整役が決める |
| 工程どうしの結果が食い違う（例：曲順が、進行表と解説で違う） | 次の工程へ渡す前の確認 | 調整役が、結果を突き合わせてから渡す |
| 担当が、同じファイルを同時に書き換えて壊す | 担当ごとの場所の分離 | 作業場所を分ける。書くファイルを分ける |
| 長い作業の途中で、最初の決まりを忘れる | 圧縮で消えない置き場所 | 決まりは `CLAUDE.md` に、進み具合はファイルに書く |
| 新しいセッションで、前回の続きができない | セッションをまたぐ記憶 | 再開（`resume`）か、引き継ぎのファイル |
| 種類ごとの処理に、違う種類の入力が届いている | 振り分け（ルーティング）の分類の基準 | [分類のステップを直す](#routing-diagnosis) |
| ツールの結果が大きく、数回で上限に近づく | 文脈の量の管理 | 結果を絞る。古い結果を消す。圧縮する |

### ルーティングで、分類の誤りを見つけて直す {#routing-diagnosis}

**ルーティング**は、入力の種類を判定し、種類ごとの専用の処理へ送る構成です。種類がはっきり分かれていて、**分類を正確にできるとき**に向きます。

1. 入力が届く（例：楽器の相談）
2. 分類のステップが、種類を 1 つ決める（弾き方、手入れ、修理）
3. その種類の専用の処理が、答えを作る

#### 前から順に見る {#routing-first-error}

答えがおかしいときは、ログで、各ステップの入力と出力を**前から順に**見ます。直すのは、**最初に誤りが出たステップ**です。

- **分類が誤っている**：分類を直します。修理の相談が「弾き方」の処理に届いていれば、その処理のプロンプトを直しても、修理の答えにはなりません。
- **分類は正しい**：後ろの、専用の処理を直します。

#### 分類だけを評価して、直す {#routing-fix}

1. 正しい種類を付けた問い合わせを集め、**分類のステップだけ**を評価する。
2. どの種類を、どの種類と間違えたかを数える。多い組み合わせから直す。
3. 種類を分ける基準と、間違えた問い合わせに似た例を、分類のプロンプトに足す。
4. 同じ集まりで、もう一度評価する。**ほかの種類が悪くなっていないか**も見る。

プロンプトに例として入れた問い合わせは、評価の集まりから外します。残すと、実際より良い結果に見えるからです。2 と、この注意は、分類を評価するときの一般的な方法です。指標の選び方は、[分野 4 の「何を測るか」](./developer-4-evals#what-to-measure)にあります。

#### 2 つの種類にまたがる問い合わせ {#routing-mixed-input}

1 つの問い合わせに用件が 2 つあると、分類を誤りやすくなります。公式の手引きは、どの用件を優先するかを、プロンプトではっきりさせるように勧めています。

たとえば、次のように書きます。基準と例は、このサイトで作ったものです。

```text
種類は、いちばん困っていることで決める。
きっかけや、ついでの質問では決めない。

例：「弦を替えたら音が出なくなりました。
替え方も知りたいです」→ 修理
理由：困っているのは、音が出ないこと。
```

#### 原因に届かない直し方 {#routing-wrong-fixes}

- **後ろの処理に、別の種類の手順も足す**：分類の誤りは残ります。足した手順のせいで、その処理が本来受け持つ種類の答えが悪くなることもあります。
- **後ろの答えを検査して、直させる**：違う種類の処理が作った答えなので、言い回しを直しても用件に合いません。分類の誤りも、次の問い合わせでまた起きます。
- **振り分けをやめ、1 つのプロンプトにまとめる**：分類の誤りはなくなりますが、ある種類に合わせた調整が、ほかの種類を悪くしやすくなります。種類がはっきり分かれているなら、先に分類を直します。

### 調整役に、上限と、渡す前の確認を持たせる {#orchestrator-controls}

調整役（オーケストレーター）の仕事は、4 つあります。

1. 仕事を**分ける**
2. 担当に**任せる**
3. **作業量を決める**
4. 結果を**確かめてから**、次へ渡す

1 と 2 だけでは、くり返し、使いすぎ、工程どうしの食い違いが止まりません。

- **同じ検索をくり返し、トークンが予定を超える** → 3 が足りない。**上限**を付ける。
- **工程どうしの結果が食い違う** → 4 が足りない。**渡す前の確認**を足す。

#### 上限は 2 種類 {#two-limits}

**プロンプトに書く目安**は、担当の数や検索の回数を、仕事の難しさに合わせて示すものです。Anthropic の調査システムでは、事実を調べるだけなら担当 1 つでツールの呼び出しは 3〜10 回、比較なら担当 2〜4 つで 10〜15 回ずつ、と書いています。守るかどうかは、モデルの判断です。

**設定で止める上限**は、Claude Code が数えて止めます。

- **`AgentDefinition` の `maxTurns`**：そのサブエージェントのターン数を数えます。達すると、途中までの出力が、「部分的」の印付きで親に返ります。
- **`max_budget_usd`**：`query` 全体の推定の費用を数えます。サブエージェントの分も含みます。達すると、結果の `subtype` が `error_max_budget_usd` になります。

```python
from claude_agent_sdk import AgentDefinition, ClaudeAgentOptions

options = ClaudeAgentOptions(
    max_budget_usd=1.0,  # 全体の費用の上限の目安（ドル）
    agents={
        "song-researcher": AgentDefinition(
            description="演奏会の曲の、長さと編成を調べる担当",
            prompt=(
                "渡された曲だけを調べ、長さ、編成、出典を返してください。"
                "検索は 1 曲につき 3 回までです。"
            ),
            tools=["WebSearch", "WebFetch"],
            maxTurns=8,  # この担当のターン数の上限
        )
    },
)
```

`prompt` の「3 回まで」が目安、`maxTurns` と `max_budget_usd` が設定の上限です。

- **「部分的」の印が付いた結果を、完了として扱いません。** 足りない分を続けさせるか、足りないと分かる形で次へ渡します。この印が付くのは、Claude Code 2.1.246 以降です。
- **`max_budget_usd` は、少し超えることがあります。** 応答が届いたあとで比べるからです。余裕を持たせて決めます。
- **上限は、歯止めです。** くり返しの原因は、別に調べます。任せる文章があいまい、エラーの文から次の手が分からない、などです。

#### 渡す前に、何を確かめるか {#check-before-handoff}

演奏会の冊子を、曲を調べる担当、進行表を作る担当、解説を書く担当で作るとします。調整役は、次の工程へ渡す前に、次のことを確かめます。

- **そろっているか**：全部の曲に、長さと出典があるか。「部分的」の結果がないか。
- **食い違いがないか**：曲順と曲名が、進行表と解説で同じか。
- **足りないときにどうするか**：担当に戻す。追加で調べる。直せなければ、人に聞く。

曲順が同じかのように、決まった形で比べられるものは、コードで確かめます。

#### 似ているが、直らない対策 {#orchestrator-wrong-fixes}

- **同じ作業を 2 つの担当に任せて、比べる**：量が増えます。見つかるのは同じ作業の中の違いで、別の工程どうしの食い違いは見つかりません。
- **再試行を増やす**：担当は失敗していないので、再試行は動きません。
- **トレースの記録だけを足す**：あとで原因を調べるのには役立ちますが、次へ渡る前には止まりません。
- **サブエージェントどうしで解消させる**：全体を見て決める役が、いないままです。やり取りも増えます。

### 長い仕事を、失敗した所から再開できるようにする {#resume-from-failure}

#### 何が起きて困るのか {#restart-problem}

長い仕事を担当に分けて進めると、**1 つの失敗で全体が止まり、済んだ分まで最初からやり直す**ことになります。費用と時間が、余分にかかります。

#### 直し方：1 つ済むたびに、外へ保存する {#save-progress}

- 担当の仕事が 1 つ済むたびに、**結果**と**どこまで済んだか**を、エージェントの外（ファイルやデータベース）に保存します。
- 再実行では、済んだものを飛ばし、**残りだけ**を行います。

次の例は、島ごとに担当へ頼んで、昔話を集めるプログラムです。`research` は、担当に 1 つの島を頼み、結果の文章を返す、自分で書く関数です。

```python
import json
from pathlib import Path

DONE = Path("done.json")


def load_done():
    if not DONE.exists():
        return {}
    text = DONE.read_text(
        encoding="utf-8"
    )
    return json.loads(text)


def save_done(done):
    # 別の名前で書いてから、置き換える
    tmp = Path("done.json.tmp")
    text = json.dumps(
        done, ensure_ascii=False
    )
    tmp.write_text(
        text, encoding="utf-8"
    )
    tmp.replace(DONE)


def run_all(islands, research):
    done = load_done()
    for island in islands:
        if island in done:
            # 済んだものは飛ばす
            continue
        result = research(island)
        done[island] = result
        # 1 つ済むたびに保存する
        save_done(done)
    return done
```

- **`load_done`**：前に済んだ結果を読みます。ファイルがなければ、空から始めます。
- **`save_done`**：別の名前で書いてから置き換えます。書いている途中で止まっても、前の記録が壊れません。
- **`done`**：島の名前と結果の組です。名前があれば、済んだと分かります。

10 の島のうち、8 番目で失敗させてから、もう一度実行しました。`research` は、担当の代わりの関数で、API は呼んでいません。

- **保存しない**：2 回目は、10 の島を全部やり直しました。
- **1 つ済むたびに保存する**：2 回目は、残りの 3 つだけでした。

いくつもの担当を同時に動かすなら、保存は調整役の 1 か所で行います。同じファイルに同時に書くと、記録が消えることがあるからです。

#### 再試行とは、役割が違う {#retry-and-resume}

- **再試行**：通信の乱れのように、**すぐに直る失敗**に効きます。
- **保存と再開**：再試行しても直らず、**あとで続けるとき**に効きます。

両方を組み合わせます。Anthropic の調査システムも、再試行と、定期的なチェックポイント（途中の状態の保存）を組み合わせています。ツールの失敗は、[Claude にも伝えます](./developer-8-tools-mcp#tool-failure-result)。別の方法で進められることがあるからです。

#### セッションの再開とは、残すものが違う {#session-and-progress}

- **セッションの再開**：**会話の履歴**を続けます。くわしくは、[セッションの状態、再開、分岐](./architect-1-agents#_1-7-セッションの状態、再開、分岐)にあります。
- **ここで残すもの**：**仕事の結果と、進み具合**です。新しいセッションからでも、残りを進められます。

#### 代わりにならない方法 {#resume-non-fixes}

- **1 つのエージェントにまとめる**：担当への引き継ぎで、情報が落ちることは減ります。途中で止まれば、保存していない分は失われます。
- **同時に動かす数を減らす**：一度に多く送りすぎて起きる失敗は減ります。ほかの失敗で止まったときは、やはり最初からです。
- **失敗した分を外して仕上げる**：一部だけでも急いで出したいときには役立ちます。足りない分は、足りないままです。

#### 注意：保存した結果は、古くなる {#stale-results}

このサイトで整理した注意です。在庫や価格のように変わる情報なら、**取得した時刻**も残し、使ってよい期限を決めます。期限を過ぎたものは、済んでいても取り直します。

### メモリの 3 つの置き場所

| 置き場所 | 残る範囲 | 入れるもの |
|---|---|---|
| 会話の履歴 | 圧縮されるまで | 今の作業のやり取り |
| ファイル（メモ、進み具合） | 作業の環境がある間 | 決まったこと、残りの仕事、調べた結果 |
| `CLAUDE.md`、メモリのしくみ | セッションをまたいで | いつも守る決まり、次も使う知識 |

Agent SDK では、会話が長くなると自動で圧縮され、古い部分が要約に替わります。**最初の依頼に書いた決まりは、残らないことがあります。** `CLAUDE.md` は毎回の依頼に入るので、残ります。

関係する節：[セッションの状態、再開、分岐](./architect-1-agents#_1-7-セッションの状態、再開、分岐)、[要約を重ねても、正確な値を失わない](./architect-5-context-reliability#_5-1-要約を重ねても、正確な値を失わない)、[長い調査では、段階ごとに要約を渡す](./architect-5-context-reliability#_5-4-長い調査では、段階ごとに要約を渡して、新しい文脈で続ける)。

### 試験での見分け方

1. **症状を抑えるだけの選択肢**（上限を増やす、大きいモデルに替える）より、欠けている設計を足す選択肢を選ぶ。
2. 上限（`max_turns`）は、歯止めであって、終了の判定ではない。両方が要る。[くり返しの原因も、別に調べる](#two-limits)。
3. 「終わったはずなのに続く」と「続くはずなのに終わる」は、どちらも、`stop_reason` の扱いを先に見る。
4. 「使いすぎ」と「食い違い」が両方あれば、上限と、渡す前の確認の**両方**を足す選択肢を選ぶ。
5. 複数のステップをつないだ構成では、**最初に誤りが出たステップ**を直す選択肢を選ぶ。分類が誤っているのに、[後ろの処理を直す案](#routing-wrong-fixes)は外す。
6. 「1 つの失敗で、済んだ分までやり直す」→ [1 つ済むたびに外へ保存し、残りだけを再実行する](#resume-from-failure)。再試行を増やすだけの案は外す。

### 紛らわしいもの

- **「忘れた」には、3 つの原因がある。** 履歴を送っていない（統合）、圧縮で消えた（置き場所）、別のセッションやサブエージェントだった（引き継ぎ）。記録で、その情報が届いていたかを見て分けます。

## 確認問題

すべて自作の問題です。

<QuizQuestion
  :number="1"
  question="保険の請求を処理するしくみを作ります。書類の種類は 3 つに決まっていて、確認の順番は規程で定められ、監査では、決められた順番で行ったことを示す必要があります。文章の読み取りには判断が要ります。最も適切な構成はどれですか。"
  :choices="['すべてのツールを渡した 1 つのエージェントに、規程を読ませて任せる', '順番をコードで固定し、読み取りと判断の工程だけで Claude を呼ぶ', '調整役が、請求ごとに必要な担当を考えて作る', '3 つのエージェントに相談させ、多数決で順番を決める']"
  answer="B"
>

- **A（誤り）**：規程を読んでいても、順番を必ず守るとは示せません。
- **B（正解）**：順番はコードが守り、判断が要るところだけ Claude を使います。
- **C（誤り）**：種類も手順も決まっているので、毎回考えさせる必要がありません。
- **D（誤り）**：決まっている順番を、揺らぐものにしています。

</QuizQuestion>

<QuizQuestion
  :number="2"
  question="3 人のチームが、数時間かかる資料の調査をエージェントに任せたいと考えています。サーバーの運用に手をかけたくなく、扱うのは公開の情報だけで、データの保存に特別な条件はありません。最初に検討する実行環境はどれですか。"
  :choices="['Messages API で、ループとサンドボックスを自作する', 'Agent SDK を、自分たちの Kubernetes で動かす', 'Managed Agents の、クラウドの環境を使う', 'Managed Agents で、セルフホストのサンドボックスを使う']"
  answer="C"
>

- **A・B（誤り）**：動かせますが、隔離や記録の保存を自分たちで運用することになります。
- **C（正解）**：長い仕事に向き、ループもサンドボックスも任せられます。
- **D（誤り）**：ツールを自分の環境で動かす必要がないので、手間だけが増えます。

</QuizQuestion>

<QuizQuestion
  :number="3"
  question="Agent SDK のエージェントが、設定ファイル config.yaml を書き換えないように、Write と Edit を対象にした PreToolUse のフックで拒否しています。ところが、記録を見ると、Bash の sed コマンドで書き換えられていました。最も適切な直し方はどれですか。"
  :choices="['同じ検査を PostToolUse に移す', 'システムプロンプトに、sed を使わないことと書く', 'Bash を外すか、サンドボックスでそのファイルへの書き込みを禁止する', 'max_turns を減らす']"
  answer="C"
>

- **A（誤り）**：書き換えられたあとに動きます。
- **B（誤り）**：必ず守られるとは限らず、`sed` 以外の方法もあります。
- **C（正解）**：書く道そのものをふさぎます。
- **D（誤り）**：1 回のターンでも、書き換えはできます。

</QuizQuestion>

<QuizQuestion
  :number="4"
  question="自作のループで、エージェントが「まず在庫を調べます」と書いたところで終わり、答えが返りません。記録を見ると、その応答には文章と tool_use の両方があり、stop_reason は tool_use でした。原因はどれですか。"
  :choices="['応答に文章があれば、完了とみなすように作られている', 'コンテキストウィンドウが一杯になっている', 'ツールの説明が短すぎる', 'エフォートが低すぎる']"
  answer="A"
>

- **A（正解）**：文章とツールの呼び出しは、1 つの応答に一緒に入ることがあります。終わりかどうかは、`stop_reason` で判定します。
- **B（誤り）**：それなら、停止理由が違います。
- **C・D（誤り）**：Claude は、正しくツールを呼ぼうとしています。

</QuizQuestion>

<QuizQuestion
  :number="5"
  question="Agent SDK で、何時間も続く移行の作業をしています。最初の依頼に「本番のスキーマには触れない」と書きましたが、作業の後半で、エージェントが本番のスキーマを変えようとしました。記録には、その少し前に compact_boundary がありました。適切な対策を 2 つ選んでください。"
  :choices="['決まりを CLAUDE.md に移し、圧縮のあとも毎回読み込まれるようにする', 'コンテキストウィンドウの大きいモデルに替えれば、決まりは必ず守られる', '本番のスキーマを変える操作を、PreToolUse のフックで拒否する', '最初の依頼で、同じ決まりを 3 回くり返して書く']"
  answer="A,C"
>

- **A（正解）**：最初の依頼は要約に置き換わりますが、`CLAUDE.md` は毎回の依頼に入ります。
- **B（誤り）**：圧縮が遅くなるだけで、必ず守られることにはなりません。
- **C（正解）**：忘れても、実行されません。
- **D（誤り）**：3 回書いても、まとめて要約されます。

</QuizQuestion>

<QuizQuestion
  :number="6"
  question="調整役が「先ほどの不具合の原因を調べて」とだけ書いて、サブエージェントに任せました。サブエージェントは、別の不具合を調べて報告しました。最も適切な直し方はどれですか。"
  :choices="['サブエージェントのモデルを上げる', '任せる文章に、不具合の症状、エラーの文、関係するファイルの場所、返してほしい内容を書く', 'サブエージェントに、すべてのツールを渡す', 'サブエージェントの最大のターン数を増やす']"
  answer="B"
>

- **A・C・D（誤り）**：「先ほど」が何かを知らないままなので、直りません。
- **B（正解）**：サブエージェントには、親の会話が届きません。必要なことを、任せる文章に書きます。

</QuizQuestion>

<QuizQuestion
  :number="7"
  question="気温を返す独自のツールは、入力に station、days、unit の 3 つが必須です。unit をいつも celsius にするため、PreToolUse のフックで、hookSpecificOutput の中に hookEventName と、unit だけを入れた updatedInput を返しました。すると、ツールの呼び出しが、入力の検証エラーになりました。最も適切な直し方はどれですか。"
  :choices="['updatedInput を、戻り値のトップレベルに移す', 'permissionDecision に allow を加える', '同じ処理を PostToolUse のフックに移す', '元の tool_input を展開し、unit だけを変えた辞書を updatedInput に入れる']"
  answer="D"
>

- **A（誤り）**：トップレベルに置くと、書き換えが反映されません。
- **B（誤り）**：承認を省くだけで、`station` と `days` は欠けたままです。
- **C（誤り）**：`PostToolUse` は実行のあとに動くので、入力は直せません。
- **D（正解）**：`updatedInput` は入力の全体を置き換えます。変えない項目も含めて返します。

</QuizQuestion>

<QuizQuestion
  :number="8"
  question="天体観測の記録を整理するエージェントを、Python の Agent SDK で作りました。日時を協定世界時で書かせるため、UserPromptSubmit のフックで、書き方の決まりを additionalContext として返しています。親のエージェントは守りますが、親が起動したサブエージェントの報告だけ、日時が現地の時刻になっています。フックで直す方法として、最も適切なものはどれですか。"
  :choices="['SessionStart のコールバック関数を登録し、会話の始まりに同じ決まりを返す', 'Stop のフックで、親が応答を終えるたびに同じ決まりを返す', 'SubagentStart のフックで、同じ決まりを additionalContext として返す', 'UserPromptSubmit のフックで返す文を、もっと強い言い方に変える']"
  answer="C"
>

サブエージェントには、親の会話が届きません。親のコンテキストに足した決まりも、届きません。

- **A（誤り）**：入る先は、親のコンテキストです。また、Python では `SessionStart` をコールバック関数で書けません。
- **B（誤り）**：届く先は親で、サブエージェントが報告したあとです。
- **C（正解）**：サブエージェントのコンテキストの始まりに入ります。
- **D（誤り）**：言い方を変えても、届く先は親のままです。

</QuizQuestion>

<QuizQuestion
  :number="9"
  question="人形劇の準備を手伝うしくみを作ります。台本、舞台の大きさ、人形の動きの 3 つを決めますが、舞台の大きさを変えると動きが変わり、動きに合わせて台本も直します。この見直しは何度も起きます。最も適切な構成はどれですか。"
  :choices="['3 つの担当に分けて同時に進め、最後に調整役がまとめる', '1 つのエージェントが、3 つの内容を同じコンテキストに持って進める', '台本、舞台、動きの順に、1 回ずつ流すワークフローにする', '3 つの担当に分け、変更のたびに全員へ途中の結果を送る']"
  answer="B"
>

3 つの工程は、互いの結果に依存しています。ほかの結果を待たずに最後まで進められる工程がありません。

- **A（誤り）**：始めたあとの変更が、ほかの担当に伝わりません。まとめる段階で食い違います。
- **B（正解）**：最新の前提がいつも 1 か所にあるので、変更をすぐ、ほかの工程に反映できます。
- **C（誤り）**：1 回ずつ流すだけでは、後の工程で分かったことを、前に戻せません。
- **D（誤り）**：待ち合わせが増えて並列の利点が減り、トークンも増えます。

</QuizQuestion>

<QuizQuestion
  :number="10"
  question="町歩きの地図を作るしくみで、調整役が、史跡を調べる担当、道順を決める担当、説明文を書く担当に任せています。史跡の担当は同じ検索を何十回もくり返し、できた地図では、道順にない史跡の説明文が載っていました。どの担当も、エラーは返していません。最も適切な直し方はどれですか。"
  :choices="['担当ごとの再試行の回数を増やし、すべての呼び出しをトレースに記録する', '史跡の調査を 2 つの担当に任せ、結果が同じなら採用する', '担当ごとにターン数の上限を付け、調整役が道順と説明文の史跡を突き合わせてから次へ渡す', '担当どうしで直接やり取りさせ、食い違いを解消させる']"
  answer="C"
>

困りごとは 2 つです。検索のくり返しには上限、工程どうしの食い違いには、渡す前の確認が要ります。

- **A（誤り）**：失敗していないので、再試行は動きません。記録は、食い違いが次へ渡るのを止めません。
- **B（誤り）**：検索の量が増えます。道順と説明文の食い違いは、見つかりません。
- **C（正解）**：両方に対応します。上限に達した結果は、完了として扱わず、足りない分を確かめます。
- **D（誤り）**：やり取りが増え、くり返しも止まりません。全体を確かめる役も、いないままです。

</QuizQuestion>

<QuizQuestion
  :number="11"
  question="星座早見盤のプログラムを、Agent SDK のエージェントに直させています。システムプロンプトに「最後にテストを実行し、失敗したら直すこと」と書きましたが、ときどき、テストを実行せずに「直しました」と答えて終わります。テストが失敗している間は、作業を続けさせたいと考えています。最も適切な直し方はどれですか。"
  :choices="['システムプロンプトの指示を大文字にし、「必ず」を足す', 'Stop フックでテストを実行し、失敗なら decision に block を入れ、reason に失敗の内容を書いて返す', 'PostToolUse フックで、Edit が成功するたびにテストを実行し、結果を記録する', 'max_turns を 2 倍にし、テストを実行する余裕を持たせる']"
  answer="B"
>

「終わる時点で」「Claude の判断によらずに」確かめることが条件です。

- **A（誤り）**：言い方を強めても、実行するかどうかは Claude の判断のままです。
- **B（正解）**：答え終えようとするたびにテストが動き、失敗なら、その内容を受け取って作業を続けます。
- **C（誤り）**：記録は残りますが、失敗したまま終わるのを止めません。
- **D（誤り）**：上限を広げても、上限の前に自分で終わることは防げません。

</QuizQuestion>

<QuizQuestion
  :number="12"
  question="天文の愛好会が、公開されている観測データを集めて整理し、図表の付いた資料を作る仕事を、Claude に任せます。1 件に 2 時間ほどかかり、結果は翌日までにあれば足ります。会にはサーバーがなく、実行環境の管理もしたくありません。データの保存に、特別な条件はありません。「会員のパソコンで、夜のうちに claude -p を動かす」という案について、最も適切な判断はどれですか。"
  :choices="['採用する。翌日までという条件は、夜間に手元で動かす指定にあたる', '採用する。claude -p なら、ツールは Anthropic のサンドボックスで動く', '採用しない。claude -p にはループがなく、ツールを続けて使えない', '採用しない。マシンと隔離の管理が残るので、Managed Agents のクラウド環境を使う']"
  answer="D"
>

- **A（誤り）**：「翌日までにあればよい」は、その場で待たなくてよいという意味です。動かす場所は決めていません。
- **B（誤り）**：`claude -p` のツールは、コマンドを動かしたマシンで動きます。
- **C（誤り）**：`claude -p` にも、ループは付いています。採用しない理由が違います。
- **D（正解）**：`claude -p` では、パソコンを動かし続けることも、隔離も、会の仕事に残ります。クラウド環境なら、ループ、隔離、保存を任せられます。

</QuizQuestion>

<QuizQuestion
  :number="13"
  question="美術館のチームは、Python で作った収蔵品の管理アプリに、修復の記録をまとめるエージェントを組み込みます。修復の記録は、館内のネットワークからしか届かないデータベースにあります。Claude Code と同じファイルのツールとフックも使います。サーバーは、チームがすでに運用しています。最も適切な設計はどれですか。"
  :choices="['Messages API の web_fetch に、館内のデータベースの URL を渡す', 'Managed Agents のクラウド環境で、Bash から館内のデータベースにつなぐ', 'Agent SDK をアプリに組み込み、データベースを調べるカスタムツールを作る', 'Agent SDK をアプリに組み込み、モデルも館内で動かして外への通信をなくす']"
  answer="C"
>

- **A（誤り）**：`web_fetch` で取得するのは、Anthropic の側です。館内にしかないデータベースには届きません。
- **B（誤り）**：サンドボックスは Anthropic の側にあるので、そのままでは届きません。
- **C（正解）**：カスタムツールはアプリのプロセスの中で動くので、アプリから届くデータベースを使えます。ファイルのツールとフックも付いてきます。
- **D（誤り）**：Agent SDK で自分の側に置けるのは、ループとツールです。モデルは館内では動きません。

</QuizQuestion>

<QuizQuestion
  :number="14"
  question="渡り鳥の観察小屋で、質問に答えるアプリを Python の Agent SDK で作りました。質問のたびに今の風速を Claude に知らせるため、.claude/settings.json に UserPromptSubmit のコマンドのフックを書き、風速の文を systemMessage に入れた JSON を出力しています。アプリが受け取るメッセージには毎回風速が出ますが、Claude は「今の風速は分かりません」と答えます。最も適切な直し方はどれですか。"
  :choices="['setting_sources に project を足し、設定ファイルを読み込ませる', 'フックのイベントを PostToolUse に変える', 'decision を block にし、風速を reason に入れる', '風速の文を、hookSpecificOutput の中の additionalContext に入れる']"
  answer="D"
>

風速はアプリに毎回出ているので、フックは読み込まれ、動いています。違うのは、届く相手です。

- **A（誤り）**：設定ファイルは、もう読み込まれています。届く相手は変わりません。
- **B（誤り）**：ツールを使わない質問では動きません。`systemMessage` のままなら、届く相手も同じです。
- **C（誤り）**：質問そのものが止まります。このイベントの `reason` は、Claude に届きません。
- **D（正解）**：質問と一緒に、Claude に届きます。

</QuizQuestion>

<QuizQuestion
  :number="15"
  question="凧の歴史を調べるアプリは、Messages API の Web 検索ツールを使います。stop_reason が pause_turn なら、最新の応答だけを最初の質問のうしろに置いて送り直し、end_turn の応答だけを画面に出しています。一時停止が 2 回続くと、400 エラーになったり、答えの前半が抜けたりします。直し方として、最も適切なものはどれですか。"
  :choices="['max_tokens を上げて、1 回の応答で最後まで書けるようにする', 'pause_turn の応答のあとに、「続けてください」という user のメッセージを足す', 'Web 検索ツールの max_uses を増やして、検索が止まらないようにする', 'pause_turn の応答をすべて返った順に messages に残し、表示では全部の応答の文章をつなぐ']"
  answer="D"
>

- **A（誤り）**：`max_tokens` は、出力の長さの上限です。サーバー側のくり返しの上限は変わりません。
- **B（誤り）**：続きを頼むときに、`user` のメッセージは足しません。1 回目の応答が抜けていることも、直りません。
- **C（誤り）**：`max_uses` は、検索の回数の上限です。一時停止はなくならず、応答の残し方も直りません。
- **D（正解）**：続きの応答には、新しい内容しか入りません。前の応答を抜かずに送り、表示でもつなぎます。

</QuizQuestion>

<QuizQuestion
  :number="16"
  question="鉱物の標本についての質問に答えるしくみは、Claude が質問を「見分け方」「手入れ」「展示会」の 3 つに分け、種類ごとの専用のプロンプトに渡します。「白い粉が付きました。これは何で、どう落とせばよいですか」のような質問で、落とし方が答えに出ません。ログでは、この種の質問はどれも「見分け方」に分類されていました。「手入れ」に届いた質問には、落とし方を正しく答えています。最初にするべきことはどれですか。"
  :choices="['「見分け方」のプロンプトに、手入れの手順も書き足す', '答えを検査する Claude を最後に足し、落とし方がなければ書き直させる', '3 つのプロンプトを 1 つにまとめ、分類をやめる', '用件が 2 つある質問の分け方の基準と例を分類のプロンプトに足し、正しい種類を付けた質問で分類を評価し直す']"
  answer="D"
>

- **A（誤り）**：分類の誤りが残ります。「見分け方」のプロンプトに、別の種類の仕事が混ざります。
- **B（誤り）**：誤りは、答えを作る前の分類で起きています。同じ種類の質問が来るたびに、また起きます。
- **C（誤り）**：「手入れ」の専用のプロンプトは、正しく答えています。うまく動いている分け方まで、なくしてしまいます。
- **D（正解）**：最初に誤りが出たのは、分類のステップです。評価し直すと、ほかの種類が悪くなっていないかも分かります。

</QuizQuestion>

<QuizQuestion
  :number="17"
  question="郷土料理の聞き書きから、材料と手順を抜き出し、それをもとに紹介カードの文章を作ります。毎回、この 2 つのステップを同じ順番で行い、ツールは使いません。結果がおかしいときに、各ステップで Claude に実際に送った内容と応答を見て、原因を調べたいと考えています。間に入る層は、できるだけ少なくします。最も適切な方法はどれですか。"
  :choices="['Messages API を直接 2 回呼び、各ステップで送る内容と応答を記録する', 'エージェントフレームワークを入れ、プロンプトの組み立ては任せて、最後の結果だけを記録する', '1 つのエージェントにまとめて任せ、順番も Claude に決めさせる', 'Claude に、どんなプロンプトを受け取ったかを、答えの最後に説明させる']"
  answer="A"
>

- **A（正解）**：順番はコードで決まり、送った内容と応答がそのまま残ります。間に入る層も増えません。
- **B（誤り）**：層が増え、最後の結果だけでは、各ステップで送った内容が分かりません。
- **C（誤り）**：順番は決まっているので、Claude に決めさせる必要はありません。
- **D（誤り）**：Claude が書いた説明は、実際に送った内容の記録ではありません。

</QuizQuestion>

<QuizQuestion
  :number="18"
  question="国内の 40 の滝について、1 つずつ担当のエージェントに成り立ちを調べさせ、最後に 1 冊の資料にします。1 つの滝に 10 分ほどかかります。ときどき、調べる先のサイトが数時間止まります。その間は何度やり直しても失敗し、プログラムは終了して、次の実行では 1 つ目の滝から始まります。調べた内容は、数か月は変わりません。資料には 40 の滝がすべて要ります。済んだ分をやり直さずに仕上げるには、どう直しますか。"
  :choices="['失敗したときの再試行を、3 回から 10 回に増やす', '40 の滝を、1 つのエージェントにまとめて調べさせる', '1 つの滝が済むたびに結果をファイルに保存し、次の実行では、保存のない滝だけを調べる', '失敗した滝を飛ばして先へ進み、調べられた滝だけで資料を作る']"
  answer="C"
>

- **A（誤り）**：すぐに直る失敗には効きますが、サイトは数時間止まります。終了すれば、また 1 つ目からです。
- **B（誤り）**：まとめても、サイトは止まります。保存していなければ、済んだ分は失われます。
- **C（正解）**：サイトが直ったあとに実行すれば、残りの滝だけで済みます。内容は数か月変わらないので、保存した結果も使えます。
- **D（誤り）**：先へは進めますが、40 の滝がそろいません。

</QuizQuestion>

## まとめ

- 手順を書けるならワークフロー、書けないならエージェント。誤りの代償と監査の条件が厳しい工程は、コードで固定する。
- 決まった順番の短い処理は、Messages API を直接呼んで書ける。フレームワークを使うなら、送られた内容と応答を確かめられるようにする。
- ほかの結果を待たずに最後まで進められる仕事は、分けて並列に。互いに依存する工程は、1 つのエージェントで進める。
- 実行環境は、データの保存の条件、届く必要があるもの、運用の手間の順に選ぶ。ループ、隔離、保存の 3 つを、だれが受け持つかで見る。
- Agent SDK では、ループと組み込みツールは `claude` のプロセス、カスタムツールはアプリのプロセスで動く。モデルは自分のマシンにはなく、ツールの結果は次のリクエストで送られる。
- Agent SDK では、`allowed_tools` は「聞かずに通す」、`tools` と `disallowed_tools` が「使えるかどうか」。上限は、既定ではない。
- 必ず起きてほしいことは、フックに書く。いつ動くか、何をするかの順に選び、防ぐなら `PreToolUse`。
- メッセージのたびに変わる情報は、`UserPromptSubmit` の `additionalContext` で Claude に届ける。`systemMessage` と、このイベントの `reason` は、利用者に届く。
- 入力を書き換えるなら、`hookSpecificOutput` の中の `updatedInput` に、変えない項目も含めた入力の全体を入れる。
- 条件を満たすまで終わらせないなら、`Stop` フックで確かめ、`decision` に `"block"` を返す。続けて止められる回数には、上限がある。
- サーバーツールの `pause_turn` は、完成ではなく一時停止。応答をすべて順に残し、同じ `tools` で送り直す。回数には上限を付ける。
- 診断では、終了の判定、任せる文章、残る置き場所、文脈の量の、どれが欠けているかを見る。
- ルーティングの答えがおかしいときは、ログを前から見て、最初に誤りが出たステップを直す。分類の誤りは、分類のプロンプトの基準と例で直し、分類だけを評価し直す。
- 調整役には、分ける、任せるに加えて、作業量の上限と、次へ渡す前の確認を持たせる。
- 長い仕事は、1 つ済むたびに結果と進み具合を外へ保存し、再実行では残りだけを行う。すぐ直る失敗には、再試行を組み合わせる。

## 確認の記録

- [Claude Certified Developer – Foundations 試験ガイド（日本語版、Version 1.1、2026 年 12 月 7 日発効）](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946795/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7_Japanese.pdf)：分野 1 の出題目標
- [Building effective agents（Anthropic Engineering）](https://www.anthropic.com/engineering/building-effective-agents)（ワークフローとエージェントの違い、5 つの型、ルーティングが向く場面、単純な形から始めること、フレームワークの利点と注意、状況が変わったという冒頭の注記）、[Agent SDK overview（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/overview)、[Modifying system prompts（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/modifying-system-prompts)（最小限のデフォルト、プリセット、`CLAUDE.md` と環境の情報の入る場所、送った内容の確かめ方）、[Use Claude Code features in the SDK（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/claude-code-features)（`setting_sources` に関係なく読み込まれるもの）、[Observability（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/observability) と [Monitoring（Claude Code Docs）](https://code.claude.com/docs/en/monitoring-usage)（`OTEL_LOG_RAW_API_BODIES`、テレメトリの設定）、[Strands Agents](https://strandsagents.com/) と[その GitHub の README](https://github.com/strands-agents/harness-sdk)、[LangGraph overview（LangChain のドキュメント）](https://docs.langchain.com/oss/python/langgraph/overview)（フレームワークの例と、作っているところ）、[Ticket routing（Claude API Docs）](https://platform.claude.com/docs/en/about-claude/use-case-guides/ticket-routing)（分類の評価、用件が 2 つ以上ある問い合わせ、プロンプトに基準と例を足すこと）
- [How we built our multi-agent research system（Anthropic Engineering）](https://www.anthropic.com/research/multi-agent-research-system)（トークンの量の比較、マルチエージェントに向かない分野、作業量の目安、調整役が結果をまとめて追加の調査を決めること、失敗した所からの再開、再試行とチェックポイントの組み合わせ）、[Create custom subagents（Claude Code Docs）](https://code.claude.com/docs/en/sub-agents)（サブエージェントとメインの会話の選び方）
- [Claude Managed Agents overview（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/overview) と [Choosing an agent environment（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/choosing-an-environment)（動く場所、向く場面、データの保存、セルフホストのサンドボックス）
- [Session budgets（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/budgets)（`budget` の書き方、上限を少し超えること）
- [Start a session（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/sessions)（`initial_events`）、[Define your agent（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/agent-setup)、[Cloud environment setup（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/environments)（`networking`）、[Adding files（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/files)（`/mnt/session/outputs/`、`scope_id`、一覧に出る時期）、[Session event stream（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/events-and-streaming) と [Session operations（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/session-operations)（セッションの状態、ストリーミング、`stop_reason`）、[Build in Console（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/onboarding)（画面で試してからコードで使う流れ）、[Tools（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/tools)（ツールの無効化、カスタムツール）、[Permission policies（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/permission-policies)、[Subscribe to webhooks（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/webhooks)、[Pricing（Claude API Docs）](https://platform.claude.com/docs/en/about-claude/pricing)（費用と計算例）、[Scheduled deployments（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/scheduled-deployments)
- [Run Claude Code programmatically（Claude Code Docs）](https://code.claude.com/docs/en/headless)（`claude -p`、`--continue`、`--resume`）
- [Self-hosted sandboxes（Claude API Docs）](https://platform.claude.com/docs/en/managed-agents/self-hosted-sandboxes)、[MCP tunnels（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/mcp-tunnels/overview)、[Web fetch tool（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-fetch-tool)（内部のシステムに届くか）、[Tools reference（Claude Code Docs）](https://code.claude.com/docs/en/tools-reference)（`WebFetch` が断る取得先）
- [Agent SDK overview（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/overview) と [Hosting the Agent SDK（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/hosting)
- [Quickstart（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/quickstart)（準備、`query`、メッセージの受け取り方）と [Track cost and usage（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/cost-tracking)（費用が見積もりであること）
- [How the agent loop works（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/agent-loop)（ターン、上限、費用が上限を超える理由、圧縮）
- [Intercept and control agent behavior with hooks（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/hooks)（引数、戻り値の 2 層、`updatedInput`、関数が失敗したときの動き、変えた入力が適用されないときの確かめ方、使えるイベント、Python で使えないイベント、`setting_sources` とコマンドのフック、`systemMessage`、時間切れの扱い、`Stop` が `on_failure` を無視すること）、[Hooks reference（Claude Code Docs）](https://code.claude.com/docs/en/hooks)（動く回数、`matcher` の値、`additionalContext` の届く先、標準出力の文が届くイベント、`UserPromptSubmit` の `reason` と時間切れ、`SessionStart` の `source`、`Stop` の入力と `decision`、イベントごとの判断の書き方、終了コード）、[Automate actions with hooks（Claude Code Docs）](https://code.claude.com/docs/en/hooks-guide)（`Stop` フックを続けて止められる回数の上限、`stop_hook_active`）、[Environment variables（Claude Code Docs）](https://code.claude.com/docs/en/env-vars)（`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`）、[Hooks reference の PreToolUse decision control（Claude Code Docs）](https://code.claude.com/docs/en/hooks#pretooluse-decision-control)、[Python SDK reference（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/python)、[Subagents in the SDK（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/subagents)（`maxTurns`、部分的な結果、費用の上限の範囲）、[Configure permissions（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/permissions)、[Modifying system prompts（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/modifying-system-prompts)、[Custom tools（Claude Code Docs）](https://code.claude.com/docs/en/agent-sdk/custom-tools)
- [Server tools（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/server-tools)（`pause_turn` の続け方、`container`、クライアントツールと一緒に呼ばれたとき）、[Stop reasons and fallback（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)（くり返しの上限、回数に上限のあるループ）、[How tool use works（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works)（ツールが動く場所）、[Web search tool（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool)（`max_uses`）

| 項目 | 内容 |
|---|---|
| 最終確認日 | 2027 年 1 月 1 日 |
| 検証の状況 | 試験ガイドの出題目標と、公式ドキュメントの内容をもとに書いている。「最小のエージェントを動かす」「フックを足して、`input_data` を見る」「`updatedInput` の置き場所を間違えると、どうなるか」「`updatedInput` を正しい場所に置いて、確かめる」「`updatedInput` に、変えない項目を入れないと、どうなるか」の例は、Python 3.13 と claude-agent-sdk 0.2.205 で実行した結果を載せている。そのほかのコードの例は、Agent SDK では動かしていない。入力を書き換えるフックの例は、関数だけを Python で呼び出して、戻り値の形を確かめた。`Stop` フックの例は、関数だけを本物の pytest で動かし、失敗と合格の戻り値を確かめた。TypeScript の例は、公式の型の定義と照らし合わせた。Managed Agents の日の出の例は、anthropic 2.25.0 で、まねた応答を返す手元のサーバーにつないで動かした。本物の API では動かしていない。「一時停止の続きを、動かして確かめる」は、実際の API（`claude-haiku-5-5`、Python の SDK 2.25.0）で、各 1 回動かした結果。「3 つの頼み方で、Managed Agents を動かす」は、実際の Console と API（`claude-haiku-5-5`）で、各 1 回動かした結果。「動いているときの構成」と「メッセージのたびに、最新の情報を足す」は、claude-agent-sdk 0.2.205 を、まねた応答を返す手元のサーバーにつないで確かめた。後者で確かめたのは、何が API に送られるかと、時間切れの動き。Claude の答えは、「動かして確かめる」の 4 通りを、本物の API で 1 回ずつ動かして確かめた。「サーバーツールの一時停止から、続きを進める」のコードは、Python の anthropic 2.25.0 を同じ形のサーバーにつなぎ、一時停止が 0 回、2 回、上限まで続く場合の動きを確かめた |
| 確かめていない内容 | 「長い仕事を、失敗した所から再開できるようにする」の、再試行やセッションの再開との分け方、代わりにならない方法、古くなることへの注意は、公式の記述をもとにこのサイトで整理したもの。コードは、担当の代わりの関数で動かし、API は呼んでいない。条件で選ぶ表、「任せられるものは 3 つ」の分け方と「問題文の条件を読み分ける」の読み方、「内部のシステムに、ツールが届くか」の分け方、分ける理由の表、「工程が互いに依存するなら、分けない」の問いと条件、症状の表、「ルーティングで、分類の誤りを見つけて直す」の調べる順番と、原因に届かない直し方、「調整役に、上限と、渡す前の確認を持たせる」の 4 つの仕事と直し方の見分け方、フックの「いつ動くか」と「場面から見分ける」の表は、公式の説明をもとにこのサイトで整理したもので、同じ形の表が公式にあるわけではない。Managed Agents はベータなので、試験での扱いと今の仕様が違う可能性がある。「2 つのステップを、API を直接呼んで書く」のコードは、Python の SDK 2.25.0 で、まねた応答を返す手元のサーバーにつないで動かした。本物の API では動かしていない。「Claude Agent SDK が、自動で足すもの」の数も、手元のサーバーに届いたリクエストを数えたもので、本物の API は呼んでいない。`pause_turn` のコードの例（Web 検索）は、本物の API では動かしていない。「一時停止の続きを、動かして確かめる」でも、本物の `pause_turn` は起きていないので、実際に一時停止した応答の続きを進めることは、確かめていない。応答を足した場合と足さない場合の違いも、本物の API では比べていない。「動かして確かめる」の 4 通りは 1 回ずつなので、毎回同じ答えになるかと、長い会話で古い値が多く残った場合は確かめていない |
