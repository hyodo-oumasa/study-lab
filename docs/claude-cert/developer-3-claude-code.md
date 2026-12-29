---
pageClass: sectioned-doc
sectionNumbers: true
outline: [2, 4]
---

# Developer 分野 3：Claude Code

[Claude Certified Developer – Foundations](./developer) の出題分野 3「Claude Code」の解説です。比重は 8%（採点される 60 問のうち約 5 問）です。

この分野は、[Architect – Foundations の分野 3](./architect-3-claude-code) と多くが重なります。`CLAUDE.md` の階層、スキル、場所ごとのルール、Plan モードの詳しい説明はそちらにあります。このページでは、場所の選び方、操作、拡張手段の選び方、プラグインでの配布をまとめます。

## この出題分野の目標

| 番号 | 出題目標 | 問われること |
|---|---|---|
| 3.1 | Claude Code の操作 | 使う場所、セッション、`CLAUDE.md` と設定の優先順位、権限モード、対話なしの実行、コマンド |
| 3.2 | Claude Code のカスタマイズと拡張 | スキル、プラグイン、ルール、フック、サブエージェントから選び、作り、配ること |

番号は、このサイトで付けたものです。

## 英語と日本語の用語

| 英語 | このサイトでの日本語 | 意味 |
|---|---|---|
| CLI（command-line interface） | ターミナル版 | 文字のコマンドで操作する Claude Code |
| session | セッション | 保存される、ひと続きの会話 |
| permission mode | 権限モード | 確認なしで何をしてよいかを決めるモード |
| headless / non-interactive | ヘッドレス、対話なし | 画面でのやり取りなしに、1 回の指示で動かすこと |
| streaming output | ストリーミング出力 | 結果を、できた順に少しずつ出すこと |
| managed settings | 管理の設定 | 組織が配り、利用者が変えられない設定 |
| skill | スキル | 必要なときに読む手順や知識。`/名前` でも呼べる |
| hook | フック | 決まったタイミングで、必ず動く処理 |
| subagent | サブエージェント | 別の文脈で働き、要約だけを返すエージェント |
| plugin | プラグイン | スキルやフックなどを、まとめて配る単位 |
| marketplace | マーケットプレイス | プラグインの一覧と取得元を書いたカタログ |
| manifest | マニフェスト | プラグインの名前や版を書いたファイル（`plugin.json`） |
| checkpoint / rewind | チェックポイント / 巻き戻し | 編集の前の状態の記録 / そこへ戻すこと |

## 3.1 Claude Code の操作

### 要点

- **中身は同じで、場所ごとに得意なことが違う。** 手元で動くか、クラウドで動くかを、まず見ます。
- **`CLAUDE.md` は足し合わされ、設定は上書きされる。** 優先順位の働き方が違います。
- **対話なしの実行では、確認に答える人がいない。** 許可を、先に渡しておきます。

### どこで使うか

| 場所 | 向いていること |
|---|---|
| ターミナル版（CLI） | スクリプト、自動化、離れたサーバー。機能がいちばんそろう |
| デスクトップ | 変更を目で見て確かめる、いくつものセッションを並べる |
| IDE（VS Code、JetBrains） | エディターから離れずに、差分や選んだ範囲を扱う |
| ウェブ | 途中の指示が少ない長い作業。パソコンを閉じても続く |
| モバイル | 外出先で作業を始める、進み具合を見る |

- 手元で動くもの（ターミナル版、デスクトップ、IDE）は、同じ設定、`CLAUDE.md`、`.mcp.json` を読みます。
- ウェブは、クラウドで**リポジトリを取り出して**動きます。プッシュしていないコミットや、手元だけの設定は、そのままでは届きません（[分野 2 の「どの設定が、どの環境に届くか」](./developer-2-integration#どの設定が、どの環境に届くか)）。
- 手元で動いているセッションを、スマートフォンから操作するのは、**Remote Control** です。動く場所は、手元のままです。

### セッションを扱う

| したいこと | 使うもの |
|---|---|
| 直前の会話の続き | `claude --continue` |
| 前の会話を選んで続ける | `claude --resume`、`/resume` |
| 今の会話を残して、別の案を試す | `/branch`、`--fork-session` |
| 関係のない仕事を始める | `/clear` |
| 同じ仕事を続けながら、文脈を空ける | `/compact`（残したいことを書き添えられる） |
| 編集や会話を、前の時点に戻す | `/rewind` |

**`/rewind` は、Git の代わりにはなりません。** Bash のコマンドだけで変えたファイルなど、戻せないものがあります。

### `CLAUDE.md` と設定の優先順位

| | `CLAUDE.md` | `settings.json` |
|---|---|---|
| 書くもの | 決まり、背景、作業のしかた | 許可、フック、環境変数など |
| 複数あるとき | **すべて足し合わせる**。広い範囲のものから順に読む | 同じ項目は、**上の層が勝つ** |
| 守られ方 | Claude への指示。必ず守られるとは限らない | Claude Code が働かせる |

設定の優先順位は、上から次の順です。

1. 管理の設定（組織）
2. コマンドの引数（`--settings` など）
3. `.claude/settings.local.json`（自分だけ、このプロジェクト）
4. `.claude/settings.json`（チームで共有）
5. `~/.claude/settings.json`（自分のすべてのプロジェクト）

許可のルールのような**一覧の項目は、上書きではなく合わさります。** 上の層で許可しても、下の層の拒否は消えません。

詳しくは、[設定ファイルの置き場の一覧](./architect-3-claude-code#設定ファイルの置き場の一覧) と [Architect 3.1 CLAUDE.md の階層](./architect-3-claude-code#_3-1-claude-md-の階層) にあります。

### 権限モード

| モード | 確認なしで動くもの | 向いている場面 |
|---|---|---|
| `default`（Manual） | 作業フォルダーの中を読むこと | 大事な作業、慣れないコード |
| `acceptEdits` | 読むこと、ファイルの編集、`mkdir` などの基本の操作 | 差分を見ながら進める |
| `plan` | 読むことと、調べるためのコマンド | 変える前に調べて、計画を立てる |
| `auto` | ほぼすべて。別のモデルが、裏で安全かを確かめる | 長い作業 |
| `dontAsk` | 読むことと、先に許可したもの。**ほかは拒否** | CI、スクリプト |
| `bypassPermissions` | ほぼすべて。安全の確かめもない | 隔離したコンテナや仮想マシンだけ |

- **拒否のルール（deny）は、どのモードでも効きます。** `bypassPermissions` でも同じです。
- 始まるときのモードは、版と使う場所で変わります。大事な作業では、表示されているモードを確かめます。

### 対話なしで動かす

```bash
claude -p "変更された関数の一覧を出してください" \
  --permission-mode dontAsk \
  --allowedTools "Read" "Bash(git diff *)" \
  --output-format json
```

| 付けるもの | 働き |
|---|---|
| `-p` | 対話なしで動かし、結果を出して終わる |
| `--output-format` | `text`（既定）、`json`（最後にまとめて。費用やセッションの ID も入る）、`stream-json`（1 行に 1 つの JSON を、起きた順に） |
| `--json-schema` | 答えの形を決める。`json` と一緒に使い、`structured_output` に入る |
| `--allowedTools` | 確認なしで使ってよいツール |
| `--max-turns`、`--max-budget-usd` | 往復の回数、費用の上限 |
| `--bare` | フック、スキル、MCP、`CLAUDE.md` などの自動の読み込みを省く。どの機械でも同じ条件で動かしたいときに使う |

- 文字が出るたびに受け取るには、`stream-json` に `--verbose` と `--include-partial-messages` を付けます。
- `-p` では、フォルダーを信頼するかの確認が出ません。**中身を信頼できないリポジトリ**では、そのフックや MCP サーバーが動いてしまいます。

CI での使い方は、[Architect 3.6 CI/CD への組み込み](./architect-3-claude-code#_3-6-ci-cd-への組み込み) にあります。

### よく使うコマンド

| コマンド | 働き |
|---|---|
| `/init` | リポジトリを調べて、`CLAUDE.md` の下書きを作る |
| `/memory` | 読み込む `CLAUDE.md` と、自動のメモを開く |
| `/context` | 何が文脈を使っているかを見る |
| `/usage` | 費用と、プランの上限を見る（`/cost` も同じ） |
| `/permissions` | 許可、確認、拒否のルールを扱う |
| `/hooks`、`/mcp`、`/plugin` | フックの一覧、MCP サーバーの接続と認証、プラグインの管理 |
| `/status` | どの設定ファイルが効いているかなどを見る |
| `/doctor` | 設定の問題を調べ、直し方を出す |

### 試験での見分け方

1. 「パソコンを閉じても続けたい」→ ウェブ。「手元の環境を使ったまま、外から見たい」→ Remote Control。
2. 「CI で止まる、拒否される」→ 許可が渡っていない。`--allowedTools` か、コミットした設定。
3. 「プログラムで結果を読む」→ `json`。「途中の様子を画面に出す」→ `stream-json`。
4. 「設定を書いたのに効かない」→ 上の層に、同じ項目がないか。`/status` で確かめる。

### 紛らわしいもの

- **`/clear` と `/compact`**：前者は空から始め、後者は要約して続けます。
- **`dontAsk` と `bypassPermissions`**：名前は似ていますが、前者は**拒否**、後者は**実行**します。
- **`CLAUDE.md` と許可のルール**：「`.env` を読まない」を必ず守らせるなら、`CLAUDE.md` ではなく、`permissions.deny` です。

## 3.2 Claude Code のカスタマイズと拡張

### 要点

- **「いつ動くか」で選ぶ。** 毎回読むのか、必要なときか、決まったタイミングで必ずか。
- **まず 1 つのプロジェクトで作り、広く配るときにプラグインにする。**

### 選び方

| 手段 | いつ働くか | 向いているもの | きっかけの例 |
|---|---|---|---|
| `CLAUDE.md` | 毎回、始めに読む | どの作業でも守る決まり。200 行未満が目安 | Claude が、同じ誤りを 2 回した |
| ルール（`.claude/rules/`） | `paths` に合うファイルを扱うとき | 一部のファイルだけの決まり | テストのファイルだけ、書き方が違う |
| スキル | 合う仕事のとき、または `/名前` | 手順、参考の資料 | 同じ手順を、3 回貼り付けた |
| サブエージェント | 任せたとき | 大量に読む調査、別の目での確認 | 調べた結果で、会話がいっぱいになる |
| フック | 決まったタイミングで**必ず** | 整形、検査、禁止 | 毎回、頼まずに起きてほしい |
| MCP サーバー | Claude がツールを呼ぶとき | 外のデータと操作 | 別の画面から、いつも写している |
| プラグイン | 入れたところで、中身がそれぞれ働く | 上のものを、まとめて配る | 2 つ目のリポジトリで、同じ設定が要る |

スラッシュコマンドは、**スキルにまとめられました**。`.claude/commands/` のファイルも動きますが、新しく作るなら、資料も一緒に置けるスキルにします（[Architect 3.2](./architect-3-claude-code#_3-2-スラッシュコマンドとスキル)）。ルールの書き方は [Architect 3.3](./architect-3-claude-code#_3-3-ファイルの場所ごとのルール) にあります。

### スキルの、呼び出し方を決める項目

| 書くもの | 利用者が `/名前` で呼ぶ | Claude が自分で使う | 向いている例 |
|---|---|---|---|
| 何も書かない | できる | できる | 確認の手順 |
| `disable-model-invocation: true` | できる | できない | 公開、送信など、人が時機を決めるもの |
| `user-invocable: false` | できない | できる | 背景の知識 |

- `context: fork` を付けると、サブエージェントの中で動き、元の会話を汚しません。書き方は、[スキルを、別のコンテキストで動かす](#skill-fork)にあります。
- `$ARGUMENTS` は、呼ぶときに渡した文字に置き換わります。
- `allowed-tools` は、確認なしで使えるツールを**足す**項目です。ほかのツールを禁じるものではありません。

### スキルの構造と、読み込まれる時点 {#skill-loading}

スキルのどの部分が、いつコンテキストに入るかが分かると、量が多いときの直し方を選べます。用語の意味は、[用語集の「Claude Code とスキル」](./developer-glossary#skill)にあります。置き場所と優先順位は、[Architect 3.2](./architect-3-claude-code#_3-2-スラッシュコマンドとスキル)にあります。

#### フォルダーと SKILL.md

```text
.claude/skills/sales-report/
├── SKILL.md            ← 必須。フロントマターと本文
├── tables/
│   ├── orders.md       ← 注文の表の、列の意味
│   └── customers.md    ← 顧客の表の、列の意味
└── scripts/
    └── check_csv.py    ← 実行するプログラム
```

```markdown
---
name: sales-report
description: 売上の CSV を集計して、月ごとの報告を作る。売上の集計や、月次の報告を頼まれたときに使う。
---

1. `scripts/check_csv.py` を実行し、誤りがあれば報告して止まる
2. 月ごとに合計し、前の月との差を計算する
3. 表と、3 行の説明を書く

## 列の意味を調べるとき

- 注文の CSV を扱うとき：[tables/orders.md](tables/orders.md)
- 顧客の CSV を扱うとき：[tables/customers.md](tables/customers.md)
```

`---` で囲んだ部分がフロントマター、その下が本文です。

#### 読み込みの 3 段階

| 段階 | いつ | コンテキストに入るもの | 上の例では |
|---|---|---|---|
| 1 | セッションの始まり | 名前と `description` だけ | `sales-report` と、その説明の文 |
| 2 | スキルが使われるとき | `SKILL.md` の**本文の全部** | 手順と、列の資料への案内 |
| 3 | Claude が必要と判断したとき | 読んだ補助ファイルの中身。プログラムは**実行され、出力だけ** | 注文を扱うなら `orders.md` だけ。`check_csv.py` は、コードではなく結果だけ |

**本文は、一度入ると、その後のやり取りでも残ります。** 使い終わっても消えません。そのため、本文の長さは、スキルを使うたびの負担になります。会話が長くなって要約されたときも、使ったスキルの本文は、量の上限の中で入れ直されます。

#### 分け方の決まり

- **`SKILL.md` は、500 行以内にする。** 超えるなら、詳しい内容を補助ファイルに分けます。
- **補助ファイルは、「何が書かれ、いつ読むか」を `SKILL.md` に書いて、リンクする。** 書かないと、Claude は読む時機を判断できません。
- **リンクは、`SKILL.md` から直接にする。** `SKILL.md` → `a.md` → `b.md` のように、補助ファイルから別の補助ファイルへ案内すると、Claude が `b.md` の一部だけを読んで、情報が欠けることがあります。
- **必要な単位で分ける。** 分けたファイルも、読めば、その中身は入ります。1 つの大きな資料をそのまま別のファイルに移しただけでは、読んだときに全部が入ります。上の例のように、表ごとに分ければ、使う分だけで済みます。

#### 量が多いときの、直し方の見分け方 {#skill-size-fixes}

| 困りごと | 直し方 | 理由 |
|---|---|---|
| スキルを**使うたび**に、多く入る | 本文の詳しい部分を、補助ファイルに分ける | 本文は、使うと全部が入る |
| スキルを**使わない会話**でも、多く入る | `CLAUDE.md` にある手順を、スキルへ移す | `CLAUDE.md` は、毎回全部が入る |
| スキルの**途中の作業**で、メインの会話が埋まる | `context: fork` で、サブエージェントに任せる | 途中で読んだ内容は、サブエージェントの側に入り、メインには結果だけが返る |

**`context: fork` は、本文を短くする方法ではありません。** 本文の全部が、サブエージェントへの依頼として渡されます。メインの会話には入りませんが、サブエージェントが受け取る本文の量は同じです。本文が長いことが原因なら、補助ファイルに分けます。実装の例は、[次の節](#skill-fork)にあります。

### スキルを、別のコンテキストで動かす {#skill-fork}

[上の表](#skill-size-fixes)の 3 行目、`context: fork` の書き方と、確かめ方です。

#### しくみ {#skill-fork-mechanism}

フロントマターに `context: fork` と書くと、スキルを呼んだときに、新しいサブエージェントが起動します。

1. `SKILL.md` の本文が、そのまま**サブエージェントへの依頼**になります。
2. サブエージェントが、ファイルを読み、作業をします。読んだ中身は、サブエージェントの側に入ります。
3. メインの会話には、**結果だけ**が返ります。

どのサブエージェントを使うかは、`agent` で選びます。省くと `general-purpose` です。`Explore` と `Plan` は、`CLAUDE.md` を読まずに始まります。

#### 実装する {#skill-fork-example}

点検の報告書を全部読み、記入の不備を数えるスキルです。

```text
.claude/skills/report-audit/
└── SKILL.md
reports/
├── r01.md
├── …
└── r06.md
```

`SKILL.md` の全文です。

```markdown
---
name: report-audit
description: 点検の報告書をまとめて調べ、不備の傾向を報告する。報告書の不備の集計を頼まれたときに使う。
context: fork
allowed-tools: Read Glob
---

`reports/` フォルダーの報告書を調べ、不備の傾向をまとめる。

1. `reports/*.md` を Glob で探す
2. 1 件ずつ Read で読み、「記入の確認結果」の行を見る
3. 不備の種類ごとに件数を数える
4. 次の形だけを返す。報告書の本文は写さない

- 調べた件数
- 不備の種類と件数（多い順）
- いちばん多い不備のファイル名
```

`/report-audit` と打つと動きます。`description` に合う依頼をしたときに、Claude が自分で使うこともあります。

#### 書くときの決まり {#skill-fork-rules}

- **必要なことを、本文に全部書く。** サブエージェントには、これまでの会話が見えません。対象の場所、手順、返す形を書きます。
- **返す形を決める。** メインの会話に入るのは、返ってきた文章です。読んだ本文を写して返すと、そのぶんメインの会話に入ります。上の例では「報告書の本文は写さない」と書いています。
- **作業の指示がないスキルには、付けない。** 「この命名の決まりを使う」のような方針だけでは、サブエージェントは何をすればよいか分からず、意味のある結果が返りません。

#### 結果を待つか、待たないか {#skill-fork-background}

既定では、サブエージェントは裏で動きます。その間も会話を続けられ、終わると結果が届きます。その場で結果を待つなら、フロントマターに `background: false` を足します。`claude -p` で動かすときは、書かなくても結果を待ちます。

#### 読んだ中身が、どちらに入ったかを確かめる {#skill-fork-check}

`context: fork` の行がないスキル `report-audit-main` も作り、`claude -p` で 1 回ずつ動かしました。

```bash
claude -p "/report-audit" --output-format stream-json --verbose > fork.jsonl
```

出力は、1 行が 1 つの出来事です。`parent_tool_use_id` に値がある行は、サブエージェントの側の出来事です。メインの会話の行では `null` です。6 つの報告書には、`MARK-01` から `MARK-06` の目印を 1 つずつ書いておき、どちらの側に現れたかを数えました。

```python
import json
import re
import sys

main, sub = set(), set()
for line in open(sys.argv[1], encoding="utf-8"):
    event = json.loads(line)
    if event.get("type") not in ("assistant", "user"):
        continue
    found = re.findall(r"MARK-\d+", json.dumps(event))  # ファイルごとの目印
    if event.get("parent_tool_use_id"):
        sub.update(found)  # サブエージェントの側
    else:
        main.update(found)  # メインの会話

print("メインの会話に入ったファイル:", len(main))
print("サブエージェントの側に入ったファイル:", len(sub))
```

| | メインの会話に入ったファイル | サブエージェントの側に入ったファイル |
|---|---|---|
| `context: fork` なし | 6 件 | 0 件 |
| `context: fork` あり | **0 件** | 6 件 |

集計は、どちらも同じでした（日付がない 3 件、担当者名がない 1 件、写真がない 1 件。残りの 1 件は不備なし）。**読んだファイルの数は同じで、中身が入る場所だけが変わりました。**

#### 名前や働きが似ているもの {#skill-fork-lookalikes}

- **現在の会話のフォーク（`/subtask`）**：今の会話を**引き継いだ**サブエージェントを動かします。`context: fork` は、名前は似ていますが、これまでの会話を引き継ぎません。
- **補助ファイルに分ける**：要る資料だけを読むようにして、**読む量**を減らします。`context: fork` は、**読む場所**を分けます。
- **`allowed-tools`**：確認なしで使えるツールを足します。読む量も、読む場所も変わりません。
- **`/compact`**：今ある会話を要約して短くします。先に短くするだけなので、そのあとスキルが読んだ中身は、またメインの会話に入ります。

これまでの会話の内容が要る作業なら、`context: fork` ではなく、現在の会話のフォークを使います。

### スキルが自動で使われないとき {#skill-not-triggering}

スキルが使われ始めるきっかけは、2 つあります。人が `/名前` で呼ぶか、Claude が依頼を読んで選ぶかです。Claude が選ぶときに見るのは、[段階 1](#skill-loading) で入る**一覧**です。一覧には、名前と `description` が載ります。`when_to_use`（使う場面の補足）を書いていれば、`description` の後ろに続きます。**本文は、まだ読まれていません。**

#### `/名前` で呼んで、切り分ける {#skill-trigger-steps}

`/名前` で呼び、期待どおりに動くかを確かめます。

- **期待どおりに動く**：本文は原因ではありません。次の順に調べます。
  1. `disable-model-invocation: true` が書かれていないか。書かれていれば、Claude は自分では使いません。
  2. フロントマターの書き方に誤りがないか。YAML として読めないと、本文だけが読み込まれます。`/名前` では動きますが、`description` は使われません。`claude plugin validate .claude/skills` で、誤りのあるファイルを探せます。
  3. `description` に、用途と使う場面が、依頼で使われる言葉で書かれているか。
  4. その文が、一覧で切られたり、落とされたりしていないか。
- **呼べるが、結果が違う**：本文の手順を直します。
- **名前が見つからない**：置き場所と、フォルダーの名前を調べます。

#### 説明が一覧から欠ける、2 つの原因 {#skill-listing-limits}

| | 1 件ごとの上限 | 一覧全体の予算 |
|---|---|---|
| 決まり | `description` と `when_to_use` を合わせて 1,536 文字 | コンテキストウィンドウの 1% に当たる文字数 |
| 超えたとき | その説明の、後ろが切られる | 呼び出しが少ないスキルから、説明が落とされる。名前は残る |
| 起きやすい場合 | 1 つの説明が長い | スキルの数が多い |
| 直し方 | 用途と使う場面を、先頭に書く | 使わないスキルを減らす。説明を短くする |

- 数値は既定の値で、どちらも設定で変えられます。
- `/doctor` で、一覧が使うコンテキストの量の見積もりと、その量が大きいスキルを確かめられます。

#### 用途の文が、上限の中に残るかを調べる {#check-description-limit}

説明の文字列を 1,536 文字で切り、用途の文が残るかを調べます。Claude Code の実際の処理ではなく、**文の位置を確かめるだけの例**です。

```python
LIMIT = 1536  # 一覧に載る、1 件の説明の上限（文字）

PURPOSE = "野鳥の観察メモを、種名、場所、時刻の表にまとめる。観察メモの整理を頼まれたときに使う。"
HISTORY = "この手順は、観察記録の書き方を見直したときに作られた。" * 60  # 長い経緯の代わり


def check(label, description):
    listed = description[:LIMIT]  # 先頭から 1,536 文字だけを残す
    result = "残る" if PURPOSE in listed else "切られる"
    print(f"{label}: 全体 {len(description)} 文字、用途の文は{result}")


check("経緯が先", HISTORY + PURPOSE)
check("用途が先", PURPOSE + HISTORY)
check("用途だけ", PURPOSE)
```

```text
経緯が先: 全体 1663 文字、用途の文は切られる
用途が先: 全体 1663 文字、用途の文は残る
用途だけ: 全体 43 文字、用途の文は残る
```

用途の文は、どれも同じです。経緯を先に書いた説明では、用途の文が 1,536 文字より後ろにあるので、一覧に残りません。

#### 直す前と、直したあとの SKILL.md {#fix-skill-description}

直す前：

```markdown
---
name: bird-log
description: この手順は、観察記録の書き方を見直したときに作られた。（経緯が 1,600 文字ほど続く）野鳥の観察メモを、種名、場所、時刻の表にまとめる。観察メモの整理を頼まれたときに使う。
---

1. メモから、種名、場所、時刻を取り出す
2. 時刻の順に並べて、表にする
```

直したあと：

```markdown
---
name: bird-log
description: 野鳥の観察メモを、種名、場所、時刻の表にまとめる。観察メモの整理を頼まれたときに使う。
---

1. メモから、種名、場所、時刻を取り出す
2. 時刻の順に並べて、表にする

手順を見直した経緯を調べるとき：[history.md](history.md)
```

経緯は、スキルを選ぶためには要りません。補助ファイルに移し、いつ読むかを本文に書きます。

#### 原因に届かない直し方 {#skill-trigger-non-fixes}

| 直し方 | 直らない理由 |
|---|---|
| 本文の先頭に、用途を書く | `description` があれば、一覧に載るのは `description`。本文は、選ばれたあとに読まれる |
| スキルを、`~/.claude/skills/` に移す | 使えるプロジェクトの範囲が変わるだけ。説明は同じところで切られる |
| `CLAUDE.md` に「このスキルを使う」と書く | 助けになることはある。ただし、使わない会話でも毎回読み込まれ、原因の `description` は直らない |

#### 直したあとの確かめ方 {#check-skill-trigger}

スキルの名前を書かずに、2 種類の依頼を試します。

- **使ってほしい依頼**：「昨日の観察メモを、表に整理して」のように、言い方を変えて何通りか試す。
- **使ってほしくない依頼**：「野鳥の写真の撮り方を教えて」のように、言葉は近いが、用途が違うものを試す。ここで使われるなら、説明を具体的にする。

### フックで、必ず起こす

| タイミング | できること | 例 |
|---|---|---|
| `PreToolUse` | 実行の前。**止められる** | 決まったフォルダーへの書き込みを禁じる |
| `PostToolUse` | 成功したあと。取り消しはできない | 編集のたびに、書式を整える |
| `SessionStart` | 始まり、再開のとき | 最新の状況を読み込ませる |
| `Stop` | Claude が答え終えたとき | テストが通るまで、終わらせない |

コマンドのフックでは、**終了コード 2** が「止める」の合図です。1 では止まりません。許可のルールとの順番は、[分野 7](./developer-7-security) にあります。

### プラグインにして配る

```text
my-plugin/
├── .claude-plugin/
│   └── plugin.json      ← ここに置くのは、これだけ
├── skills/
│   └── review/
│       └── SKILL.md
├── agents/
├── hooks/
│   └── hooks.json
└── .mcp.json
```

```json
{
  "name": "my-plugin",
  "description": "コードの確認の手順と、書式を整えるフック",
  "version": "1.0.0"
}
```

1. フォルダーを作り、`claude --plugin-dir ./my-plugin` で、入れずに試す。
2. `claude plugin validate ./my-plugin` で、書き方の誤りを調べる。
3. `.claude-plugin/marketplace.json` を持つリポジトリ（マーケットプレイス）に載せる。
4. 使う人は、マーケットプレイスを 1 回登録し、`/plugin` から入れる。

- スキルの名前には、`/my-plugin:review` のように**プラグインの名前が付きます**。ほかのプラグインとぶつかりません。
- `version` を書いたら、更新のたびに上げます。変えないと、使う人は古い版のままです。
- プラグインのサブエージェントでは、`hooks`、`mcpServers`、`permissionMode` の項目は**無視されます**。安全のためです。
- 同じフックを、設定とプラグインの両方に残すと、**2 回動きます**。

プラグインどうしの依存と版の固定は、[分野 2](./developer-2-integration) にあります。

### どの範囲に置くか

| 届けたい相手 | 置き場所 |
|---|---|
| 自分だけ、全部のプロジェクト | `~/.claude/` の中 |
| このリポジトリを使う全員 | `.claude/` に入れて、コミットする |
| いくつものリポジトリ、別のチーム | プラグインとマーケットプレイス |
| 組織の全員に、必ず | 管理の設定 |

### 試験での見分け方

1. 「必ず」「毎回」「例外なく」→ フック。`CLAUDE.md` に強く書く、は外す。
2. 「いくつものリポジトリへ、更新も届けたい」→ プラグイン。ファイルの写しは外す。
3. 「たまにしか使わない長い手順で、`CLAUDE.md` が膨らんだ」→ スキルへ移す。
4. 「人が指示したときだけ動く」→ `disable-model-invocation: true`。
5. 「`/名前` では動くが、自動では使われない」→ 本文ではなく、`description` と呼び出しの設定。用途を `description` の先頭に書く選択肢を選ぶ。

### 紛らわしいもの

- **スキルとサブエージェント**：スキルは「手順」、サブエージェントは「別の文脈で働く人」です。組み合わせられます。
- **ルールとスキル**：ルールは、ファイルの場所で決まる守りごと。スキルは、仕事の種類で使う手順です。
- **プラグインと MCP サーバー**：MCP サーバーは接続そのもの、プラグインは入れ物です。プラグインの中に、MCP サーバーの設定を入れられます。

## 確認問題

すべて自作の問題です。

<QuizQuestion
  :number="1"
  question="夜の自動処理で claude -p を動かしています。使ってよいのは、ファイルを読むことと、テストの実行だけです。それ以外が必要になったら、待たずに拒否してほしいと考えています。最も適切な指定はどれですか。"
  :choices="['--permission-mode bypassPermissions', '--permission-mode acceptEdits', '--permission-mode dontAsk と、--allowedTools での許可', 'CLAUDE.md に、読むこととテスト以外は禁止と書く']"
  answer="C"
>

- **A（誤り）**：逆に、ほぼすべてが実行されます。
- **B（誤り）**：ファイルの編集まで、確認なしで動きます。
- **C（正解）**：先に許可したものだけが動き、確認が要るものは拒否されます。
- **D（誤り）**：指示であり、権限の制限ではありません。

</QuizQuestion>

<QuizQuestion
  :number="2"
  question="あるチームのスキル 3 つ、フック 2 つ、MCP サーバーの設定 1 つを、12 個のリポジトリで使うことになりました。直したら、更新も届けたいと考えています。最も適切な方法はどれですか。"
  :choices="['1 つのプラグインにまとめ、マーケットプレイスから入れてもらう', '.claude フォルダーを、12 個のリポジトリに書き写す', 'すべての内容を CLAUDE.md に書いて配る', '全員の ~/.claude/settings.local.json に手で書いてもらう']"
  answer="A"
>

- **A（正解）**：種類の違うものを 1 つにまとめ、版を付けて更新できます。
- **B（誤り）**：直すたびに 12 か所を変えることになり、ずれていきます。
- **C（誤り）**：フックや MCP サーバーの設定は、`CLAUDE.md` では働きません。
- **D（誤り）**：手作業で、更新も届きません。

</QuizQuestion>

<QuizQuestion
  :number="3"
  question="本番へ公開するスキルを作りました。Claude が会話の流れから自分で始めることがないようにし、人が /deploy と打ったときだけ動かしたいと考えています。最も適切な設定はどれですか。"
  :choices="['user-invocable: false を書く', 'disable-model-invocation: true を書く', 'allowed-tools を空にする', 'description に、慎重に使うことと書く']"
  answer="B"
>

- **A（誤り）**：逆です。人が呼べなくなり、Claude だけが使えます。
- **B（正解）**：Claude からは呼べなくなり、`/deploy` では動きます。
- **C（誤り）**：確認なしで使えるツールを足す項目で、呼び出し方は変わりません。
- **D（誤り）**：選ばれにくくなるかもしれませんが、防げません。

</QuizQuestion>

<QuizQuestion
  :number="4"
  question="Claude がファイルを編集するたびに、例外なく書式を整えるコマンドを動かしたいと考えています。CLAUDE.md に書きましたが、ときどき忘れられます。最も適切な方法はどれですか。"
  :choices="['CLAUDE.md の先頭に、大文字で書き直す', '書式を整えるスキルを作り、Claude が選ぶのを待つ', '書式を整えるサブエージェントを作る', 'PostToolUse のフックで、編集のあとにコマンドを動かす']"
  answer="D"
>

- **A（誤り）**：指示である点は変わりません。
- **B・C（誤り）**：使うかどうかを、Claude が決めます。
- **D（正解）**：Claude の判断によらず、編集のあとに必ず動きます。

</QuizQuestion>

<QuizQuestion
  :number="5"
  question="自作の画面に、claude -p の途中の様子を、起きた順に表示したいと考えています。最も適切な出力の形はどれですか。"
  :choices="['--output-format text', '--output-format json', '--output-format stream-json', '--json-schema だけを付ける']"
  answer="C"
>

- **A（誤り）**：最後の答えの文字だけです。
- **B（誤り）**：終わってから、まとめて 1 つの JSON が出ます。
- **C（正解）**：1 行に 1 つの JSON で、出来事が順に届きます。
- **D（誤り）**：答えの形を決めるもので、途中の様子は届きません。

</QuizQuestion>

<QuizQuestion
  :number="6"
  question="CLAUDE.md と settings.json の説明として、正しいものを 2 つ選んでください。"
  :choices="['CLAUDE.md が複数あるときは、いちばん近いものだけが読まれる', 'settings.json の同じ項目は、優先順位の高い層の値が使われる', '個人の ~/.claude/settings.json は、プロジェクトの設定より優先される', '許可のルールの一覧は、層をまたいで合わさる']"
  answer="B,D"
>

- **A（誤り）**：上のフォルダーや個人のものも、足し合わせて読みます。
- **B（正解）**：管理の設定、コマンドの引数、自分だけのプロジェクトの設定、共有の設定、個人の設定の順です。
- **C（誤り）**：個人の設定は、いちばん下です。
- **D（正解）**：そのため、どこかの層で拒否したものは、別の層の許可では使えるようになりません。

</QuizQuestion>

<QuizQuestion
  :number="7"
  question="楽譜の誤りを調べるスキルがあります。/score-check と打つと期待どおりに動きますが、「この楽譜の間違いを探して」と頼んでも使われません。description は 2,400 文字あり、前半は作られた経緯で、用途は最後の 1 文にだけ書かれています。disable-model-invocation は書かれておらず、入れているスキルは 3 つだけです。最も適切な直し方はどれですか。"
  :choices="['SKILL.md の本文の先頭に、用途と使う場面を書く', '用途と使う場面を description の先頭に書き、経緯は補助ファイルに移す', 'スキルを ~/.claude/skills/ に移し、すべてのプロジェクトで使えるようにする', '使っていないスキルを減らし、一覧全体の予算を空ける']"
  answer="B"
>

`/score-check` では動くので、本文は原因ではありません。用途の文は 1,536 文字より後ろにあり、一覧では切られています。

- **A（誤り）**：Claude が選ぶ時点では、本文は読まれていません。
- **B（正解）**：用途が、一覧に載る範囲に入ります。
- **C（誤り）**：使える範囲が変わるだけで、説明は同じところで切られます。
- **D（誤り）**：スキルが多すぎて説明が落とされる場合の直し方です。1 件ごとの上限は、スキルを減らしても変わりません。

</QuizQuestion>

<QuizQuestion
  :number="8"
  question="気象の観測日誌を 50 件読み、記録が抜けている日を一覧にするスキルがあります。SKILL.md の本文は 20 行です。結果は正しいのですが、使ったあとは日誌の中身でメインの会話が埋まり、続きの作業がしにくくなります。これまでの会話の内容は、集計には要りません。最も適切な直し方はどれですか。"
  :choices="['フロントマターに allowed-tools: Read Glob を足す', 'SKILL.md の手順を、補助ファイルに分ける', 'フロントマターに context: fork を足し、返す形を本文に書く', 'スキルを使う前に、毎回 /compact を実行する']"
  answer="C"
>

埋まる原因は、途中で読む 50 件の日誌です。サブエージェントに読ませれば、メインの会話には一覧だけが返ります。

- **A（誤り）**：確認なしで使えるツールが増えるだけです。読んだ中身は、メインの会話に入ります。
- **B（誤り）**：本文は 20 行で、長くありません。日誌を読む量も変わりません。
- **C（正解）**：日誌の中身は、サブエージェントの側に入ります。
- **D（誤り）**：先に短くしても、そのあと読む 50 件が、またメインの会話に入ります。

</QuizQuestion>

## まとめ

- ターミナル版、デスクトップ、IDE は手元で、ウェブはクラウドで動く。ウェブに届くのは、リポジトリにあるもの。
- `CLAUDE.md` は足し合わせ、設定は上の層が勝つ。一覧の項目は合わさる。
- 対話なしでは、`dontAsk` と `--allowedTools`。読み取り方に合わせて、`json` か `stream-json`。
- 毎回の決まりは `CLAUDE.md`、一部のファイルはルール、手順はスキル、必ずはフック、大量の調査はサブエージェント。
- いくつものリポジトリに配るなら、プラグイン。
- スキルが `/名前` では動くのに自動では使われないなら、`description` を調べる。用途と使う場面を、先頭に書く。
- 途中で大量に読むスキルは、`context: fork` でサブエージェントに任せる。会話の履歴は見えないので、場所、手順、返す形を本文に書く。

## 確認の記録

- [Claude Certified Developer – Foundations 試験ガイド（日本語版、Version 1.1、2026 年 12 月 7 日発効）](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946795/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7_Japanese.pdf)：分野 3 の出題目標
- [Platforms and integrations](https://code.claude.com/docs/en/platforms)、[Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web)、[Mobile](https://code.claude.com/docs/en/mobile)（以下、すべて Claude Code Docs）
- [Manage sessions](https://code.claude.com/docs/en/sessions)、[Checkpointing](https://code.claude.com/docs/en/checkpointing)、[Commands](https://code.claude.com/docs/en/commands)
- [Memory](https://code.claude.com/docs/en/memory)、[Settings files and precedence](https://code.claude.com/docs/en/settings)、[Choose a permission mode](https://code.claude.com/docs/en/permission-modes)
- [Run Claude Code programmatically](https://code.claude.com/docs/en/headless)（`parent_tool_use_id` の意味も）、[CLI reference](https://code.claude.com/docs/en/cli-reference)
- [Extend Claude Code](https://code.claude.com/docs/en/features-overview)（手段の比べ方と、きっかけの例）、[Skills](https://code.claude.com/docs/en/skills)（補助ファイル、本文が残ること、`context: fork`、自動で使われないときの調べ方、説明の上限と一覧の予算）、[Hooks reference](https://code.claude.com/docs/en/hooks)、[Subagents](https://code.claude.com/docs/en/sub-agents)
- [Plugins](https://code.claude.com/docs/en/plugins/overview)、[Create a plugin](https://code.claude.com/docs/en/plugins/create)、[Create a marketplace](https://code.claude.com/docs/en/plugins/create-marketplace)
- [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)（読み込みの 3 段階）と [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)（500 行の目安、リンクを 1 段にする理由、分け方）。この 2 つは、Claude API Docs

| 項目 | 内容 |
|---|---|
| 最終確認日 | 2026 年 12 月 29 日 |
| 検証の状況 | 試験ガイドの出題目標と、公式ドキュメントの内容をもとに書いている。コマンド、スキル、プラグインの例は、`report-audit` を除いて、このページのためには動かしていない。`report-audit` は、Claude Code 2.1.353 と Claude Haiku 5.5 で、`context: fork` ありとなしを 1 回ずつ動かした結果。説明を 1,536 文字で切る Python のコードの出力は、Python 3.13 で動かした結果 |
| 確かめていない内容 | 試験が、Claude Code のどの版をもとにしているかは分からない。コマンドの名前や、始まるときの権限モードは、版によって変わる。「量が多いときの、直し方の見分け方」の表と、スキルが自動で使われないときに調べる順番、原因に届かない直し方の表は、公式の説明をもとにこのサイトで整理したもの |
