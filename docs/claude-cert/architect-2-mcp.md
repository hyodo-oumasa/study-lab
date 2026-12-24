# Architect 分野 2：ツールの設計と MCP

[Claude Certified Architect – Foundations](./architect) の出題分野 2「ツールの設計と MCP の組み込み（Tool Design & MCP Integration）」の解説です。比重は 18%（60 問のうち約 11 問）です。

MCP（Model Context Protocol）は、Claude などの AI のアプリに、外部のツールやデータをつなぐための共通の決まりです。仕組みの全体は「Claude Code」のテーマの [07. MCP とコネクター](../claude-code/07-mcp-and-connectors) で、サーバーの作り方は [08. MCP サーバーを自作する](../claude-code/08-build-an-mcp-server) で扱いました。このページでは、試験ガイドの 5 つの課題ごとに、試験で問われる判断の基準を整理し、手で試した結果を加えます。

## この出題分野の課題

| 課題 | 内容 | 関係するページ |
|---|---|---|
| 2.1 | 説明と境界がはっきりした、ツールの形（インターフェース）を設計する | このページ |
| 2.2 | MCP のツールが、構造化したエラーを返すようにする | このページ |
| 2.3 | ツールをエージェントに適切に振り分け、`tool_choice` を設定する | このページ |
| 2.4 | MCP サーバーを、Claude Code とエージェントのワークフローに組み込む | このページ、[07. MCP とコネクター](../claude-code/07-mcp-and-connectors)、[08. MCP サーバーを自作する](../claude-code/08-build-an-mcp-server) |
| 2.5 | 組み込みのツール（Read、Write、Edit、Bash、Grep、Glob）を、場面に合わせて選んで使う | このページ |

## 英語と日本語の用語

| 英語 | このサイトでの日本語 | 意味 |
|---|---|---|
| tool | ツール | Claude が呼び出して、操作や検索をさせるための関数 |
| tool description | ツールの説明 | ツールが何をするか、いつ使うかを書いた文章。Claude はこれを読んでツールを選ぶ |
| input schema | 入力のスキーマ | ツールが受け取る引数の名前、種類、必須かどうかを、JSON スキーマで表したもの |
| resource | リソース | サーバーが公開する、読むためのデータ（文書の一覧、ファイルの中身など） |
| resource template | リソースのテンプレート | `docs://documents/{doc_id}` のように、一部を変数にしたリソースの住所 |
| prompt | プロンプト | サーバーが用意する、決まった頼み方のひな形。利用者が選んで使う |
| `isError` | （エラーの印） | ツールの結果に付ける印。`true` なら、ツールの実行が失敗したことを表す |
| transient / validation / permission error | 一時的なエラー / 入力のエラー / 権限のエラー | エラーの種類。やり直して直るかどうかが違う |
| retryable | やり直してよい | 同じ呼び出しをもう一度試せば、成功する見込みがあること |
| backoff / exponential backoff | バックオフ / 指数バックオフ | やり直す前に少し待ち、やり直すたびに待つ時間を延ばすやり方。毎回 2 倍にするものが指数バックオフ |
| catch-all exception handling | すべての例外の受け止め | どの種類の失敗もまとめて受け止める書き方（Python の `except Exception:` など）。同じメッセージを返すと、失敗の種類が消える |
| agent loop | エージェントループ | Claude に依頼を送り、返ってきた `tool_use` のツールを実行し、結果を `tool_result` として返す、を繰り返すプログラム |
| hook | フック | 決まった時点で自動で動く処理。Agent SDK の `PostToolUse` は、ツールの結果が Claude に渡る前に動く |
| coordinator / subagent | 調整役 / サブエージェント | 全体をまとめるエージェントと、仕事の一部を任されるエージェント |
| resilience | レジリエンス（回復力） | 一部が失敗しても、全体としては役に立つ結果を出し続けられる性質 |
| error propagation | エラーの伝え方（エラー伝播） | 下の担当で起きた失敗を、上の調整役へ伝えること |
| `tool_choice` | （ツールの選ばせ方） | Messages API で、Claude にツールを使わせるかどうかを決める設定 |
| tool search tool | ツール検索ツール | ツールの定義を最初から全部見せず、Claude が必要になったときに探して読み込むための、Anthropic の側で動くツール |
| `defer_loading` | （読み込みの後回し） | ツールの定義に付ける指定。`true` にすると、検索で見つかるまで、その定義を Claude のコンテキストに入れない |
| `tool_use` block | （ツールを使う依頼） | Claude の応答に入る、「このツールを、この引数で呼んでほしい」という依頼 |
| `tool_result` block | （ツールの結果） | ツールを実行した結果。次のリクエストで、利用者の発言として Claude に返す |
| client tool | クライアントツール | 自分で定義し、**自分のアプリケーションで実行する**ツール |
| server tool | サーバーツール | ウェブ検索のように、**Anthropic の側で実行される**ツール |
| scope | 範囲 | MCP サーバーの設定が効く範囲（自分だけか、チームで共有するか） |
| environment variable expansion | 環境変数の展開 | 設定ファイルに `${名前}` と書き、実行するときに環境変数の値に置き換えること |
| `.mcp.json` | （プロジェクトの MCP 設定） | プロジェクトの直下に置く、チームで共有する MCP サーバーの設定ファイル。先頭の点も名前に含む |
| placeholder | プレースホルダー | あとで本物の値に置き換わる、仮の印。`.mcp.json` の `${名前}` がこれに当たる |
| MCP Inspector | MCP Inspector | MCP サーバーを、ブラウザーの画面から手で試すための公式の道具 |
| MCP host | MCP ホスト | Claude を動かすアプリケーション。MCP サーバーごとに MCP クライアントを作り、複数のサーバーに同時につながる |
| MCP client | MCP クライアント | ホストの中で、MCP サーバー 1 つとの通信を受け持つ部品 |
| transport | トランスポート | ホストとサーバーのつなぎ方。同じマシンの子プロセスとつなぐ stdio と、ネットワーク越しにつなぐ Streamable HTTP がある |
| unified tool registry | 統一されたツールの登録簿 | ホストが、つないだすべてのサーバーのツールの一覧を、1 つにまとめたもの |
| routing | 振り分け、ルーティング | 受け取ったものを、決まった行き先へ送ること。ツールの呼び出しをサーバーへ振り分けるのはホスト、仕事をサブエージェントへ振り分けるのはコーディネーター |
| least privilege | 必要最小限の権限 | 役割に必要なものだけを使えるようにし、それ以外は渡さないという考え方 |

## MCP の 3 つの基本要素

MCP サーバーが提供するものは、ツール、リソース、プロンプトの 3 つです。違いは、「だれが使うと決めるか」です。

| 基本要素 | だれが決めるか | 使われ方の例 |
|---|---|---|
| ツール | モデル（Claude） | Claude が、必要だと判断したときに呼び出す（書き込み、外部の API の呼び出し） |
| リソース | アプリ | アプリが、どのデータを会話に入れるかを決める（ファイルの中身、一覧） |
| プロンプト | 利用者 | 利用者が、スラッシュコマンドやメニューから選ぶ |

試験では、この区別がそのまま判断の基準になります。たとえば、「Claude に毎回ツールで探させるのではなく、使えるデータの一覧を先に渡したい」場面では、一覧をリソースとして公開します（2.4）。

## 2.1 ツールの説明と境界

### 要点

- **Claude がツールを選ぶ主な手がかりは、ツールの説明です。** Claude がツールについて知ることができるのは、名前、説明、入力のスキーマだけです。説明が短すぎると、似たツールの間で選び方がぶれます。
- **説明には、何をするか、いつ使うか（いつ使わないか）、各引数の意味、注意点を書く。** 公式ドキュメントは、説明を「とても詳しく」書くことを、ツールの性能に最も効く点としています。目安は、1 つのツールに 3〜4 文以上です。
- **似た説明のツールが並ぶと、呼び間違いが起きる。** 役割が重なるツールは、名前を変え、説明で違いをはっきりさせます。
- **何でもできる 1 つのツールより、目的ごとに分けたツールのほうが選びやすい。** 分けたツールには、それぞれ入力と出力の約束（何を受け取り、何を返すか）を決めます。
- **システムプロンプトの言葉も、ツールの選び方に影響する。** 「〇〇と言われたら△△する」のような、言葉に反応する指示があると、意図しないツールが選ばれることがあります。ツールの説明を直しても選び方が直らないときは、システムプロンプトを見直します。

### ツールの説明とは、どこに書かれ、どう Claude に届くか

ツールの説明は、プロジェクトの紹介文や、人が読むための注釈ではありません。**Claude がツールを選ぶときに読む、ツールの定義の一部**です。

MCP サーバーのツールは、次の順で Claude に届きます。

1. **サーバーを作る人**が、ツールごとに名前、説明（`description`）、入力のスキーマを書く
2. **クライアント**（Claude Code や Agent SDK で作ったアプリ）が、`tools/list` でサーバーにツールの一覧を求める
3. サーバーは、名前、説明、入力のスキーマを返す
4. クライアントは、それを組み込みのツール（Read、Grep など）の定義と一緒に、Claude への依頼に付けて送る
5. **Claude** は、並んだツールの名前と説明を読み比べて、どれを呼ぶかを決める

`tools/list` が返すツールの定義は、たとえば次の形です。

```json
{
  "name": "find_broken_links",
  "description": "サイトの全ページのリンクをたどり、開けないリンクを探す。",
  "inputSchema": {
    "type": "object",
    "properties": {
      "site_dir": { "type": "string" }
    },
    "required": ["site_dir"]
  }
}
```

Claude は、ツールの中のプログラムを見られません。見えるのは、この名前、説明、入力のスキーマだけです。説明が 1 行しかないと、そのツールで何が分かるのか、ほかのツールより何が優れているのかが、Claude に伝わりません。

### 例：組み込みのツールに、MCP のツールが負けるとき

上の `find_broken_links` を接続しても、「リンク切れはある？」と聞くと、Claude が組み込みの Grep で `http` を探してばかりいることがあります。Grep の説明には、何を探せて、何を返すかが詳しく書かれています。`find_broken_links` の説明は 1 行です。読み比べると、「Grep でリンクを探せば足りそうだ」と判断しやすくなります。

説明を、次のように書き直します。

```text
サイトの全ページのリンクをたどり、実際に開いて、開けないリンクを探す。
ページの中のリンクだけでなく、外部のサイトへのリンクも確かめる。
結果は、リンク元のページ、リンク先の URL、失敗の理由の一覧で返す。
失敗の理由は、404（ページがない）や、時間切れなど。
リンク切れや、移動したページを調べるときに使う。
ファイルの中の文字を探すだけなら、Grep を使う。
```

書いたことは、公式ドキュメントが挙げる項目と同じです。

- **何をするか**：リンクをたどり、実際に開いて確かめる
- **何を返すか**：リンク元、リンク先、失敗の理由
- **いつ使うか**：リンク切れや移動したページを調べるとき
- **いつ使わないか**：文字を探すだけなら Grep

Grep では分からないこと（実際に開けるかどうか）が書かれたので、Claude は違いを読み取れます。

**選ばれないときに、先に直すのは説明。**

- **ツールを細かく分ける**：何でもする 1 つのツールが、自分たちのほかのツールと重なるときに効きます。説明が 1 行のままでは、分けたツールも、Grep より向いていることが伝わりません。
- **システムプロンプトに「〇〇のときは、このツールを使う」と書く**：言い方の違う質問では効かず、ほかのツールの選び方にも影響することがあります。
- **Grep を外す**：エラーメッセージや関数名を探すなど、Grep にしかできない使い道まで失います。

### 似たツールを取り違えるとき：試験ガイドの対処と、残る疑問

似たツールの間で呼び間違いが起きたとき、何を直すかは原因によって変わります。試験ガイドが挙げる対処、公式ドキュメントの勧め、まだはっきりしない点を分けて書きます。

#### 試験ガイドが挙げる対処（原因ごと）

- **説明が短い、あいまい** → 説明を書き直す。何をするか、何を返すか、似たツールとどう使い分けるかまで書く（2.1 スキル 1）。説明は、Claude がツールを選ぶ主な手がかりです（2.1 知識 1）。
- **違う仕事なのに、説明が似ている** → 名前と説明を変えて、重なりをなくす（2.1 スキル 2）。ガイドの例は、ほぼ同じ説明の `analyze_content` を、ウェブ用の名前と説明に変えるものです。
- **1 つのツールが、いくつもの仕事を抱えている** → 目的ごとのツールに分ける（2.1 スキル 3）。
- **依頼そのものがあいまい** → どちらを選ぶかの理由を示す few-shot の例を、2〜4 個加える（4.2）。4.2 は、few-shot の役割の 1 つに「曖昧なリクエストに対するツール選択」を挙げています。
- **ツールが多すぎる** → 役割に必要なツールだけに絞る（2.3）。

#### 公式ドキュメントの勧め：関連する操作を、少数のツールにまとめる

Define tools は、操作ごとに別々のツールを作らず、`action` パラメータを持つ 1 つのツールにまとめることを勧めています。例は `create_pr`・`review_pr`・`merge_pr` をまとめるもので、ツールが少ないほど、選ぶときのあいまいさが減る、としています。試験ガイドには、この「まとめる」対処は出てきません。

宿泊予約の例で考えます（説明のための例です）。

- 料金を返す `refund_payment` と、次回使える割引券を渡す `issue_voucher` を、1 つの `compensate_guest` にまとめ、`method` パラメータで `refund` か `voucher` を選ばせる。
- 予約を調べる `get_booking` が部屋の状態もすでに返しているなら、`get_room_status` を `get_booking` の `include_room_status` にまとめる。

#### 残る疑問

資料で確かめられなかった点や、資料によって扱いが分かれる点です。結論は出していません。

1. **まとめると、取り違えはなくなるのか。**
   - まとめると、ツールの名前を選ぶ場面はなくなります。しかし、返金にするか割引券にするかの判断は、パラメータの値として残ります。値を間違えれば、お客さんに起きる結果は、ツールを取り違えたときと同じです。
   - 「ツール選択の正解率」のように、呼んだツールの名前で測っていると、誤りがパラメータに移っても数字に出ません。良くなったかを確かめるには、値まで含めて「正しい処理をしたか」で、まとめる前と後を測る必要があります。
   - 一方、片方の仕事がもう片方に含まれている場合（`get_booking` が部屋の状態も返しているのに `get_room_status` を呼ぶ）は、まとめると、同じデータを 2 回取りに行く呼び出しはなくなります。
2. **まとめるのは、few-shot の例を加えるより効くのか。** 比べた公式の資料は見つけていません。Define tools は、まとめるとあいまいさが減るとは書いていますが、ほかの方法とは比べていません。同じ物差しで測らないと分かりません。
3. **few-shot の例は、例に近い場面でしか効かないのか。** 試験ガイド 4.2 は、few-shot の例によって、決めたケースだけでなく新しいパターンにも判断を広げられる、としています。「言い回しが違うと効かない」と言い切る根拠は見つけていません。
4. **名前と説明を変える（試験ガイド）か、まとめる（公式ドキュメント）か。** どちらを選ぶかの基準は、どちらの資料にも書かれていません。「違う仕事なのに説明が似ているなら名前と説明を変え、仕事そのものが重なっているならまとめる」という分け方は考えられますが、資料で確かめたものではありません。

#### 試験での扱い

- 問題文に書かれた原因を見て、上の「試験ガイドが挙げる対処」から選びます。
- 「最初のステップ」と問われたら、手間の小さい対処（説明を直す）を先に考えます。
- 選択肢にガイドの対処がなく、重なる組を取り除くのが「まとめる」だけのときは、まとめる案が正解とされることがあります。その場合も、疑問 1 のとおり、判断がパラメータに移るだけの面があります。
- 試験ガイドのサンプル問題にも、似たツールの選び間違いを扱う問題があります。統合と few-shot の例がどう扱われているかは、原文で確かめてください。

### 前のツールの出力を、次のツールの入力に使うとき：変わらない識別子で受け渡す

一覧を返すツールと、その中の 1 件を処理するツールを組み合わせるとき、「何で 1 件を指すか」が、2 つのツールの間の約束（インターフェース）になります。一覧の中の位置（1 番、2 番）で指すと、取り違えが起きます。

例として、上司の仕事を手伝うエージェントを考えます（このサイトで作った例です）。

- `list_leave_requests` は、1 人の社員の休暇の申請を、最終更新日時の新しい順に並べ、1 からの番号を付けて返す
- `approve_leave` は、その番号（`item_no`）で申請を受け取り、承認する

2 人の社員の申請を続けて調べてから、1 人目の申請を承認するよう頼むと、2 人目の申請が承認されることがあります。

<figure class="fig">
<svg viewBox="0 0 680 640" role="img" aria-labelledby="fig-idx-title">
<title id="fig-idx-title">一覧の番号で申請を取り違える流れ。Claude が田中さんと佐藤さんの申請を続けて調べる。ツールが覚える一覧は、佐藤さんの一覧に替わる。Claude が田中さんの 2 番のつもりで item_no 2 を渡すと、ツールは佐藤さんの一覧の 2 番を承認する</title>
<defs><marker id="fig-ix" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g class="fig-purple"><rect x="45" y="40" width="170" height="56" rx="8"/><text class="fig-th" x="130" y="60" text-anchor="middle" dominant-baseline="central">Claude</text><text class="fig-ts" x="130" y="78" text-anchor="middle" dominant-baseline="central">履歴の一覧を読む</text></g>
<g class="fig-teal"><rect x="255" y="40" width="170" height="56" rx="8"/><text class="fig-th" x="340" y="60" text-anchor="middle" dominant-baseline="central">ツールの実装</text><text class="fig-ts" x="340" y="78" text-anchor="middle" dominant-baseline="central">自分のプログラム</text></g>
<g class="fig-gray"><rect x="465" y="40" width="170" height="56" rx="8"/><text class="fig-th" x="550" y="60" text-anchor="middle" dominant-baseline="central">ツールが覚える一覧</text><text class="fig-ts" x="550" y="78" text-anchor="middle" dominant-baseline="central">直前に返したもの</text></g>
<line class="fig-life" x1="130" y1="96" x2="130" y2="575" stroke-dasharray="4 4"/>
<line class="fig-life" x1="340" y1="96" x2="340" y2="575" stroke-dasharray="4 4"/>
<line class="fig-life" x1="550" y1="96" x2="550" y2="575" stroke-dasharray="4 4"/>
<text class="fig-ts" x="235" y="128" text-anchor="middle">① list_leave_requests（田中）</text>
<line class="fig-arr" x1="134" y1="140" x2="334" y2="140" marker-end="url(#fig-ix)"/>
<text class="fig-ts" x="235" y="175" text-anchor="middle">② 田中の一覧</text>
<text class="fig-ts" x="235" y="193" text-anchor="middle">1 R-31・2 R-27・3 R-19</text>
<line class="fig-arr" x1="336" y1="205" x2="136" y2="205" marker-end="url(#fig-ix)"/>
<g class="fig-gray"><rect x="480" y="160" width="140" height="40" rx="8"/><text class="fig-th" x="550" y="180" text-anchor="middle" dominant-baseline="central">田中の一覧</text></g>
<text class="fig-ts" x="235" y="248" text-anchor="middle">③ list_leave_requests（佐藤）</text>
<line class="fig-arr" x1="134" y1="260" x2="334" y2="260" marker-end="url(#fig-ix)"/>
<text class="fig-ts" x="235" y="295" text-anchor="middle">④ 佐藤の一覧</text>
<text class="fig-ts" x="235" y="313" text-anchor="middle">1 R-40・2 R-35</text>
<line class="fig-arr" x1="336" y1="325" x2="136" y2="325" marker-end="url(#fig-ix)"/>
<g class="fig-gray"><rect x="480" y="280" width="140" height="40" rx="8" style="stroke-width:2"/><text class="fig-th" x="550" y="300" text-anchor="middle" dominant-baseline="central">佐藤の一覧に替わる</text></g>
<text class="fig-ts" x="235" y="362" text-anchor="middle">⑤ approve_leave（item_no: 2）</text>
<text class="fig-ts" x="235" y="380" text-anchor="middle">つもり：田中の 2 番（R-27）</text>
<line class="fig-arr" x1="134" y1="392" x2="334" y2="392" marker-end="url(#fig-ix)"/>
<text class="fig-ts" x="445" y="428" text-anchor="middle">⑥ 覚えている一覧の 2 番</text>
<line class="fig-arr" x1="344" y1="440" x2="544" y2="440" marker-end="url(#fig-ix)"/>
<text class="fig-ts" x="445" y="483" text-anchor="middle">⑦ R-35（佐藤の申請）</text>
<line class="fig-arr" x1="546" y1="495" x2="346" y2="495" marker-end="url(#fig-ix)" style="stroke-width:2"/>
<text class="fig-ts" x="235" y="538" text-anchor="middle">⑧ tool_result：R-35 を承認した</text>
<line class="fig-arr" x1="336" y1="550" x2="136" y2="550" marker-end="url(#fig-ix)" style="stroke-width:2"/>
<text class="fig-ts" x="340" y="610" text-anchor="middle">同じ「2」を、Claude は田中の一覧で、ツールは直前の佐藤の一覧で読む</text>
</svg>
<figcaption>図 1　一覧の番号で申請を取り違える流れ。ツールの実装は、番号を、直前に返した一覧で読む作りになっている。太い矢印が、取り違えた結果。</figcaption>
</figure>

Claude は、履歴にある田中さんの一覧を正しく読み、正しい番号を書いています。誤りは、番号を申請に結び付ける、ツールの実装の側にあります。

#### 番号の意味を変える 3 つのこと

「2 番」がどの申請を指すかは、次の 3 つで決まります。どれか 1 つが変わると、同じ「2」が別の申請を指します。

| 変わること | 例 |
| --- | --- |
| ① どの一覧か | 田中さんの一覧か、佐藤さんの一覧か（図 1） |
| ② 並び順 | 最終更新日時の新しい順なので、申請を承認すると、その申請が先頭に移る |
| ③ 一覧の中身 | 新しい申請が届く。処理を終えた申請が一覧から消える |

②の例です。社員の ID と番号の組で受け取り、ツールがその社員の今の一覧で番号を読む作りだとします。田中さんの一覧が「1 R-31・2 R-27・3 R-19」のとき、2 番の R-27 を承認すると、R-27 の最終更新日時が新しくなり、一覧は「1 R-27・2 R-31・3 R-19」になります。続けて、Claude が手元の一覧（調べた時点のもの）を見て、田中さんの 1 番（R-31 のつもり）を承認すると、ツールは今の並びで読み、R-27 をもう一度承認します。

#### 直し方を比べる：どれを止めるか

| 直し方 | 止めるもの | 残るもの |
| --- | --- | --- |
| 説明に「番号を渡す前に、一覧を調べ直す」と書く | なし（Claude の判断に任せる） | ①②③。調べ直してから承認するまでの間にも、一覧は変わりうる |
| 並び順を、申請番号の順に固定する | ② | ①、③。図 1 の取り違えはそのまま起きる |
| 社員の ID と番号の組で受け取る | ① | ②、③ |
| 申請番号を返し、申請番号で受け取る | ①②③ | なし |

位置を使わず、申請そのものの番号で指せば、どの一覧で見ても、並びが変わっても、同じ申請を指します。

1 つだけを止める直し方は、観測された症状によっては効いたように見えます。たとえば、社員の ID を加えると、図 1 の取り違え（①）はなくなります。それでも、同じ社員の申請を続けて処理すると、②でずれます。症状が消えたかではなく、番号の意味を変える原因が残っていないかで比べます。

#### 公式ドキュメントの勧め

Define tools の「ツールの定義の勧め」は、ツールの応答について、次の 2 つを勧めています。

- 中身の分からない内部の参照ではなく、意味があって変わらない識別子（slug や UUID など）を返す
- 次の判断に要る項目だけを返す

試験ガイドには、「変わらない識別子」を直接扱う項目はありません。近いのは、2.1 スキル 3 の、入力と出力の約束を決めた、目的ごとのツールにすることです。

#### ツールの相手を、問題文から読み分ける

ツールは、Claude とシステムの間に立ちます。向いている相手が違う、2 つの面があります。

- **Claude に向いた面**：定義（名前、説明、入力のスキーマ）。入力は Claude が書き、出力（結果、エラーの文）は Claude が読む
- **システムに向いた面**：実装（自分のプログラム）。入力を受け取って解釈し、システムを動かす

Claude とシステムは、直接やり取りしません。問題文の動詞で、相手を読み分けられます。

- 「ツールが〜を返す」：Claude が読むもの
- 「ツールが〜で受け取る」：Claude が書いた値を、実装が解釈するもの
- 「調べる」「承認する」「登録する」：実装がシステムを動かすもの

この節の例では、番号は、出力では Claude が読む値、入力では実装が解釈する値です。2 つの解釈がいつも一致するかが、ツールをつないで使うときの見どころです。

困りごとが起きている場所（Claude、ツールの実装、システム）と、選択肢が手を入れる場所が合っているかも見ます。説明やシステムプロンプトに書く直し方は、Claude に向いた面に働きかけるだけで、実装の解釈は変えません。

#### 実際の現場では

一覧の番号や、画面の表示順で対象を指す作りは、人が画面で操作するときにはよくあります。人は、目の前の一覧を見て、すぐに選ぶからです。エージェントでは、調べてから処理するまでの間に、別の検索や更新が挟まります。そのため、処理の対象は ID で受け取るのが一般的です。ここは一般的な作り方の話で、公式ドキュメントで確かめた内容ではありません。

### 試験での見分け方

- 「サーバーは正常に動いている」「ツールの一覧にも出ている」のに選ばれないなら、原因は接続ではなく説明。まず、競合するツールの説明と読み比べる。
- ツールの呼び間違いが起きている場面では、まず**ツールの説明と名前**を直す選択肢を選ぶ。モデルを変える、例を大量に足す、といった選択肢より先に来る。
- 説明を直す選択肢が複数あるときは、**ほかのツールとの違い**（いつこちらを使うか）まで書いているものを選ぶ。
- 前のツールの出力を、次のツールの入力に使う場面で取り違えが起きたら、受け渡す値が**いつ、どこで使っても同じものを指すか**を見る。一覧の中の位置なら、変わらない識別子に置き換える選択肢を選ぶ。並び順だけ、どの一覧かだけを止める選択肢は、残る原因を数えて外す。

## 2.2 構造化したエラー

### MCP のエラーは 2 種類ある

| 種類 | 返し方 | 例 | Claude に見せるか |
|---|---|---|---|
| プロトコルのエラー | JSON-RPC のエラーとして返す | 存在しないツールの呼び出し、形が決まりに合わない要求 | 見せてもよい（見せても、Claude が直せる見込みは小さい） |
| ツールの実行のエラー | ツールの結果に `isError: true` を付けて返す | 外部の API の失敗、入力の値の誤り（日付の形が違うなど）、業務のルールに反する | 見せるべき（Claude が読んで、直してやり直せる） |

### 要点

- **「失敗しました」だけのエラーでは、エージェントは次の手を選べない。** やり直すべきか、入力を直すべきか、人に伝えるべきかが分からないからです。
- **エラーには、種類、やり直してよいか、人が読める説明を入れる。** 試験ガイドは、種類の例として、一時的なエラー（時間切れ、サービスが使えない）、入力のエラー、業務のルールのエラー（方針に反する）、権限のエラーを挙げています。
- **やり直しても直らないエラーには、そのことをはっきり書く。** 業務のルールに反した場合は「やり直してはいけない」という印と、利用者に伝えられる説明を返します。無駄なやり直しを防げます。
- **「失敗」と「結果が 0 件」を区別する。** 検索が成功して、当てはまるものがなかったのは、エラーではありません。区別しないと、エージェントは成功した検索をやり直してしまいます。
- **サブエージェントの中で直せる一時的なエラーは、その中で直す。** 直せないものだけを、途中までの結果と試したことを添えて、調整役のエージェントに伝えます。

### 入力のエラーは、直し方まで書いて返す

入力の値が間違っているエラーは、待ってもう一度呼んでも直りません。Claude が入力を直せるように、次の 4 つを返します。

| 返すこと | 例（会議室の予約） | Claude ができるようになること |
|---|---|---|
| 失敗したこと | `isError: true` | 失敗だと分かる |
| 今の状態 | 予約は作られていない | 「予約できました」と、間違って伝えずに済む |
| 種類と、同じ入力でやり直してよいか | 入力のエラー。同じ入力では直らない | 同じ呼び出しをくり返さない |
| 直すための手がかり | 正しい形は `R-101`。近いものは `R-102`、`R-120` | 入力を直して、呼び直す |

`isError` は「失敗した」という印だけです。**何をすればよいかは、`content` の文章で決まります。** たとえば、`isError: true` を付けたうえで、`content` に次の内容を文字として入れます（項目の名前は、説明のために決めたもの）。

```json
{
  "errorCategory": "validation",
  "isRetryable": false,
  "message": "部屋の番号 102 の形が違います。予約は作られていません。",
  "nextStep": "R-102 のように、R- を付けて呼び直してください。",
  "candidates": ["R-102", "R-120"]
}
```

`isRetryable: false` は、「同じ入力のままでは直らない」という意味で使っています。入力を直して呼び直すことは、止めていません。紛らわしいので、説明の文にも、次にすることを書きます。

サーバーのログに詳しい原因を残すことは、開発者があとで調べるのに役立ちます。ただし、ログに書いただけの内容は、ツールの結果に入らないので、Claude の手がかりにはなりません。

### すべての例外を 1 つのメッセージにまとめると、種類が消える

ツールの中で、どの失敗もまとめて受け止め、同じメッセージを返す書き方があります。エージェント全体が止まらないように、とりあえず全部受け止めるときによく使われます。宿泊の予約を調べるツールで考えます（説明のための例です）。

```python
def find_booking(booking_id):
    try:
        return db.find_booking(booking_id)
    except Exception:
        return {"isError": True, "content": "エラーが発生しました"}
```

`try` の中で起きる失敗には、種類があります。

- 予約番号の打ち間違いで、予約が見つからない。何度呼んでも見つからないので、別の方法で探す必要がある
- データベースが混んでいて、時間切れになった。少し待ってやり直せば、直ることが多い

`except Exception:` は、どちらも同じように受け止めて、同じ文字だけを返します。**どの種類の失敗だったかという情報は、`except` の中にしかなく、ツールが値を返した時点で消えます。** Claude には、やり直せば直るのかが分かりません。そのため、見つからない予約を上限まで探し続けたり、やり直せば直った時間切れで、すぐに人へ引き継いだりします。

直すのは、情報が消えている場所、つまりツールの中です。例外の種類ごとに分けて、何が起きたかと、次に何を試すかを返します。

```python
def find_booking(booking_id):
    try:
        return db.find_booking(booking_id)
    except BookingNotFound:
        message = (
            "予約が見つかりません。番号の打ち間違いの"
            "おそれがあります。"
            "search_bookings_by_email で、"
            "メールアドレスから探してください。"
        )
    except DatabaseTimeout:
        message = (
            "データベースが時間切れになりました。"
            "一時的なものです。"
            "少し待ってやり直してください。"
        )
    return {"isError": True, "content": message}
```

`isError: true` は付けたままにします。失敗したことと、何をすればよいかの両方が、Claude に届きます。公式ドキュメントの Handle tool calls も、「failed」のような汎用のエラーの代わりに、何が起きたかと、次に何を試すべきかを書くよう勧めています。

ツールの外で直そうとしても、効きません。

- **システムプロンプトに「1 回やり直して、だめなら別のツール、それでもだめなら人へ」と書く**：エラーの種類が分からないので、どの失敗にも同じ手順を当てることになります。見つからない予約もやり直し、時間切れでも別のツールに移ります。
- **`isError` を外して、普通の結果として返す**：失敗したことまで分かりにくくなります。メッセージが 1 種類なのも変わりません。
- **エージェントループで、エラーを分類してから Claude に渡す**：エージェントループは、Claude に依頼を送り、返ってきた `tool_use` のツールを実行し、結果を `tool_result` として返す、を繰り返すプログラムです。Agent SDK では、ツールの結果が Claude に渡る前に動く `PostToolUse` のフックで、結果に情報を書き足したり（`additionalContext`）、置き換えたり（`updatedToolOutput`）できます。ここで「やり直す」「別のツールを試す」「人に引き継ぐ」のどれかの印を付ける案です。しかし、分類する処理が見る文字は、いつも「エラーが発生しました」です。同じ入力からは同じ印しか付けられないので、2 つの失敗を分けられません。情報が消えた後で、分類しようとしているからです。

### 一時的な失敗は、ツールの中でバックオフ付きでやり直す

失敗の種類を分けたら、次は「どれを、どこでやり直すか」です。

#### 要点

- **やり直して直る見込みがあるのは、一時的な失敗だけ。** 相手のサービスの時間切れや混雑は、時間を置けば成功することがあります。書類の形の誤りや、権限の拒否は、何度やり直しても同じ結果です。
- **一時的な失敗は、ツールの中でバックオフ付きでやり直す。** バックオフ（backoff）は、やり直す前に少し待ち、やり直すたびに待つ時間を延ばしていくやり方です。待つ時間を毎回 2 倍にするものを、指数バックオフ（exponential backoff）と呼びます。待つ時間と回数には、上限を決めます。
- **やり直し尽くしても直らなければ、そのことを構造化したエラーで返す。** 「やり直したが、まだ時間切れ」と分かれば、Claude は人に引き継ぐなどの次の手を選べます。最後に汎用の「失敗しました」を返すと、種類が消えて、前の節の問題に戻ります。
- **一時的でない失敗は、やり直さずにすぐ返す。** 種類と、直し方のヒントを付けます。

#### なぜ待つのか

時間切れや「混んでいます」は、相手のサーバーに負荷がかかっているときに起きます。すぐにやり直すと、混んでいるところへさらに頼みを送ることになり、混雑が長引きます。少し待てば、相手が回復する時間ができます。1 回で直らなければ、混雑が長引いているかもしれないので、もっと長く待ちます。

Claude API の SDK も、同じやり方をしています（公式ドキュメント「Claude API errors」の Retries）。

- 失敗したリクエストを、既定で 2 回までやり直す（合わせて 3 回試す）。
- やり直すのは、接続のエラー、時間切れ、408・409・429・500 以上のエラー。
- 応答に `retry-after` ヘッダー（何秒待てばよいかを、サーバーが知らせる欄）があれば、その秒数だけ待つ。なければ、0.5 秒から 8 秒までの指数バックオフで待つ。
- SDK を使わないときは、自分のコードで、バックオフと、やり直す回数の上限を設けるよう勧めている。

#### 例：予約を調べるツールに、やり直しを加える

前の節の `find_booking` に、時間切れのときだけのやり直しを加えます（説明のための例です）。

```python
import time

def find_booking(booking_id):
    wait = 0.5
    for attempt in range(3):
        try:
            return db.find_booking(booking_id)
        except DatabaseTimeout:
            if attempt == 2:
                break
            time.sleep(wait)
            wait *= 2
        except BookingNotFound:
            return {
                "isError": True,
                "content": (
                    "予約が見つかりません。"
                    "やり直しても結果は変わりません。"
                    "search_bookings_by_email で、"
                    "メールアドレスから探してください。"
                ),
            }
    return {
        "isError": True,
        "content": (
            "データベースが時間切れになりました。"
            "3 回試しましたが、直りませんでした。"
            "障害が続いている可能性があります。"
        ),
    }
```

- 時間切れなら、0.5 秒、1 秒と待って、合わせて 3 回試します。直れば、Claude は失敗があったことを知らずに済みます。
- 予約が見つからないときは、やり直さずにすぐ返します。
- 3 回とも時間切れなら、試した回数を書いて返します。

#### 失敗の種類ごとの扱い

抽出の結果を検証し、別のシステムに提出する仕組みで、よく起きる失敗を分けます。

- **相手のサービスの時間切れ、混雑**：一時的。ツールの中でバックオフ付きでやり直し、直らなければ、そのことを返す。
- **スキーマの検証の失敗**：同じ入力のままでは直らない。どの項目がどう違うかを返し、Claude に入力を直させる（[分野 4 の 4.4](./architect-4-prompt-output) の、エラーを添えたやり直し）。
- **元の書類の形の誤り**：やり直しても直らない。人に回すための情報を返す。
- **権限の拒否**：権限が変わらない限り直らない。人に回すための情報を返す。

同じ「やり直し」でも、意味が違うものがあります。

- **ツールの中のやり直し**（この節）：同じ呼び出しを、時間を置いてもう一度送る。判断はいらない。
- **分野 4 の 4.4 のやり直し**：検証のエラーを Claude に見せて、抽出をやり直させる。Claude が中身を直す。

#### ツールの中でやり直す理由

待ってやり直すだけなら、判断はいりません。Claude にやり直させると、そのたびにやり取りが 1 往復増え、トークンも使います。決まった手順で済むことは、ツールの中で済ませます（ここは、このサイトの説明です）。

複数のエージェントで組む場合も、考え方は同じです。下の「サブエージェントの失敗を、調整役にどう伝えるか」のとおり、一時的な失敗は、近いところで直します。

### 失敗したときのふるまいがばらばらなら、エラーの返し方を疑う

同じツールが失敗したのに、エージェントのふるまいが毎回違うことがあります。やり直しを繰り返すとき、すぐ人に引き継ぐとき、利用者に確かめるときがある、という形です。どのふるまいも、ある種類の失敗には正しく、別の種類には誤りです。部品の在庫を調べるツールで考えます（説明のための例です）。

| 失敗の種類 | 正しい次の手 | エラーの文が 1 種類だと、起きうる誤り |
|---|---|---|
| 部品の番号が存在しない | やり直さず、番号を利用者に確かめる | 何度やり直しても見つからないのに、上限までやり直す |
| 通信の一時的な失敗 | 待ってやり直す（ツールの中で、バックオフ付きで） | やり直せば直ったのに、すぐ人に引き継ぐ |
| 権限の拒否 | 人に回す | 利用者には直せないのに、利用者に確かめる |

ふるまいがばらばらなのは、Claude の判断がぶれているからではありません。**エラーの文が 1 種類なので、どの種類かを読み取れず、どの手を選んでも、どこかの種類で外れる**からです。直すのは、種類を知っている唯一の場所、つまりツール（MCP サーバー）の中です。種類、やり直してよいか、人が読める説明を、エラーの応答に入れます。

ほかの手は、同じ理由で効きません。

- **エラーを読み分ける few-shot の例を足す、エラーを分析するツールを作る、システムプロンプトに手順を書く**：どれも、受け取るのは同じ 1 種類の文です。読み取る材料がないところに、判断を足すことになります。
- **すべての失敗を、ツールの中でバックオフ付きでやり直す**：上の表の 2 行目には正しい手です。しかし、存在しない番号や権限の拒否まで待たせます。やり直し尽くした後に返るのも同じ文なので、種類が分からないことも残ります。

#### 「存在しない」は、エラーか 0 件か

試験ガイドの 2.2 は、「アクセスの失敗」と「当てはまるものがなかった、有効な空の結果」を区別するよう求めています。条件で探す検索が成功して、当てはまるものがなかったなら、0 件の結果として返します。

一方、番号を指定して 1 件を取り出すツールで、その番号が存在しないときは、エラーとして返す設計も、0 件の結果として返す設計も考えられます。どちらにするべきかを決めた公式ドキュメントは、見つけていません。どちらにしても、一時的な失敗と区別でき、やり直させないことが大事です。

#### 実際の現場では

サーバーが一律の「失敗しました」を返すのは、よくあることです。すべての例外をまとめて受け止める書き方のほかに、内部の事情を外に出さないための配慮から、そうなることもあります。直すときも、人が読める説明には、利用者に見せてよい範囲だけを書きます。権限の内部の構成や、システムの詳しいエラーは、サーバーのログに残します。ここは一般的な現場の話で、公式ドキュメントで確かめた内容ではありません。

### スキーマに合うのに、検証で拒否されたとき

ツールの引数が、構文もスキーマも正しいのに、自分のプログラムの検証で拒否されることがあります。たとえば、経費の明細を登録するツール `submit_expense_items` で、社内の検証が「領収書のない明細」と「規程の上限を超える明細」を理由に拒否する場合です（説明のための例です）。

スキーマが決めるのは、引数の形です。中身が業務の決まりに合うかは、スキーマでは決まりません。試験ガイドの 4.4 も、ツールの使用でなくなるスキーマの構文の誤りと、意味の検証エラーを分けています（[分野 4 の 4.4](./architect-4-prompt-output)）。

#### 返し方：その呼び出しへの `tool_result` に、`is_error` と項目ごとの理由を書く

拒否を知っているのは、ツールの実装（自分のプログラム）だけです。Claude がそれを知る道は、その `tool_use` への答えの `tool_result` しかありません。ツールの定義と実装の置き場所は、分野 1 の[図 3・図 4](./architect-1-agents#ツールの定義と実装は、どこにあるか) を見てください。

<figure class="fig">
<svg viewBox="0 0 680 740" role="img" aria-labelledby="fig-reject-title">
<title id="fig-reject-title">検証で拒否されたときのやり取り。自分のプログラムが Claude に依頼し、Claude が tool_use を返す。プログラムが社内の検証にかけ、拒否されたら、履歴に is_error の tool_result を足して依頼し直す。Claude が直した明細で呼び直し、合格したら tool_result を返し、Claude が end_turn で終える</title>
<defs><marker id="fig-rj" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g class="fig-purple"><rect x="45" y="40" width="170" height="56" rx="8"/><text class="fig-th" x="130" y="60" text-anchor="middle" dominant-baseline="central">Claude</text><text class="fig-ts" x="130" y="78" text-anchor="middle" dominant-baseline="central">Claude API の向こう側</text></g>
<g class="fig-teal"><rect x="255" y="40" width="170" height="56" rx="8"/><text class="fig-th" x="340" y="60" text-anchor="middle" dominant-baseline="central">自分のプログラム</text><text class="fig-ts" x="340" y="78" text-anchor="middle" dominant-baseline="central">ループとツールの実装</text></g>
<g class="fig-gray"><rect x="465" y="40" width="170" height="56" rx="8"/><text class="fig-th" x="550" y="60" text-anchor="middle" dominant-baseline="central">社内の検証</text><text class="fig-ts" x="550" y="78" text-anchor="middle" dominant-baseline="central">規程で判定</text></g>
<line class="fig-life" x1="130" y1="96" x2="130" y2="670" stroke-dasharray="4 4"/>
<line class="fig-life" x1="340" y1="96" x2="340" y2="670" stroke-dasharray="4 4"/>
<line class="fig-life" x1="550" y1="96" x2="550" y2="670" stroke-dasharray="4 4"/>
<text class="fig-ts" x="235" y="128" text-anchor="middle">① 依頼：履歴とツールの定義</text>
<line class="fig-arr" x1="336" y1="140" x2="136" y2="140" marker-end="url(#fig-rj)"/>
<text class="fig-ts" x="235" y="183" text-anchor="middle">② tool_use（toolu_1）明細 5 件</text>
<line class="fig-arr" x1="134" y1="195" x2="334" y2="195" marker-end="url(#fig-rj)"/>
<text class="fig-ts" x="445" y="238" text-anchor="middle">③ 明細を検証にかける</text>
<line class="fig-arr" x1="344" y1="250" x2="544" y2="250" marker-end="url(#fig-rj)"/>
<text class="fig-ts" x="445" y="293" text-anchor="middle">④ 拒否：明細 2・4 と理由</text>
<line class="fig-arr" x1="546" y1="305" x2="346" y2="305" marker-end="url(#fig-rj)" style="stroke-width:2"/>
<text class="fig-ts" x="235" y="336" text-anchor="middle">⑤ 新しい依頼：履歴 ＋ tool_result</text>
<text class="fig-ts" x="235" y="354" text-anchor="middle">（toolu_1、is_error: true、理由）</text>
<line class="fig-arr" x1="336" y1="366" x2="136" y2="366" marker-end="url(#fig-rj)" style="stroke-width:2"/>
<text class="fig-ts" x="235" y="409" text-anchor="middle">⑥ tool_use（toolu_2）直した明細</text>
<line class="fig-arr" x1="134" y1="421" x2="334" y2="421" marker-end="url(#fig-rj)"/>
<text class="fig-ts" x="445" y="464" text-anchor="middle">⑦ もう一度検証にかける</text>
<line class="fig-arr" x1="344" y1="476" x2="544" y2="476" marker-end="url(#fig-rj)"/>
<text class="fig-ts" x="445" y="519" text-anchor="middle">⑧ 合格（経費システムに登録）</text>
<line class="fig-arr" x1="546" y1="531" x2="346" y2="531" marker-end="url(#fig-rj)"/>
<text class="fig-ts" x="235" y="574" text-anchor="middle">⑨ tool_result（toolu_2）登録した</text>
<line class="fig-arr" x1="336" y1="586" x2="136" y2="586" marker-end="url(#fig-rj)"/>
<text class="fig-ts" x="235" y="629" text-anchor="middle">⑩ 応答：end_turn（終わり）</text>
<line class="fig-arr" x1="134" y1="641" x2="334" y2="641" marker-end="url(#fig-rj)"/>
<text class="fig-ts" x="340" y="700" text-anchor="middle">Claude と社内の検証は直接つながらない。すべて自分のプログラムを通る</text>
</svg>
<figcaption>図 2　検証で拒否されたときのやり取り（Messages API で組む場合）。太い矢印が、拒否が Claude に届くまでの道。⑤ は、② の tool_use への答えとして、履歴のすぐ後ろに置く。</figcaption>
</figure>

⑤ の `user` メッセージは、たとえば次のようになります（説明のための例です）。

```json
{
  "role": "user",
  "content": [
    {
      "type": "tool_result",
      "tool_use_id": "toolu_1",
      "is_error": true,
      "content": "明細 2 と 4 を受け付けませんでした。明細はまだ 1 件も登録していません。明細 2：領収書の番号がありません。領収書のない明細は登録できません。明細 4：交際費が 1 人あたりの上限 5,000 円を超えています。明細 2 と 4 を直すか外して、もう一度呼んでください。"
    }
  ]
}
```

- **何が違うか**を、項目ごとに書きます。「2 件を受け付けませんでした」だけでは、Claude はどれを直せばよいか分かりません。
- **今の状態**（まだ登録していない）と、**次にすること**も書きます。公式ドキュメント（Handle tool calls）も、「failed」のような汎用のエラーではなく、何が違ったかと、次に何を試すべきかを書くよう勧めています。

#### ほかの返し方が外れる理由

- **通った明細だけを登録して終える**：Claude には、拒否されたことも理由も届きません。検証が拒否したのは呼び出し全体なのに、自分のプログラムが一部だけを通すことになります。
- **システムプロンプトに方針を足して、最初からやり直す**：方針を足しても、今回のどの明細がなぜ拒否されたかは届きません。ここまでの作業も捨てます。同じ拒否が何度も起きるなら、方針やツールの説明を見直すことは、開発の段階では役に立ちます。
- **理由を、文章だけの `user` メッセージで送る**：中身は正しくても、形が誤りです。`tool_use` の直後には、その id への `tool_result` が要ります（分野 1 の [1.1](./architect-1-agents#_1-1-エージェントループ-ツールの結果の返し方)）。公式ドキュメントは、このとき「tool_use ids were found without tool_result blocks immediately after」のようなエラーになると書いています。

#### やり直させるか：Claude が入力を変えれば、拒否の理由がなくなるか

上の「要点」には、業務のルールに反したら「やり直してはいけない」という印を返す、とあります。この節と食い違うように見えますが、見ている場面が違います。

- **やり直させない**：同じ依頼を何度送っても、決まりは変わらないとき。例は、上限を超える返金の依頼です。Claude が入力を変えても、拒否の理由はなくなりません。
- **理由を返して直させる**：Claude の入力そのものが、拒否の原因のとき。この節の例では、明細を直すか外せば、規程を満たせます。

`isRetryable: false` を「同じ入力のままでは直らない」の意味で使うことは、上の「入力のエラーは、直し方まで書いて返す」で書いたとおりです。

#### やり直しには上限を決める

公式ドキュメント（Handle tool calls）は、`is_error` を受け取った Claude はツールを呼び直す「かもしれない」とし、ループで許すやり直しの回数を制限するよう書いています。Claude が必ず直すとは限りません。

上限まで直らなかったときは、通った明細だけを登録し、拒否された明細を人の確認に回す、という終え方が考えられます。ここは一般的な作り方の話で、公式ドキュメントで確かめた内容ではありません。

Agent SDK で組む場合も、Claude に届くものは同じです。ツールの処理の関数が、`"is_error": True`（Python）を付けた結果と理由を返せば、SDK がそれを `tool_result` にして Claude に届けます（Give Claude custom tools の Handle errors）。

### サブエージェントの失敗を、調整役にどう伝えるか

複数のエージェントで作業を分けるしくみでは、全体をまとめる**調整役**（コーディネーター）が、検索や分析などの担当（**サブエージェント**）に仕事を頼みます。担当はそれぞれ別のコンテキストで動き、調整役に見えるのは、担当が返した報告だけです。報告に書かれていないことは、調整役には分かりません。

一部が失敗しても、全体としては役に立つ結果を出し続けられる性質を、**レジリエンス**（回復力）と呼びます。これを高めるには、次の順に扱います。

1. **担当の中でやり直す。** 通信の一時的な失敗は、少し待ってやり直すと直ることが多い。直れば、調整役に伝える必要はない。
2. **直らなければ、判断の材料をそろえて報告する。** 何が起きたか、何を試したか、途中までに分かったこと、ほかに取れる手段を返す。
3. **調整役が次の手を決める。** 別の言葉で頼み直す、別の担当に頼む、途中までの結果で進める、のどれかを選ぶ。途中までの結果で進めるときは、調べきれなかった範囲を、最後の報告書に書く。

2 の報告は、たとえば次のような形になります（項目の名前は、説明のために決めたもの）。

```json
{
  "status": "partial",
  "failure_type": "timeout",
  "attempted_queries": ["電気自動車 販売台数 2026", "EV 市場 予測"],
  "partial_results": [
    { "title": "……", "url": "……" }
  ],
  "alternatives": ["業界団体の統計を調べる"]
}
```

失敗したときの返し方によって、調整役にできることが変わります。

| 担当の返し方 | 調整役に分かること | 起きること |
|---|---|---|
| 「検索に失敗しました」とだけ返す | 失敗したことだけ | 途中までの結果があることも知らず、止めるか、省くしかない |
| 0 件の成功として返す | 「情報はなかった」と誤解する | 欠けていることに気づかないまま、報告書ができる |
| 失敗をそのまま上へ流し、全体を止める | （作業が終わる） | うまくいっていた、ほかの担当の結果も無駄になる |
| 材料をそろえて返す | 失敗の種類、試したこと、途中の結果 | やり直すか、途中の結果で進めるかを選べる |

調整役に、担当のツールの呼び出しを 1 つずつ確かめさせる必要はありません。それをすると、担当に分けた意味（細かい経過を調整役のコンテキストに入れないこと）がなくなります。

### 試験での見分け方

- エラーへの対応を問う場面では、**種類と、やり直してよいかを返す**選択肢を選ぶ。汎用の「Operation failed」を返す選択肢や、エラーを空の結果に見せかける選択肢は誤り。
- 迷ったら、「**Claude がこの返事だけを読んで、次の手を決められるか**」で確かめる。`isError: true` が付いていても、原因と合わない文章（入力のエラーなのに「時間を置いて」）では足りない。
- ツールが**すべての例外を受け止めて、同じメッセージを返している**なら、失敗の種類はツールの中で消えている。直すのはツールの中で、種類ごとに原因と次に試すことを返す選択肢を選ぶ。システムプロンプトの手順、`isError` を外すこと、ループやフックでの分類は、消えた情報を取り戻せない。
- 「**やり直す**」選択肢は、何をやり直すかを見る。時間切れのような一時的な失敗だけを、バックオフ付きで、回数の上限を決めてやり直すなら ○ の候補。すべての失敗をやり直すもの、すぐに続けてやり直すものは誤り。スキーマの違反や権限の拒否は、やり直しても直らない。
- 問題文が、**失敗したときのふるまいをいくつか挙げ、それぞれが不適切な理由を添えている**なら、理由の中に「種類ごとに正しい手が違う」ことが書かれている。エラーの文が 1 種類なら、ツールの中で種類とやり直してよいかを返す選択肢を選ぶ。few-shot の例やエラーを分析するツールは、同じ文しか読めない。
- 引数が**スキーマに合うのに、自分のプログラムの検証で拒否された**なら、その `tool_use_id` への `tool_result` に `is_error: true` と項目ごとの理由を書いて返す選択肢を選ぶ。理由を文章だけの `user` メッセージで送る選択肢は、`tool_result` がないので形の誤り。やり直させるかは、「Claude が入力を変えれば、拒否の理由がなくなるか」で決める。
- 失敗した結果を、スキーマを満たす空の JSON に置き換えて返す選択肢は誤り。失敗が、正常なデータのふりをして下流へ流れる。
- 複数のエージェントの場面では、「**一時的な失敗は担当の中でやり直し、直らなければ、試したことと途中の結果を付けて返す**」選択肢を選ぶ。やり直しはしても、最後に「失敗」とだけ返すものは誤り。

## 2.3 ツールの振り分けと `tool_choice`

### 要点

- **エージェントに渡すツールは、役割に必要なものだけにする。** ツールが多すぎると（たとえば 4〜5 個ではなく 18 個）、選ぶ判断が難しくなり、選び方が不安定になります。
- **専門外のツールを持つエージェントは、それを誤って使いやすい。** たとえば、情報をまとめる役のエージェントが、ウェブ検索を始めてしまう、といったことが起きます。
- **よく使う、役割をまたぐ機能は、範囲を絞ったツールで渡す。** 汎用のツール（何でも取ってこられるもの）は、制限付きのツール（決まった種類のものだけを扱うもの）に置き換えます。複雑なものは、調整役のエージェントに任せます。
- **`tool_choice` には 4 つの値がある。**

| 値 | 働き |
|---|---|
| `auto` | 使うかどうかを Claude が決める。ツールを渡したときの既定 |
| `any` | 渡したツールのどれかを、必ず使わせる |
| `tool`（`{"type": "tool", "name": "..."}`） | 決めたツールを、必ず使わせる |
| `none` | ツールを使わせない。ツールを渡さないときの既定 |

- **最初に必ず呼ばせたいツールがあるときは、`tool` で指定する。** 次の手順は、次のやり取りで処理します。会話の文章ではなく必ずツールを呼ばせたいときは `any` を使います。

### 図で見る：ツールの往復と `tool_choice`

緑はアプリケーションの側、紫は Anthropic の側（Claude）を表します。

<figure class="fig">
<svg viewBox="0 0 680 460" role="img" aria-labelledby="fig-loop-title">
<title id="fig-loop-title">クライアントツールの往復。アプリが tools と tool_choice を付けて送り、Claude が tool_use を返し、アプリがツールを実行して tool_result を送り、Claude が最終的な答えを返す</title>
<defs><marker id="fig-a1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g class="fig-teal"><rect x="50" y="30" width="180" height="44" rx="8"/><text class="fig-th" x="140" y="52" text-anchor="middle" dominant-baseline="central">アプリケーション</text></g>
<g class="fig-purple"><rect x="430" y="30" width="220" height="44" rx="8"/><text class="fig-th" x="540" y="52" text-anchor="middle" dominant-baseline="central">Anthropic の API（Claude）</text></g>
<line class="fig-life" x1="140" y1="74" x2="140" y2="225"/><line class="fig-life" x1="140" y1="281" x2="140" y2="430"/><line class="fig-life" x1="540" y1="74" x2="540" y2="430"/>
<text class="fig-ts" x="340" y="118" text-anchor="middle">① リクエスト：質問・tools・tool_choice</text>
<line class="fig-arr" x1="140" y1="130" x2="538" y2="130" marker-end="url(#fig-a1)"/>
<text class="fig-ts" x="340" y="178" text-anchor="middle">② 応答：tool_use（このツールを呼んで）</text>
<line class="fig-arr" x1="540" y1="190" x2="142" y2="190" marker-end="url(#fig-a1)"/>
<g class="fig-teal"><rect x="50" y="225" width="180" height="56" rx="8"/><text class="fig-th" x="140" y="243" text-anchor="middle" dominant-baseline="central">③ ツールを実行</text><text class="fig-ts" x="140" y="263" text-anchor="middle" dominant-baseline="central">自作のツールなど</text></g>
<text class="fig-ts" x="340" y="318" text-anchor="middle">④ リクエスト：tool_result（実行の結果）</text>
<line class="fig-arr" x1="140" y1="330" x2="538" y2="330" marker-end="url(#fig-a1)"/>
<text class="fig-ts" x="340" y="388" text-anchor="middle">⑤ 応答：最終的な答え</text>
<line class="fig-arr" x1="540" y1="400" x2="142" y2="400" marker-end="url(#fig-a1)"/>
</svg>
<figcaption>図 3　クライアントツールの往復。<code>tool_choice</code> は ① に入る「頼み方の指定」（アプリ → Claude）、<code>tool_use</code> は ② で返る「頼みごとそのもの」（Claude → アプリ）。③ を実行するのは、いつもアプリケーション。</figcaption>
</figure>

<figure class="fig">
<svg viewBox="0 0 680 380" role="img" aria-labelledby="fig-values-title">
<title id="fig-values-title">tool_choice の 4 つの値と Claude の応答。auto は文章か tool_use、any はどれかのツールの tool_use、tool は指定したツールの tool_use、none は文章だけ</title>
<defs><marker id="fig-a2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g class="fig-teal"><rect x="40" y="40" width="220" height="56" rx="8"/><text class="fig-th" x="150" y="58" text-anchor="middle" dominant-baseline="central">auto（既定）</text><text class="fig-ts" x="150" y="78" text-anchor="middle" dominant-baseline="central">使うかは Claude が決める</text></g>
<line class="fig-arr" x1="260" y1="68" x2="318" y2="68" marker-end="url(#fig-a2)"/>
<g class="fig-purple"><rect x="320" y="40" width="320" height="56" rx="8"/><text class="fig-th" x="480" y="58" text-anchor="middle" dominant-baseline="central">文章 か tool_use</text><text class="fig-ts" x="480" y="78" text-anchor="middle" dominant-baseline="central">ツールを使わないこともある</text></g>
<g class="fig-teal"><rect x="40" y="122" width="220" height="56" rx="8"/><text class="fig-th" x="150" y="140" text-anchor="middle" dominant-baseline="central">any</text><text class="fig-ts" x="150" y="160" text-anchor="middle" dominant-baseline="central">どれかを必ず頼む</text></g>
<line class="fig-arr" x1="260" y1="150" x2="318" y2="150" marker-end="url(#fig-a2)"/>
<g class="fig-purple"><rect x="320" y="122" width="320" height="56" rx="8"/><text class="fig-th" x="480" y="140" text-anchor="middle" dominant-baseline="central">tool_use（どれかは Claude が選ぶ）</text><text class="fig-ts" x="480" y="160" text-anchor="middle" dominant-baseline="central">文章だけの返事はしない</text></g>
<g class="fig-teal"><rect x="40" y="204" width="220" height="56" rx="8"/><text class="fig-th" x="150" y="222" text-anchor="middle" dominant-baseline="central">tool（名前を指定）</text><text class="fig-ts" x="150" y="242" text-anchor="middle" dominant-baseline="central">このツールを必ず頼む</text></g>
<line class="fig-arr" x1="260" y1="232" x2="318" y2="232" marker-end="url(#fig-a2)"/>
<g class="fig-purple"><rect x="320" y="204" width="320" height="56" rx="8"/><text class="fig-th" x="480" y="222" text-anchor="middle" dominant-baseline="central">tool_use（指定したツール）</text><text class="fig-ts" x="480" y="242" text-anchor="middle" dominant-baseline="central">例：extract_metadata</text></g>
<g class="fig-teal"><rect x="40" y="286" width="220" height="56" rx="8"/><text class="fig-th" x="150" y="304" text-anchor="middle" dominant-baseline="central">none</text><text class="fig-ts" x="150" y="324" text-anchor="middle" dominant-baseline="central">ツールを頼ませない</text></g>
<line class="fig-arr" x1="260" y1="314" x2="318" y2="314" marker-end="url(#fig-a2)"/>
<g class="fig-purple"><rect x="320" y="286" width="320" height="56" rx="8"/><text class="fig-th" x="480" y="304" text-anchor="middle" dominant-baseline="central">文章だけ</text><text class="fig-ts" x="480" y="324" text-anchor="middle" dominant-baseline="central">ツールは呼ばない</text></g>
</svg>
<figcaption>図 4　<code>tool_choice</code> の値と、Claude の応答。どの値でも、ツールを実行するのはアプリケーション。</figcaption>
</figure>

<figure class="fig">
<svg viewBox="0 0 680 378" role="img" aria-labelledby="fig-usage-title">
<title id="fig-usage-title">tool_choice の 2 つの使い方。最初の手順を決める使い方と、構造化出力の使い方</title>
<defs><marker id="fig-a3" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g class="fig-gray"><rect x="40" y="40" width="290" height="298" rx="20"/><text class="fig-th" x="60" y="64">使い方 1：最初の手順を決める</text></g>
<g class="fig-gray"><rect x="350" y="40" width="290" height="298" rx="20"/><text class="fig-th" x="370" y="64">使い方 2：構造化出力</text></g>
<g class="fig-teal"><rect x="60" y="90" width="250" height="56" rx="8"/><text class="fig-th" x="185" y="108" text-anchor="middle" dominant-baseline="central">1 回目：tool を指定</text><text class="fig-ts" x="185" y="128" text-anchor="middle" dominant-baseline="central">extract_metadata を強制</text></g>
<line class="fig-arr" x1="185" y1="146" x2="185" y2="174" marker-end="url(#fig-a3)"/>
<g class="fig-purple"><rect x="60" y="176" width="250" height="56" rx="8"/><text class="fig-th" x="185" y="194" text-anchor="middle" dominant-baseline="central">tool_use が返る</text><text class="fig-ts" x="185" y="214" text-anchor="middle" dominant-baseline="central">アプリが実行して結果を返す</text></g>
<line class="fig-arr" x1="185" y1="232" x2="185" y2="260" marker-end="url(#fig-a3)"/>
<g class="fig-teal"><rect x="60" y="262" width="250" height="56" rx="8"/><text class="fig-th" x="185" y="280" text-anchor="middle" dominant-baseline="central">2 回目：auto に戻す</text><text class="fig-ts" x="185" y="300" text-anchor="middle" dominant-baseline="central">次の手順は Claude が判断</text></g>
<g class="fig-teal"><rect x="370" y="90" width="250" height="56" rx="8"/><text class="fig-th" x="495" y="108" text-anchor="middle" dominant-baseline="central">any か tool を指定</text><text class="fig-ts" x="495" y="128" text-anchor="middle" dominant-baseline="central">抽出用のツールを渡す</text></g>
<line class="fig-arr" x1="495" y1="146" x2="495" y2="174" marker-end="url(#fig-a3)"/>
<g class="fig-purple"><rect x="370" y="176" width="250" height="56" rx="8"/><text class="fig-th" x="495" y="194" text-anchor="middle" dominant-baseline="central">tool_use の input</text><text class="fig-ts" x="495" y="214" text-anchor="middle" dominant-baseline="central">＝ スキーマどおりの JSON</text></g>
<line class="fig-arr" x1="495" y1="232" x2="495" y2="260" marker-end="url(#fig-a3)"/>
<g class="fig-teal"><rect x="370" y="262" width="250" height="56" rx="8"/><text class="fig-th" x="495" y="280" text-anchor="middle" dominant-baseline="central">アプリは input を読む</text><text class="fig-ts" x="495" y="300" text-anchor="middle" dominant-baseline="central">実行するものはない</text></g>
</svg>
<figcaption>図 5　試験ガイドに出てくる 2 つの使い方。使い方 1 は、最初の 1 回だけ <code>tool</code> で強制し、次の回からは Claude に任せる。使い方 2 は、ツールの入力のスキーマを「取り出したいデータの形」として作り、<code>tool_use</code> の input を答えとして読む。</figcaption>
</figure>

<figure class="fig">
<svg viewBox="0 0 680 346" role="img" aria-labelledby="fig-batch-title">
<title id="fig-batch-title">バッチ処理での、クライアントツールとサーバーツールの場所。サーバーツールはバッチの中で実行されるが、クライアントツールは tool_use で止まり、アプリが実行して tool_result を付けて送り直す</title>
<defs><marker id="fig-a4" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g class="fig-teal"><rect x="40" y="40" width="250" height="266" rx="20"/><text class="fig-th" x="60" y="64">アプリケーション（手元）</text></g>
<g class="fig-purple"><rect x="390" y="40" width="250" height="266" rx="20"/><text class="fig-th" x="410" y="64">Anthropic</text></g>
<rect class="fig-box" x="60" y="80" width="210" height="100" rx="8"/><text class="fig-th" x="165" y="118" text-anchor="middle" dominant-baseline="central">アプリのコード</text><text class="fig-ts" x="165" y="142" text-anchor="middle" dominant-baseline="central">custom_id で照合</text>
<rect class="fig-box" x="410" y="80" width="210" height="100" rx="8"/><text class="fig-th" x="515" y="118" text-anchor="middle" dominant-baseline="central">バッチ処理</text><text class="fig-ts" x="515" y="142" text-anchor="middle" dominant-baseline="central">預かって、あとで返す</text>
<text class="fig-ts" x="340" y="92" text-anchor="middle">① 送る</text>
<line class="fig-arr" x1="270" y1="102" x2="408" y2="102" marker-end="url(#fig-a4)"/>
<text class="fig-ts" x="340" y="122" text-anchor="middle">② tool_use</text>
<line class="fig-arr" x1="410" y1="132" x2="272" y2="132" marker-end="url(#fig-a4)"/>
<text class="fig-ts" x="340" y="152" text-anchor="middle">④ tool_result</text>
<line class="fig-arr" x1="270" y1="162" x2="408" y2="162" marker-end="url(#fig-a4)"/>
<rect class="fig-box" x="60" y="230" width="210" height="56" rx="8"/><text class="fig-th" x="165" y="248" text-anchor="middle" dominant-baseline="central">自作のツール</text><text class="fig-ts" x="165" y="268" text-anchor="middle" dominant-baseline="central">クライアントツール</text>
<rect class="fig-box" x="410" y="230" width="210" height="56" rx="8"/><text class="fig-th" x="515" y="248" text-anchor="middle" dominant-baseline="central">web_search</text><text class="fig-ts" x="515" y="268" text-anchor="middle" dominant-baseline="central">サーバーツール</text>
<line class="fig-arr" x1="165" y1="184" x2="165" y2="226" marker-start="url(#fig-a4)" marker-end="url(#fig-a4)"/>
<text class="fig-ts" x="177" y="209">③ 実行</text>
<line class="fig-arr" x1="515" y1="184" x2="515" y2="226" marker-start="url(#fig-a4)" marker-end="url(#fig-a4)"/>
<text class="fig-ts" x="527" y="209">中で実行</text>
</svg>
<figcaption>図 6　バッチ処理とツールの場所。サーバーツールは Anthropic の中で実行されるので、バッチの中でも結果まで進む。クライアントツールは ② の <code>tool_use</code> で止まって返るので、<code>custom_id</code> でどのリクエストかを照合し、③ アプリで実行して、④ <code>tool_result</code> を付けた次のリクエストを送る（次のバッチでも、通常の呼び出しでもよい）。</figcaption>
</figure>

### ツールが多すぎて、絞れないとき（ツール検索ツール）

複数の MCP サーバーをつなぐと、ツールが数百個になることがあります。公式ドキュメント（Tool search tool）は、次の 2 つの困りごとを挙げています。

- **定義がコンテキストを埋める。** 複数のサーバーをつないだ例では、作業を始める前に、定義だけで約 5 万 5 千トークンを使う。
- **選び方の精度が落ちる。** 使えるツールが 30〜50 個を超えると、Claude が正しいツールを選ぶ力が落ちる。

役割ごとに渡すツールを絞れるなら、絞ります（この節の要点）。ですが、どの依頼にどのツールが要るかが前もって分からず、1 つの会話でどのツールも使える必要があるときは、絞れません。そのときに使うのが、**ツール検索ツール**です。

ツール検索ツールは、図書館の蔵書検索のようなものです。机（コンテキスト）には、検索の端末と、よく使う数冊だけを置きます。ほかの本は書庫に入れておき、必要になったら検索して、当てはまる数冊だけを持ってきます。

動く順番は、次のとおりです。

1. 最初にコンテキストに入るのは、ツール検索ツールと、`defer_loading` を付けていない少数のツールだけ。
2. Claude が、必要になったときに検索ツールを呼ぶ。
3. API が検索し、当てはまるツールの参照を返す（既定では 5 個まで）。参照は、API がツールの定義に展開する。
4. Claude が、見つかったツールを呼ぶ。

ツール検索ツールは、Anthropic の側で動くサーバーツールです。検索の呼び出しに、アプリケーションから `tool_result` を返す必要はありません。

**`defer_loading`** は「読み込みを後回しにする」という意味です。`"defer_loading": true` を付けたツールは、検索で見つかるまで、Claude のコンテキストに入りません。

- **定義そのものは、毎回 `tools` に全部入れて送る。** 決まるのは、送るかどうかではなく、コンテキストに入れるかどうか。全部のツールが `tools` にあるので、どの依頼にも応えられる。
- **よく使う 3〜5 個には付けない。** 毎回使うツールまで、毎回検索させないため。
- **検索ツール自身には付けない。** 少なくとも 1 つは付けないツールが要り、全部に付けるとエラーになる。
- **MCP のツールは、MCP サーバーの設定（`mcp_toolset`）で指定する。** サーバー全体（`default_config`）か、ツールごと（`configs`）に付ける。

検索の種類は 2 つあります。

| 種類 | `type` | Claude の探し方 |
|---|---|---|
| 正規表現 | `tool_search_tool_regex_20251119` | `booking_.*` のような、文字の並びのパターンで探す |
| BM25 | `tool_search_tool_bm25_20251119` | 「予約を取り消す」のような、ふつうの言葉で探す |

どちらも、ツールの名前と説明から探します。公式ドキュメントは、次のことを勧めています。

- 名前に `booking_`、`payment_` のような共通の頭を付け、仲間のツールがまとめて見つかるようにする。
- 説明に、利用者が使う言葉を入れる。
- システムプロンプトに、検索できるツールの分野（予約、決済など）を書いておく。

[2.1](#_2-1-ツールの説明と境界) で見た「Claude は説明を読み比べて選ぶ」は、検索でも同じです。

### 困りごとが 2 つあるとき：ステップを分け、それぞれを仕組みで決める

役割の違う処理（たとえば、調べる、書き換える、記録する）を、1 回の呼び出しにまとめ、全部のツールを渡すと、次の 2 つが起きやすくなります。

- **場違いなツールが呼ばれる。** 調べる段階なのに、書き換える用のツールが呼ばれる。
- **決めた形ではなく、文章が返る。** `auto` では、ツールを呼ぶかどうかを Claude が決めるので、ツールを呼ばずに文章で答えることがある。

2 つは原因が違うので、効く手も違います。

| 困りごと | 原因 | 効く手 |
|---|---|---|
| 場違いなツールが呼ばれる | その段階で、そのツールが選べる | 処理をステップに分け、ステップごとに必要なツールだけを渡す |
| 文章が返る | `auto` で、呼ばないことも選べる | そのステップで、報告用のツールを `tool_choice` で指定する |

ツールの説明に「いつ使い、いつ使わないか」を書くことは、公式ドキュメントが最も大事とする手です（2.1）。ただし、説明は Claude が選ぶときの手がかりです。選べるツールがあること自体と、`auto` で呼ばずに答えられることは、残ります。

#### 何を、どこまで保証するか

公式ドキュメント（Define tools、Strict tool use、Structured outputs）で確かめた範囲です。

| 手 | 決めること | 保証しないこと |
|---|---|---|
| ツールの説明、プロンプト、例 | Claude の判断の手がかり | 何も保証しない |
| 渡すツールの一覧 | 選べる範囲。渡していないツールは呼べない | 渡した中のどれを選ぶか |
| `tool_choice` | 呼ぶかどうか（`auto`・`any`・`tool`・`none`） | 入力の中身 |
| `strict: true` | ツールの入力が、スキーマに合うこと | ツールを呼ぶこと。`auto` では、呼ばずに答えることがある |
| Structured outputs | 応答が、決めた JSON の形になること | 中身の正しさ |
| 自分のコード（検査、フック） | 実行してよいか | — |

`any` と `tool` が使えないモデル（Claude Opus 5.5 など）では、「必ず決めた形で返す」の代わりは Structured outputs です。`auto` で「このツールを使って」と頼む方法では、Claude が呼ばずに答えることがあるので、公式ドキュメントも `tool_use` ブロックがあるかを確かめるよう書いています。

#### 「残す」という制約は、手段を縛らない

問題文に「ほかの箇所での処理は維持しつつ」のような制約があるとき、決めているのは、**最後にその機能が動いていること**です。構成（呼び出しをいくつに分けるか、どこにどのツールを渡すか）は縛っていません。

- **結果を決める言葉**：「維持しつつ」「残す」「〜が動き続けるように」「〜を損なわずに」
- **手段を縛る言葉**：「変更せずに」「〜を使わずに」「〜だけで」「既存の〜のまま」

結果を決める制約は、たいてい、単純すぎる手を消すためにあります。場違いなツールを「一覧から消す」手は、その機能が要らない場合にしか使えません。「消さずに、置き場所を分ける」がステップの分割です。

制約を読んだら、その制約で消える選択肢を 1 つ挙げます。読み方によって、困りごとを全部消せる選択肢がなくなるなら、読み方が広すぎます。

### 試験での見分け方

- 「必ずツールを呼ばせたい」「特定のツールを最初に呼ばせたい」場面では、プロンプトでお願いする選択肢より、`tool_choice` の設定を選ぶ。
- 誤用が起きている場面では、プロンプトで禁止するより、**そのエージェントに渡すツールを絞る**選択肢を選ぶ。
- ツールが多すぎるのに、「1 つの会話でどのツールも使える必要がある」と書かれていたら、絞る選択肢ではなく、ツール検索ツールと `defer_loading` の選択肢を選ぶ。説明を短くする、プロンプトキャッシュを使う、`tool_choice` を `any` にする、の 3 つは、コンテキストの占有と取り違えの両方には効かない。
- 困りごとが 2 つ以上あるときは、選択肢を困りごとごとに ○・× で採点する。「場違いなツールが呼ばれる」と「文章が返る」が並んだら、ステップを分けて渡すツールを絞り、`tool_choice` で報告用のツールを指定する選択肢を選ぶ。説明を書き足す、名前に接頭辞を付ける、だけの選択肢は、`auto` のままなので文章の応答が残る。
- 「入力によって、ツールが要るときと要らないときがある」「文書ごとに次の行動を変えたい」場面では、`tool_choice` を `auto` のままにする選択肢を選ぶ。呼ぶか呼ばないかを Claude が決められるのは、4 つの値のうち `auto` だけです。ツールを渡したときの既定なので、「何も指定しない」も同じ意味になります。

### 紛らわしいもの

- `any` と `tool` を使うと、Claude はツールの呼び出しの前に説明の文章を書きません。公式ドキュメントによると、Claude Opus 5.5、Claude Sonnet 5.5、Claude Fable 5.1・5.2 などのモデルでは、`any` と `tool` はエラーになります。試験は、試験ガイドの書き方（`any` と `tool` が使える前提）で答えます。これらのモデルで、Claude に考えてからツールを呼ばせたいときは、`auto` にして、いつ呼ぶかをプロンプトに書きます。入力や答えの形を保証したいときは、strict tool use や structured outputs を使います。
- **ツールを呼ばせない方法は 3 つあり、確実さが違う。**
  - `none` にする：ツールの一覧は渡したまま、呼べなくする。
  - ツールを渡さない：既定の値が `none` になる。渡していないツールは呼べない。
  - プロンプトで「ツールを使わないで」と頼む：`auto` のままなので、Claude への依頼にとどまる。守られる保証はない。

  特定のツールだけを呼ばせたくないときは、そのツールを一覧から外します（この節の要点）。
- **`auto` のままでも、判断の材料は足せる。** ツールの説明に「いつ使うか」を書き（2.1）、プロンプトに呼ぶ場面を書くと、Claude が呼ぶかどうかを決めやすくなります。最後に決めるのは Claude です。
- **プロンプトキャッシュは、コンテキストの占有を減らさない。** キャッシュは、毎回同じ定義を送るときの料金と待ち時間を下げます。キャッシュした定義も、コンテキストには載ったままです。なお、`defer_loading` を付けたツールは、キャッシュする先頭部分から外されるので、2 つは一緒に使えます。
- **`tool_choice` は、仕事をするエージェントを変えない。** 調整役に抽出のツールを強制しても、調整役が自分で抽出するだけです。サブエージェントに任せるには、Agent ツールと、サブエージェントの定義が要ります（[分野 1 の 1.3](./architect-1-agents#_1-3-サブエージェントに仕事を任せる前提)）。
- **`tool_choice` は、ツールを実行する人を変えない。** 強制しても、返ってくるのは `tool_use` ブロック（呼んでほしいという依頼）までです。クライアントツールは、いつも自分のアプリケーションが実行し、結果を `tool_result` ブロックで返します。Anthropic の側で実行されるのは、ウェブ検索などのサーバーツールだけです。
- **バッチ処理（Message Batches API）の中では、クライアントツールのやり取りを続けられない。** 試験ガイドの 4.5 は、バッチが 1 つのリクエストの中での複数回のツールのやり取りに対応しないこと（リクエストの途中でツールを実行して結果を返せないこと）を挙げています。バッチの結果に `tool_use` があれば、次のように進めます。
  1. 結果は送った順に返るとは限らないので、`custom_id`（リクエストごとに付けた名札）で、どのリクエストのものかを特定する
  2. 自分のアプリケーションでツールを実行する
  3. 結果を `tool_result` ブロックに入れて、次のリクエストを送る（次のバッチでも、通常の呼び出しでもよい）
- **ツールの結果を前もって予想して書き込むのは誤り。** `tool_result` には、実際に実行した結果を入れます。予想を入れると、Claude は存在しない結果をもとに答えを書きます。

## 2.4 MCP サーバーの組み込み

### 要点

- **設定の範囲は 3 つある。**

| 範囲 | 保存先 | 共有 |
|---|---|---|
| ローカル（既定） | `~/.claude.json` の、そのプロジェクトの欄 | しない（自分の、そのプロジェクトだけ） |
| プロジェクト | プロジェクトの直下の `.mcp.json` | する（Git で共有） |
| 利用者 | `~/.claude.json` の `mcpServers` | しない（自分の、すべてのプロジェクト） |

- **チームで共有するサーバーは `.mcp.json`、個人用や試し中のサーバーは `~/.claude.json`。**
- **トークンなどの秘密の値は、`.mcp.json` に直接書かない。** `${GITHUB_TOKEN}` のように環境変数の展開を使えば、設定は共有しつつ、値は各自の環境に置けます。展開は、サーバーの `command`、`args`、`env`、`url`、`headers` で使えます。`${名前:-既定の値}` と書くと、環境変数がないときの値も決められます。
- **設定したすべてのサーバーのツールは、つないだときに見つかり、同時に使えるようになる。**
- **使えるデータの一覧は、リソースとして公開する。** 課題の要約、文書の階層、データベースのスキーマなどを一覧として渡すと、Claude が手探りでツールを呼ぶ回数を減らせます。
- **よくある連携（課題管理のサービスなど）は、自分で作るより、既にある MCP サーバーを使う。** 自分で作るのは、チームに固有のワークフローに限ります。
- **MCP のツールの説明が短いと、Claude は組み込みのツール（Grep など）を先に使ってしまう。** MCP のツールの機能と出力を、説明に詳しく書きます。

### `.mcp.json` とは

`.mcp.json` は、**ファイルの名前そのもの**です。先頭の点（`.`）も、名前に含まれます。

- **置き場所**：プロジェクトのいちばん上のフォルダー（リポジトリの直下）。`README.md` と同じ並び
- **中身**：そのプロジェクトで使う MCP サーバーの一覧と、起動のしかた。`mcpServers` の中に、サーバーの名前ごとに書く
- **形式**：JSON。拡張子の `.json` はそのため

```text
my-project/
├── .mcp.json
├── README.md
└── src/
```

Mac や Linux では、名前が `.` で始まるファイルは**隠しファイル**として扱われ、ふつうは表示されません。Finder では `Command + Shift + .`（ピリオド）で、ターミナルでは `ls -a` で見えるようになります。

手で書くこともできますが、プロジェクトのフォルダーで次のコマンドを実行すると、Claude Code が作って、サーバーの設定を書き込みます。

```bash
claude mcp add --scope project サーバーの名前 -- 起動のコマンド
```

似た名前と取り違えないようにします。

- **`.mcp.json`**：プロジェクトの直下。Git でチームと共有する
- **`~/.claude.json`**：自分のホームフォルダーにある、1 つのファイル。ローカルと利用者の範囲の設定が入り、共有しない
- **`.claude/`**：プロジェクトの中のフォルダー。`.mcp.json` をこの中に置くと、読み込まれない

### 「ほかの人には見えない」ときの見分け方

`claude mcp add` を、`--scope` を付けずに使うと、**ローカル**の範囲に入ります。設定は自分のパソコンの `~/.claude.json` に入るので、リポジトリをクローンしたほかの人には届きません。

範囲は、2 つの問いで分けると迷いません。

| 範囲 | だれが使えるか | どのプロジェクトで使えるか | リポジトリに入るか |
|---|---|---|---|
| ローカル（既定） | 自分だけ | このプロジェクトだけ | 入らない |
| 利用者（`--scope user`） | 自分だけ | 自分のすべてのプロジェクト | 入らない |
| プロジェクト（`--scope project`） | クローンした全員 | このプロジェクトだけ | 入る（`.mcp.json`） |

ローカルから**利用者**に変えても、広がるのは「どのプロジェクトで使えるか」だけです。「だれが使えるか」は自分だけのままなので、チームには届きません。チームに届けるには、**プロジェクト**の範囲にして、`.mcp.json` をコミットします。

秘密の値は、**プレースホルダー**を使って分けます。プレースホルダーは、あとで本物の値に置き換わる、仮の印です。申込書の「氏名：＿＿＿＿」の空欄のように、場所だけを用意しておき、中身は使う人がそれぞれ入れます。

```json
{
  "mcpServers": {
    "source-db": {
      "command": "source-db-server",
      "env": {
        "SOURCE_DB_TOKEN": "${SOURCE_DB_TOKEN}"
      }
    }
  }
}
```

`${SOURCE_DB_TOKEN}` が、プレースホルダーです。「ここには、`SOURCE_DB_TOKEN` という名前の環境変数の値を入れる」という意味です。Claude Code がサーバーを起動するときに、各自の環境変数の値に置き換えます。環境変数を設定していないと、置き換わらずに `${SOURCE_DB_TOKEN}` という文字のまま渡ります（[実際にやってみる 8](#_8-mcp-json-で、claude-code-にサーバーを組み込む) で確かめた）。

まとめると、次のように分けて扱います。

- `.mcp.json` には、`${SOURCE_DB_TOKEN}` のような**環境変数の名前**だけを書く
- 値は、各自が自分の環境変数に設定する
- どの名前の環境変数が要るかを、新しく入る人向けの手順書（README など）に書いておく

`~/.claude.json` をリポジトリに入れるのは誤りです。このファイルには、ほかのプロジェクトの設定や、アプリの状態も入っています。値をそのまま書いたサーバーの設定があれば、それも公開されます。

### 試験での見分け方

- 「既定のコマンドで追加した」「ほかの人には見えない」とあれば、原因はローカルの範囲。直すのはプロジェクトの範囲で、利用者の範囲ではない。
- 「チームで共有したい」なら `.mcp.json`、「自分だけで試したい」なら `~/.claude.json` を選ぶ。
- 「秘密の値をコミットしたくない」なら、環境変数の展開を選ぶ。値をそのまま書く選択肢や、各自が手で設定ファイルを直す選択肢は誤り。

### 複数の MCP サーバーを、同時につなぐ

この節は、課題 2.4 のうち、エージェントのワークフローで複数の MCP サーバーを使うときの、つなぎ方と割り当て方を説明します。

#### 要点

- **MCP のホストは、サーバーごとにクライアントを 1 つ作り、複数のサーバーに同時につながる。** これが MCP の標準の形です（MCP の Architecture）。
- **設定したすべてのサーバーのツールは、つないだときに見つかり、同時に使える**（試験ガイド 2.4）。「1 つずつつなぎ直す」必要はありません。
- **ツールの一覧を 1 つにまとめ、呼び出しを持ち主のサーバーへ振り分けるのは、ホスト**です。MCP の Architecture は、まとめた一覧を unified tool registry（統一されたツールの登録簿）と呼んでいます。
- **サブエージェントには、役割に必要なサーバーだけを割り当て、つないだままにする。** 余計な権限を与えず、途中のつなぎ直しも起きません。

#### ホスト、クライアント、サーバー、Claude の関係

- **MCP サーバー**：ツールを提供するプログラムです。データベースや文書の保管場所のような「サービス」と Claude の間に立ち、サービスの機能をツールの形にして見せます。
- **MCP ホスト**：Claude を動かすアプリケーションです。Agent SDK で作ったシステムでは、その中で動く Claude Code がホストの役目をします。
- **MCP クライアント**：ホストの中で、サーバー 1 つとの通信を受け持つ部品です。
- **Claude（モデル）**：考える部分です。コーディネーターも、それぞれのサブエージェントも、中身は別々の Claude との会話です。違うのは、渡されたシステムプロンプトと、使えるツールだけです。

<figure class="fig">
<svg viewBox="0 0 680 540" role="img" aria-labelledby="fig-host-title">
<title id="fig-host-title">ホストの中で、コーディネーターとサブエージェントの会話が動き、Claude とやり取りする。サブエージェントのツールの呼び出しは、ホストが振り分けて、クライアントからサーバーへ送る</title>
<defs><marker id="fig-a5" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g class="fig-purple"><rect x="80" y="30" width="170" height="56" rx="8"/><text class="fig-th" x="165" y="49" text-anchor="middle" dominant-baseline="central">Claude（モデル）</text><text class="fig-ts" x="165" y="69" text-anchor="middle" dominant-baseline="central">どの担当も、ここで考える</text></g>
<rect class="fig-box" x="40" y="120" width="470" height="354" rx="20" stroke-dasharray="4 4"/>
<text class="fig-th" x="275" y="148">ホスト</text>
<text class="fig-ts" x="275" y="168">Agent SDK で作ったプログラム</text>
<text class="fig-ts" x="275" y="186">中で Claude Code が動く</text>
<line class="fig-arr" x1="165" y1="90" x2="165" y2="181" marker-start="url(#fig-a5)" marker-end="url(#fig-a5)"/>
<g class="fig-purple"><rect x="80" y="185" width="170" height="56" rx="8"/><text class="fig-th" x="165" y="204" text-anchor="middle" dominant-baseline="central">コーディネーター</text><text class="fig-ts" x="165" y="224" text-anchor="middle" dominant-baseline="central">Agent ツールで任せる</text></g>
<g class="fig-purple"><rect x="80" y="285" width="170" height="56" rx="8"/><text class="fig-th" x="165" y="304" text-anchor="middle" dominant-baseline="central">物件検索の担当</text><text class="fig-ts" x="165" y="324" text-anchor="middle" dominant-baseline="central">MCP のツールを呼ぶ</text></g>
<g class="fig-purple"><rect x="80" y="375" width="170" height="56" rx="8"/><text class="fig-th" x="165" y="394" text-anchor="middle" dominant-baseline="central">契約確認の担当</text><text class="fig-ts" x="165" y="414" text-anchor="middle" dominant-baseline="central">MCP のツールを呼ぶ</text></g>
<path class="fig-arr" d="M80 213 L62 213 L62 403 L76 403" marker-end="url(#fig-a5)"/>
<path class="fig-arr" d="M62 313 L76 313" marker-end="url(#fig-a5)"/>
<g class="fig-teal"><rect x="275" y="290" width="95" height="164" rx="8"/><text class="fig-th" x="322" y="350" text-anchor="middle" dominant-baseline="central">振り分け</text><text class="fig-ts" x="322" y="374" text-anchor="middle" dominant-baseline="central">ツール名で</text><text class="fig-ts" x="322" y="392" text-anchor="middle" dominant-baseline="central">持ち主を探す</text></g>
<line class="fig-arr" x1="250" y1="313" x2="271" y2="313" marker-end="url(#fig-a5)"/>
<line class="fig-arr" x1="250" y1="403" x2="271" y2="403" marker-end="url(#fig-a5)"/>
<g class="fig-teal"><rect x="385" y="300" width="115" height="40" rx="6"/><text class="fig-ts" x="442" y="320" text-anchor="middle" dominant-baseline="central">クライアント 1</text></g>
<g class="fig-teal"><rect x="385" y="352" width="115" height="40" rx="6"/><text class="fig-ts" x="442" y="372" text-anchor="middle" dominant-baseline="central">クライアント 2</text></g>
<g class="fig-teal"><rect x="385" y="404" width="115" height="40" rx="6"/><text class="fig-ts" x="442" y="424" text-anchor="middle" dominant-baseline="central">クライアント 3</text></g>
<line class="fig-arr" x1="370" y1="320" x2="381" y2="320" marker-end="url(#fig-a5)"/>
<line class="fig-arr" x1="370" y1="372" x2="381" y2="372" marker-end="url(#fig-a5)"/>
<line class="fig-arr" x1="370" y1="424" x2="381" y2="424" marker-end="url(#fig-a5)"/>
<text class="fig-ts" x="580" y="282" text-anchor="middle">MCP サーバー</text>
<g class="fig-gray"><rect x="520" y="300" width="120" height="40" rx="6"/><text class="fig-ts" x="580" y="320" text-anchor="middle" dominant-baseline="central">物件 DB</text></g>
<g class="fig-gray"><rect x="520" y="352" width="120" height="40" rx="6"/><text class="fig-ts" x="580" y="372" text-anchor="middle" dominant-baseline="central">社内の契約書</text></g>
<g class="fig-gray"><rect x="520" y="404" width="120" height="40" rx="6"/><text class="fig-ts" x="580" y="424" text-anchor="middle" dominant-baseline="central">地図</text></g>
<line class="fig-arr" x1="500" y1="320" x2="516" y2="320" marker-end="url(#fig-a5)"/>
<line class="fig-arr" x1="500" y1="372" x2="516" y2="372" marker-end="url(#fig-a5)"/>
<line class="fig-arr" x1="500" y1="424" x2="516" y2="424" marker-end="url(#fig-a5)"/>
<g class="fig-purple"><rect x="40" y="494" width="14" height="14" rx="3"/></g>
<text class="fig-ts" x="62" y="501" dominant-baseline="central">Claude が考える部分（担当はどれも Claude との会話）</text>
<g class="fig-teal"><rect x="40" y="516" width="14" height="14" rx="3"/></g>
<text class="fig-ts" x="62" y="523" dominant-baseline="central">ホストのプログラムが機械的に行う部分</text>
</svg>
<figcaption>図 7　物件調査のエージェントの例。Claude からの矢印はコーディネーターにだけ描いたが、どの担当も同じように Claude とやり取りする。ツールの呼び出しを持ち主のサーバーへ振り分けるのはホストで、コーディネーターは関わらない。</figcaption>
</figure>

この図には、「振り分け」が 2 種類あります。何を、どこへ、誰が振り分けるかが違います。

- **仕事の振り分け**：仕事を、サブエージェントへ。コーディネーター（Claude）が、Agent ツールで考えて決めます。
- **ツールの呼び出しの振り分け**：Claude が出した `tool_use` を、そのツールを持つサーバーへ。ホストのプログラムが、ツールの名前から機械的に決めます。Claude Code では、MCP のツールは `mcp__サーバー名__ツール名` という名前になるので、名前から持ち主が分かります。

#### 物理的な配置

- **Claude** は、Anthropic のデータセンターで動いています。手元に置くことはできません。Amazon Bedrock などを通して使う場合も、モデルはその事業者のデータセンターにあります。
- **ホスト**は、使う側が用意したマシン（開発者の PC、社内のサーバー、クラウドのコンテナなど）で動き、インターネット越しに Claude を呼び出します。
- **MCP サーバー**のつなぎ方（トランスポート）は 2 種類あります。
  - **stdio**：ホストと同じマシンの子プロセスとして動きます。MCP の Architecture によると、ふつう 1 つのクライアントだけを相手にします。
  - **Streamable HTTP**：別のマシンで動き、ネットワーク越しにつなぎます。ふつう多くのクライアントを相手にします。

<figure class="fig">
<svg viewBox="0 0 680 500" role="img" aria-labelledby="fig-place-title">
<title id="fig-place-title">Claude は Anthropic のクラウドにあり、ホストのプログラムは会社のマシンで動く。地図のサーバーは同じマシンの子プロセス、社内の契約書のサーバーは社内ネットワーク、物件 DB のサーバーは外部の提供元にある</title>
<defs><marker id="fig-a6" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<rect class="fig-box" x="100" y="30" width="260" height="90" rx="16" stroke-dasharray="4 4"/>
<text class="fig-ts" x="116" y="50">Anthropic のクラウド</text>
<g class="fig-purple"><rect x="140" y="62" width="180" height="44" rx="8"/><text class="fig-th" x="230" y="84" text-anchor="middle" dominant-baseline="central">Claude（モデル）</text></g>
<rect class="fig-box" x="40" y="160" width="400" height="300" rx="20" stroke-dasharray="4 4"/>
<text class="fig-ts" x="60" y="184">会社の環境（例）</text>
<rect class="fig-box" x="60" y="200" width="365" height="150" rx="12"/>
<text class="fig-th" x="260" y="222">ホストのマシン</text>
<text class="fig-ts" x="260" y="240">PC、社内サーバーなど</text>
<g class="fig-teal"><rect x="80" y="260" width="160" height="70" rx="8"/><text class="fig-th" x="160" y="285" text-anchor="middle" dominant-baseline="central">ホストのプログラム</text><text class="fig-ts" x="160" y="307" text-anchor="middle" dominant-baseline="central">担当の会話を動かす</text></g>
<g class="fig-gray"><rect x="260" y="260" width="150" height="70" rx="8"/><text class="fig-th" x="335" y="285" text-anchor="middle" dominant-baseline="central">地図</text><text class="fig-ts" x="335" y="307" text-anchor="middle" dominant-baseline="central">stdio・子プロセス</text></g>
<g class="fig-gray"><rect x="60" y="380" width="200" height="56" rx="8"/><text class="fig-th" x="160" y="399" text-anchor="middle" dominant-baseline="central">社内の契約書</text><text class="fig-ts" x="160" y="419" text-anchor="middle" dominant-baseline="central">HTTP・社内ネットワーク</text></g>
<rect class="fig-box" x="470" y="160" width="170" height="300" rx="20" stroke-dasharray="4 4"/>
<text class="fig-ts" x="486" y="184">外部のサービス（例）</text>
<g class="fig-gray"><rect x="485" y="260" width="140" height="70" rx="8"/><text class="fig-th" x="555" y="285" text-anchor="middle" dominant-baseline="central">物件 DB</text><text class="fig-ts" x="555" y="307" text-anchor="middle" dominant-baseline="central">HTTP・提供元が運営</text></g>
<line class="fig-arr" x1="225" y1="110" x2="225" y2="256" marker-start="url(#fig-a6)" marker-end="url(#fig-a6)"/>
<text class="fig-ts" x="235" y="140">インターネット（API）</text>
<line class="fig-arr" x1="240" y1="295" x2="256" y2="295" marker-end="url(#fig-a6)"/>
<line class="fig-arr" x1="160" y1="330" x2="160" y2="376" marker-end="url(#fig-a6)"/>
<path class="fig-arr" d="M205 330 L205 366 L555 366 L555 334" marker-end="url(#fig-a6)"/>
</svg>
<figcaption>図 8　物理的な配置の例。MCP サーバーとの接続は、すべて会社の側にあるホストが持つ。Claude はサーバーに直接つながらず、受け取るのはツールの名前と説明、実行した結果の文字だけ。どのサーバーを stdio と HTTP のどちらで置くかは、環境によって変わる。</figcaption>
</figure>

Claude はサーバーに直接つながらないので、社内の契約書のサーバーは、社内ネットワークに置いたまま使えます。ただし、ツールの結果として返した文書の中身は、会話の一部として Claude に送られます。

つなぎ直しが重い理由も、配置から分かります。stdio のサーバーなら、つなぎ直すたびにプログラムを起動し直します。HTTP のサーバーなら、ネットワークの接続と、必要なら認証をやり直します（ここは、配置から導いた一般的な話です）。

#### いつ、誰が、ツールの一覧を取るか

図 7 と図 8 は、部品の置き場所を示しました。ここでは、時間の順に、誰が何をするかを見ます。

例は、Agent SDK で作った、開発チーム向けのエージェントです。Git、チケット管理（Jira）、ドキュメント検索の 3 つの MCP サーバーを設定してあります。利用者が「JIRA-482 のブランチを作り、チケットにドキュメントのリンクを足して」と頼みます。

<figure class="fig">
<svg viewBox="0 0 680 510" role="img" aria-labelledby="fig-when-title">
<title id="fig-when-title">開始時に 1 回だけ、ホストが 3 つのサーバーから一覧を取ってまとめる。このとき Claude は関わらない。依頼が届くと、ホストが依頼と一覧を Claude に渡し、Claude が返した tool_use を、ホストが名前を見て持ち主のサーバーへ送り、結果を Claude に返す</title>
<defs><marker id="fig-a9" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="fig-head" d="M2 1L8 5L2 9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<g class="fig-purple"><rect x="50" y="30" width="160" height="44" rx="8"/><text class="fig-th" x="130" y="52" text-anchor="middle" dominant-baseline="central">Claude（モデル）</text></g>
<g class="fig-teal"><rect x="260" y="30" width="160" height="44" rx="8"/><text class="fig-th" x="340" y="52" text-anchor="middle" dominant-baseline="central">ホスト</text></g>
<g class="fig-gray"><rect x="470" y="30" width="160" height="44" rx="8"/><text class="fig-th" x="550" y="52" text-anchor="middle" dominant-baseline="central">MCP サーバー（3 つ）</text></g>
<line class="fig-arr" x1="340" y1="74" x2="340" y2="166" stroke-dasharray="3 4"/>
<line class="fig-arr" x1="340" y1="202" x2="340" y2="445" stroke-dasharray="3 4"/>
<line class="fig-arr" x1="550" y1="74" x2="550" y2="445" stroke-dasharray="3 4"/>
<line class="fig-arr" x1="130" y1="246" x2="130" y2="445" stroke-dasharray="3 4"/>
<text class="fig-th" x="130" y="108" text-anchor="middle" dominant-baseline="central">① 開始時（1 回だけ）</text>
<text class="fig-ts" x="130" y="130" text-anchor="middle" dominant-baseline="central">Claude は、まだ関わらない</text>
<text class="fig-ts" x="445" y="98" text-anchor="middle" dominant-baseline="central">ツールの一覧をください</text>
<line class="fig-arr" x1="344" y1="112" x2="545" y2="112" marker-end="url(#fig-a9)"/>
<text class="fig-ts" x="445" y="138" text-anchor="middle" dominant-baseline="central">一覧を返す（3 つとも）</text>
<line class="fig-arr" x1="546" y1="152" x2="345" y2="152" marker-end="url(#fig-a9)"/>
<g class="fig-teal"><rect x="250" y="166" width="180" height="36" rx="8"/><text class="fig-th" x="340" y="184" text-anchor="middle" dominant-baseline="central">一覧を 1 つにまとめる</text></g>
<text class="fig-th" x="130" y="228" text-anchor="middle" dominant-baseline="central">② 依頼が届いてから</text>
<text class="fig-ts" x="235" y="258" text-anchor="middle" dominant-baseline="central">依頼とツールの一覧</text>
<line class="fig-arr" x1="336" y1="272" x2="135" y2="272" marker-end="url(#fig-a9)"/>
<text class="fig-ts" x="235" y="298" text-anchor="middle" dominant-baseline="central">tool_use（jira の get_issue）</text>
<line class="fig-arr" x1="134" y1="312" x2="335" y2="312" marker-end="url(#fig-a9)"/>
<text class="fig-ts" x="445" y="338" text-anchor="middle" dominant-baseline="central">名前を見て、jira へ送る</text>
<line class="fig-arr" x1="344" y1="352" x2="545" y2="352" marker-end="url(#fig-a9)"/>
<text class="fig-ts" x="445" y="378" text-anchor="middle" dominant-baseline="central">結果</text>
<line class="fig-arr" x1="546" y1="392" x2="345" y2="392" marker-end="url(#fig-a9)"/>
<text class="fig-ts" x="235" y="418" text-anchor="middle" dominant-baseline="central">tool_result（結果）</text>
<line class="fig-arr" x1="336" y1="432" x2="135" y2="432" marker-end="url(#fig-a9)"/>
<text class="fig-ts" x="340" y="472" text-anchor="middle" dominant-baseline="central">↻ 次は git、docs、jira のツールで、tool_use から結果までをくり返す</text>
</svg>
<figcaption>図 9　ツールの一覧を取るのは開始時の 1 回で、Claude は関わらない。依頼のあとは、Claude がツールの名前を書き、ホストがその名前を見て送り先を決める。ツールの名前は、図を読みやすくするための例。</figcaption>
</figure>

- **① 開始時（1 回だけ）**：公式ドキュメント（Agent SDK の Connect to external tools with MCP）によると、MCP サーバーは、セッションの開始時に接続を始めます。最初のターンは、一部のサーバーを待ちます。まだ接続中のサーバーは、開始のメッセージ（init）で `pending` と出て、つながった時点から使えます。ホストは、受け取った一覧を 1 つにまとめます。名前は `mcp__サーバー名__ツール名` です。
- **② 依頼が届いてから**：Claude は、一覧から選んで `tool_use` を書くだけです。ホストは、名前の `mcp__jira__` の部分を見て、Jira のサーバーへ送ります。送り先は名前で決まるので、考える必要はありません。3 つのサーバーのツールが同じ一覧にあるので、1 つの依頼の中で混ぜて使えます。

**主語の見分け方：その動作に、接続が要るか**

- **接続が要る、機械的な動作は、ホスト。** サーバーにつなぐ、一覧を取る、一覧をまとめる、`tool_use` をサーバーへ送る、結果を Claude に返す。
- **考える動作は、Claude。** どのツールを使うかを選ぶ、順番を決める、引数を書く、結果を読んで次を決める。
- **Claude は、文字を読み書きするだけ。** MCP サーバーへの接続を持ちません（図 8）。「Claude がサーバーに問い合わせる」と書いた選択肢は、その時点で誤りです。
- **「エージェント」は、Claude だけを指すことも、ホストを含むシステム全体を指すこともある。** 主語で決まらないときは、「いつ」（開始時か、依頼のたびか）と、「考える必要があるか」（名前で決まることを、判断すると書いていないか）で見ます。

**ツール検索があっても、変わらない**

Agent SDK では、ツール検索が既定で有効です（Agent SDK の Tool search）。

- 有効なときは、ツールの定義を、最初は Claude のコンテキストに入れません。渡すのは、使えるツールの要約だけです。
- Claude は、必要になったときにツールを探します。関連の強いものを、既定で最大 5 個読み込みます。
- このとき探すのは、ホストの手元にある一覧です。サーバーへの問い合わせではありません。

変わるのは、定義を Claude に見せる時期だけです。どのサーバーのツールも同じセッションで使える点は、変わりません。

#### サブエージェントに、必要なサーバーだけを割り当てる

Agent SDK のサブエージェントの定義（`AgentDefinition`）や、Claude Code のサブエージェントのファイルでは、`mcpServers` で MCP サーバーを割り当てます。

- **名前で参照する**：すでに設定してあるサーバーの名前を書きます。親のセッションの接続を共有します。
- **定義をその場に書く**（インライン）：サブエージェントが始まるときにつながり、そのサーバーを使う最後のエージェントが終わると切れます。
- `mcpServers` は、親から**受け継いだサーバーに足す**ものです。受け継いだサーバーを使わせないときは、`disallowedTools` に `mcp__サーバー名` を書いて外します。

```yaml
---
name: contract-checker
description: 契約書を読み、条項の問題を探す
mcpServers:
  - contracts
disallowedTools:
  - mcp__property-db
  - mcp__maps
---
```

この例では、契約確認の担当に、設定済みの契約書のサーバー（`contracts`）を割り当て、物件 DB と地図のサーバーを外しています。サーバーの名前は、この例のために作ったものです。

#### 試験での見分け方

1. **設計案が前提にしている制約を探す。** 「1 つずつしかつなげない」のような制約が、MCP や Agent SDK の標準の仕組みに本当にあるかを確かめます。なければ、標準どおりに戻す選択肢を選びます。
2. **同じ手間が残る選択肢は外す。** 段階の境目でつなぎ直すなど、タイミングを変えただけのものです。
3. **自作や集約の選択肢は、問題文に理由がなければ外す。** 試験ガイド 2.4 は、既にある MCP サーバーを選び、自作はチームに固有の作業に限る、としています。
4. **別々のサービスや役割のツールを、1 つにまとめる選択肢は、疑う。** 使い分けの手がかり（2.1）と、担当ごとの絞り込みを失います。仕事が重なる似たツールをまとめる話は、2.1 の「似たツールを取り違えるとき」で扱っています（扱いには疑問が残ります）。
5. **2 つ選ぶ問題では、仕組みの側と使う側の組み合わせを疑う。** 「ホストが全部につなぎ、一覧をまとめて振り分ける」と「担当には必要なものだけを割り当て、つないだままにする」の組です。
6. **「ルーティング」「振り分け」は、何を、どこへ、を確かめる。** 主語が書かれていなければ、問題文の設計案の主語で補います。
7. **「いつ」も確かめる。** ツールの一覧を取るのは、開始時の 1 回です。「依頼のたびに」「ターンごとに」サーバーへ問い合わせる、切り替える、と書いた選択肢は誤りです。

#### 答えが変わる条件

問題文に次のような条件が書かれていたら、判断を変えます。

- 「同時に保てる接続の数に、厳しい上限がある」→ 段階ごとに切り替える案が候補になる
- 「ツールが多すぎて、Claude が選び間違える」→ ツールを減らす案が候補になる。2.3 の「ツールが多すぎて、絞れないとき（ツール検索ツール）」も候補
- 「既存のサーバーがなく、チームに固有の作業」→ 自作のサーバーが候補になる

こうした条件がなければ、標準のやり方（同時につなぐ、役割で絞る）を選びます。

#### 紛らわしいもの

- **ツールの呼び出しの振り分けは、コーディネーターの仕事ではない。** コーディネーターが振り分けるのは仕事です。
- **自作の 1 つのサーバーにまとめる案。** 既存の個別のサーバーを廃止して、自作のサーバーがサービスを直接呼ぶ形です。
  - 3 つとも自作だった場合は、配置や監視が 1 つになり、運用の手間が減る面もあります。一方で、1 つが止まると全部が止まり、認証情報が 1 か所に集まります。どちらが得かは環境しだいです（一般的な運用の話）。
  - 試験で問題になるのは運用の費用ではありません。困りごとを直接解いているか、余計な作り替えをしていないか、ほかの設計の原則を壊していないかです。
  - 見せるツールを 1 つにまとめると、Claude が使い分けにくくなり、ツールを渡された担当は全員が全部のサービスに届きます。
- **サーバーを 1 つにまとめても、ツールを分けて見せるなら、話は別。** Claude Code では、`disallowedTools` に `mcp__サーバー名__ツール名` と書いて、ツールを 1 つずつ外すこともできます。

## 2.5 組み込みのツールの使い分け

### 要点

| ツール | 使う場面 |
|---|---|
| Grep | ファイルの**中身**を探す（関数の呼び出し元、エラーメッセージ、import の文） |
| Glob | ファイルの**名前や場所**で探す（`**/*.test.tsx` のような形） |
| Read / Write | ファイル全体を読む、書く |
| Edit | ファイルの一部を、ほかと重ならない文字列を目印に置き換える |
| Bash | コマンドを実行する |

- **Edit は、置き換える前の文字列が、ファイルの中にちょうど 1 回だけ出てくるときに使える。** 文字列がずれている（空白 1 つでも）と失敗し、2 回以上出てくると、周りを含めた長い文字列で場所を絞るか、すべてを置き換える設定にする必要があります。
- **Edit は、文字列をそのまま照らし合わせる。** 正規表現（`.*` のような、文字の並びのパターン）や、だいたい合っていればよいという照らし合わせはできません。`old_string`（置き換える前の文字列）に正規表現の記号を書いても、その記号の文字そのものを探します。
- **Edit で目印が見つからないときは、Read でファイル全体を読んでから、Write で書き直す。**
- **大きなコードを理解するときは、最初に全部を読まない。** Grep で入口を見つけ、Read で import をたどって流れを追います。別のモジュールを経由して使われている関数は、まず外に出している名前をすべて調べ、それぞれをコード全体で検索します。

### 大きなリポジトリでは、パスで絞ってから中身を探す

「Grep で入口を見つけ、Read でたどる」は、探す識別子の出現が限られているときの手順です。識別子が共通ライブラリや自動生成のコード、テスト用のデータにも大量に出るリポジトリでは、リポジトリ全体の Grep の結果だけで、コンテキストが埋まります。

こういうときは、範囲を次の順に狭めます。

1. **パスで絞る（Glob）。** ディレクトリやファイルの名前が処理を表しているなら（`payments-refund`、`claims-intake` など）、中身を読まずに候補を絞れます。
2. **中身で探す（Grep）。** 絞ったパスの範囲だけで、識別子を探します。
3. **必要なものだけ読む（Read）。** 見つかった入口のファイルを読み、import をたどります。

最初の道具は、手がかりがどこにはっきり出ているかで選びます。

| 手がかり | 最初の道具 |
|---|---|
| 名前が処理を表している。中身の識別子は大量に出る | Glob でパスを絞る |
| 名前からは分からない。中身の識別子は限られている | Grep で中身を探す |
| 名前からも分からず、識別子も大量に出る | 入口を説明する資料（README など）を、必要な分だけ読む |

公式ドキュメント（Tools reference）で確かめた、関係する動きは次のとおりです。

- **Grep の既定の出力は、一致したファイルのパスだけ**（`files_with_matches`）です。一致した行は、出力の形を `content` にしたときに返ります。パスだけでも、数が多ければコンテキストは埋まります。
- **Grep 自体にも、範囲を絞る指定がある。** 探す場所（`path`）、ファイル名の形（`glob`）、言語の種類（`type`）で絞れます。「パスで絞ってから中身を探す」は、Grep のこの指定でも行えます。
- **結果を受け取ってから除いても、遅い。** ツールの結果は、すべて Claude のコンテキストに入ります。共通ライブラリなどを除くのは、Grep を呼ぶ前、範囲を指定する段階で行います。
- **Glob は既定で `.gitignore` を見ない。** 無視されたファイルも見つけます。Grep は `.gitignore` に従い、無視されたファイルを飛ばします。

### 別の名前で公開された関数の呼び出し元を、漏れなく探す

関数の引数を変える前に、その関数の呼び出し元を 1 つ残らず探す場面です。試験ガイドは、別のモジュールを経由して使われる関数は、まず公開されている名前をすべて特定し、それぞれをコードベース全体で検索する、としています。

最初に押さえることは、**Grep が見つけるのは、指定した文字列だけ**だということです。「この関数」を探しているのではなく、「この文字の並び」を探しています。同じ関数でも、別の名前で書かれていれば、その名前を探さない限り見つかりません。

#### 例：税の計算の関数

次のようなコードベースで考えます（このサイトで作った例です）。

- **libs/tax.ts**（コアライブラリ）：`calculateTax` と、端数を丸める `roundYen` を定義している
- **orders/index.ts**（ラッパー）：`calculateTax` を `computeOrderTax` という名前で公開している。注文まわりの、ほかの関数も公開している
- **invoices/index.ts**（ラッパー）：`calculateTax` を `computeInvoiceTax` という名前で公開している
- **admin.ts**：`calculateTax` を、元の名前で呼んでいる
- **checkout.ts**：orders から取り込んだ `computeOrderTax` を呼んでいる
- **billing.ts**：invoices から取り込んだ `computeInvoiceTax` を呼んでいる
- **report.ts**：libs/tax から `roundYen` だけを取り込んでいる。`calculateTax` は使っていない

引数を変えたときに直す必要があるのは、admin.ts、checkout.ts、billing.ts の 3 つです。

探し方ごとに、何が見つかり、何が漏れるかを見ます。

- **元の名前 `calculateTax` で、全体を Grep する**
  - 見つかる：定義、2 つのラッパー、admin.ts
  - 漏れる：checkout.ts と billing.ts。どちらにも `calculateTax` という文字はない
- **取り込んでいる（import している）ファイルを Grep で探し、1 つずつ読む**
  - 見つかる：ライブラリやラッパーを取り込んでいる、すべてのファイル
  - むだになる：report.ts のように、ほかの関数のために取り込んだファイルも読むことになる
  - 漏れるおそれ：読んでも、`computeOrderTax` が同じ関数だと分かるのは、ラッパーを読んで名前を知っているときだけ。知らないラッパーから取り込んだファイルは、探す対象に入らない
- **ドキュメントで関数名を探す**
  - 見つかる：ドキュメントに書かれた使い方
  - 漏れる：書かれていない呼び出しは、すべて。ドキュメントが実際のコードとずれていることもある
- **公開されている名前を全部特定し、名前ごとに全体を Grep する**
  - 見つかる：admin.ts、checkout.ts、billing.ts
  - 漏れる：なし（下の「限界」を除く）

#### 名前の一覧を、先に作る

最後の探し方を、この例に当てはめると、次の 3 段になります。

1. **元の名前で Grep する。** `calculateTax` を探すと、ラッパーの orders/index.ts と invoices/index.ts が見つかる。ラッパーがどこにあるかは、ここで分かる。
2. **ラッパーを Read で読む。** 公開している名前が `computeOrderTax` と `computeInvoiceTax` だと分かる。名前の一覧は、`calculateTax`、`computeOrderTax`、`computeInvoiceTax` の 3 つになる。
3. **名前ごとに、全体を Grep する。** checkout.ts と billing.ts が見つかる。admin.ts と合わせて、3 つがそろう。

- 読むのは、ラッパーの数ファイルだけです。`roundYen` しか使わない report.ts は、最初から出てきません。
- 1 段目の「元の名前で Grep」は、それだけでは足りませんが、手順の入口としては正しい検索です。
- ラッパーを、さらに別のモジュールが名前を変えて公開していることもあります。その場合は、新しい名前が出てこなくなるまで、2 と 3 をくり返します（一般的な調べ方の話です）。
- Grep は ripgrep の正規表現で探すので（Tools reference）、`calculateTax|computeOrderTax|computeInvoiceTax` のように、名前を 1 回の検索にまとめることもできるはずです。手では試していません。影響を報告するなら、一致した行と行番号を返す出力の形（`content`）が向きます。

#### 探す単位を、目的に合わせる

分野 1 の 1.6 では、[影響の大きいモジュールを見つけるために、import している箇所を Grep で探しました](./architect-1-agents#「最初に」と聞かれたら、1-段目の「構造の把握」を選ぶ)。似た手に見えますが、知りたいことの単位が違います。

- **1.6**：どのモジュールが、多くのモジュールから使われているか。単位は**モジュール**。import の文が、ちょうどこの単位を表している。
- **ここ**：1 つの関数が、どこで呼ばれているか。単位は**関数の名前**。import の文から分かるかどうかは、書き方による。

import の文には、2 つの書き方があります（Python の例）。

- **モジュールごと取り込む**：`import libs.tax` や `from libs import tax`。文に出てくるのはモジュールの名前だけで、その中のどの関数を使うかは、文からは分からない。呼ぶときは `tax.calculate_tax(...)` のように書く。
- **名前を指定して取り込む**：`from libs.tax import calculate_tax`。関数の名前が文に出てくる。ただし、ラッパーから取り込むときに出てくるのは、別の名前のほう（`from orders import compute_order_tax`）。

どちらの書き方でも、関数の名前の一覧があれば、名前ごとの Grep で、取り込む文と呼び出しの両方が見つかります。モジュールごと取り込む書き方でも、呼ぶ行には `tax.calculate_tax` のように関数の名前が出るからです。


#### 確認：名前が 1 つなら

ラッパーが名前を変えずに `calculateTax` のまま公開しているなら、元の名前で全体を Grep するだけで足ります。名前の一覧が要るのは、別の名前があるときです。問題文に「名前を変えて公開している」と書いてあれば、それが決め手です。

#### 正解の方法にも、限界がある

ここは一般的な話で、公式ドキュメントで確かめた内容ではありません。

- 文字列から名前を組み立てて呼ぶような、動的な呼び出しは、Grep では見つかりません。
- 別の変数に入れてから呼ぶ場合（`const f = computeOrderTax` のあと `f()`）、代入の行は見つかります。呼び出しの箇所は、Read で確かめます。
- そのため、実際の現場では、変更のあとに型の検査やテストでも確かめるのがふつうです。

Claude Code には、言語サーバーを使う LSP ツールもあります。名前の参照をすべて探す、呼び出しの階層をたどる、といったことができ、言語ごとのプラグインを入れると使えるようになります（Tools reference）。試験ガイドには出てこないので、試験では Read、Grep、Glob で答えます。

### 試験での見分け方

- 「中身で探す」なら Grep、「名前の形で探す」なら Glob。逆の選択肢が、紛らわしい誤りとして出やすい。
- Edit が「一意な目印が見つからない」で失敗したときの選択肢は、次のように見分ける。
  - 周りの行を含めて `old_string` を長くし、1 か所に絞る → ○
  - すべての出現を置き換えてよいなら、`replace_all: true` → ○
  - Read でファイル全体を読み、Write で書き直す → ○（試験ガイドが挙げる、Edit の代わりの手）
  - `old_string` に正規表現を書いて、場所を指定する → ×（Edit は正規表現を使えない）
- 「Grep で入口を見つけ、Read でたどる」を書いた選択肢でも、問題文に「識別子が大量に出る」「名前が処理を表す」とあれば、パスで先に絞る選択肢を選ぶ。全体を Grep してから結果を除く案は、除く前の結果がコンテキストに入る。
- 「すべての呼び出し元」を探す問題で、「名前を変えて公開している」「ラッパー」とあったら、公開されている名前を全部特定してから、名前ごとに Grep する選択肢。元の名前だけの Grep は漏れる。import しているファイルを探して読む案は、読む量が増えるうえ、別名を知らなければ見抜けない。

## 実際にやってみる

Claude Academy の「Model Context Protocol入門」の練習用プロジェクト（文書を管理するサーバーと、それを使うチャット）を使い、ツールを作って試しました。使ったのは、MCP の Python SDK（バージョン 1.30.0）です。

### 1. ツールを作り、何が Claude に渡るかを見る

Python SDK では、関数にデコレーター（関数の上に付ける `@` の印）を付けると、ツールになります。次は、その形を示すための短い例です。

```python
from mcp.server.fastmcp import FastMCP
from pydantic import Field

mcp = FastMCP("Example")

@mcp.tool(
    name="read_item",
    description="Read the text of one item by its ID and return it as a string.",
)
def read_item(item_id: str = Field(description="ID of the item to read")):
    ...
```

練習用プロジェクトでは、文書を読むツールと、文書の一部を置き換えるツールを作りました。サーバーを起動し、ツールの一覧を要求する小さな確認用のプログラムを動かすと、文書を読むツールについて、次の入力のスキーマが返りました。

```json
{
  "properties": {
    "doc_id": {
      "description": "Id of the document to read",
      "title": "Doc Id",
      "type": "string"
    }
  },
  "required": ["doc_id"],
  "title": "read_documentArguments",
  "type": "object"
}
```

| 確かめたこと | 結果 |
|---|---|
| 引数の型と `Field` の説明は、どこに入るか | 型は `type` に、説明は `description` に入った。引数は `required`（必須）になった |
| ある文書を読む | `isError` は `false`。文書の中身が返った |
| ない文書を読む（関数の中で例外を投げる） | `isError` は `true`。中身は「Error executing tool read_doc_contents: Doc with id nothing.txt not found」 |
| 文書を直してから読み直す | 直した内容が返った |

関数の中で例外を投げると、SDK がツールの実行のエラー（`isError: true`）に変えて返しました。ただし、中身はただの文章で、エラーの種類や、やり直してよいかは入っていません。2.2 の構造化したエラーは、これに種類などを加える設計です。

### 2. MCP Inspector で、手でツールを呼ぶ

MCP Inspector を起動し、ブラウザーの画面からサーバーにつないで、文書を読むツールを呼び出しました。

- Tools の画面には、2 つのツールと、それぞれの説明と入力の欄が出た。文書の ID を入れて実行すると、中身が表示された。
- 画面の右の Messages の欄には、裏で送られた要求の名前（`tools/list`、`tools/call`、`resources/templates/list` など）が並んだ。つないだ直後に、Inspector はツール、リソース、プロンプトの一覧を自動で要求していた。

レッスンでは、`mcp dev mcp_server.py` で Inspector を起動します。このコマンドは、内部で uv（Python の部品を入れる道具）を使ってサーバーを起動するため、uv がないと動きません。uv がない環境では、Inspector を直接起動し、サーバーを起動するコマンドを続けて書きます。

```bash
npx @modelcontextprotocol/inspector .venv/bin/python mcp_server.py
```

### 3. クライアントを作り、Claude にツールを使わせる

クライアントは、MCP サーバーにつないで要求を送る側のプログラムです。練習用プロジェクトのチャットでは、クライアントが Claude と MCP サーバーの間に立ちます。クライアントには、次の 2 つの働きを書きました。

- ツールの一覧を受け取る：サーバーに `tools/list` を送る
- ツールを呼び出す：サーバーに `tools/call` を送る

Python SDK では、サーバーとの接続（セッション）のメソッドを呼ぶと、これらの要求が送られます。次は、その形を示すための短い例です。

```python
from mcp import ClientSession

async def show_tools(session: ClientSession) -> None:
    listed = await session.list_tools()          # tools/list を送る
    for tool in listed.tools:
        print(tool.name, tool.description)
    result = await session.call_tool("read_item", {"item_id": "a1"})  # tools/call を送る
    print(result.isError, result.content)
```

チャットは、次の順に動きます。この繰り返しを、エージェントループと呼びます（分野 1.1）。

1. 質問と一緒に、ツールの一覧（名前、説明、入力のスキーマ）を Claude に渡す
2. Claude の応答の `stop_reason` が `"tool_use"` なら、Claude が指定したツールと引数で、クライアントが `tools/call` を送る
3. ツールの結果を `tool_result` として会話に加え、もう一度 Claude に送る。結果の `isError` は、`tool_result` の `is_error` に移す
4. `stop_reason` が `"tool_use"` 以外になったら、Claude の答えを表示して終わる

どのツールを、どの引数で呼ぶかは、Claude が決めます。クライアントは、Claude の指定どおりにサーバーへ取り次ぐだけです。これが、ツールは「モデルが制御する」という意味です。

チャット（モデルは Claude Haiku 4.5）で、次の 2 つを質問しました。

| 質問 | Claude の動き |
|---|---|
| ある文書の中身を尋ねる | 「文書を読みます」と短く書いてから、文書を読むツールを呼んだ。文書の中身をもとに答えた |
| ない文書の中身を尋ねる | 同じように文書を読むツールを呼んだ。ツールは `isError: true` を返し、Claude は「その文書はないか、見つからない」と答えた |

2 つ目では、ツールの実行のエラーを Claude に渡したので、Claude はエラーの内容をもとに答えられました。MCP の仕様も、ツールの実行のエラーはモデルに渡すべき（SHOULD）としています。モデルがエラーを見て、自分でやり方を直せるようにするためです（2.2）。ただし、このエラーは 1. で見たとおりただの文章なので、Claude は「ない」のか「一時的に読めない」のかを見分けられません。

### 4. リソースを作り、アプリケーションが文書を渡す

リソースは、URI（リソースを区別する、住所のような文字列）で指定して読む情報です。ツールと違い、Claude は自分ではリソースを読みません。いつ、どのリソースを読むかは、アプリケーション（ここではチャットのプログラム）が決めます。

Python SDK では、関数にデコレーターを付けると、リソースになります。URI の中に `{ }` で囲んだ部分があると、リソーステンプレート（URI の一部を変えて、いろいろなリソースを読めるようにするもの）になります。次は、その形を示すための短い例です。

```python
@mcp.resource("items://all", mime_type="application/json")
def list_items() -> list[str]:
    return ["a1", "b2"]

@mcp.resource("items://all/{item_id}", mime_type="text/plain")
def read_item_text(item_id: str) -> str:
    ...
```

練習用プロジェクトでは、文書の ID の一覧を返すリソースと、1 つの文書の中身を返すリソーステンプレートを作りました。クライアントには、リソースを読む働き（サーバーに `resources/read` を送る）を書きました。

| 確かめたこと | 結果 |
|---|---|
| 一覧の要求 | 固定の URI のリソースは `resources/list` に、テンプレートは `resources/templates/list` に出た |
| 一覧のリソースを読む | 中身は JSON の文字列で、`mimeType` は `application/json` だった。クライアントで、`mimeType` を見て Python のリストに戻した |
| 1 つの文書のリソースを読む | 文書の中身が、文字として返った |
| ない文書のリソースを読む（関数の中で例外を投げる） | ツールのような `isError: true` の結果ではなく、JSON-RPC のエラーとして返った。エラーコードは 0 だった |

MCP の仕様は、リソースが見つからないときに、エラーコード `-32002` を返すべき（SHOULD）としています。SDK 1.30.0 で関数の中から例外を投げただけでは、このコードになりませんでした。

チャットでは、質問の中に `@` を付けて文書の ID を書くと、チャットのプログラムがその文書のリソースを読み、中身を質問の中に入れて Claude に送ります。

| 質問 | Claude の動き |
|---|---|
| `@` を付けた文書の中身を尋ねる | 文書を読むツールを呼ばずに、すぐ答えた。文書の中身が、すでに質問に入っていたため |
| 同じ質問で、文書の ID のすぐ後ろに「?」を付ける | 文書を読むツールを呼んでから答えた |

2 つ目では、チャットのプログラムが「?」まで含めて文書の ID として探したため、一致する文書がなく、中身が質問に入りませんでした。そこで Claude は、ツールで文書を読みに行きました。リソースを使うかどうかはアプリケーションが決め、ツールを使うかどうかは Claude が決める、という違いが表れています。

### 5. プロンプトを作り、ユーザーが指示文を選ぶ

プロンプトは、決まった指示文のひな形です。サーバーが用意し、ユーザーが選んで使います（ユーザーが制御する）。MCP の仕様では、プロンプトをチャットの「/」で始まるコマンド（スラッシュコマンド）として見せる例が挙げられています。

Python SDK では、関数にデコレーターを付けると、プロンプトになります。関数の引数が、プロンプトの引数になります。次は、その形を示すための短い例です。

```python
from mcp.server.fastmcp.prompts import base

@mcp.prompt(name="explain", description="Explain one item in plain words.")
def explain_item(item_id: str = Field(description="ID of the item to explain")):
    return [base.UserMessage(f"Explain the item {item_id} in plain words.")]
```

練習用プロジェクトでは、2 つのプロンプトを作りました。違いは、指示文に文書の中身を入れるかどうかです。

- 文書を Markdown に書き直すプロンプト：指示文には文書の ID だけを入れ、ツールで読んで、ツールで書き換えるよう指示した
- 文書を要約するプロンプト：サーバーが文書の中身を指示文に入れて返した

クライアントには、プロンプトの一覧を受け取る働き（`prompts/list`）と、引数を埋めた指示文を受け取る働き（`prompts/get`）を書きました。

| 確かめたこと | 結果 |
|---|---|
| 一覧の要求 | 2 つのプロンプトが、名前、説明、引数とともに出た。関数の引数は、`required`（必須）の引数になり、`Field` の説明が付いた |
| 指示文を受け取る | 引数を埋めた指示文が、`user` の役割のメッセージとして返った |
| ない文書、引数の不足、ないプロンプト名 | どれも JSON-RPC のエラーとして返った。エラーコードは、どれも 0 だった |

MCP の仕様は、ないプロンプト名と、必須の引数の不足に、エラーコード `-32602`（Invalid params）を返すべき（SHOULD）としています。SDK 1.30.0 で、このコードにはなりませんでした。

チャットで「/」に続けてプロンプトの名前と文書の ID を書くと、チャットのプログラムが指示文を受け取り、会話に加えて Claude に送ります。

| 操作 | Claude の動き |
|---|---|
| 書き直すプロンプトを使う | ツールを 2 回呼んだ（文書を読む、書き換える）。最後に、見出しを付けた Markdown の文章を返した |
| そのあと、`@` で同じ文書の中身を尋ねる | ツールを呼ばずに、書き換えたあとの中身をもとに答えた |
| 要約するプロンプトを使う | 文書の中身が指示文に入っていたのに、文書を読むツールを呼んでから要約した |

要約のプロンプトでは、文書の中身が指示文に入っていても、Claude は文書を読むツールを呼んでから要約しました。答えは正しく出ました。必要な情報が手元にあっても、ツールを使うかどうかは Claude が決めます（2.1）。

### 6. 構造化したエラーを返し、Claude の扱いを見る

1. では、関数の中で例外を投げると、エラーの中身がただの文章になりました。ここでは、エラーの中身を JSON にして、次の 3 つを入れました（2.2）。

- `errorCategory`：エラーの種類。ここでは、入力の誤り（`validation`）と、業務のルールに反する（`business`）を使った
- `isRetryable`：やり直してよいか
- `message`：人が読める説明

Python SDK では、ツールの関数から `CallToolResult`（ツールの結果を表す型）を返すと、その内容がそのまま結果になります。次は、その形を示すための短い例です。

```python
import json
from mcp.types import CallToolResult, TextContent

def error_result(category: str, message: str, retryable: bool) -> CallToolResult:
    body = {"errorCategory": category, "isRetryable": retryable, "message": message}
    return CallToolResult(isError=True, content=[TextContent(type="text", text=json.dumps(body))])
```

練習用プロジェクトでは、次の 2 つを加えました。

- キーワードで文書を探すツール：当てはまる文書が 0 件でも、エラーにせず、件数 0 の結果を返す。キーワードが空なら、入力の誤りとして返す
- 文書を書き換えるツールに、業務のルールを追加：法的な記録の文書は、書き換え禁止にした

| 確かめたこと | 結果 |
|---|---|
| 当てはまる文書がある検索 | `isError` は `false`。件数 1 と、文書の ID が返った |
| 当てはまる文書がない検索 | `isError` は `false`。件数 0 の結果が返った |
| 空のキーワードでの検索 | `isError` は `true`。種類は `validation`、やり直し不可 |
| 書き換え禁止の文書を書き換える | `isError` は `true`。種類は `business`、やり直し不可。文書は書き換わらなかった |

チャットで、次の 2 つを試しました。

| 質問 | Claude の動き |
|---|---|
| どの文書が、ある話題（どの文書にも出てこない言葉）に触れているか | 検索のツールを 1 回呼び、「当てはまる文書はない」と答えた。検索をやり直さなかった |
| 書き換え禁止の文書の、ある言葉を書き換える | 文書を読んでから、書き換えのツールを 1 回呼んだ。エラーを受け取ると、書き換えをやり直さず、「法的な記録で、読み取り専用なので書き換えられない」と答えた |

0 件の結果をエラーにしなかったので、Claude は検索の失敗と取り違えずに答えました。業務のルールのエラーには、やり直し不可と説明を入れたので、Claude はやり直さずに、理由をユーザーに伝えました。

### 7. `tool_choice` の値で、Claude の動きを比べる

同じ質問を、`tool_choice` の 4 つの値で 1 回ずつ Claude（Claude Haiku 4.5）に送り、最初の応答を比べました（2.3）。渡したツールは、ここまでに作った 3 つ（文書を読む、文書を探す、文書を書き換える）です。ツールは実行せず、Claude が何をしようとしたかだけを見ました。

```python
response = client.messages.create(
    model="claude-haiku-4-5",
    max_tokens=1024,
    tools=tools,
    tool_choice={"type": "any"},  # auto / any / tool / none を入れ替える
    messages=[{"role": "user", "content": question}],
)
```

質問 1 は、ツールが要らない質問（「どんなアシスタントか、1 文で答えて」）です。

| 値 | Claude の動き |
|---|---|
| `auto` | 文章だけで答えた |
| `any` | 文書を探すツールを、キーワード「assistant」で呼んだ。文章はなかった |
| `tool`（文書を読むツールを指定） | 文書を読むツールを、ありもしない文書の ID で呼んだ。文章はなかった |
| `none` | 文章だけで答えた |

質問 2 は、ツールを使えば答えられる質問（「report.pdf には何が書いてあるか」）です。

| 値 | Claude の動き |
|---|---|
| `auto` | 「読みます」と短く書いてから、文書を読むツールを呼んだ |
| `any` | 文書を読むツールを呼んだ。文章はなかった |
| `tool`（文書を読むツールを指定） | 文書を読むツールを呼んだ。文章はなかった |
| `none` | 「読みます」とだけ書いて、ツールを呼ばずに終わった（`stop_reason` は `end_turn`） |

分かったことは、次の 3 つです。

- `any` と `tool` では、質問に関係なく、必ずツールが呼ばれた。ツールが要らない質問でも呼ばれ、引数は意味のない値になった。強制は、いつもツールの結果が必要な処理に限って使う
- `any` と `tool` では、ツールの呼び出しの前に文章がなかった
- `none` では、ツールが必要な質問でもツールは呼ばれなかった。Claude は「読みます」と書いたが、実際には呼んでいない。ツールを使わせない設定にしたときは、Claude の文章がツールを使ったように見えても、結果は得られていない

### 8. `.mcp.json` で、Claude Code にサーバーを組み込む

練習用のサーバーを、プロジェクトの `.mcp.json` に書いて、Claude Code から使いました（2.4）。秘密の値の代わりに、ダミーのトークンを環境変数で渡しました。

```json
{
  "mcpServers": {
    "example": {
      "command": "${EXAMPLE_PYTHON:-.venv/bin/python}",
      "args": ["server.py"],
      "env": {
        "EXAMPLE_API_TOKEN": "${EXAMPLE_API_TOKEN}"
      }
    }
  }
}
```

- `${名前:-既定の値}`：環境変数がないときは、既定の値を使う
- `${名前}`：環境変数の値に置き換える。`.mcp.json` には値そのものを書かない

サーバーには、トークンが届いたかどうかだけを返すツールを加えました。トークンの値そのものは返しません。

| 確かめたこと | 結果 |
|---|---|
| `claude mcp list` で状態を見る（トークンの環境変数は設定しない） | サーバーは「承認待ち」だった。「環境変数がない」という警告が出た |
| Claude Code を起動する | 「プロジェクトで新しい MCP サーバーが見つかった」という確認が出た。このサーバーだけを使う選択肢を選んだ |
| トークンの環境変数を設定せずに、ツールを呼ぶ | 値は届かず、`${...}` という文字のまま届いた |
| ダミーの値を設定して起動し直し、ツールを呼ぶ | 値が届いた |

分かったことは、次の 3 つです。

- プロジェクトの `.mcp.json` のサーバーは、利用者が承認するまで使えない。サーバーはコードを実行できるので、共有された設定でも、各自が承認する
- 環境変数を設定しないと、設定は読み込まれるが、値は `${...}` という文字のまま渡る。`claude mcp list` の警告で気づける
- `.mcp.json` には `${名前}` だけを書き、値は各自の環境で設定する。設定ファイルを共有しても、秘密の値は共有されない

### 9. 組み込みのツールの使い分けを見る

小さな練習用のコード（請求額を計算する関数、それを使う API とレポート、設定ファイル、テスト）を用意し、Claude Code に 4 つの作業を頼みました（2.5）。`claude -p`（1 回だけ動かして終わる使い方）で動かし、出力の形式を `stream-json` にして、使ったツールを順に表示しました。

macOS の Claude Code は、既定では Glob と Grep のツールを持たず、Bash で `find` と `grep` を使います（公式ドキュメントによる）。試験ガイドは Glob と Grep がある前提なので、`--tools` で使えるツールを Read、Grep、Glob、Edit の 4 つにしました。

```bash
claude -p "質問" --tools "Read,Grep,Glob,Edit" --allowedTools "Edit" \
  --output-format stream-json --verbose
```

練習用のコードには、次の 2 つの仕掛けを入れました。

- 関数 `calculate_total` を、パッケージの `__init__.py` で `compute_total` という別の名前で外に出し、API ではその名前で使う
- 設定ファイルの 2 つの欄に、同じ行 `"timeout": 30,` を置く

| 頼んだこと | 使ったツール |
|---|---|
| テストファイルの一覧を出す | Glob を `**/test_*.py` などの名前の形で 3 回使った |
| あるエラーメッセージを出しているファイルを探す | Grep をメッセージの文字列で 1 回使い、ファイルと行を答えた |
| 関数 `calculate_total` が使われている場所をすべて探す | Grep で `calculate_total` を探し、別の名前で外に出していることに気づいて、`compute_total` などでもう一度 Grep を使った。別の名前で使っている API も含めて答えた |
| 設定ファイルの片方の欄だけ、`timeout` を 30 から 60 に変える | Read で読んでから Edit を 1 回使った。置き換える前の文字列には、その欄の `"host"` の行も含めていた。もう片方の欄は変わらなかった |

分かったことは、次の 3 つです。

- 名前の形で探すときは Glob、中身で探すときは Grep が使われた
- 関数が使われている場所を探すとき、まず元の名前で Grep を使い、外に出している別の名前を見つけて、その名前でも探した。別の名前で使っている場所は、元の名前の検索だけでは見つからない
- 同じ行が 2 か所にあるファイルでは、Edit の置き換える前の文字列に周りの行を含め、1 か所だけに当てはまるようにしていた

## 確認問題

すべて自作の問題です。

<QuizQuestion
  :number="1"
  question="在庫を調べる MCP のツールが、外部のサービスの時間切れで失敗することがあります。エージェントがこの失敗に正しく対応できるようにするには、ツールは何を返すのが最もよいですか。"
  :choices="['空の在庫の一覧を返し、失敗したことは伝えない', 'isError を true にし、エラーの種類が一時的なものであることと、やり直してよいことを、説明と合わせて返す', 'isError を true にし、「Operation failed」とだけ返す', 'サーバーの中で成功するまで何度でもやり直し、エージェントには何も返さない']"
  answer="B"
>

エージェントが「やり直すか、ほかの手を取るか」を判断できる情報を返すのが、最もよい対応です。

- **A（誤り）**：失敗を「結果が 0 件」に見せかけると、エージェントは在庫がないと誤解します。失敗と、0 件の成功は区別します。
- **B（正解）**：種類（一時的）と、やり直してよいことが分かるので、エージェントはやり直しを選べます。
- **C（誤り）**：失敗したことしか分からず、次の手を選べません。
- **D（誤り）**：サービスが長く止まっていると、いつまでも返りません。直せないエラーは、エージェントに伝えます。

</QuizQuestion>

<QuizQuestion
  :number="2"
  question="チームの全員が、同じ課題管理の MCP サーバーを Claude Code で使えるようにしたい。サーバーには、各自のアクセストークンが必要です。最もよい設定はどれですか。"
  :choices="['各自の ~/.claude.json に、トークンを書いたサーバーの設定を手で追加してもらう', 'プロジェクトの .mcp.json にトークンをそのまま書き、リポジトリにコミットする', 'プロジェクトの .mcp.json にサーバーを設定し、トークンは ${ISSUE_TOKEN} のように環境変数の展開で渡す', 'CLAUDE.md に、サーバーの設定方法とトークンの入れ方を書いておく']"
  answer="C"
>

設定はチームで共有し、秘密の値は共有しない、という組み合わせが最もよい対応です。

- **A（誤り）**：動きますが、各自の手作業になり、設定がそろいません。`~/.claude.json` は、個人用や試し中のサーバーの置き場所です。
- **B（誤り）**：トークンがリポジトリに残り、だれでも読めてしまいます。
- **C（正解）**：`.mcp.json` で設定を共有でき、トークンは各自の環境変数から実行するときに読み込まれます。
- **D（誤り）**：説明を書いても、サーバーはつながりません。

</QuizQuestion>

<QuizQuestion
  :number="3"
  question="社内の文書を扱うエージェントが、どの文書があるかを知るために、毎回、検索のツールを何度も呼んでいます。この手探りの呼び出しを減らすのに、最も合う MCP の使い方はどれですか。"
  :choices="['文書の一覧（題名と階層）を、MCP のリソースとして公開する', '検索のツールの説明を短くして、呼ばれにくくする', 'すべての文書の中身を、システムプロンプトに入れる', 'tool_choice を none にして、ツールを使わせない']"
  answer="A"
>

使えるデータの一覧を先に渡せば、手探りで探す必要がなくなります。

- **A（正解）**：リソースは、アプリが会話に入れるデータです。一覧を公開すれば、エージェントは、どの文書があるかを最初から把握できます。
- **B（誤り）**：説明を短くすると、ツールの選び方が不安定になります。呼び出しの回数の問題は解決しません。
- **C（誤り）**：文書が多いと、コンテキストを大きく使います。必要なのは中身ではなく一覧です。
- **D（誤り）**：文書を読めなくなり、仕事ができません。

</QuizQuestion>

<QuizQuestion
  :number="4"
  question="大きなリポジトリで、エラーメッセージ「quota exceeded」を出しているコードの場所を見つけたい。最初に使う組み込みのツールはどれですか。"
  :choices="['Glob で **/*.py を探す', 'Grep で「quota exceeded」を探す', 'Read で、すべてのファイルを順に読む', 'Edit で「quota exceeded」を置き換えてみる']"
  answer="B"
>

ファイルの中身から文字列を探すのは、Grep の役目です。

- **A（誤り）**：Glob は、ファイルの名前や場所の形で探します。中身は見ません。
- **B（正解）**：Grep で、エラーメッセージを含むファイルと行が分かります。そこから Read で読み進めます。
- **C（誤り）**：最初にすべてを読むと、時間とコンテキストを大きく使います。
- **D（誤り）**：Edit は、場所を見つけるためのツールではありません。

</QuizQuestion>

<QuizQuestion
  :number="5"
  question="Message Batches API で送る 1 つのリクエストに、次の 4 つのツールを渡しました。そのリクエストの処理の途中で、Claude が実行の結果を受け取って答えに使えるのはどれですか。"
  :choices="['社内の顧客データベースを引く、自作のツール', '自社のサーバーにあるファイルを読む、自作のツール', 'Anthropic のウェブ検索のツール', '自社の在庫の API を呼ぶ、自作のツール']"
  answer="C"
>

どこで実行されるかで分けます。バッチの中で、途中で結果が返るのは、Anthropic の側で実行されるサーバーツールだけです。

- **A（誤り）**：自作のツールは、自分のアプリケーションが実行します。バッチの結果に `tool_use` ブロックが返るだけなので、`custom_id` で特定して実行し、結果を付けた次のリクエストを送ります。
- **B（誤り）**：A と同じく、自分のアプリケーションが実行するクライアントツールです。
- **C（正解）**：ウェブ検索はサーバーツールで、Anthropic の側で実行されます。バッチの中でも使えます。
- **D（誤り）**：A と同じく、自分のアプリケーションが実行するクライアントツールです。

</QuizQuestion>

<QuizQuestion
  :number="6"
  question="旅行の計画を作るしくみで、調整役が「宿を探す担当」と「交通を調べる担当」に仕事を頼みます。宿を探す担当の検索は正常に終わりましたが、条件に合う宿は 1 件もありませんでした。この担当の返し方として、最もよいものはどれですか。"
  :choices="['一時的な失敗として、同じ条件で検索を何度もやり直してから返す', '検索に失敗した、とだけ返す', '検索は成功し、条件に合う宿は 0 件だったことを、使った条件と一緒に返す', '計画づくり全体を止める']"
  answer="C"
>

検索は成功しています。「調べられなかった」のではなく、「調べたら、なかった」場面です。

- **A（誤り）**：失敗していないので、同じ条件でやり直しても結果は変わりません。
- **B（誤り）**：調整役が「調べられなかった」と誤解し、無駄なやり直しを頼んでしまいます。
- **C（正解）**：調整役は、条件をゆるめて頼み直す、利用者に相談する、といった次の手を選べます。
- **D（誤り）**：交通を調べる担当の結果まで無駄になります。

</QuizQuestion>

<QuizQuestion
  :number="7"
  question="荷物の集荷を申し込む MCP のツールがあります。郵便番号の桁が足りず、配送会社のサービスに断られました。Claude が自分で直して続けられるように、ツールが返すものとして適切なものを 2 つ選んでください。"
  :choices="['isError を true にし、申し込みは受け付けられていないことと、住所から調べた郵便番号の候補を返す', 'isError を true にし、「混み合っています。時間を置いてください」と返す', 'isError を true にし、入力のエラーであること、同じ値では直らないこと、正しい形の例を返す', '通常の結果として、配送会社の受付番号を空のまま返す']"
  answer="A,C"
>

「この返事だけを読んで、次に何をすればよいか分かるか」で確かめます。

- **A（正解）**：申し込めていないことが分かり、候補から選んで呼び直せます。
- **B（誤り）**：失敗は伝わりますが、原因が違います。待っても、桁の足りない郵便番号は直りません。
- **C（正解）**：くり返しても無駄だと分かり、例を見て値を直せます。
- **D（誤り）**：成功に見えるので、失敗に気づけません。

</QuizQuestion>

<QuizQuestion
  :number="8"
  question="チームで、社内の用語集を検索する MCP サーバーを使い始めました。1 人が、自分のパソコンで claude mcp add を、オプションを付けずに実行して追加しました。ほかの人がリポジトリをクローンしても、このサーバーは出てきません。サーバーには API キーが要りますが、キーはリポジトリに入れたくありません。適切なものを 2 つ選んでください。"
  :choices="['--scope user で追加し直し、自分のすべてのプロジェクトで使えるようにする', '--scope project で追加し直し、API キーを ${GLOSSARY_API_KEY} のように書いた .mcp.json をコミットする', '追加した人の ~/.claude.json をリポジトリに入れ、ほかの人に使ってもらう', 'API キーは各自が環境変数に設定し、必要な環境変数の名前を README に書く']"
  answer="B,D"
>

オプションなしの `claude mcp add` は、ローカルの範囲に入ります。自分のパソコンにしか設定がないので、ほかの人には届きません。

- **A（誤り）**：自分のすべてのプロジェクトに広がるだけで、ほかの人には届きません。
- **B（正解）**：`.mcp.json` がリポジトリに入り、クローンした全員に届きます。キーは名前だけです。
- **C（誤り）**：ほかのプロジェクトの設定やアプリの状態まで公開されます。キーが書かれていれば、それも漏れます。
- **D（正解）**：キーの値はリポジトリの外に置き、何を設定すればよいかだけを共有します。

</QuizQuestion>

<QuizQuestion
  :number="9"
  question="会議室の予約を扱う MCP サーバーを、社内のアシスタントに接続しました。サーバーは正常に動き、ツールの一覧にも find_free_rooms が出ています。ところが「明日の午後、6 人で使える部屋は？」と聞くと、アシスタントは組み込みの検索ツールで、社内の案内文書から会議室の一覧を探してばかりいます。find_free_rooms の説明は「空き部屋を探す。」の 1 行です。最も効果的な方法はどれですか。"
  :choices="['find_free_rooms を、find_by_time、find_by_capacity、find_by_floor の 3 つのツールに分ける', 'find_free_rooms の説明に、予約の状況を確かめて、指定の時間に空いている部屋を、定員と設備付きで返すことと、どんな質問で使うかを書く', 'システムプロンプトに「部屋と言われたら find_free_rooms を使う」と書く', 'MCP サーバーを接続しているときは、組み込みの検索ツールを外す']"
  answer="B"
>

サーバーは動いていて、一覧にも出ています。足りないのは、Claude が読む説明です。

- **A（誤り）**：説明が短いままでは、分けたツールも選ばれる理由が伝わりません。
- **B（正解）**：案内文書の一覧では分からない、予約の状況まで分かることが伝わります。
- **C（誤り）**：「部屋」と言わない質問では効かず、ほかの場面にも影響することがあります。
- **D（誤り）**：文書を探すという、検索ツールにしかできない使い道まで失います。

</QuizQuestion>

<QuizQuestion
  :number="10"
  question="社内の経費の問い合わせに答えるアシスタントを作っています。渡したツールは、規程を検索する search_policy と、申請の状況を調べる get_claim_status の 2 つです。「交通費の締め日は？」のように規程を調べる質問もあれば、「ありがとう」のようにツールが要らない一言もあります。ツールを呼ぶかどうかを、質問ごとに Claude に決めさせたいとき、tool_choice はどうしますか。"
  :choices="['any にする', '何も指定しない（auto のまま）', 'none にする', 'tool にして、search_policy を指定する']"
  answer="B"
>

呼ぶかどうかを Claude が決められるのは、`auto` だけです。

- **A（誤り）**：「ありがとう」にも、どちらかのツールが呼ばれます。
- **B（正解）**：ツールを渡したときの既定は `auto` で、呼ぶかどうかを Claude が決めます。
- **C（誤り）**：規程を調べる質問にも、ツールが呼ばれません。
- **D（誤り）**：申請の状況を聞かれても、規程の検索が呼ばれます。

</QuizQuestion>

<QuizQuestion
  :number="11"
  question="社内の問い合わせ窓口のアシスタントに、人事、経費、IT、施設の 4 つの MCP サーバーをつなぎ、合わせて約 150 個のツールを tools に渡しています。問い合わせがどの分野かは前もって分からないので、1 つの会話でどのツールも使える必要があります。ところが、ツールの定義だけでコンテキストの大部分を使い、似た名前のツールを取り違えることも増えました。最も適切な変更はどれですか。"
  :choices="['問い合わせの分野ごとに会話を分け、その分野のサーバーだけをつなぐ', 'ツール検索ツールを tools に加え、よく使う数個を除くツールに defer_loading: true を付ける', 'すべてのツールの定義を、プロンプトキャッシュの対象にする', 'ツールの説明を短くして、定義の合計の長さを減らす']"
  answer="B"
>

「1 つの会話でどのツールも使える」という条件があるので、ツールを減らすのではなく、必要になるまで読み込まない方法を選びます。

- **A（誤り）**：1 つの会話でどのツールも使える、という条件を満たせません。
- **B（正解）**：最初は検索ツールとよく使うツールだけが見え、必要なツールは検索で読み込まれます。全部のツールは tools に残ります。
- **C（誤り）**：料金と待ち時間は下がりますが、定義はコンテキストに載ったままです。取り違えも減りません。
- **D（誤り）**：似たツールを見分ける手がかりが減り、取り違えはむしろ増えやすくなります。

</QuizQuestion>

<QuizQuestion
  :number="12"
  question="Agent SDK で、物件を調べるエージェントを作っています。物件検索の担当は、物件のデータベースの MCP サーバーと、地図の MCP サーバーの 2 つを使います。今は、地図のツールが要るたびに、データベースのサーバーとの接続を切って地図のサーバーにつなぎ直していて、待ち時間が長くなっています。最も適切な直し方はどれですか。"
  :choices="['2 つのサーバーを、自作の 1 つのサーバーで置き換え、「物件調査」のツール 1 つだけを見せる', '物件検索の担当の定義に 2 つのサーバーを割り当て、実行中はどちらもつないだままにする', '仕事を「データベースで探す段階」と「地図で確かめる段階」に分け、段階の境目でつなぎ直す', 'コーディネーターが地図のツールの呼び出しを受け取り、地図のサーバーへ送り直す']"
  answer="B"
>

「1 つずつしかつなげない」という前提が、そもそもありません。MCP のホストは、複数のサーバーに同時につながります。

- **A（誤り）**：作り直しになるうえ、ツールが 1 つになり、Claude が使い分けにくくなります。問題文に、既存のサーバーでは足りない理由はありません。
- **B（正解）**：標準のやり方です。役割に必要な 2 つだけを割り当て、つないだままにするので、つなぎ直しが起きません。
- **C（誤り）**：つなぎ直す回数が減るだけで、つなぎ直し自体は残ります。
- **D（誤り）**：ツールの呼び出しをサーバーへ振り分けるのは、ホストの仕事です。コーディネーターに転送させても、つなぎ直しの問題は解けません。

</QuizQuestion>

<QuizQuestion
  :number="13"
  question="社内のヘルプデスクのエージェントが、MCP のツール reset_password でパスワードを再発行しています。このツールはすべての例外を受け止め、isError: true と「エラーが発生しました」だけを返します。記録を見ると、存在しない社員 ID のまま再発行を何度も繰り返す場合と、社員の名簿のサーバーが一時的に混んでいただけなのに、すぐに人へ引き継ぐ場合がありました。Claude が失敗の種類ごとに正しい次の手を選べるようにする変更はどれですか。"
  :choices="['システムプロンプトに「ツールが失敗したら 2 回までやり直し、それでも失敗したら人に引き継ぐ」と書く', 'PostToolUse のフックで、ツールが失敗したら、結果に「推奨：やり直す」と書き足す', 'isError: true は付けたまま、「社員 ID が存在しません。find_user で氏名から探してください」「名簿のサーバーが混んでいます。少し待ってやり直してください」のように、原因ごとに違うメッセージを返す', 'isError を外し、「処理できませんでした」を普通の結果として返す']"
  answer="C"
>

失敗の種類という情報は、ツールの中の例外の受け止め方で消えています。直すのは、ツールの中です。

- **A（誤り）**：種類が分からないまま、どの失敗にも同じ手順を当てます。存在しない社員 ID でも 2 回やり直し、混んでいただけでも 2 回で人に引き継ぎます。
- **B（誤り）**：フックが見る文字は、いつも「エラーが発生しました」です。どの失敗にも「やり直す」が付くので、存在しない社員 ID の繰り返しはむしろ増えます。
- **C（正解）**：失敗したことと、原因と、次に試すことが Claude に届きます。存在しないなら別のツールで探し、混んでいるならやり直す、と選び分けられます。
- **D（誤り）**：失敗したことまで分かりにくくなります。メッセージも 1 種類のままです。

</QuizQuestion>

<QuizQuestion
  :number="14"
  question="Claude Code で、設定ファイルの timeout: 30 を timeout: 60 に変えたいところ、Edit が「old_string がファイルの中に 3 回出てくる」と失敗しました。変えたいのは、[database] の節にある 1 か所だけです。次の手として正しくないものはどれですか。"
  :choices="['[database] の行から timeout: 30 までの数行を old_string にして、1 か所に絞る', 'old_string を「\\[database\\][\\s\\S]*?timeout: 30」のような正規表現にして、[database] の節の中だけを指定する', 'Read でファイル全体を読み、[database] の節の値だけを変えた内容を、Write で書き直す', '3 か所すべてを変えてよいか確かめ、よければ replace_all: true で置き換える']"
  answer="B"
>

Edit は、`old_string` の文字列をそのまま探します。

- **A（正しい）**：周りの行を含めると、ファイルの中で 1 回だけ出てくる文字列になり、Edit が通ります。
- **B（正しくない）**：Edit は正規表現を使えません。記号を含んだ文字列そのものを探すので、見つからずに失敗します。
- **C（正しい）**：試験ガイドが挙げる、Edit で一意な目印が見つからないときの手です。
- **D（正しい）**：全部を変えてよい場合に限って使えます。今回は 1 か所だけなので、確かめてから使います。

</QuizQuestion>

<QuizQuestion
  :number="15"
  question="Claude が、請求書から取り出した内容を会計システムに登録するツール post_invoice を使っています。このツールは、会計システムの時間切れ、取引先コードの未登録、登録の権限がないこと、のどれでも、isError: true と「登録に失敗しました」だけを返します。記録を見ると、権限がないのに何度も登録を試す場合と、会計システムが一瞬混んでいただけなのに人に引き継ぐ場合がありました。変更として最も適切な組み合わせはどれですか。"
  :choices="['ツールの説明文に「登録の失敗には、時間切れ、未登録、権限など、いろいろな原因がある」と書き足す', 'ツールの中で、どの失敗でもすぐに 5 回続けてやり直し、それでも失敗したら「登録に失敗しました」を返す', 'ツールの中で、時間切れだけを、待つ時間を延ばしながら回数の上限までやり直す。それ以外と、やり直し尽くした時間切れは、種類・やり直してよいか・次に試すことを付けたエラーとして返す', '失敗したときは、会計システムの形に合う空の登録データを返し、処理を先に進める']"
  answer="C"
>

やり直して直るのは、一時的な失敗（時間切れ）だけです。それ以外は、種類が分かる形で Claude に返します。

- **A（誤り）**：説明文は、ツールを呼ぶ前に読む固定の文です。実行したときの返事は「登録に失敗しました」のままなので、今回の失敗がどれかは分かりません。
- **B（誤り）**：権限がない失敗も 5 回やり直します。すぐに続けてやり直すので、混んでいる会計システムにさらに負荷をかけます。最後に汎用のメッセージを返すので、種類も消えたままです。
- **C（正解）**：時間切れはツールの中で、待つ時間を延ばしながらやり直します（バックオフ）。直らなかった時間切れと、ほかの失敗は、種類と次に試すことが Claude に届くので、取引先コードを確かめるのか、人に引き継ぐのかを選べます。
- **D（誤り）**：失敗が、正常な登録のふりをして先に進みます。誤りが隠れ、あとで見つけにくくなります。

</QuizQuestion>

<QuizQuestion
  :number="16"
  question="社内のヘルプデスクのエージェントに、社内の手順書を探す search_kb と、過去の問い合わせの記録を探す search_tickets を渡しています。2 つのツールの説明は、どちらも「社内の情報を検索します」の 1 文だけです。手順を聞かれたのに過去の問い合わせを探す、という呼び間違いが続いています。最も適切な変更はどれですか。"
  :choices="['システムプロンプトに、手順を聞かれた場合と過去の問い合わせを聞かれた場合の、ツールの選び方の例を 6 つ加える', '名前を search_procedures と search_past_tickets に変え、それぞれの説明に、何を探し、何を返すか、もう一方ではなくこちらを使う場面を書く', '2 つを 1 つの search ツールにまとめ、source パラメータで探す先を選ばせる', 'より性能の高いモデルに切り替える']"
  answer="B"
>

2 つは違う仕事（手順書と、過去の問い合わせ）をしているのに、説明が同じです。原因は説明なので、名前と説明で違いを伝えます。

- **A（誤り）**：2 つの説明が同じという原因が残ります。説明を直す前に例を足しても、Claude がツールを見分ける材料は増えません（試験ガイド 2.1 知識 1）。
- **B（正解）**：試験ガイド 2.1 スキル 2（名前と説明を変えて、重なりをなくす）と、スキル 1（似たツールとの使い分けまで書く）に当たります。
- **C（誤り）**：試験ガイドにない対処です。違う仕事をまとめても、どちらを探すかの判断は source の値に移るだけで、その値の違いを説明する必要は残ります。
- **D（誤り）**：説明が同じままでは、どのモデルにとっても見分ける材料がありません。

</QuizQuestion>

<QuizQuestion
  :number="17"
  question="Claude Code で、大きなリポジトリの中から、注文のキャンセルの処理がどこで行われているかを調べます。組み込みの Read・Grep・Glob が使えます。機能ごとのディレクトリが約 200 あり、order-cancel や order-history のように、名前が機能を表しています。一方、cancel という語は、共通のユーティリティ、自動生成の型定義、テスト用のデータにも数千か所出てきます。最初に取る進め方として、最も適切なものはどれですか。"
  :choices="['リポジトリ全体を cancel で Grep し、一致したファイルを順に Read して、import をたどる', 'Glob で order-cancel など関係しそうなディレクトリに絞り、その範囲だけで Grep する', '約 200 のディレクトリの README をすべて Read し、キャンセルを扱うディレクトリを探す', 'リポジトリ全体を cancel で Grep し、返ったパスから共通のユーティリティやテストを除いてから Read する']"
  answer="B"
>

名前が機能を表し、中身の語は大量に出ます。パスで絞ってから、中身を探します。

- **A（誤り）**：語の出現が限られていれば良い手順ですが、数千か所に出るので、Grep の結果と読むファイルでコンテキストが埋まります。
- **B（正解）**：中身を読まずにパスで候補を絞り、その範囲だけで探すので、大量の一致を最初から避けられます。
- **C（誤り）**：名前で分かることを、中身を読んで調べることになります。200 の README の読み込み自体が、大量の入力になります。
- **D（誤り）**：除くのは結果を受け取った後なので、除く前の一覧が、まずコンテキストに入ります。

</QuizQuestion>

<QuizQuestion
  :number="18"
  question="問い合わせの自動処理で、1 回の Messages API の呼び出しに、問い合わせの分類、返信の送信、顧客管理システムへの記録をまとめ、record_category、send_reply、log_to_crm の 3 つのツールを渡しています。tool_choice は auto です。ログを見ると、分類の段階で send_reply が呼ばれ、分類を確かめる前に返信が送られることがあります。また、record_category の呼び出しではなく、分類を文章で書いた応答が返ることがあります。分類の済んだ問い合わせへの自動返信は、これからも続けます。最も効果的な変更はどれですか。"
  :choices="['各ツールの説明に、分類の段階では send_reply を使わないことと、分類は必ず record_category で返すことを書く', '分類と返信を別のステップに分け、分類のステップには record_category だけを渡し、tool_choice で record_category を指定する', '1 回の呼び出しのまま、ツールの一覧から send_reply を外す', '1 回の呼び出しのまま、tool_choice を any にする']"
  answer="B"
>

困りごとは 2 つ（場違いなツール、文章の応答）で、制約は「自動返信を続ける」です。

- **A（誤り）**：説明は選ぶときの手がかりなので、send_reply は選べるままです。`auto` なので、文章で答えることも残ります。
- **B（正解）**：分類のステップでは send_reply を選べず、record_category の呼び出しが必ず返ります。返信は自分のステップで続けられます。
- **C（誤り）**：場違いなツールは消えますが、自動返信もなくなり、制約に反します。`auto` のままなので、文章の応答も残ります。
- **D（誤り）**：どれかのツールは必ず呼ばれるので、文章の応答は消えます。ただし、3 つとも選べるので、分類の段階で send_reply が呼ばれることは残ります。

</QuizQuestion>

<QuizQuestion
  :number="19"
  question="図書館の利用者に答えるエージェントが、MCP サーバーの search_catalog で蔵書を探しています。このツールは、検索サービスの時間切れ、利用者の資格では見られない資料への権限の拒否、のどちらが起きても、同じ文「検索できませんでした」を返します。当てはまる資料がなかったときも、同じ文を返します。そのため、エージェントは、時間切れのときに「その本は所蔵していません」と答えたり、権限の拒否のときに検索を何度もやり直したりします。最も効果的な変更はどれですか。"
  :choices="['システムプロンプトに、検索できなかったら 2 回やり直し、それでもだめなら司書に引き継ぐ、と書く', 'ツールの中で、時間切れだけを待ってやり直し、直らなければ一時的な失敗として返す。権限の拒否は、種類とやり直せないことを付けて返す。当てはまる資料がないときは、失敗ではなく 0 件の結果として返す', 'ツールの中で、すべての失敗を、待つ時間を延ばしながら 3 回までやり直す', 'エラーの文を読み分けるための few-shot の例を、システムプロンプトに 3 つ加える']"
  answer="B"
>

3 つの場合が 1 つの文にまとめられ、種類がツールの中で消えています。

- **A（誤り）**：どの場合にも同じ手順を当てます。権限の拒否もやり直し、0 件の結果も司書に引き継ぎます。
- **B（正解）**：種類ごとに分けて返すので、エージェントは、やり直さずに待つ、司書に回す、「所蔵していない」と答える、を正しく選べます。0 件は有効な結果で、失敗ではありません。
- **C（誤り）**：時間切れには効きますが、権限の拒否と 0 件の結果まで待たせます。最後に返るのも同じ文なので、区別できないことは残ります。
- **D（誤り）**：例があっても、読み取る文が 1 種類なので、見分ける手がかりがありません。

</QuizQuestion>

<QuizQuestion
  :number="20"
  question="Messages API で組んだ発注のエージェントが、place_orders ツールで 6 行の発注を求めました。引数はスキーマに完全に合っていましたが、自分のプログラムの検証が、取引を止めている仕入れ先あての行と、部署の予算を超える行があるとして、呼び出し全体を受け付けませんでした。どの行を直すかは、Claude が決められます。プログラムが次にすることとして、最も適切なものはどれですか。"
  :choices="['検証を通った行だけを発注し、受け付けなかった行は捨てて、処理を終える', 'その tool_use_id への tool_result に is_error: true を付け、受け付けなかった行ごとに理由を書いて返す', '受け付けなかった行と理由を書いた文章を、tool_result を付けずに次の user メッセージとして送り、発注のやり直しを頼む', 'その tool_use_id への tool_result に、一部を受け付けませんでした、とだけ書いて返す']"
  answer="B"
>

形は正しく、中身が業務の決まりに合いません。Claude が行を直せば、拒否の理由はなくなります。

- **A（誤り）**：Claude には、受け付けなかったことも理由も届きません。検証が受け付けなかったのは呼び出し全体です。
- **B（正解）**：失敗したことと、どの行をどう直すかが、その呼び出しへの答えとして Claude に届きます。
- **C（誤り）**：`tool_use` の直後に、その id への `tool_result` がないので、リクエストがエラーになります。
- **D（誤り）**：形は正しいものの、どの行がなぜ受け付けられなかったかが分かりません。`is_error` もないので、失敗したことも伝わりにくくなります。

</QuizQuestion>

<QuizQuestion
  :number="21"
  question="家電の修理の受付を手伝うエージェントで、find_tickets は、1 人の客の受付を最終更新日時の新しい順に並べ、1 からの行番号を付けて返します。close_ticket は、客の ID と行番号で受付を閉じます。客の ID を加えてから、ほかの客の受付を閉じる誤りはなくなりました。ところが、同じ客の受付を 2 件続けて閉じると、2 件目で別の受付が閉じられることがあります。閉じた受付は、一覧から消えます。最も適切な変更はどれですか。"
  :choices="['find_tickets の並び順を、受付番号の順に固定する', 'close_ticket の説明に、閉じる前に必ず find_tickets を呼び直すよう書く', 'find_tickets が受付番号を返し、close_ticket は受付番号で受付を閉じる', 'close_ticket が、閉じた受付の内容を返し、Claude に確かめさせる']"
  answer="C"
>

行番号の意味は、どの一覧か、並び順、一覧の中身で変わります。客の ID で止まったのは「どの一覧か」だけです。1 件目を閉じると、その受付が一覧から消え、後ろの行が繰り上がります。

- **A（誤り）**：並び順は止まりますが、閉じた受付が消えて行が繰り上がることは残ります。
- **B（誤り）**：Claude の判断に任せる直し方です。呼び直してから閉じるまでの間に一覧が変われば、ずれます。
- **C（正解）**：受付番号は、一覧の中の位置に左右されないので、何件続けて閉じても同じ受付を指します。
- **D（誤り）**：閉じたあとで気づくだけで、取り違えは防げません。

</QuizQuestion>

<QuizQuestion
  :number="22"
  question="物流の会社で、配送料を計算する関数 shippingFee の引数を変えることになりました。shippingFee は共通ライブラリで定義され、国内配送のモジュールでは domesticFee、海外配送のモジュールでは intlFee という名前で公開されています。Read、Grep、Glob を使えるエージェントに、変更の前に呼び出し元を漏れなく探させたい。最も適切な進め方はどれですか。"
  :choices="['shippingFee で全体を Grep し、見つかった箇所を呼び出し元として報告させる', '共通ライブラリを取り込んでいるファイルを Grep で探し、すべて読んで shippingFee を使っているか確かめさせる', 'shippingFee で Grep してラッパーを見つけ、ラッパーを読んで公開名を確かめ、shippingFee、domesticFee、intlFee のそれぞれで全体を Grep させる', '国内配送と海外配送のディレクトリを Glob で一覧にし、その中のファイルをすべて読ませる']"
  answer="C"
>

探す単位は、関数の名前です。同じ関数に 3 つの名前があるので、3 つとも探します。

- **A（誤り）**：domesticFee や intlFee の名前で呼んでいる箇所は、shippingFee という文字を含まないので見つかりません。
- **B（誤り）**：ほかの関数のために取り込んだファイルまで読むことになります。ラッパーから取り込んで domesticFee の名前で呼んでいる箇所は、探す対象に入らず、読んでも同じ関数だと分からないおそれがあります。
- **C（正解）**：ラッパーで公開されている名前を洗い出してから、名前ごとに全体を探すので、どの名前で呼ばれていても見つかります。
- **D（誤り）**：2 つのディレクトリの外にある呼び出しが漏れます。中のファイルをすべて読むので、読む量も多くなります。

</QuizQuestion>

<QuizQuestion
  :number="23"
  question="社内の経費精算を手伝うエージェントを、Agent SDK で作りました。会計システム、社内規程の文書検索、チャット通知の 3 つの MCP サーバーを設定してあります。社員が「先月の交通費を規程どおりに申請して、上司に知らせて」と頼みました。このとき起きることの説明として、正しいものはどれですか。"
  :choices="['依頼が届くたびに、Claude が 3 つのサーバーに問い合わせて、どのツールがあるかを調べる', 'セッションの開始時に、ホストが 3 つのサーバーからツールの一覧を受け取ってまとめておく。Claude が書いた tool_use は、ホストがツールの名前を見て、持ち主のサーバーへ送る', 'Claude が、依頼に最も関係の深いサーバーを 1 つ選び、そのサーバーのツールだけを使う', 'ツール検索が有効なので、Claude がツールを探すたびに、ホストが 3 つのサーバーへ一覧を問い合わせ直す']"
  answer="B"
>

一覧を取るのは開始時の 1 回で、取るのも送るのもホストです。Claude はツールの名前を書くだけです。

- **A（誤り）**：Claude は MCP サーバーへの接続を持ちません。一覧も、依頼のたびではなく、開始時に取ってあります。
- **B（正解）**：開始時に一覧をまとめ、呼び出しは名前で持ち主のサーバーへ送ります。3 つのサーバーのツールを、1 つの依頼の中で混ぜて使えます。
- **C（誤り）**：この依頼は、規程の確認、申請、通知の 3 つのサーバーにまたがります。1 つのサーバーでは処理できません。
- **D（誤り）**：ツール検索が探すのは、ホストの手元にある一覧です。変わるのは、定義を Claude に見せる時期だけです。

</QuizQuestion>

## まとめ

- 大きなリポジトリで識別子が大量に出るときは、パスで絞る（Glob）→ 中身で探す（Grep）→ 必要なものだけ読む（Read）の順に狭める。最初の道具は、手がかりが名前と中身のどちらにはっきり出ているかで選ぶ。
- MCP の基本要素は、ツール（モデルが決める）、リソース（アプリが決める）、プロンプト（利用者が決める）の 3 つ。
- ツールの説明は、`tools/list` でクライアントに届き、Claude への依頼に付けて送られる。Claude が見られるのは、名前、説明、入力のスキーマだけ。
- Claude がツールを選ぶ主な手がかりは説明。何をするか、いつ使うか、ほかのツールとの違いまで書く。役割の重なるツールは、名前と説明を直すか、目的ごとに分ける。似たツールの取り違えは、原因（説明の不足、説明の重なり、依頼のあいまいさ、数の多さ）で対処を選ぶ。公式ドキュメントの「関連する操作を少数のツールにまとめる」は試験ガイドになく、判断がパラメータに移るだけではないか、という疑問が残る。
- 一覧を返すツールと、その中の 1 件を処理するツールを組み合わせるときは、一覧の中の位置ではなく、意味があって変わらない識別子（申請番号など）で受け渡す。位置の意味は、どの一覧か、並び順、一覧の中身で変わる。並び順だけ、どの一覧かだけを止める直し方では、ほかの原因が残る。
- ツールの実行の失敗は `isError: true` で返し、種類とやり直してよいかを入れる。入力のエラーなら、今の状態と、直すための手がかりも入れる。失敗と 0 件の成功を区別する。すべての例外を同じメッセージにまとめると、種類がツールの中で消えるので、ツールの中で種類ごとに分けて返す。時間切れのような一時的な失敗は、ツールの中でバックオフ付き（待つ時間を延ばしながら、回数の上限まで）でやり直し、直らなければそのことを返す。失敗したときのふるまいがばらばらなのは、エラーの文が 1 種類で種類を読み取れないから。直すのはツールの中で、few-shot の例や分析用のツール、すべての失敗へのやり直しでは直らない。引数がスキーマに合うのに自分の検証で拒否したときは、その `tool_use_id` への `tool_result` に `is_error: true` と項目ごとの理由を書く。Claude が入力を変えれば拒否の理由がなくなるなら直させ、やり直しには上限を決める。サブエージェントは、一時的な失敗を自分の中でやり直し、直らなければ、試したことと途中の結果を付けて調整役に返す。
- 1 回の呼び出しに役割の違う処理とツールを詰めると、場違いなツールの呼び出しと、文章の応答が起きる。ステップを分けて必要なツールだけを渡し（選べる範囲）、決まった形で返すステップでは `tool_choice` でツールを指定する（呼ぶかどうか）。説明は手がかりで、どちらも保証しない。「残す」という制約は結果を決めていて、構成は縛らない。
- エージェントには、役割に必要なツールだけを渡す。必ずツールを呼ばせるなら `tool_choice` の `any`、特定のツールなら `tool`。呼ぶかどうかを入力ごとに Claude に決めさせるなら `auto`（既定）。呼ばせないなら `none` にするか、ツールを渡さない。
- ツールが多すぎるのに、1 つの会話でどのツールも使える必要があるときは、ツール検索ツールを加え、よく使う 3〜5 個を除くツールに `defer_loading: true` を付ける。定義は全部送り、コンテキストには必要なものだけが入る。
- チームで共有するサーバーは `.mcp.json`、自分だけのサーバーは `~/.claude.json`。秘密の値は環境変数の展開で渡す。オプションなしの `claude mcp add` はローカルの範囲で、チームには届かない。利用者の範囲にしても届かない。使えるデータの一覧はリソースで公開する。
- MCP のホストは、サーバーごとにクライアントを作り、複数のサーバーに同時につながる。ツールの一覧をまとめ、呼び出しを持ち主のサーバーへ振り分けるのはホストで、コーディネーターではない。サブエージェントには、役割に必要なサーバーだけを `mcpServers` で割り当て（受け継いだものは `disallowedTools` で外す）、つないだままにする。「1 つずつつなぎ直す」前提の設計案は、標準のやり方に戻す。
- ツールの一覧は、セッションの開始時に、ホストが各サーバーから受け取ってまとめる。依頼のたびに問い合わせることはない。Claude はツールの名前を書くだけで、送り先はホストが名前から機械的に決める。ツール検索が有効でも、探すのはホストの手元の一覧。
- 中身で探すなら Grep、名前で探すなら Glob。Edit は文字列をそのまま照らし合わせ、正規表現は使えない。一意な目印が見つからなければ、周りを含めて長くするか、Read と Write に切り替える。
- 1 つの関数の呼び出し元を全部探すときは、探す単位は関数の名前。別の名前で公開されていれば、元の名前の Grep でラッパーを見つけ、Read で公開名を確かめ、名前ごとに全体を Grep する。import しているファイルを探して読む方法は、モジュールを取り込んだファイルが全部出てくるので、読む量が増える。モジュールごと取り込む書き方では、import の文から、その関数を使っているかは分からない。

## 試験ガイドとの対応

試験ガイドが、課題ごとに挙げている「知っておくこと」と「できること」の項目を、このサイトで要約し、確かめた公式ドキュメントと、このページで扱った節を並べました。

| 課題 | 試験ガイドの項目（要約） | 確かめた公式ドキュメント | このページの節 |
|---|---|---|---|
| 2.1 | ツールを選ぶ主な手がかりは説明。短い説明では選び方がぶれる | Define tools、MCP の仕様（Tools の一覧） | 2.1（「ツールの説明とは、どこに書かれ、どう Claude に届くか」「例：組み込みのツールに、MCP のツールが負けるとき」）、確認問題 9 |
| 2.1 | 重なる説明は呼び間違いを生む。名前と説明を変えて重なりをなくす（4.2：あいまいなツール選択を示す few-shot の例） | Define tools（関連する操作を `action` パラメータを持つ少数のツールにまとめる。試験ガイドにはない） | 2.1「似たツールを取り違えるとき：試験ガイドの対処と、残る疑問」、確認問題 16 |
| 2.1 | 説明に、入力の形、例、境界を書く | Define tools | 2.1 |
| 2.1 | 似た説明のツールは、名前と説明を直して違いをはっきりさせる | Define tools | 2.1 |
| 2.1 | 汎用のツールを、目的ごとのツールに分ける | Define tools | 2.1 |
| 2.1（関連） | （試験ガイドに直接の項目はない。スキル 3 の入力と出力の約束に近い）前のツールの出力を次のツールの入力に使うときは、変わらない識別子で受け渡す | Define tools（意味があって変わらない識別子を返し、中身の分からない内部の参照は返さない。次の判断に要る項目だけを返す） | 2.1「前のツールの出力を、次のツールの入力に使うとき」、図 1、確認問題 21 |
| 2.1 | 言葉に反応するシステムプロンプトの指示を見直す | （公式ドキュメントでは見つけていない） | 2.1 |
| 2.2 | ツールの失敗は `isError` で伝える | MCP の仕様（Tools） | 2.2、実際にやってみる 1 |
| 2.2 | 一時的、入力、業務のルール、権限のエラーを区別し、やり直してよいかを返す | （区別の項目は公式ドキュメントでは見つけていない）、Claude API errors（バックオフ付きのやり直し） | 2.2、「一時的な失敗は、ツールの中でバックオフ付きでやり直す」、確認問題 15 |
| 2.2 | 汎用の「失敗しました」では、正しく回復できない | Handle tool calls、Writing effective tools for agents、MCP の仕様（Tools）、Agent SDK の Hooks（`PostToolUse` の `additionalContext`、`updatedToolOutput`） | 2.2（「入力のエラーは、直し方まで書いて返す」「すべての例外を 1 つのメッセージにまとめると、種類が消える」「失敗したときのふるまいがばらばらなら、エラーの返し方を疑う」）、確認問題 13、19 |
| 2.2・4.4 | （知識 4・スキル 1 の組み合わせ）スキーマに合うのに意味や業務の決まりで拒否したときは、具体的な誤りを添えて直させる | Handle tool calls（`is_error` は失敗または無効な呼び出し、`tool_result` は `tool_use` の直後、汎用のエラーでなく次に試すことを書く、やり直しの回数を制限する）、Give Claude custom tools（Agent SDK の `is_error`） | 2.2「スキーマに合うのに、検証で拒否されたとき」、図 2、確認問題 20 |
| 2.2 | 失敗と、0 件の成功を区別する | （公式ドキュメントでは見つけていない） | 2.2、「「存在しない」は、エラーか 0 件か」、確認問題 19 |
| 2.2 | サブエージェントの中で直せるものは直し、直せないものを途中の結果と一緒に伝える | （公式ドキュメントでは見つけていない） | 2.2 |
| 5.3 | 失敗の種類、試したこと、途中の結果、ほかの手段を返し、調整役が次の手を選べるようにする | （公式ドキュメントでは見つけていない） | 2.2（「サブエージェントの失敗を、調整役にどう伝えるか」） |
| 5.3 | 失敗を 0 件の成功に見せることと、1 つの失敗で全体を止めることを避ける | （公式ドキュメントでは見つけていない） | 2.2（同じ節） |
| 2.3 | ツールが多すぎると、選び方が不安定になる。役割に必要なものだけを渡す | （公式ドキュメントでは見つけていない） | 2.3 |
| 2.3（関連） | （試験ガイドにはない。ツールが多すぎて絞れないときの方法） | Tool search tool（定義だけで約 5 万 5 千トークン、30〜50 個を超えると選ぶ精度が落ちる、`defer_loading`、よく使う 3〜5 個は付けない） | 2.3「ツールが多すぎて、絞れないとき」、確認問題 11 |
| 2.3 | 汎用のツールを、制限付きのツールに置き換える | （公式ドキュメントでは見つけていない） | 2.3 |
| 2.3 | `tool_choice` の `auto`（ツールを呼ばずに文章を返すことがある）、`any`、`tool` | Define tools（4 つの値と既定。`auto` は呼ぶかどうかを Claude が決める） | 2.3、確認問題 10 |
| 2.3 | （知識 3・スキル 1・スキル 4・5 の組み合わせ）役割の違う処理をステップに分けて必要なツールだけを渡し、決まった形で返すステップでは `tool_choice` でツールを指定する | Define tools（説明は最も大事な要素。`tool_choice` の 4 つの値。`any` と `tool` が使えないモデルと、その代わり。`auto` で頼んでも呼ばずに答えることがある）、Strict tool use（入力の形）、Structured outputs（応答の形） | 2.3 の「困りごとが 2 つあるとき」、確認問題 18 |
| 2.4 | `.mcp.json`（プロジェクト）と `~/.claude.json`（利用者）の使い分け | Claude Code の MCP、MCP quickstart（範囲ごとの保存先。ローカルが既定） | 2.4（「ほかの人には見えない」ときの見分け方）、確認問題 8 |
| 2.4 | `.mcp.json` での環境変数の展開 | Claude Code の MCP | 2.4 |
| 2.4 | 使えるデータの一覧を、リソースとして公開する | MCP の仕様（Resources） | MCP の 3 つの基本要素、2.4 |
| 2.4 | 設定したすべての MCP サーバーのツールが、接続したときに見つかり、同時に使える | MCP の Architecture（サーバーごとにクライアント、unified tool registry、呼び出しを適切なサーバーへ振り分ける、stdio と Streamable HTTP）、Create custom subagents と Subagents in the SDK（`mcpServers`、`disallowedTools`）、Agent SDK の Connect to external tools with MCP（開始時に接続、`pending`、ツールの名前）、Agent SDK の Tool search（既定で有効、最大 5 個） | 2.4「複数の MCP サーバーを、同時につなぐ」「いつ、誰が、ツールの一覧を取るか」、図 9、確認問題 12、23 |
| 2.4 | 既にある MCP サーバーを先に使い、自作はチーム固有のものに限る | （公式ドキュメントでは見つけていない） | 2.4、2.4「複数の MCP サーバーを、同時につなぐ」の見分け方 |
| 2.5 | Grep は中身、Glob は名前の形で探す | Tools reference | 2.5 |
| 2.5 | Edit は一意な文字列で置き換える。見つからなければ Read と Write | Tools reference（Edit は文字列をそのまま照らし合わせ、正規表現は使えない） | 2.5、確認問題 14 |
| 2.5 | Grep で入口を見つけ、Read でたどって、少しずつ理解する | （公式ドキュメントでは見つけていない） | 2.5 |
| 2.5 | （試験ガイドのスキル 1・2・4 の組み合わせ）名前が処理を表し、識別子が大量に出るなら、Glob でパスを絞ってから Grep する | Tools reference（Grep の既定の出力はパスだけ、`path`・`glob`・`type` で絞れる、Glob と `.gitignore`） | 2.5 の「大きなリポジトリでは、パスで絞ってから中身を探す」、確認問題 17 |
| 2.5 | 別のモジュールを経由して使われる関数は、公開されている名前をすべて特定し、それぞれをコードベース全体で検索する | Tools reference（Grep は ripgrep の正規表現、出力の形。LSP ツール）。別の名前をたどる手順そのものは、公式ドキュメントでは見つけていない | 2.5 の「別の名前で公開された関数の呼び出し元を、漏れなく探す」、実際にやってみる 9、確認問題 22 |

「公式ドキュメントでは見つけていない」の項目は、試験ガイドに書かれている内容を、そのまま説明しています。

## 教材で確かめる

Claude Academy の「[Model Context Protocol入門](https://academy.claude.com/ja/courses/introduction-to-model-context-protocol)」は、Anthropic Partner Academy が、この試験の準備に役立つ無料のコースとして挙げている 1 つです。10 のレッスンで、MCP の仕組み、ツール、MCP Inspector、クライアント、リソース、プロンプトを、練習用プロジェクトを完成させながら学びます。最後に、最終評価のクイズがあります。

このコースは、MCP の 3 つの基本要素と、2.4 の土台になります。2.2（エラーの種類）、2.3（ツールの振り分けと `tool_choice`）、2.5（組み込みのツール）は、このページの各節で補ってください。

## 確認の記録

- Claude Certified Architect – Foundations 試験ガイド（日本語版、Version 1.1、2026 年 11 月。Anthropic Partner Academy で公開）
- [Model Context Protocol の仕様（2025-11-25 版）：Server Features の概要](https://modelcontextprotocol.io/specification/2025-11-25/server/index)、[Tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)、[Resources](https://modelcontextprotocol.io/specification/2025-11-25/server/resources)、[Prompts](https://modelcontextprotocol.io/specification/2025-11-25/server/prompts)
- [Define tools（Claude Platform Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools)
- [Strict tool use（Claude Platform Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use)（ツールの入力がスキーマに合うことの保証）
- [Structured outputs（Claude Platform Docs）](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)（応答を決めた JSON の形にする）
- [Tool search tool（Claude Platform Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool)
- [Handle tool calls（Claude Platform Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls)
- [Give Claude custom tools（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/custom-tools)（Handle errors：処理の関数が返す `is_error`）
- [Claude API errors（Claude Platform Docs）](https://platform.claude.com/docs/en/api/errors)（Retries：SDK のやり直しの回数と、指数バックオフ）
- [Writing effective tools for agents（Anthropic Engineering）](https://www.anthropic.com/engineering/writing-tools-for-agents)
- [Tool use with Claude（Claude Platform Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)
- [Batch processing（Claude Platform Docs）](https://platform.claude.com/docs/en/build-with-claude/batch-processing)
- [Connect Claude Code to tools via MCP（Claude Code Docs）](https://code.claude.com/docs/en/mcp)
- [Tools reference（Claude Code Docs）](https://code.claude.com/docs/en/tools-reference)
- [How we built our multi-agent research system（Anthropic Engineering）](https://www.anthropic.com/engineering/multi-agent-research-system)
- [Architecture overview（Model Context Protocol、2026-07-28 版）](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture)
- [Create custom subagents（Claude Code Docs）](https://code.claude.com/docs/en/sub-agents)（`mcpServers` の名前の参照とインライン）と [Subagents in the SDK（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/subagents)（`AgentDefinition` の `mcpServers`、`disallowedTools`）
- [Connect to external tools with MCP（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/mcp)（Connection timing：開始時に接続、`pending`。ツールの名前）
- [Tool search（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/tool-search)（既定で有効、最大 5 個を読み込む）
- [Intercept and control agent behavior with hooks（Agent SDK Docs）](https://code.claude.com/docs/en/agent-sdk/hooks)（`PostToolUse` で、ツールの結果に書き足す、置き換える）
- [Model Context Protocol入門（Claude Academy）](https://academy.claude.com/ja/courses/introduction-to-model-context-protocol)

| 項目 | 内容 |
|---|---|
| 最終確認日 | 2026 年 12 月 5 日 |
| 追記 | 2026 年 12 月 17 日。2.3 の「図で見る」（図 3〜6）、用語の表（`tool_use`、`tool_result`、クライアントツール、サーバーツール）、2.3 の「紛らわしいもの」（`tool_choice` とツールを実行する人、バッチ処理とツール）、確認問題 5 を、試験ガイドの 4.5 と、上の「Tool use with Claude」「Batch processing」で確かめて足した。2026 年 12 月 20 日。2.2 の「サブエージェントの失敗を、調整役にどう伝えるか」と確認問題 6 を、試験ガイドの 2.2 と 5.3 をもとに足した。担当が別のコンテキストで動くことと、やり直しの仕組みを組み合わせることは、上の「How we built our multi-agent research system」で確かめた。同じ日に、2.2 の「入力のエラーは、直し方まで書いて返す」と確認問題 7 を、試験ガイドの 2.2 と、上の「Handle tool calls」「Writing effective tools for agents」、[MCP の仕様（2026-07-28 版）の Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) をもとに足した。この節の JSON の例は、手では試していない。2026 年 12 月 21 日。2.4 の「「ほかの人には見えない」ときの見分け方」と確認問題 8 と、プレースホルダー、`.mcp.json` の説明を、試験ガイドの 2.4 と、Claude Code の [MCP](https://code.claude.com/docs/en/mcp#mcp-installation-scopes)、[MCP quickstart](https://code.claude.com/docs/en/mcp-quickstart#find-your-configuration-on-disk)、[Debug your configuration](https://code.claude.com/docs/en/debug-your-config#check-common-causes)（`.claude/` の中に置くと読み込まれない）で確かめて足した。同じ日に、2.1 の「ツールの説明とは、どこに書かれ、どう Claude に届くか」「例：組み込みのツールに、MCP のツールが負けるとき」と確認問題 9 を、試験ガイドの 2.1・2.4 と、Define tools、MCP の仕様（Tools）で確かめて足した。説明の書き直しの例は、手では試していない。同じ日に、2.3 の紛らわしいものに、強制が拒否されるモデルでの代わりの方法と、`tool_choice` は仕事をするエージェントを変えないことを、Thinking with tool use（Claude API Docs）と分野 1 の 1.3 の確認をもとに足した。同じ日に、2.3 の見分け方（入力ごとにツールが要るかどうかが変わるなら `auto`）、紛らわしいもの（ツールを呼ばせない 3 つの方法、`auto` の判断の材料）、確認問題 10 を、試験ガイドの 2.3 と Define tools で確かめて足した。同じ日に、2.3 の「ツールが多すぎて、絞れないとき（ツール検索ツール）」、用語の表（ツール検索ツール、`defer_loading`）、紛らわしいもの（プロンプトキャッシュ）、確認問題 11 を、上の Tool search tool で確かめて足した。ツール検索ツールは試験ガイドにはない。手では試していない。2026 年 12 月 22 日。2.4 の「複数の MCP サーバーを、同時につなぐ」（図 7、図 8）、用語の表（MCP ホスト、MCP クライアント、トランスポート、統一されたツールの登録簿、振り分け、必要最小限の権限）、確認問題 12 を、試験ガイドの 2.4 と、上の「Architecture overview」「Create custom subagents」「Subagents in the SDK」で確かめて足した。図の物件調査の例と、サブエージェントの設定の例は、このサイトで作ったもので、手では試していない。同じ日に、2.2 の「すべての例外を 1 つのメッセージにまとめると、種類が消える」、用語の表（すべての例外の受け止め、エージェントループ、フック）、見分け方、確認問題 13 を、試験ガイドの 2.2 と、上の「Handle tool calls」「Intercept and control agent behavior with hooks」で確かめて足した。Python の例は、このサイトで作ったもので、手では試していない。2026 年 12 月 22 日。2.5 の「Edit は、文字列をそのまま照らし合わせる」と試験での見分け方、確認問題 14 を、試験ガイドの 2.5 と Tools reference で確かめて足した。2.2 の「一時的な失敗は、ツールの中でバックオフ付きでやり直す」、用語の表（バックオフ）、確認問題 15 を、試験ガイドの 2.2 と Claude API errors で確かめて足した。find_booking の例は、このサイトで作ったもの。同じ日に、2.1 の「似たツールを取り違えるとき：試験ガイドの対処と、残る疑問」と確認問題 16 を、試験ガイドの 2.1・2.3・4.2 と Define tools で確かめて足した。「残る疑問」は資料で確かめられなかった点で、結論は出していない。宿泊予約とヘルプデスクの例は、このサイトで作ったもの。同じ日に、2.4 の見分け方の「ツールを 1 つにまとめる選択肢は、疑う」を、別々のサービスや役割のツールの話に限る書き方に直した。2026 年 12 月 23 日。2.5 の「大きなリポジトリでは、パスで絞ってから中身を探す」、見分け方の 1 項目、確認問題 17 を、試験ガイドの 2.5 と、上の Tools reference で確かめて足した。2026 年 12 月 23 日。2.3 の「困りごとが 2 つあるとき：ステップを分け、それぞれを仕組みで決める」（何をどこまで保証するか、「残す」という制約の読み方）、見分け方の 1 項目、確認問題 18 を、試験ガイドの 2.3 と、上の Define tools、Strict tool use、Structured outputs で確かめて足した。同じ日に、2.2 の「失敗したときのふるまいがばらばらなら、エラーの返し方を疑う」（「存在しない」は、エラーか 0 件か、実際の現場では）、見分け方の 1 項目、確認問題 19 を、試験ガイドの 2.2 と、上の Handle tool calls、MCP の仕様（Tools）で確かめて足した。番号を指定するツールで「存在しない」をどちらで返すべきかは、資料で確かめられなかった。部品の在庫と図書館の例は、このサイトで作ったもの。同じ日に、2.2 の「スキーマに合うのに、検証で拒否されたとき」（図 2、`tool_result` の例、ほかの返し方が外れる理由、やり直させるかの見分け方、やり直しの上限）、見分け方の 1 項目、確認問題 20 を、試験ガイドの 2.2・4.4 と、上の Handle tool calls、Give Claude custom tools で確かめて足した。これに合わせて、それまでの図 1〜6 を図 2〜7 に番号を振り直した。上限まで直らなかったときの終え方は、一般的な作り方の話。経費と発注の例は、このサイトで作ったもの。同じ日に、2.1 の「前のツールの出力を、次のツールの入力に使うとき：変わらない識別子で受け渡す」（図 1、番号の意味を変える 3 つのこと、直し方の比べ方、公式ドキュメントの勧め、ツールの相手の読み分け、実際の現場では）、見分け方の 1 項目、確認問題 21 を、試験ガイドの 2.1 と、上の Define tools で確かめて足した。これに合わせて、それまでの図 1〜7 を図 2〜8 に番号を振り直した。実際の現場の話は、一般的な作り方の話。休暇の申請と修理の受付の例は、このサイトで作ったもの。2026 年 12 月 24 日。2.5 の「別の名前で公開された関数の呼び出し元を、漏れなく探す」、見分け方の 1 項目、確認問題 22 を、試験ガイドの 2.5 と、上の Tools reference で確かめて足した。名前を 1 回の検索にまとめる書き方は、Grep が ripgrep の正規表現を使うことからの推測で、手では試していない。正解の方法の限界は、一般的な話。税の計算と配送料の例は、このサイトで作ったもの。import の 2 つの書き方は、Python の書き方の一般的な説明。2026 年 12 月 24 日。2.4 の「いつ、誰が、ツールの一覧を取るか」、図 9、見分け方の 1 項目、確認問題 23 を、試験ガイドの 2.4 と、上の Agent SDK の「Connect to external tools with MCP」「Tool search」で確かめて足した。開発チームの例と経費精算の例、図のツールの名前は、このサイトで作ったもの |
| 使った道具 | MCP の Python SDK 1.30.0、MCP Inspector 2.13.0、Claude Haiku 4.5、Claude Code（macOS） |
| 検証の状況 | 「実際にやってみる」は、この Mac で確かめた結果。それ以外の節は、試験ガイドと公式ドキュメントの内容をもとに書いている |
| 補足 | `mcp dev` が uv を使うことは、SDK 1.30.0 のソースコードで確かめた |
