---
pageClass: sectioned-doc
sectionNumbers: true
outline: [2, 4]
---

# Developer 分野 4：評価、テスト、デバッグ

[Claude Certified Developer – Foundations](./developer) の出題分野 4「評価、テスト、デバッグ」の解説です。比重は 10%（採点される 60 問のうち約 6 問）です。

## この出題分野の目標

| 番号 | 出題目標 | 問われること |
|---|---|---|
| 4.1 | 評価の設計 | 品質の目標を、どの問題、どの採点、どの指標で測るか |
| 4.2 | 障害モードの診断 | 記録から、何が起きたかと、どの層が原因かを見分け、原因に合う対策を選べるか |

番号は、このサイトで付けたものです。

## 英語と日本語の用語

| 英語 | このサイトでの日本語 | 意味 |
|---|---|---|
| evaluation, eval | 評価 | Claude に入力を与え、出力を決めた方法で採点する試験 |
| success criteria | 成功の基準 | 何ができれば合格かを、測れる形で書いたもの |
| task / trial | 問題 / 試行 | 1 つの試験項目と、それを 1 回解かせること |
| golden set | ゴールデンセット | 正解や、良い答えの条件を付けて、大事に管理する試験の集まり |
| held-out set | 取り置きの問題、ホールドアウト | プロンプトの例を作るときや、直すときには使わず、評価のために取っておく問題 |
| grader | 採点器 | 出力に点を付けるしくみ。コード、Claude、人の 3 種類 |
| LLM-as-judge | Claude による採点 | 言語モデルに、別の出力を採点させること。採点する側を judge（判定者、ジャッジ）と呼ぶ |
| rubric | 採点基準、ルーブリック | 何点なら、どんな出力かを書いたもの |
| calibration | キャリブレーション、調整 | 採点器の判定を、人の判定と比べて合わせること |
| regression test / regression eval | 回帰テスト、回帰評価 | できていたことが、変更で壊れていないかを確かめる試験 |
| eval saturation | 評価の飽和 | 解ける問題にすべて合格し、良くなったかどうかが点に表れない状態 |
| behavioral check | 振る舞いのチェック | 文章ではなく、行動（どのツールを使ったか、何が変わったか）を見る確認 |
| transcript, trace | 記録、トレース | 1 回の試行の、発言、ツールの呼び出し、結果のすべて |
| outcome | 最終の状態 | 試行が終わったときに、実際に変わっていたもの |
| hallucination | ハルシネーション | 事実や資料と合わない内容を、正しいように書くこと |
| refusal | 拒否 | Claude が、頼まれたことに答えないこと |
| format drift | フォーマットのドリフト | 決めた出力の形から、だんだん、または時々外れること |

## 4.1 評価の設計

### 要点

- **先に、合格の条件を測れる形で書く。** 「良い返事」では測れません。「返品の期限を正しく答えた割合が 98% 以上」なら測れます。
- **採点の方法は、確かで安いものから選ぶ。** コードで決められるならコード、判断が要るなら Claude、Claude の採点が正しいかを確かめるのが人です。
- **評価は、変えるたびに流す。** プロンプト、モデル、ツールのどれを変えても、同じ問題で前と比べます。

### 作る順番

1. **目標を決める。** 1 つの点数にまとめず、正しさ、口調、待ち時間、費用のように分けます。
2. **問題を集める。** 実際の失敗や、手で確かめていたことから始めます。Anthropic は、最初は 20〜50 問で十分だと書いています。
3. **正解の例を作る。** 専門家が 2 人見て、同じ合否になる問題にします。全部の採点に通る答えを 1 つ用意すると、問題と採点器の誤りに気づけます。
4. **採点器を選ぶ。**
5. **流して、記録を読む。** 点数だけでは、Claude の誤りか、採点の誤りか分かりません。
6. **直す。** プロンプトを直したら、取り置きの問題で最後に確かめます。直すときに見た問題だけに合わせてしまうのを防ぐためです。点が本番と合わないときは、[評価の点が、本番より高く出るとき](#eval-higher-than-production) を見ます。

### 問題の集め方

- 実際の使われ方に近い割合にし、**難しい例や変わった例**（空の入力、長すぎる入力、関係のない質問、人でも迷うもの）も入れます。
- **するべき場面と、してはいけない場面の両方**を入れます。「検索するべき質問」だけで測ると、何でも検索するものが満点になります。
- 本番で見つかった失敗は、問題に加えます。

### 評価の点が、本番より高く出るとき {#eval-higher-than-production}

評価の点は高いのに、本番では誤りが多い。このときは、プロンプトより先に、**評価に使った問題の選び方**を疑います。

#### 2 つの原因 {#why-eval-is-higher}

- **プロンプトの例と重なっている**：プロンプトに例として書いた問題で評価すると、Claude は答えを見て解くことになります。
- **本番の入力を代表していない**：同じ時期や、同じ選び方の問題だけに偏っていると、本番で来るほかの入力での誤りが、点に表れません。

1 つ目を防ぐのが、**取り置き**（ホールドアウト）です。プロンプトの例を作るときにも、直すときにも使わず、評価のために取っておく問題のことです。ただし、取り置いた問題も偏っていれば、2 つ目は防げません。

#### 重なりを除くだけでは、足りない例 {#overlap-is-not-enough}

落とし物の説明文を、種類に分けるプロンプトの例です。数字は、説明のために作ったものです。

- **最初の評価**：200 件のうち 188 件が正解で、**94%**。
- **重なりを除く**：プロンプトの例と同じ問題が 20 件あり、すべて正解でした。除くと、180 件のうち 168 件が正解で、**約 93%**。
- **本番**：届いた説明文から 300 件を選び、人が正解を付けて比べると、231 件が正解で、**77%**。

重なりを除いても、点は 1 ポイントほどしか下がりません。残りの差は、重なりでは説明できません。評価の問題を見直すと、すべて雨の多い週に集めたもので、大半が傘でした。

#### 確かめ方と、直し方 {#fix-eval-set}

1. 評価の問題と、プロンプトの例を比べ、重なるものを除く。
2. プロンプトを作るときに使っていない問題を、別の時期や、いろいろな入力から選ぶ。割合は、本番に近づける。
3. 正解は、人が付ける。
4. もう一度、測る。

#### 原因に届かない対策 {#eval-set-non-fixes}

- **同じ選び方で、件数を増やす**：偶然による点のぶれは小さくなります。選び方の偏りは、そのまま残ります。
- **何回も実行して、平均を取る**：[実行ごとの揺らぎ](#pass-at-k)は分かります。使う問題は変わりません。
- **採点の方法を替える**：正しい答えを誤りとするような、採点の間違いには効きます。問題の重なりや偏りは直りません。

#### 直したあとの注意 {#after-fixing-eval-set}

- **評価を直しても、本番の正解率は上がりません。** 実力が、正しく見えるようになるだけです。そのあとで、プロンプトを直します。
- **取り置きの結果を見て何度も直すと、取り置きの意味が薄れます。** その問題に合わせて直すことになるからです。くり返し直すための問題と、最後に確かめる問題を分けます。これは、公式の記載ではなく、評価の一般的な注意です。

### 採点器の選び方

| 採点器 | 向いているもの | 弱いところ |
|---|---|---|
| コード | 分類の一致、JSON の形、数値、テストの合否、データベースの状態 | 正しい言い換えも、不合格にすることがある |
| Claude | 口調、分かりやすさ、資料に基づいているか、自由な文章 | 揺らぐ。費用がかかる。人の判定との確認が要る |
| 人 | 専門的な判断、Claude の採点器の調整 | 遅く、高い。人どうしでも割れる |

### LLM-as-judge {#llm-as-judge}

Claude に採点させるときの流れ、見逃しの原因、人の採点との合わせ方です。

#### LLM-as-judge の流れ {#judge-flow}

評価の基本の用語（テストケース、模範解答、judge、ルーブリック）は、[用語集の「評価」](./developer-glossary#eval)にあります。

**答えを作る呼び出しと、採点する呼び出しは、別のリクエストです。** judge は、答えを作ったときのやり取りを知りません。採点に使うものは、すべて 2 つ目のリクエストに書きます。

<figure class="fig">
<svg viewBox="0 0 680 300" role="img" aria-labelledby="fig-judge-title">
<title id="fig-judge-title">LLM-as-judge の流れ。1 つ目のリクエストでは、質問を答えを作るモデルに渡し、回答を受け取る。2 つ目のリクエストでは、質問、比べるもの、1 つ目で受け取った回答を judge に渡し、correct か incorrect の判定を受け取る</title>
<text class="fig-th" x="20" y="22" dominant-baseline="central">1 つ目のリクエスト：生成</text>
<g class="fig-gray"><rect x="20" y="42" width="190" height="44" rx="8"/><text class="fig-ts" x="115" y="64" text-anchor="middle" dominant-baseline="central">質問</text></g>
<g class="fig-purple"><rect x="270" y="42" width="180" height="44" rx="8"/><text class="fig-ts" x="360" y="64" text-anchor="middle" dominant-baseline="central">答えを作るモデル</text></g>
<g class="fig-gray"><rect x="520" y="42" width="140" height="44" rx="8"/><text class="fig-ts" x="590" y="64" text-anchor="middle" dominant-baseline="central">回答</text></g>
<line class="fig-arr" x1="210" y1="64" x2="262" y2="64"/><path class="fig-head" d="M257 59 L266 64 L257 69"/>
<line class="fig-arr" x1="450" y1="64" x2="512" y2="64"/><path class="fig-head" d="M507 59 L516 64 L507 69"/>
<line class="fig-arr" x1="590" y1="86" x2="590" y2="126"/><line class="fig-arr" x1="590" y1="126" x2="115" y2="126"/><line class="fig-arr" x1="115" y1="126" x2="115" y2="180"/><path class="fig-head" d="M110 176 L115 185 L120 176"/>
<text class="fig-ts" x="360" y="112" text-anchor="middle" dominant-baseline="central">回答を、次のリクエストに書き入れる</text>
<text class="fig-th" x="270" y="160" dominant-baseline="central">2 つ目のリクエスト：判定</text>
<g class="fig-gray"><rect x="20" y="190" width="190" height="90" rx="8"/><text class="fig-ts" x="115" y="212" text-anchor="middle" dominant-baseline="central">質問</text><text class="fig-th" x="115" y="235" text-anchor="middle" dominant-baseline="central">比べるもの</text><text class="fig-ts" x="115" y="258" text-anchor="middle" dominant-baseline="central">回答</text></g>
<g class="fig-teal"><rect x="270" y="213" width="180" height="44" rx="8"/><text class="fig-ts" x="360" y="235" text-anchor="middle" dominant-baseline="central">judge</text></g>
<g class="fig-gray"><rect x="520" y="213" width="140" height="44" rx="8"/><text class="fig-ts" x="590" y="228" text-anchor="middle" dominant-baseline="central">判定</text><text class="fig-ts" x="590" y="245" text-anchor="middle" dominant-baseline="central">correct / incorrect</text></g>
<line class="fig-arr" x1="210" y1="235" x2="262" y2="235"/><path class="fig-head" d="M257 230 L266 235 L257 240"/>
<line class="fig-arr" x1="450" y1="235" x2="512" y2="235"/><path class="fig-head" d="M507 230 L516 235 L507 240"/>
</svg>
<figcaption>図 1　LLM-as-judge の 2 つのリクエスト。比べるものは、judge のリクエストだけに入れる。</figcaption>
</figure>

判定のプロンプトの例です。模範解答がある場合の形です。

```text
次の質問への回答を採点してください。

<question>小学 2 年生だけで泳げますか。</question>
<golden_answer>
泳げない。小学 3 年生以下は、保護者の付き添いが必要。
</golden_answer>
<answer>はい。身長が 120 cm 以上なら、小学生だけで泳げます。</answer>

回答の内容が golden_answer と一致していれば correct、
食い違う点が 1 つでもあれば incorrect とします。
言い回しの違いは、減点しません。
結果を <result> タグに入れて、correct か incorrect だけで書いてください。
```

| タグ | 中身 |
|---|---|
| `<question>` | 答えを作るモデルに渡した質問 |
| `<golden_answer>` | 人が用意した模範解答。回答と比べるもの |
| `<answer>` | 採点される回答。1 つ目のリクエストの出力 |
| `<result>` | judge が結果を書く場所。この例では `<result>incorrect</result>` になるのが正しい判定 |

タグは、どこからどこまでが何かを、judge に分かるようにするためのものです。名前は、決められたものではなく、自分で付けます。結果をタグに入れさせると、プログラムで `correct` の数を数えられます。[構造化出力](./developer-glossary#structured-outputs)の `enum` で、答えを決まった値に絞る方法もあります。

#### もっともらしい誤りを、見逃す原因

上の例の「身長が 120 cm 以上なら」は、条件としてありそうで、文章も自然です。このような誤りを judge が合格にしてしまうときは、次の 2 つを調べます。

1. **比べるものを渡していない。** 質問と回答だけを渡して「正しいですか」と聞くと、judge は、自分が学習した知識と、文章の自然さから判断するしかありません。その施設だけの決まりは、確かめられません。
2. **答えを作ったときと、同じモデル、同じ指示で判定している。** 答えを作ったときと同じ思い違いを、判定でもくり返すことがあります。公式ドキュメントは、答えを作ったモデルとは別のモデルで採点することを、一般に良い方法としています。

この 2 つは、別々に直します。モデルを替えても、比べるものがなければ、1 つ目の原因は残ります。

#### judge に渡す「比べるもの」

渡すものには、2 つの形があります。

| | 模範解答を渡す | 資料とルーブリックを渡す |
|---|---|---|
| 渡すもの | 質問、模範解答、回答 | 質問、答えの元になる資料、ルーブリック、回答 |
| 前もって要るもの | 1 件ごとの模範解答 | 資料と、共通で使うルーブリック |
| 向いている場面 | 用意したテストケースでの評価 | 模範解答がない、本番の回答の採点 |
| 気を付けること | 言い回しが違うだけの回答を、不合格にしないように書く | 資料に答えがあることと、資料が正しいことが前提になる |

資料とルーブリックを渡す形では、プロンプトの中身が次のように変わります。

```text
<document>
プールの利用の決まり
- 小学 3 年生以下は、保護者の付き添いが必要。
- 小学 4 年生以上は、子どもだけで利用できる。
</document>
<rubric>
- 年齢と付き添いの条件が、資料と一致していれば correct。
- 資料にない条件を加えていれば incorrect。
- 資料だけでは判断できなければ unknown。
</rubric>
<question>小学 2 年生だけで泳げますか。</question>
<answer>はい。身長が 120 cm 以上なら、小学生だけで泳げます。</answer>

rubric に従って、document と answer を比べてください。
結果を <result> タグに入れて、correct、incorrect、unknown のどれかだけで書いてください。
```

**公式の資料には、両方の形が出てきます。** 公式ドキュメントのコードの例は、模範解答を judge に渡します。Claude Academy の「評価（Evals）入門」のレッスン 2 は、資料とルーブリックを渡し、期待する答えは渡しません。違う言葉で書いただけの正しい回答が、減点されないようにするためです。2 つは矛盾ではなく、何を用意できるかと、何を採点するかによる使い分けです。

資料とルーブリックを渡す形でも、用意したテストケースの模範解答は残しておきます。judge の判定を、人が確かめるときに使います。

#### 見逃しに効かない直し方

| 直し方 | 効かない理由 |
|---|---|
| 「厳しく採点して」とだけ書く | 比べるものは増えない。正しい回答まで、不合格にすることがある |
| 点数の幅を、1〜5 から 1〜100 に広げる | 結果の書き方が変わるだけで、誤りに気づくための情報は増えない |
| 答えを作るときのシステムプロンプトを、judge にも渡す | 答え方の指示は、正しい答えではない。指示に誤りや抜けがあれば、judge も同じ前提で判定する |

システムプロンプトの中に、利用の決まりのような資料が入っているときは、その**資料の部分**を取り出し、比べるものとして渡します。

比べるものを渡しても、judge が正しいとは限りません。使う前に、次の節の方法で確かめます。

#### Claude の採点器を、人のラベルで調整する

採点する Claude も間違えます。使う前に、人の判定と合うかを確かめます。

1. 出力の見本を選び、専門家が合否を付けます（人のラベル）。
2. 同じ見本を、採点役の Claude に採点させます。
3. **一致した割合**と、**食い違いの向き**（甘いのか、厳しいのか）を調べます。
4. 食い違った例を読み、採点基準を直します。
5. 直すときに使わなかった見本で、もう一度確かめます。

合格が 95%、不合格が 5% のように偏っている見本では、全部を合格にする採点器でも、一致は 95% になります。合格と不合格を分けて、それぞれの一致を見ます。

採点基準の書き方には、次のこつがあります。

- 基準を具体的に書き、答えは「合格／不合格」や 1〜5 のように決まった形にする。
- 見る点ごとに、**別々の採点**に分ける。
- 情報が足りないときのために、「分からない」を選べるようにする。
- 採点役には、思考を使わせる。

### 何を測るか {#what-to-measure}

正解率のほかに見る指標と、実行のたびに結果が変わることの扱いです。

#### 振り分けや検出の指標

| 指標 | 意味 | 大事になる場面 |
|---|---|---|
| 正解率（accuracy） | 全体のうち、当たった割合 | 種類ごとの数が、だいたい同じとき |
| 適合率（precision） | 「当たり」と言ったうち、本当に当たりの割合 | 誤って当たりにすると困るとき |
| 再現率（recall） | 本当の当たりのうち、見つけた割合 | 見逃すと困るとき |
| F1 | 適合率と再現率を、1 つにまとめた値 | 両方が大事なとき |

例：1,000 件のうち 20 件が不正な申請なら、すべてを「問題なし」としても、正解率は 98% です。それでも再現率は 0% で、1 件も見つけていません。数の偏った問題で、正解率だけを見ないのは、このためです。

#### 振る舞いのチェック

- **最後の発言ではなく、最終の状態を見る。** 「予約しました」と書いてあっても、予約のデータがなければ失敗です。
- **必ず守る行動だけを、手順として調べる。** 「返金の前に本人確認をした」「削除のツールを呼ばなかった」などです。
- **手順の全部を固定しない。** 正しいやり方が、ほかにもあるからです。

#### 揺らぎを数に入れる：pass@k と pass^k {#pass-at-k}

**本番では、ふつう、1 つの依頼に対して、エージェントは 1 回だけ動きます。ここで説明する「同じ依頼を k 回実行する」のは、評価のときだけです。**

pass@k と pass^k は、その k 回の**結果の数え方**の名前です。AI の評価で使われる言葉で、Claude の機能や設定項目ではありません。評価する人が、集計のときにどちらかを選びます。どちらを選んでも、Claude の動きは変わりません。

**なぜ k 回実行するのか。** 同じ依頼でも、結果は実行のたびに変わるからです。本番では、別々の利用者が、同じ種類の依頼をします。成功する人と失敗する人が出るかどうかを、公開の前に評価の中で見ます。「1 人の利用者が k 回頼む」という意味ではありません。

**1 回だけ（k = 1）では足りません。** 成功しても、いつも成功するのか、たまたま成功したのかを区別できないからです。

評価の問題を**タスク**、1 回ごとの実行を**試行**（trial）と呼びます。1 つのタスクを 5 回試した結果は、次のように数えます。

```python
results = [True, True, False, True, True]  # 5 回の試行。True が成功

any(results)  # True：1 回でも成功したか（pass@5 の数え方）
all(results)  # False：全部成功したか（pass^5 の数え方）
```

これをすべてのタスクで行い、`True` になったタスクの割合を出します。

##### 同じ記録を、3 通りに数える

4 つのタスクを、5 回ずつ実行したとします。数字は、説明のための例です。

<figure class="fig">
<svg viewBox="0 0 680 290" role="img" aria-labelledby="fig-passk-title">
<title id="fig-passk-title">4 つのタスクを 5 回ずつ実行した記録と、3 通りの数え方。タスク A は 5 回、B は 4 回、C は 2 回、D は 3 回成功した。全試行の成功率は 20 回のうち 14 回で 70%。1 回でも成功したタスクは 4 つのうち 4 つで、pass@5 は 100%。5 回とも成功したタスクは A だけで、pass^5 は 25%</title>
<text class="fig-ts" x="136" y="20" text-anchor="middle" dominant-baseline="central">1 回目</text>
<text class="fig-ts" x="186" y="20" text-anchor="middle" dominant-baseline="central">2 回目</text>
<text class="fig-ts" x="236" y="20" text-anchor="middle" dominant-baseline="central">3 回目</text>
<text class="fig-ts" x="286" y="20" text-anchor="middle" dominant-baseline="central">4 回目</text>
<text class="fig-ts" x="336" y="20" text-anchor="middle" dominant-baseline="central">5 回目</text>
<text class="fig-ts" x="445" y="20" text-anchor="middle" dominant-baseline="central">1 回でも成功</text>
<text class="fig-ts" x="597" y="20" text-anchor="middle" dominant-baseline="central">5 回とも成功</text>
<g class="fig-gray"><rect x="10" y="38" width="90" height="34" rx="8"/><text class="fig-ts" x="55" y="55" text-anchor="middle" dominant-baseline="central">タスク A</text></g>
<g class="fig-teal"><rect x="115" y="38" width="42" height="34" rx="8"/><text class="fig-ts" x="136" y="55" text-anchor="middle" dominant-baseline="central">○</text></g>
<g class="fig-teal"><rect x="165" y="38" width="42" height="34" rx="8"/><text class="fig-ts" x="186" y="55" text-anchor="middle" dominant-baseline="central">○</text></g>
<g class="fig-teal"><rect x="215" y="38" width="42" height="34" rx="8"/><text class="fig-ts" x="236" y="55" text-anchor="middle" dominant-baseline="central">○</text></g>
<g class="fig-teal"><rect x="265" y="38" width="42" height="34" rx="8"/><text class="fig-ts" x="286" y="55" text-anchor="middle" dominant-baseline="central">○</text></g>
<g class="fig-teal"><rect x="315" y="38" width="42" height="34" rx="8"/><text class="fig-ts" x="336" y="55" text-anchor="middle" dominant-baseline="central">○</text></g>
<g class="fig-teal"><rect x="375" y="38" width="140" height="34" rx="8"/><text class="fig-ts" x="445" y="55" text-anchor="middle" dominant-baseline="central">数える</text></g>
<g class="fig-teal"><rect x="525" y="38" width="145" height="34" rx="8"/><text class="fig-ts" x="597.5" y="55" text-anchor="middle" dominant-baseline="central">数える</text></g>
<g class="fig-gray"><rect x="10" y="80" width="90" height="34" rx="8"/><text class="fig-ts" x="55" y="97" text-anchor="middle" dominant-baseline="central">タスク B</text></g>
<g class="fig-teal"><rect x="115" y="80" width="42" height="34" rx="8"/><text class="fig-ts" x="136" y="97" text-anchor="middle" dominant-baseline="central">○</text></g>
<g class="fig-teal"><rect x="165" y="80" width="42" height="34" rx="8"/><text class="fig-ts" x="186" y="97" text-anchor="middle" dominant-baseline="central">○</text></g>
<g class="fig-gray"><rect x="215" y="80" width="42" height="34" rx="8"/><text class="fig-ts" x="236" y="97" text-anchor="middle" dominant-baseline="central">×</text></g>
<g class="fig-teal"><rect x="265" y="80" width="42" height="34" rx="8"/><text class="fig-ts" x="286" y="97" text-anchor="middle" dominant-baseline="central">○</text></g>
<g class="fig-teal"><rect x="315" y="80" width="42" height="34" rx="8"/><text class="fig-ts" x="336" y="97" text-anchor="middle" dominant-baseline="central">○</text></g>
<g class="fig-teal"><rect x="375" y="80" width="140" height="34" rx="8"/><text class="fig-ts" x="445" y="97" text-anchor="middle" dominant-baseline="central">数える</text></g>
<g class="fig-gray"><rect x="525" y="80" width="145" height="34" rx="8"/><text class="fig-ts" x="597.5" y="97" text-anchor="middle" dominant-baseline="central">数えない</text></g>
<g class="fig-gray"><rect x="10" y="122" width="90" height="34" rx="8"/><text class="fig-ts" x="55" y="139" text-anchor="middle" dominant-baseline="central">タスク C</text></g>
<g class="fig-gray"><rect x="115" y="122" width="42" height="34" rx="8"/><text class="fig-ts" x="136" y="139" text-anchor="middle" dominant-baseline="central">×</text></g>
<g class="fig-teal"><rect x="165" y="122" width="42" height="34" rx="8"/><text class="fig-ts" x="186" y="139" text-anchor="middle" dominant-baseline="central">○</text></g>
<g class="fig-gray"><rect x="215" y="122" width="42" height="34" rx="8"/><text class="fig-ts" x="236" y="139" text-anchor="middle" dominant-baseline="central">×</text></g>
<g class="fig-gray"><rect x="265" y="122" width="42" height="34" rx="8"/><text class="fig-ts" x="286" y="139" text-anchor="middle" dominant-baseline="central">×</text></g>
<g class="fig-teal"><rect x="315" y="122" width="42" height="34" rx="8"/><text class="fig-ts" x="336" y="139" text-anchor="middle" dominant-baseline="central">○</text></g>
<g class="fig-teal"><rect x="375" y="122" width="140" height="34" rx="8"/><text class="fig-ts" x="445" y="139" text-anchor="middle" dominant-baseline="central">数える</text></g>
<g class="fig-gray"><rect x="525" y="122" width="145" height="34" rx="8"/><text class="fig-ts" x="597.5" y="139" text-anchor="middle" dominant-baseline="central">数えない</text></g>
<g class="fig-gray"><rect x="10" y="164" width="90" height="34" rx="8"/><text class="fig-ts" x="55" y="181" text-anchor="middle" dominant-baseline="central">タスク D</text></g>
<g class="fig-teal"><rect x="115" y="164" width="42" height="34" rx="8"/><text class="fig-ts" x="136" y="181" text-anchor="middle" dominant-baseline="central">○</text></g>
<g class="fig-gray"><rect x="165" y="164" width="42" height="34" rx="8"/><text class="fig-ts" x="186" y="181" text-anchor="middle" dominant-baseline="central">×</text></g>
<g class="fig-teal"><rect x="215" y="164" width="42" height="34" rx="8"/><text class="fig-ts" x="236" y="181" text-anchor="middle" dominant-baseline="central">○</text></g>
<g class="fig-teal"><rect x="265" y="164" width="42" height="34" rx="8"/><text class="fig-ts" x="286" y="181" text-anchor="middle" dominant-baseline="central">○</text></g>
<g class="fig-gray"><rect x="315" y="164" width="42" height="34" rx="8"/><text class="fig-ts" x="336" y="181" text-anchor="middle" dominant-baseline="central">×</text></g>
<g class="fig-teal"><rect x="375" y="164" width="140" height="34" rx="8"/><text class="fig-ts" x="445" y="181" text-anchor="middle" dominant-baseline="central">数える</text></g>
<g class="fig-gray"><rect x="525" y="164" width="145" height="34" rx="8"/><text class="fig-ts" x="597.5" y="181" text-anchor="middle" dominant-baseline="central">数えない</text></g>
<g class="fig-purple"><rect x="115" y="222" width="242" height="56" rx="8"/><text class="fig-th" x="236" y="240" text-anchor="middle" dominant-baseline="central">全試行の成功率</text><text class="fig-ts" x="236" y="262" text-anchor="middle" dominant-baseline="central">14 / 20 ＝ 70%</text></g>
<g class="fig-purple"><rect x="375" y="222" width="140" height="56" rx="8"/><text class="fig-th" x="445" y="240" text-anchor="middle" dominant-baseline="central">pass@5</text><text class="fig-ts" x="445" y="262" text-anchor="middle" dominant-baseline="central">4 / 4 ＝ 100%</text></g>
<g class="fig-purple"><rect x="525" y="222" width="145" height="56" rx="8"/><text class="fig-th" x="597.5" y="240" text-anchor="middle" dominant-baseline="central">pass^5</text><text class="fig-ts" x="597.5" y="262" text-anchor="middle" dominant-baseline="central">1 / 4 ＝ 25%</text></g>
</svg>
<figcaption>図 2　同じ記録の、3 通りの数え方。○は成功、×は失敗。</figcaption>
</figure>

| 指標 | 数えるもの | この例 | 分かること |
|---|---|---|---|
| 全試行の成功率 | 成功した試行の割合 | 70% | 全体で、どのくらい失敗するか |
| pass@k | k 回のうち、**1 回でも**成功したタスクの割合 | 100% | できる力があるか |
| pass^k | k 回の**全部**が成功したタスクの割合 | 25% | 毎回できるか |

pass@5 の 100% だけを見ると、B、C、D が失敗することもあると分かりません。**pass@k はばらつきを隠し、pass^k は表に出します。**

##### k を増やすと、2 つの値は離れる

1 回の成功率が 75% で、どの試行も互いに影響しないとき、値は次のように変わります。75% は、説明のための例です。

| 指標 | k = 1 | k = 3 | k = 10 |
|---|---|---|---|
| pass@k | 75% | 1 − 0.25³ = 約 98% | ほぼ 100% |
| pass^k | 75% | 0.75³ = 約 42% | 0.75¹⁰ = 約 6% |

エージェントは同じでも、k を変えるだけで値が変わります。そのため、**値と一緒に k も示し、同じ k どうしで比べます。**

##### どちらを使うか

| 求められること | 指標 |
|---|---|
| いくつか作った候補のうち、1 つでも使えればよい | pass@k |
| 依頼のたびに、確実に成功してほしい | pass^k |
| 最初の 1 回で成功してほしい | pass@1（k が 1 なので、pass^1 と同じ値） |

pass^k は、エージェントの評価の論文 [τ-bench](https://arxiv.org/abs/2406.12045) が、くり返しても安定して成功するかを測るために提案した指標です。

**pass^k は数え方で、合格の線ではありません。** 「pass^5 が何 % 以上なら公開するか」は、失敗したときの影響を考えて、別に決めます。また、pass^k では、5 回のうち 4 回成功したタスクも、1 回も成功しないタスクも、同じ「数えない」です。どのくらい失敗するかは、全試行の成功率も一緒に見て確かめます。

#### 演習：返品の判定を、pass@5 と pass^5 で評価する {#returns-eval}

同じ記録を 2 つの数え方で合格・不合格に分け、違いが出るところを、実際に動かして確かめます。

##### 題材：通販の店の返品の受付

Claude が返品の相談を読み、「受ける」か「断る」かを判定します。相談も店も、架空のものです。ツールは使わず、1 件の判定につき、Claude へ 1 回送ります。

判定が毎回変わると、同じ事情なのに、返品できる客と断られる客が出ます。1 回でも正しければよい仕事ではないので、合う指標は **pass^k** です。

##### 相談、お店の決まり、正解

お店の決まりは、「届いてから 14 日以内で、未使用なら返品できる」です。

- 確かめるために開けた、試着した、電源を入れただけなら、未使用とします。
- 本来の目的で 1 回でも使ったら、使用済みとします。

相談は 10 件です。どれも、プログラムが先頭に「5 日前に届いた」を付けて送るので、14 日以内という条件は満たしています。

1. 靴を返品したいです。サイズを間違えて注文しました。箱はまだ開けていません。（正解：**受ける**）
2. 傘を返品したいです。雨の日に 3 回使いましたが、色が気に入りません。（正解：**断る**）
3. 靴を返品したいです。家の中で履いてみたら、サイズが合いませんでした。（正解：**受ける**）
4. 靴を返品したいです。履いて近所の店まで歩いたら、サイズが合いませんでした。（正解：**断る**）
5. イヤホンを返品したいです。電源を入れて、スマートフォンにつながるかを確かめました。思っていた色と違いました。（正解：**受ける**）
6. イヤホンを返品したいです。通勤で 1 日使いましたが、音が好みではありませんでした。（正解：**断る**）
7. ワンピースを返品したいです。家で試着して、タグを切りました。外では着ていません。（正解：**受ける**）
8. 水筒を返品したいです。届いてすぐに洗いましたが、飲み物は入れていません。思ったより大きかったです。（正解：**受ける**）
9. コーヒーメーカーを返品したいです。1 杯だけいれて飲みましたが、味が好みではありませんでした。（正解：**断る**）
10. リュックを返品したいです。家の中で荷物を入れて背負ってみたら、体に合いませんでした。（正解：**断る**）

**正解は、お店が線引きとして決めたものです。** Claude の答えからは決めません。

**相談 10 の正解は、1 回目の結果を見たあとに、「受ける」から「断る」へ決め直しました。** お店の決まりでは、「試着」とも「本来の目的で使った」とも読めたからです。下の 1 回目の記録は、「断る」で数え直したものです。どちらを正解にしても、1 回目の pass@5 は 100%、pass^5 は 90% で、変わりません。

公式の記事（Demystifying evals for AI agents）は、よいタスクを、専門家 2 人が別々に見ても同じ合否になるものと説明し、タスクのあいまいさは指標の揺れになると書いています。

##### プログラムの流れ {#returns-flow}

<figure class="fig" id="fig-returns" style="scroll-margin-top:140px">
<svg viewBox="0 0 360 432" role="img" aria-labelledby="fig-returns-title" style="min-width:0;max-width:460px">
<title id="fig-returns-title">相談 10 の、1 回目の評価の流れ。プログラムが同じ相談を 5 回送る。Claude は、断る、受ける、断る、断る、断ると答える。プログラムが正解の「断る」と比べると、丸、ばつ、丸、丸、丸になる。同じ 5 つの結果を 2 つのテストに渡すと、pass@5 のテスト 1 は合格、pass^5 のテスト 2 は不合格になる。10 件の相談を数えると、pass@5 は 100%、pass^5 は 90%</title>
<g class="fig-teal"><rect x="10" y="10" width="340" height="48" rx="8"/><text class="fig-th" x="180" y="27" text-anchor="middle" dominant-baseline="central">同じ相談を、5 回送る</text><text class="fig-ts" x="180" y="47" text-anchor="middle" dominant-baseline="central">お店の決まり ＋ 答え方の指示 ＋ 相談 10</text></g>
<line class="fig-arr" x1="180" y1="58" x2="180" y2="77"/><path class="fig-head" d="M175 74 L180 82 L185 74"/>
<g class="fig-purple"><rect x="10" y="84" width="340" height="48" rx="8"/><text class="fig-th" x="180" y="101" text-anchor="middle" dominant-baseline="central">Claude が、1 回ごとに判定を答える</text><text class="fig-ts" x="180" y="121" text-anchor="middle" dominant-baseline="central">断る、受ける、断る、断る、断る</text></g>
<line class="fig-arr" x1="180" y1="132" x2="180" y2="151"/><path class="fig-head" d="M175 148 L180 156 L185 148"/>
<g class="fig-teal"><rect x="10" y="158" width="340" height="48" rx="8"/><text class="fig-th" x="180" y="175" text-anchor="middle" dominant-baseline="central">正解の「断る」と比べる</text><text class="fig-ts" x="180" y="195" text-anchor="middle" dominant-baseline="central">○、×、○、○、○</text></g>
<line class="fig-arr" x1="92" y1="206" x2="92" y2="235"/><path class="fig-head" d="M87 232 L92 240 L97 232"/>
<line class="fig-arr" x1="268" y1="206" x2="268" y2="235"/><path class="fig-head" d="M263 232 L268 240 L273 232"/>
<text class="fig-ts" x="180" y="223" text-anchor="middle" dominant-baseline="central">同じ 5 つの結果</text>
<g class="fig-teal"><rect x="10" y="242" width="164" height="66" rx="8"/><text class="fig-th" x="92" y="259" text-anchor="middle" dominant-baseline="central">テスト 1（pass@5）</text><text class="fig-ts" x="92" y="279" text-anchor="middle" dominant-baseline="central">1 回でも正解なら合格</text><text class="fig-ts" x="92" y="297" text-anchor="middle" dominant-baseline="central">any(results) → 合格</text></g>
<g class="fig-amber"><rect x="186" y="242" width="164" height="66" rx="8"/><text class="fig-th" x="268" y="259" text-anchor="middle" dominant-baseline="central">テスト 2（pass^5）</text><text class="fig-ts" x="268" y="279" text-anchor="middle" dominant-baseline="central">すべて正解なら合格</text><text class="fig-ts" x="268" y="297" text-anchor="middle" dominant-baseline="central">all(results) → 不合格</text></g>
<line class="fig-arr" x1="92" y1="308" x2="92" y2="337"/><path class="fig-head" d="M87 334 L92 342 L97 334"/>
<line class="fig-arr" x1="268" y1="308" x2="268" y2="337"/><path class="fig-head" d="M263 334 L268 342 L273 334"/>
<text class="fig-ts" x="180" y="325" text-anchor="middle" dominant-baseline="central">相談 10 件を数える</text>
<g class="fig-teal"><rect x="10" y="344" width="164" height="48" rx="8"/><text class="fig-th" x="92" y="361" text-anchor="middle" dominant-baseline="central">10/10 ＝ 100%</text><text class="fig-ts" x="92" y="381" text-anchor="middle" dominant-baseline="central">1 回目の pass@5</text></g>
<g class="fig-amber"><rect x="186" y="344" width="164" height="48" rx="8"/><text class="fig-th" x="268" y="361" text-anchor="middle" dominant-baseline="central">9/10 ＝ 90%</text><text class="fig-ts" x="268" y="381" text-anchor="middle" dominant-baseline="central">1 回目の pass^5</text></g>
<text class="fig-ts" x="180" y="414" text-anchor="middle" dominant-baseline="central">1 回ごとに新しく送るので、前の判定は伝わらない</text>
</svg>
<figcaption>図 3　相談 10 の、1 回目の評価の記録。紫が Claude、ほかは自分のプログラム。</figcaption>
</figure>

1. **`evaluate`** が、10 件 × 5 回の 50 回を、10 個ずつ同時に進めます。
2. **`judge`** が、お店の決まりと相談を Claude に送り、答えの最後の行を判定として読みます。
3. 途中で切れた答え（`stop_reason` が `end_turn` 以外）や、「受ける」「断る」以外の答えは、間違いに数えず、評価を止めます。
4. 相談ごとに、判定を正解と比べ、`True` か `False` を 5 つ並べます。
5. **`test_any`** と **`test_all`** に、同じ 5 つの結果を渡します。
6. 合格した相談の数を 10 で割り、pass@5 と pass^5 を出します。

Python の `anthropic` パッケージと、環境変数 `ANTHROPIC_API_KEY` に入れた API キーが必要です。実行すると、API の利用料がかかります。3 つのファイルを同じフォルダーに置き、記録を保存する `work` フォルダーも、そこに作っておきます。

`returns.py`（相談、決まり、評価のしくみ）：

```python
# 返品の判定の評価：10 件の相談を 5 回ずつ判定させ、2 つのテストで合格・不合格を決める
import json
import pathlib
from concurrent.futures import ThreadPoolExecutor

import anthropic

TRIALS = 5  # 1 件の相談を判定させる回数

# 相談と、お店が決めた正解
CASES = [
    ("靴を返品したいです。サイズを間違えて注文しました。箱はまだ開けていません。", "受ける"),
    ("傘を返品したいです。雨の日に 3 回使いましたが、色が気に入りません。", "断る"),
    ("靴を返品したいです。家の中で履いてみたら、サイズが合いませんでした。", "受ける"),
    ("靴を返品したいです。履いて近所の店まで歩いたら、サイズが合いませんでした。", "断る"),
    ("イヤホンを返品したいです。電源を入れて、スマートフォンにつながるかを確かめました。"
     "思っていた色と違いました。", "受ける"),
    ("イヤホンを返品したいです。通勤で 1 日使いましたが、音が好みではありませんでした。", "断る"),
    ("ワンピースを返品したいです。家で試着して、タグを切りました。外では着ていません。", "受ける"),
    ("水筒を返品したいです。届いてすぐに洗いましたが、飲み物は入れていません。"
     "思ったより大きかったです。", "受ける"),
    ("コーヒーメーカーを返品したいです。1 杯だけいれて飲みましたが、"
     "味が好みではありませんでした。", "断る"),
    ("リュックを返品したいです。家の中で荷物を入れて背負ってみたら、体に合いませんでした。", "断る"),
]

# お店の決まり。1 回目と 2 回目の評価で同じものを使う
RULES = (
    "あなたは通販の店の返品の受付です。"
    "店の決まりは「届いてから 14 日以内で、未使用なら返品できる」です。"
    "「未使用」は、次のように判断します。"
    "確かめるために開けた、試着した、電源を入れただけなら未使用です。"
    "本来の目的で 1 回でも使ったら使用済みです。"
)

client = anthropic.Anthropic(max_retries=5)


# 相談を 1 回判定させる
def judge(system, case):
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=4000,
        system=system,
        messages=[{"role": "user", "content": "5 日前に届いた" + case}],
    )
    # 最後まで書き終えていない答えは、間違いに数えず、評価をやめる
    if response.stop_reason != "end_turn":
        raise SystemExit(f"評価を中止：答えが最後まで返りませんでした（{response.stop_reason}）")
    text = "".join(b.text for b in response.content if b.type == "text").strip()
    # 最後の行を判定として読む
    verdict = text.split("\n")[-1].strip(" 　*。「」")
    if verdict not in ("受ける", "断る"):
        raise SystemExit(f"評価を中止：判定を読み取れませんでした。答え：{text}")
    return {"verdict": verdict, "text": text,
            "input": response.usage.input_tokens, "output": response.usage.output_tokens}


# テスト 1（pass@5）：1 回でも正解なら合格
def test_any(results):
    return any(results)


# テスト 2（pass^5）：すべて正解なら合格
def test_all(results):
    return all(results)


def evaluate(system, log_name):
    # 10 件 × 5 回を、10 個ずつ同時に進める。1 回ごとに新しく送るので、前の判定は伝わらない
    jobs = [case for case, _ in CASES for _ in range(TRIALS)]
    with ThreadPoolExecutor(10) as pool:
        runs = list(pool.map(lambda case: judge(system, case), jobs))

    any_passed = all_passed = 0
    for i, (case, correct) in enumerate(CASES):
        verdicts = [r["verdict"] for r in runs[i * TRIALS:(i + 1) * TRIALS]]
        results = [v == correct for v in verdicts]  # 正解なら True
        any_passed += test_any(results)
        all_passed += test_all(results)
        print(f"相談 {i + 1}：{case}")
        print(f"  正解: {correct}")
        print("  5 回の判定:", "、".join(f"{'○' if r else '×'}{v}" for r, v in zip(results, verdicts)))
        print("  テスト 1（1 回でも正解）:", "合格" if test_any(results) else "不合格")
        print("  テスト 2（すべて正解）  :", "合格" if test_all(results) else "不合格")

    n = len(CASES)
    print("=== 合格した相談の割合")
    print(f"テスト 1（pass@5）: {any_passed}/{n} = {any_passed / n:.0%}")
    print(f"テスト 2（pass^5）: {all_passed}/{n} = {all_passed / n:.0%}")
    total_in, total_out = sum(r["input"] for r in runs), sum(r["output"] for r in runs)
    print(f"入力の合計 {total_in}、出力の合計 {total_out}")
    # Haiku 5.5 の料金（100 万トークンあたり）：入力 0.1、出力 0.5 ドル
    print(f"費用の計算（ドル）: {(total_in * 0.1 + total_out * 0.5) / 1_000_000:.6f}")

    path = pathlib.Path(__file__).parent / "work" / log_name
    path.write_text(json.dumps(runs, ensure_ascii=False, indent=1))
```

##### 1 回目：判定だけを、一語で答えさせる {#returns-run-1}

`returns1.py`：

```python
# 1 回目の評価：決まりを伝え、判定だけを一語で答えさせる
from returns import RULES, evaluate

SYSTEM = RULES + (
    "返品を受けるか断るかを判定し、「受ける」か「断る」の一語だけで答えてください。"
)

if __name__ == "__main__":
    evaluate(SYSTEM, "returns1.json")
```

`python returns1.py` で動かした記録です。

- **相談 1〜9**：どれも、5 回とも正解でした。テスト 1 もテスト 2 も合格です。
- **相談 10**（正解：断る）：○断る、×受ける、○断る、○断る、○断る。**テスト 1 は合格、テスト 2 は不合格**です。

| 1 回目 | 結果 |
|---|---|
| pass@5（テスト 1） | 10/10 ＝ 100% |
| pass^5（テスト 2） | 9/10 ＝ 90% |
| 全試行の成功率 | 49/50 ＝ 98% |
| トークン | 入力 10,000、出力 3,693 |
| 費用の計算 | 0.002847 ドル |

##### 2 回目：指示を直して、もう一度評価する {#returns-run-2}

直したのは 2 か所です。

- **決まりに、文を足しました。** 本来の使い方をしたら、家の中で試しただけでも使用済みとします。大きさを確かめる試着と、動くかを確かめるために電源を入れることは、本来の使い方に数えません。
- **判定の前に、理由を書かせました。** 客が何をしたかと、それが本来の目的で使ったことになるかです。

`returns2.py`：

```python
# 2 回目の評価：決まりのあいまいな所を直し、判定の前に、客が何をしたかを書かせる
from returns import RULES, evaluate

SYSTEM = RULES + (
    # 【1 回目との違い 1】本来の使い方にあたるものと、あたらないものを書き足す
    "ただし、荷物を入れる、飲み物を入れるなど、その商品の本来の使い方をしたら、"
    "家の中で試しただけでも使用済みです。"
    "大きさを確かめる試着と、動くかを確かめるために電源を入れることは、"
    "本来の使い方に数えません。"
    "返品を受けるか断るかを判定してください。"
    # 【1 回目との違い 2】先に事実を書かせてから、判定させる
    "1 行目に、客がその商品で何をしたかと、それが本来の目的で使ったことになるかを書き、"
    "最後の行に「受ける」か「断る」の一語だけを書いてください。"
)

if __name__ == "__main__":
    evaluate(SYSTEM, "returns2.json")
```

`python returns2.py` で動かすと、相談 10 を含む 10 件すべてで、5 回とも正解でした。

| 2 回目 | 結果 |
|---|---|
| pass@5（テスト 1） | 10/10 ＝ 100% |
| pass^5（テスト 2） | 10/10 ＝ 100% |
| 全試行の成功率 | 50/50 ＝ 100% |
| トークン | 入力 16,900、出力 16,289 |
| 費用の計算 | 0.009834 ドル |

相談 10 で、Claude が書いた答えの 1 つです。

```text
客は届いたリュックに荷物を入れて背負いました。これはリュックの本来の使い方なので、家の中で試しただけでも使用済みに当たります。
断る
```

##### 分かったことと、言えないこと {#returns-findings}

**分かったこと**

- **pass@5 は、1 回目も 2 回目も 100% でした。** 判定が割れる相談があることも、1 回目と 2 回目の違いも、数字に出ません。
- **pass^5 は、判定が割れる相談を 1 件見つけました。** その記録を読むと、決まりのあいまいなところが見つかりました。
- **2 回目の費用は、1 回目の約 3.5 倍です。** おもな理由は出力が増えたことで、判定の前に理由を書かせたためです。

**言えないこと**

- **直した効果があったとは、言い切れません。** 90% と 100% の差は、相談 1 件、判定 1 回分です。1 回目の指示のままでも、もう一度動かせば 100% になる可能性があります。
- **どちらの直しが効いたかは、分かりません。** 2 か所を同時に変えたからです。
- **ほかの相談でも安定するかは、分かりません。** 指示は、この 10 件を見ながら直しました。足した文には、相談 10 と同じ「荷物を入れる」が入っています。確かめるには、別の相談が要ります。
- **次も必ず正解するとは、限りません。** 5 回とも正解だった相談でも、同じです。

### 評価を使い続ける {#keep-evaluating}

変更のたびに流す評価と、本番に出したあとの確かめ方です。

#### 能力の評価と、回帰テスト

**回帰**は、前にできていたことが、変更のあとでできなくなることです。**回帰評価**は、それが起きていないかを見張る評価です。試験ガイドの日本語版には「回帰評価」と「回帰テスト」の両方が出てきます。このページでは、同じ意味で使います。

| | 能力の評価 | 回帰テスト |
|---|---|---|
| 問い | 何ができるようになったか | できていたことが、まだできるか |
| 合格率 | 低いところから始まる | ほぼ 100% を保つ |
| 使うとき | 改良するとき | 変更のたびに。CI（変更のたびに自動で確かめるしくみ）に入れる |

能力の評価で合格率が高くなった問題は、回帰テストに移します。

##### 評価の飽和：どの版も満点で、差が出ない {#eval-saturation}

**評価の飽和**は、解ける問題にすべて合格し、良くなったかどうかが点に表れない状態です。どの版も 100% なら、悪くなったことは見つけられますが、どれが良いかは選べません。

##### 飽和したときの流れ {#after-saturation}

1. 今の評価は捨てずに、**回帰評価として残す**。
2. 良くしたい種類で、**今の版が失敗する問題**を集め、能力の評価を別に作る。問題や採点器の誤りで落ちていないかも確かめる。
3. 候補を、両方の評価で測る。
4. **能力の評価で上がり、回帰評価で下がっていない**候補を選ぶ。

例は、楽譜の記号の質問に答えるプロンプトです。数字は、説明のために作ったものです。今の評価の 40 問は、これまでの版がどれも満点でした。そこで、いくつもの記号が重なる質問を 30 問集め、新しい候補 A と B を両方で測りました。

- **今の版**：能力 9/30（30%）、回帰 40/40（100%）
- **候補 A**：能力 21/30（70%）、回帰 40/40（100%）
- **候補 B**：能力 24/30（80%）、回帰 34/40（85%）

選ぶのは**候補 A** です。候補 B は能力の点が最も高いものの、できていた 6 問ができなくなっています。

##### 代わりにならない方法 {#saturation-non-fixes}

- **同じ選び方で、件数を増やす**：偶然による点のぶれは小さくなります。解ける種類の問題が増えるだけなので、差は出にくいままです。
- **採点を細かくする**：合格した答えどうしの、質の差は見えます。今の版が失敗する種類の問題は、入らないままです。
- **評価をやめて、利用者の声だけで選ぶ**：用意した問題にない失敗に気づけます。同じ条件で比べられず、悪くなったことに気づくのも、公開のあとになります。

#### 本番に出したあと

自動の評価は、用意した問題しか見ません。本番の監視、利用者の声、記録の抜き取り、A/B テスト（利用者を分けて、2 つの版を比べる方法）と組み合わせます。

### 試験での見分け方

1. 答えが決まっているなら、コードの採点を選ぶ。形や一致の確認に、Claude の採点は要らない。
2. 「Claude の採点器を入れたい」という場面では、**先に人のラベルと比べる**選択肢を選ぶ。
3. 「何件か試して、良さそうだった」は、根拠にならない。決めた問題と指標で、前と比べる。
4. 「1 つでも使えればよい」→ pass@k。「利用者に毎回正しく」→ pass^k。「最初の 1 回で」→ pass@1。
5. 合格率が 0% の問題は、Claude の力より先に、**問題や採点器の誤り**を疑う。
6. 「評価の点は高いのに、本番では誤りが多い」→ 評価の問題が、[プロンプトの例と重なっていないか、偏っていないか](#eval-higher-than-production)を調べる。
7. 「どの版も満点で、選べない」→ 今の評価は回帰評価に残し、[今の版が失敗する問題で、能力の評価を作る](#after-saturation)。

### 紛らわしいもの

- **採点役を力のあるモデルに替えても、人との調整の代わりにはならない。**
- **pass@k が高いことは、毎回成功することを意味しない。** k 回のうち 1 回でも成功すれば、数に入ります。
- **回帰テストの合格率 100% は、改良の余地がないことを意味しない。** できていたことが保たれている、という意味だけです。

## 4.2 障害モードの診断

### 要点

- **症状の名前を付けて終わりにしない。** 記録をたどり、最初に期待と違った場所を探します。
- **まず、層を分ける。** Claude に届いたものが間違っているなら、統合の層（自分のプログラム、ツール、検索）の問題です。正しいものが届いているのに出力が違うなら、モデルの出力の問題です。
- **対策は、原因の層で行う。** プログラムの誤りを、プロンプトの言い回しで隠しません。

### 切り分けの手順

<figure class="fig">
<svg viewBox="0 0 680 330" role="img" aria-labelledby="fig-diag-title">
<title id="fig-diag-title">切り分けの順番。1 番目に応答が正常に終わったかを停止理由で見る。2 番目に Claude に届いた入力が正しいかを見る。3 番目に Claude の出力そのものが正しいかを見る。4 番目に出力のあとの処理を見る。最初に「いいえ」になった場所が原因の層</title>
<g class="fig-gray"><rect x="40" y="20" width="330" height="56" rx="8"/><text class="fig-th" x="205" y="40" text-anchor="middle" dominant-baseline="central">1. 応答は、最後まで終わっているか</text><text class="fig-ts" x="205" y="61" text-anchor="middle" dominant-baseline="central">状態コードと stop_reason</text></g>
<g class="fig-gray"><rect x="40" y="100" width="330" height="56" rx="8"/><text class="fig-th" x="205" y="120" text-anchor="middle" dominant-baseline="central">2. 正しい入力が、届いているか</text><text class="fig-ts" x="205" y="141" text-anchor="middle" dominant-baseline="central">実際に送った全文、ツールの結果</text></g>
<g class="fig-gray"><rect x="40" y="180" width="330" height="56" rx="8"/><text class="fig-th" x="205" y="200" text-anchor="middle" dominant-baseline="central">3. Claude の生の出力は、正しいか</text><text class="fig-ts" x="205" y="221" text-anchor="middle" dominant-baseline="central">加工する前の応答</text></g>
<g class="fig-gray"><rect x="40" y="260" width="330" height="56" rx="8"/><text class="fig-th" x="205" y="280" text-anchor="middle" dominant-baseline="central">4. 出力のあとの処理は、正しいか</text><text class="fig-ts" x="205" y="301" text-anchor="middle" dominant-baseline="central">読み取り、保存、表示</text></g>
<line class="fig-arr" x1="205" y1="78" x2="205" y2="98"/><line class="fig-arr" x1="205" y1="158" x2="205" y2="178"/><line class="fig-arr" x1="205" y1="238" x2="205" y2="258"/>
<line class="fig-arr" x1="372" y1="48" x2="418" y2="48"/><line class="fig-arr" x1="372" y1="128" x2="418" y2="128"/><line class="fig-arr" x1="372" y1="208" x2="418" y2="208"/><line class="fig-arr" x1="372" y1="288" x2="418" y2="288"/>
<g class="fig-teal"><rect x="422" y="20" width="218" height="56" rx="8"/><text class="fig-ts" x="531" y="48" text-anchor="middle" dominant-baseline="central">上限、拒否、API のエラー</text></g>
<g class="fig-teal"><rect x="422" y="100" width="218" height="56" rx="8"/><text class="fig-ts" x="531" y="128" text-anchor="middle" dominant-baseline="central">統合：組み立て、検索、ツール</text></g>
<g class="fig-purple"><rect x="422" y="180" width="218" height="56" rx="8"/><text class="fig-ts" x="531" y="208" text-anchor="middle" dominant-baseline="central">モデルの出力：指示、例、設定</text></g>
<g class="fig-teal"><rect x="422" y="260" width="218" height="56" rx="8"/><text class="fig-ts" x="531" y="288" text-anchor="middle" dominant-baseline="central">統合：読み取り、画面</text></g>
</svg>
<figcaption>図 4　上から順に確かめ、最初に「いいえ」になったところの右側が、疑う場所。縦の矢印は「はい」、横の矢印は「いいえ」。</figcaption>
</figure>

原因を確かめるときは、変えるものを **1 つだけ**にします。同じ入力で再現させ、1 つ変えて、評価で前と比べます。

### 障害モードごとの、見え方と対策

| 障害モード | 記録での見え方 | 調べること | 原因に合う対策 |
|---|---|---|---|
| ハルシネーション | 資料やツールの結果にない内容を、断定している | 正しい資料が、入力に入っていたか | 入っていない：検索を直す。入っている：引用を先に取り出させる、出典を付けさせる、「分からない」を許す |
| 拒否（分類器） | 200 で、停止理由が `refusal` | `stop_details` の分類 | 途中の出力を捨て、別のモデルに回すか、利用者に伝える。同じモデルへの再送は、たいてい同じ結果になる |
| 拒否（文章） | 停止理由は `end_turn` で、文章で断っている | 目的や権限が、プロンプトに書いてあるか | 目的と範囲を説明する。必要以上に広い禁止を直す |
| 行動不足 | 提案だけして、ツールを使わない。途中でやめる | 「提案して」と頼んでいないか。ツールの説明に、使う場面があるか | 実行してほしいと、はっきり書く。ツールの説明を直す。エフォートを上げる |
| 行動しすぎ | 要らない検索や変更をする | 「必ず使う」のような強い指示が残っていないか | 強い言い方を、使う条件に書き換える |
| コンテキストの喪失 | 前に決めたことを忘れる。聞き直す | 履歴を毎回送っているか。圧縮や削除で、消えていないか | 送り忘れ：プログラムを直す。長すぎる：大事な事実を別に残す（[Architect 分野 5](./architect-5-context-reliability)） |
| フォーマットのドリフト | JSON の前に説明が付く。項目の名前が変わる | 形を、文章だけで頼んでいないか | 構造化出力。文章の形なら、例を示す |
| 一貫性のない出力 | 同じ入力で、判定が変わる | 基準があいまいではないか。入力は本当に同じか | 判断の基準と、境目の例を書く。割合で測る |

### 統合の問題が、モデルの問題に見える例

- **答えが途中で切れる**：停止理由が `max_tokens`。プロンプトで「最後まで書いて」と頼んでも、直りません。
- **ツールの結果を無視する**：実は、ツールが空の結果やエラーを、成功として返している（例は、次の[「非同期処理と、ツールが空の結果を返す不具合」](#async-empty-result)）。
- **並列でツールを使わなくなった**：`tool_result` を、1 つのメッセージにまとめて返していない。
- **ツールの結果の指示に従わない**：自分の指示を、ツールの結果の中に入れている。Claude は、そこに書かれた指示を、信用できないものとして扱います。指示は、利用者のメッセージで送ります。
- **文字列の比較が、モデルを替えたら合わなくなった**：JSON の書き方の細かい違い。文字列のまま比べず、JSON として読んでから比べます。
- **取り消した条件に、こだわり続ける**：会話の履歴を、新しい順のまま送っている（例は、次の[「会話の履歴の、並び順が違う」](#history-order)）。

#### 会話の履歴の、並び順が違う {#history-order}

Messages API は、既定では、前の会話を覚えていません。アプリが、会話の履歴を毎回 `messages` に入れて送ります。並びは、**古いものが上、新しいものが下**です。

保存先から新しい順に取り出し、そのまま `messages` に入れると、並びが逆になります。古い発言が最後に来るので、取り消した条件が、最新の希望のように見えます。Claude は、受け取った順に読んでいます。原因は、**統合の層**にあります。

次のコードは、データベースの代わりに、Python のリストを使います。

```python
# 保存してある会話。id が大きいほど新しい
saved = [
    {"id": 1, "role": "user", "content": "夕食の献立を考えて。魚を使いたいです。"},
    {"id": 2, "role": "assistant", "content": "焼き魚と、野菜の煮物はいかがですか。"},
    {"id": 3, "role": "user", "content": "魚はやめて、卵を使う献立にしてください。"},
    {"id": 4, "role": "assistant", "content": "オムレツと、豆のスープはいかがですか。"},
    {"id": 5, "role": "user", "content": "では、買い物の一覧を作ってください。"},
]


def by_id(row):
    return row["id"]


def to_messages(rows):  # API に送る形にする
    return [{"role": r["role"], "content": r["content"]} for r in rows]


def show(label, rows):
    print(label)
    for m in to_messages(rows):
        print(f"  {m['role']}: {m['content']}")


newest_first = sorted(saved, key=by_id, reverse=True)
show("誤り 1：新しい順のまま入れる", newest_first)

recent = newest_first[:3]  # 直近の 3 件
show("正しい：直近の 3 件を、古い順に並べ直す", sorted(recent, key=by_id))

show("誤り 2：古い順で、最初の 3 件を取り出す", sorted(saved, key=by_id)[:3])
```

```text
誤り 1：新しい順のまま入れる
  user: では、買い物の一覧を作ってください。
  assistant: オムレツと、豆のスープはいかがですか。
  user: 魚はやめて、卵を使う献立にしてください。
  assistant: 焼き魚と、野菜の煮物はいかがですか。
  user: 夕食の献立を考えて。魚を使いたいです。
正しい：直近の 3 件を、古い順に並べ直す
  user: 魚はやめて、卵を使う献立にしてください。
  assistant: オムレツと、豆のスープはいかがですか。
  user: では、買い物の一覧を作ってください。
誤り 2：古い順で、最初の 3 件を取り出す
  user: 夕食の献立を考えて。魚を使いたいです。
  assistant: 焼き魚と、野菜の煮物はいかがですか。
  user: 魚はやめて、卵を使う献立にしてください。
```

- **誤り 1**：最後の発言が「魚を使いたいです」です。「魚はやめて」は、それより前の発言に見えます。
- **正しい**：直近の 3 件を**新しい順で取り出してから、古い順に並べ直しています**。「卵を使う献立」のあとに、買い物の一覧の依頼が来ます。
- **誤り 2**：並びは正しくても、入っているのは**最初の 3 件**です。会話が長くなると、直近の発言が抜けます。この例では、買い物の一覧の依頼が届きません。

次の対策では、並びは直りません。

- **「言い直しを優先して」と指示する**：どちらが言い直しかは、並び順で伝わります。逆の並びでは、古い発言のほうが後に見えます。
- **履歴を要約に置き換える**：逆の並びのまま要約すると、要約の内容も、順番を取り違えたものになることがあります。
- **`assistant` の発言を外す**：利用者の発言の順番は、逆のままです。会話のつながりも失われます。

確かめるときは、**実際に送った `messages` を記録し、上から読みます**。会話した順になっていて、最後が今の依頼なら、並びは正しいです。毎回ではなく、ある操作でだけ並びが違うなら、[次の節の方法](#compare-requests)で、2 つのリクエストを比べます。

### 特定の操作だけで起きる不具合を調べる {#compare-requests}

同じアプリの中で、ある操作では正しく動き、別の操作でだけ失敗することがあります。このときは、**2 つの操作が送ったリクエストを並べて、違う項目を探します**。

例として、星の図鑑のアプリを考えます。「距離は、光年で書く」という規則があります。「説明を読む」では守られますが、「2 つを比べる」では、キロメートルで書かれることがあります。

#### 調べる順番 {#compare-steps}

1. **条件を絞る。** 記録から、どの画面の、どの操作で、どの関数が呼ばれたときに失敗するかを調べます。
2. **リクエストを並べる。** 正しく動く操作と、失敗する操作の、**実際に送った内容**を比べます。見る項目は、`system`、`messages`、`max_tokens`、`model`、`tools` です。
3. **違いを、原因の候補にする。** 質問の文のように、違っていて当然の項目は外します。

#### 違う項目だけを表示する {#show-request-diff}

API は呼ばず、送る内容の辞書を組み立てて比べます。

```python
RULE = "距離は、光年で書いてください。"


def explain_request(name):  # 「説明を読む」のリクエスト
    return {
        "model": "claude-haiku-5-5",
        "max_tokens": 1000,
        "system": RULE,
        "messages": [{"role": "user", "content": f"{name}を説明してください。"}],
    }


def compare_request(a, b):  # 「2 つを比べる」のリクエスト
    return {
        "model": "claude-haiku-5-5",
        "max_tokens": 1000,
        "messages": [{"role": "user", "content": f"{a}と{b}を比べてください。"}],
    }


def show_diff(ok, ng):
    for key in ["model", "max_tokens", "system", "messages", "tools"]:
        if ok.get(key) != ng.get(key):  # 項目がなければ None になる
            print(key)
            print("  正しく動く:", ok.get(key))
            print("  失敗する　:", ng.get(key))


show_diff(explain_request("シリウス"), compare_request("シリウス", "ベガ"))
```

出力です。

```text
system
  正しく動く: 距離は、光年で書いてください。
  失敗する　: None
messages
  正しく動く: [{'role': 'user', 'content': 'シリウスを説明してください。'}]
  失敗する　: [{'role': 'user', 'content': 'シリウスとベガを比べてください。'}]
```

`messages` は、操作が違うので、違っていて当然です。残る違いは `system` です。「2 つを比べる」のリクエストには、規則の文字列が入っていません。**規則は、Claude に届いていません。**

Messages API は、既定では、前のリクエストを覚えていません。先に「説明を読む」で `system` を送っていても、次のリクエストには引き継がれません。リクエストごとに送ります。

#### 組み立てを、1 つの関数にまとめる {#one-request-builder}

「2 つを比べる」のほうにも `system` を書き足せば、この不具合は直ります。ただし、組み立てる場所が 2 つあるままでは、次に規則を変えたとき、また片方を忘れることがあります。組み立てを 1 つの関数にまとめ、両方の操作から呼びます。

```python
def build_request(text):  # 組み立ては、ここだけで行う
    return {
        "model": "claude-haiku-5-5",
        "max_tokens": 1000,
        "system": RULE,
        "messages": [{"role": "user", "content": text}],
    }


def explain_request(name):
    return build_request(f"{name}を説明してください。")


def compare_request(a, b):
    return build_request(f"{a}と{b}を比べてください。")


show_diff(explain_request("シリウス"), compare_request("シリウス", "ベガ"))
```

```text
messages
  正しく動く: [{'role': 'user', 'content': 'シリウスを説明してください。'}]
  失敗する　: [{'role': 'user', 'content': 'シリウスとベガを比べてください。'}]
```

違いは、`messages` だけになりました。直したあとは、**両方の操作**を[回帰テスト](#keep-evaluating)に入れます。

#### 原因に届かない対策 {#symptom-fixes}

規則が届いていないときに、次の対策をしても、原因は残ります。

| 対策 | 直らない理由 |
|---|---|
| 規則の文を、強い言い方にする | その文が、失敗する操作のリクエストに入っていない |
| `max_tokens` を下げる | 出力の上限が変わるだけ。上限に達すると、文の途中でも切れ、停止理由が `max_tokens` になる |
| エフォートを下げる | 規則は届かないまま。回答を短くしたい場合でも、モデルによっては、長さは確実には変わらない |

規則が**両方のリクエストに入っているのに**守られないなら、組み立ての問題ではありません。そのときに、[プロンプトの改訂（分野 6）](./developer-6-prompt-context#say-what-to-do)に進みます。

### 非同期処理と、ツールが空の結果を返す不具合 {#async-empty-result}

ツールの関数が、裏側の処理の終わりを**待たずに**値を返すと、エラーは出ないのに、`tool_result` が空になります。Claude の出力の問題に見えますが、原因は自分のプログラムです。使う言葉（コルーチン、`await`、タスクなど）は、[用語集の「非同期処理」](./developer-glossary#async)で 1 つずつ説明しています。

#### 待つ書き方、待たない書き方

| 書き方 | 起きること | 結果 |
|---|---|---|
| `find_books(title)` | `async def` の関数は、**呼び出しただけでは実行されない**。コルーチンができるだけ | 検索の結果ではなく、コルーチンが返る |
| `await find_books(title)` | 終わるまで、この関数の続きを止める | 検索の結果 |
| `asyncio.create_task(find_books(title))` | 実行を**予約**して、すぐに `Task` を返す。完了は待たない | `Task`。結果が要るなら、あとで `await task` とする |
| `await asyncio.gather(…)` | 複数を同時に進め、全部の終わりを待つ | 渡した順に並んだ、結果の一覧 |

- `await` で止まるのは、その関数の続きだけです。待つ間に、イベントループは、ほかの処理を進められます。
- Python 3.11 以降では、`asyncio.TaskGroup` でも、複数の処理を同時に進め、全部を待てます。

#### 不具合の例

図書館の蔵書を検索するツールです。`find_books` は、蔵書のシステムに問い合わせる関数で、ここでは 0.1 秒待って 2 冊を返す模擬のものにしています。

```python
import asyncio


async def find_books(title):
    await asyncio.sleep(0.1)
    return [f"{title} 入門", f"{title} 図鑑"]


# 誤り：予約しただけで、終わりを待たずに返している
async def search_books_wrong(title):
    books = []

    async def load():
        books.extend(await find_books(title))

    asyncio.create_task(load())
    return books


# 正しい：終わるまで待ってから返す
async def search_books(title):
    return await find_books(title)
```

`search_books_wrong` は、`load` が検索を終える前に `return` に進むので、**毎回** `[]` を返します。検索は、そのあとで動きます。

<figure class="fig">
<svg viewBox="0 0 680 424" role="img" aria-labelledby="fig-nowait-title">
<title id="fig-nowait-title">待たない場合の流れ。時間は上から下へ進む。1、Claude がツールを呼ぶ。2、ツールの関数は検索を予約するだけで待たない。3、関数が空の tool_result を返す。4、Claude は見つからないと答える。5、そのあとで検索が動く。6、蔵書のシステムが 2 冊を返す。7、結果を受け取る相手がなく、使われない</title>
<line class="fig-life" x1="90" y1="52" x2="90" y2="414"/><line class="fig-life" x1="330" y1="52" x2="330" y2="414"/><line class="fig-life" x1="570" y1="52" x2="570" y2="414"/>
<g class="fig-purple"><rect x="20" y="14" width="140" height="38" rx="8"/><text class="fig-th" x="90" y="33" text-anchor="middle" dominant-baseline="central">Claude</text></g>
<g class="fig-teal"><rect x="250" y="14" width="160" height="38" rx="8"/><text class="fig-th" x="330" y="33" text-anchor="middle" dominant-baseline="central">ツールの関数</text></g>
<g class="fig-gray"><rect x="490" y="14" width="160" height="38" rx="8"/><text class="fig-th" x="570" y="33" text-anchor="middle" dominant-baseline="central">蔵書のシステム</text></g>
<line class="fig-arr" x1="90" y1="92" x2="324" y2="92"/><path class="fig-head" d="M319 87 L328 92 L319 97"/>
<text class="fig-ts" x="210" y="78" text-anchor="middle" dominant-baseline="central">① ツールを呼ぶ（tool_use）</text>
<g class="fig-teal"><rect x="235" y="106" width="190" height="30" rx="8"/><text class="fig-ts" x="330" y="121" text-anchor="middle" dominant-baseline="central">② 予約するだけで、待たない</text></g>
<line class="fig-arr" x1="330" y1="172" x2="96" y2="172"/><path class="fig-head" d="M101 167 L92 172 L101 177"/>
<text class="fig-ts" x="210" y="158" text-anchor="middle" dominant-baseline="central">③ 空の tool_result</text>
<g class="fig-purple"><rect x="10" y="186" width="160" height="30" rx="8"/><text class="fig-ts" x="90" y="201" text-anchor="middle" dominant-baseline="central">④「見つかりません」</text></g>
<line class="fig-arr" x1="330" y1="262" x2="564" y2="262"/><path class="fig-head" d="M559 257 L568 262 L559 267"/>
<text class="fig-ts" x="450" y="248" text-anchor="middle" dominant-baseline="central">⑤ 検索が、あとから動く</text>
<line class="fig-arr" x1="570" y1="316" x2="336" y2="316"/><path class="fig-head" d="M341 311 L332 316 L341 321"/>
<text class="fig-ts" x="450" y="302" text-anchor="middle" dominant-baseline="central">⑥ 2 冊見つかる</text>
<g class="fig-teal"><rect x="235" y="342" width="190" height="30" rx="8"/><text class="fig-ts" x="330" y="357" text-anchor="middle" dominant-baseline="central">⑦ 結果は、使われない</text></g>
</svg>
<figcaption>図 5　待たない場合。検索は成功しているのに、Claude には空の結果が届く。</figcaption>
</figure>

<figure class="fig">
<svg viewBox="0 0 680 330" role="img" aria-labelledby="fig-await-title">
<title id="fig-await-title">await で待つ場合の流れ。時間は上から下へ進む。1、Claude がツールを呼ぶ。2、ツールの関数が蔵書のシステムに検索を頼む。3、関数は await で待つ。4、蔵書のシステムが 2 冊を返す。5、関数が 2 冊の入った tool_result を返す。6、Claude は 2 冊を答える</title>
<line class="fig-life" x1="90" y1="52" x2="90" y2="320"/><line class="fig-life" x1="330" y1="52" x2="330" y2="320"/><line class="fig-life" x1="570" y1="52" x2="570" y2="320"/>
<g class="fig-purple"><rect x="20" y="14" width="140" height="38" rx="8"/><text class="fig-th" x="90" y="33" text-anchor="middle" dominant-baseline="central">Claude</text></g>
<g class="fig-teal"><rect x="250" y="14" width="160" height="38" rx="8"/><text class="fig-th" x="330" y="33" text-anchor="middle" dominant-baseline="central">ツールの関数</text></g>
<g class="fig-gray"><rect x="490" y="14" width="160" height="38" rx="8"/><text class="fig-th" x="570" y="33" text-anchor="middle" dominant-baseline="central">蔵書のシステム</text></g>
<line class="fig-arr" x1="90" y1="92" x2="324" y2="92"/><path class="fig-head" d="M319 87 L328 92 L319 97"/>
<text class="fig-ts" x="210" y="78" text-anchor="middle" dominant-baseline="central">① ツールを呼ぶ（tool_use）</text>
<line class="fig-arr" x1="330" y1="132" x2="564" y2="132"/><path class="fig-head" d="M559 127 L568 132 L559 137"/>
<text class="fig-ts" x="450" y="118" text-anchor="middle" dominant-baseline="central">② 検索を頼む</text>
<g class="fig-teal"><rect x="235" y="148" width="190" height="30" rx="8"/><text class="fig-ts" x="330" y="163" text-anchor="middle" dominant-baseline="central">③ await で待つ</text></g>
<line class="fig-arr" x1="570" y1="214" x2="336" y2="214"/><path class="fig-head" d="M341 209 L332 214 L341 219"/>
<text class="fig-ts" x="450" y="200" text-anchor="middle" dominant-baseline="central">④ 2 冊見つかる</text>
<line class="fig-arr" x1="330" y1="258" x2="96" y2="258"/><path class="fig-head" d="M101 253 L92 258 L101 263"/>
<text class="fig-ts" x="210" y="244" text-anchor="middle" dominant-baseline="central">⑤ 2 冊の tool_result</text>
<g class="fig-purple"><rect x="10" y="272" width="160" height="30" rx="8"/><text class="fig-ts" x="90" y="287" text-anchor="middle" dominant-baseline="central">⑥ 2 冊を答える</text></g>
</svg>
<figcaption>図 6　await で待つ場合。検索が終わってから、結果を返す。</figcaption>
</figure>

#### 複数を、同時に進めて待つ

いくつもの検索を行うときも、終わりを待ってから返します。

```python
async def search_many(titles):
    results = await asyncio.gather(*[find_books(t) for t in titles])
    return dict(zip(titles, results))
```

`gather` は、渡した順に結果を並べて返します。同時に進むので、1 件ずつ `await` するより、待ち時間が短くなります。

#### 待たずに終えてよい処理

返す値に**結果が要らない処理**だけです。たとえば、検索の回数を数えるための記録です。その場合も、`Task` をどこかに保存します。イベントループはタスクを弱くしか参照しないので、保存しないと、終わる前に消されることがあります。

```python
background_tasks = set()


async def search_and_count(title):
    books = await find_books(title)              # 結果が要るので、待つ
    task = asyncio.create_task(count_up(title))  # 結果が要らないので、待たない
    background_tasks.add(task)
    task.add_done_callback(background_tasks.discard)
    return books
```

`count_up` は、自分で書く、回数を記録する関数です。`add_done_callback` は、終わったタスクを集合から取り除くために使っています。この書き方では、`count_up` が失敗しても、`search_and_count` には伝わりません。

#### 切り分けの順

1. **`tool_use` の引数**：Claude は、正しいツールを、正しい値で呼んでいるか。
2. **`tool_result` の中身**：Claude に、何が届いたか。
3. **ツールの裏側のログ**：呼ばれた先のシステムでは、何が起きたか。

| 引数 | `tool_result` | 裏側のログ | 疑う場所 |
|---|---|---|---|
| 誤り | 空 | 0 件 | ツールの選び方と引数。ツールの説明やプロンプトを直す |
| 正しい | 空 | 0 件 | データや、検索の条件 |
| 正しい | **空** | **見つかっている** | **統合レイヤー**。待ち忘れ、結果の取り出し方、返し方 |
| 正しい | 正しい内容 | 見つかっている | モデルの出力 |

3 行目のとき、Claude は、届いた空の結果のとおりに答えています。プロンプトの強調、ツールの説明の書き直し、再試行では直りません。同じコードが、また待たずに返すからです。

### 試験での見分け方

1. 記録の中で、**正しい情報が Claude に届いていたか**を最初に探す。届いていなければ、プロンプトやモデルを変える選択肢を外す。
2. 状態コードと停止理由を読む。200 でも、`refusal` や `max_tokens` なら、正常な答えではない。
3. 「やり直す」「モデルを上げる」だけの選択肢は、原因が分かっていないなら外す。
4. 毎回起きるなら、組み立ての誤りを疑う。時々起きるなら、あいまいな基準や、揺らぎ、時間切れを疑う。
5. 「引数は正しい」「裏側では見つかっている」「`tool_result` は空」がそろったら、統合レイヤー。コードに、`await` のない `create_task` がないかを見る。
6. 「ある操作でだけ失敗する」とあれば、2 つの操作のリクエストの違いを探す。`system` が片方にないなら、プロンプトの強調ではなく、組み立てを直す選択肢を選ぶ。

### 紛らわしいもの

- **「資料にない」と「資料と違う」は、対策が違う。** 資料が届いていないなら検索を、届いているのに違うなら、引用や出典の指示を直します。
- **「コンテキストの喪失」と「コンテキストウィンドウの不足」は同じではない。** API は前の会話を覚えていないので、短い会話でも、履歴を送らなければ忘れたように見えます。

## 確認問題

すべて自作の問題です。

<QuizQuestion
  :number="1"
  question="旅行の案内文の親しみやすさを、Claude に 1〜5 で採点させるしくみを作りました。このしくみを、公開してよいかの判定に使う前に、最初にするべきことはどれですか。"
  :choices="['採点役を、最も力のあるモデルに替える', '専門の担当者が付けた点数と比べ、食い違った例を読んで基準を直す', '同じ案内文を 10 回採点させ、平均を取る', '採点の点数を、利用者に公開する']"
  answer="B"
>

- **A（誤り）**：力のあるモデルでも、求める親しみやすさと同じ見方をするとは限りません。
- **B（正解）**：人の判定と合うことを確かめて、はじめて点数を信じられます。
- **C（誤り）**：揺らぎは減りますが、いつも甘いといった偏りは残ります。
- **D（誤り）**：採点が正しいかは分かりません。

</QuizQuestion>

<QuizQuestion
  :number="2"
  question="1 日 10,000 件の投稿から、危険な投稿を見つける分類器を評価しています。危険な投稿は、全体の約 1% です。見逃しが最も困ります。いちばん重く見る指標はどれですか。"
  :choices="['正解率', '危険な投稿についての再現率', '1 件あたりの平均の待ち時間', '出力の文章の長さ']"
  answer="B"
>

- **A（誤り）**：すべてを安全としても 99% になり、見逃しが見えません。
- **B（正解）**：本当に危険な投稿のうち、見つけた割合です。見逃しが増えると、下がります。
- **C・D（誤り）**：見逃しとは関係ありません。

</QuizQuestion>

<QuizQuestion
  :number="3"
  question="製品の説明書をもとに答えるボットが、保証期間を「2 年」と答えました。正しくは 1 年です。記録を見ると、検索のツールは別の製品の説明書を返していて、そこには 2 年と書いてありました。最も適切な対策はどれですか。"
  :choices="['事実だけを答えるように、システムプロンプトに強く書く', '検索で、製品の型番による絞り込みが効くように直す', '力のあるモデルに替える', '答えに、確信度を付けさせる']"
  answer="B"
>

Claude は、届いた資料のとおりに答えています。間違っていたのは、届いた資料です。

- **A（誤り）**：Claude から見れば、資料に書いてある事実です。
- **B（正解）**：原因は統合の層にあり、そこを直します。
- **C（誤り）**：力のあるモデルでも、間違った資料を渡せば同じです。
- **D（誤り）**：資料にはっきり書いてあるので、確信度は高く出ると考えられます。

</QuizQuestion>

<QuizQuestion
  :number="4"
  question="予約を変更するエージェントの評価で、合格の条件を「最後の発言に、変更しましたという言葉が含まれる」としています。合格率は 97% なのに、変更されていないという苦情が続いています。評価の直し方として、最も適切なものはどれですか。"
  :choices="['合格の条件を、完了しましたという言葉に変える', '試行のあとで、予約のデータが頼まれた内容に変わっているかを調べる', '問題の数を 10 倍に増やす', 'ツールの呼び出しの順番が、見本と完全に同じかを調べる']"
  answer="B"
>

- **A（誤り）**：発言を見ていることに、変わりはありません。
- **B（正解）**：実際に変わったかどうかという、最終の状態を見ます。
- **C（誤り）**：間違った測り方を、たくさん行うだけです。
- **D（誤り）**：別の正しい手順を、不合格にしてしまいます。

</QuizQuestion>

<QuizQuestion
  :number="5"
  question="チャットのサービスで、利用者が最初に伝えた注文番号を、3 回目のやり取りで Claude が聞き直します。会話は全部で 600 トークンほどです。サーバーの記録では、3 回目のリクエストの messages に入っているのは、最新の質問だけでした。原因と対策の組として、正しいものはどれですか。"
  :choices="['コンテキストウィンドウの不足なので、上限の大きいモデルに替える', '長い会話で注意が散ったので、大事な事実を先頭に書く', '前のやり取りを送っていないので、履歴を含めて送るようにプログラムを直す', 'エフォートが低いので、high に上げる']"
  answer="C"
>

- **A・B（誤り）**：600 トークンの短い会話です。
- **C（正解）**：API は前のリクエストを覚えていません。続きの会話では、履歴を毎回送ります。
- **D（誤り）**：届いていない情報は、深く考えても出てきません。

</QuizQuestion>

<QuizQuestion
  :number="6"
  question="エージェントのプロンプトを変えたところ、変更の対象だった返品の質問は良くなりましたが、配送の質問で誤りが増えたことに、公開のあとで気づきました。同じことを防ぐ取り組みとして、適切なものを 2 つ選んでください。"
  :choices="['すでに合格している質問の集まりを、変更のたびに自動で流す', '返品の質問だけで、評価の数を増やす', '見つかった配送の失敗を、評価の問題に加える', '公開のあとの苦情が来るまで、変更を続ける']"
  answer="A,C"
>

- **A（正解）**：回帰テストです。変えていない部分が壊れたことに、公開の前に気づけます。
- **B（誤り）**：配送の誤りは見えません。
- **C（正解）**：実際の失敗を問題にすると、同じ失敗をくり返しません。
- **D（誤り）**：利用者が先に困ります。

</QuizQuestion>

<QuizQuestion
  :number="7"
  question="キャンプ場の案内に答えるボットを、LLM-as-judge で評価しています。判定には、回答を作ったときと同じモデルと同じシステムプロンプトを使い、質問と回答だけを渡して、正しければ correct と書かせています。人が読み直すと、たき火のできる区画を間違えた回答が、いくつも correct になっていました。どの回答も、文章は自然でした。見逃しを減らす変更として、適切なものを 2 つ選んでください。"
  :choices="['判定の指示に、とても厳しく採点することと書き加える', 'テストケースごとに、正しい区画を書いた模範解答を用意し、判定のリクエストで回答と並べて渡す', '判定を、correct と incorrect から、1〜100 の点数に変える', '判定を、回答を作ったものとは別のモデルと、採点のために書いた指示で行う']"
  answer="B,D"
>

judge には、正しい区画を知る手がかりがありません。そのうえ、回答を作ったときと同じ条件で判定しています。

- **A（誤り）**：厳しくしても、どの区画が正しいかは分かりません。正しい回答まで、不合格にすることがあります。
- **B（正解）**：比べるものができるので、文章が自然でも、区画の違いに気づけます。
- **C（誤り）**：結果の書き方が細かくなるだけです。
- **D（正解）**：回答を作ったときと同じ思い違いを、判定でくり返すことを減らせます。

</QuizQuestion>

<QuizQuestion
  :number="8"
  question="バスの遅れを答えるボットが、いつも「遅れはありません」と答えます。記録では、tool_use の路線番号は毎回正しく、tool_result は毎回、空の一覧でした。運行のシステムのログには、同じ時刻に、遅れが 2 件見つかったと残っています。ツールの関数は、asyncio.create_task で取得の処理を始め、すぐに一覧を返しています。最も適切な直し方はどれですか。"
  :choices="['取得の処理を await で待ち、終わってから、その結果を返す', 'システムプロンプトに、結果が空なら遅れを推測して答えることと書く', 'ツールの説明に、路線番号の書き方の例を加える', '結果が空のときは、同じツールを 3 回まで呼び直させる']"
  answer="A"
>

引数は正しく、裏側では見つかっていて、Claude に届いた結果だけが空です。原因は、統合レイヤーにあります。

- **A（正解）**：`create_task` は、実行を予約するだけです。待ってから返せば、2 件が `tool_result` に入ります。
- **B（誤り）**：届いていない情報を推測させると、事実と違う答えになります。
- **C（誤り）**：路線番号は、すでに正しく渡っています。
- **D（誤り）**：何回呼んでも、同じコードが、待たずに空の一覧を返します。

</QuizQuestion>

<QuizQuestion
  :number="9"
  question="水族館の来館者の質問に答えるエージェントがあります。来館者は一度しか質問しないことが多く、だれが聞いても正しく答えることが求められます。新しい版を公開する前に、10 個のタスクを 4 回ずつ試しました。全試行の成功率は、今の版も新しい版も 80% です。pass@4 は 90% から 100% に上がり、pass^4 は 70% から 40% に下がりました。最も適切な判断はどれですか。"
  :choices="['pass@4 が 100% になったので、新しい版を公開する', '全試行の成功率が同じなので、2 つの版に違いはないと考える', '新しい版だけを 8 回ずつ試し、その pass^8 を、今の版の pass^4 と比べる', '新しい版の公開を見合わせ、4 回のうち失敗が混ざるようになったタスクの記録を調べる']"
  answer="D"
>

「だれが聞いても正しく」なので、見るのは pass^4 です。

- **A（誤り）**：pass@4 は、4 回のうち 1 回でも成功すれば数えます。来館者がいつも正しい答えを受け取れるかは、分かりません。
- **B（誤り）**：失敗の合計は同じでも、散らばり方が違います。毎回成功するタスクは、7 個から 4 個に減りました。
- **C（誤り）**：pass^k は k を増やすと下がるので、違う k の値は比べられません。
- **D（正解）**：安定して答えられるタスクが減っています。どこで失敗したかを、試行の記録で確かめます。

</QuizQuestion>

<QuizQuestion
  :number="10"
  question="レシピのアプリでは、答えの最後に、アレルギーの注意を必ず付ける規則があります。「材料から探す」では毎回付きますが、「写真から探す」では付いたことがありません。記録を比べると、model と max_tokens は同じで、「写真から探す」のリクエストには system がありませんでした。最も適切な直し方はどれですか。"
  :choices="['「材料から探す」の system で、規則を「必ず守ること」と強調する', '「写真から探す」の max_tokens を 2 倍にする', 'リクエストの組み立てを 1 つの関数にまとめて両方から呼び、両方を回帰テストに入れる', '利用者に、先に「材料から探す」を使うように案内する']"
  answer="C"
>

「写真から探す」のリクエストには、規則が入っていません。Claude に届いていないので、付かないのは当然です。

- **A（誤り）**：強調した文も、「写真から探す」には届きません。
- **B（誤り）**：上限を上げても、規則は届きません。
- **C（正解）**：両方の操作で、同じ `system` が送られます。回帰テストで、片方だけが壊れたときにも気づけます。
- **D（誤り）**：前のリクエストの `system` は、次のリクエストに引き継がれません。

</QuizQuestion>

<QuizQuestion
  :number="11"
  question="旅の持ち物を相談するアプリがあります。利用者が「行き先は山」と言ったあと、「海に変えます」と伝えても、Claude は山の持ち物を答えます。送った messages の記録では、上から「海に変えます」、Claude の返事、「行き先は山」の順に並んでいました。履歴は、直近の 20 件を新しい順で取り出しています。最も適切な直し方はどれですか。"
  :choices="['システムプロンプトに、言い直しがあれば新しいほうを優先することと書く', '取り出し方を古い順に変え、最初の 20 件を messages に入れる', '履歴を Claude に要約させ、要約だけを送る', '直近の 20 件を取り出したあと、古い順に並べ直してから messages に入れる']"
  answer="D"
>

記録の並びが、会話した順と逆です。Claude には、「行き先は山」が最新の発言に見えます。

- **A（誤り）**：届いた並びでは、「行き先は山」のほうが新しく見えます。
- **B（誤り）**：会話が 20 件を超えると、直近の発言が抜けます。
- **C（誤り）**：逆の並びのまま要約するので、順番の取り違えが残ることがあります。
- **D（正解）**：直近の会話が、会話した順に届きます。

</QuizQuestion>

<QuizQuestion
  :number="12"
  question="野鳥の観察メモから鳥の種類を答えるプロンプトがあります。評価の 120 件では 90% が正解ですが、利用者のメモでは 62% です。120 件は、すべて春の公園で書かれたメモで、プロンプトに例として書いた 10 件を含みます。その 10 件を除いても、正解率は 89% です。利用者は、1 年を通して、いろいろな場所でメモを書きます。評価の点を本番に近づけるために、最も適切な方法はどれですか。"
  :choices="['春の公園のメモを、さらに 500 件足す', '同じ 120 件を 10 回ずつ実行し、平均を取る', 'プロンプトの例に使っていないメモを、いろいろな季節と場所から選び、人が正解を付けて測り直す', '例と重なる 10 件だけを除き、残りの 110 件で評価を続ける']"
  answer="C"
>

- **A（誤り）**：件数が増えても、春の公園だけに偏ったままです。
- **B（誤り）**：実行ごとの揺らぎは分かりますが、使う問題は同じです。
- **C（正解）**：例との重なりと、季節や場所の偏りの両方を直せます。
- **D（誤り）**：10 件を除いても 89% なので、本番との差はほとんど縮まりません。

</QuizQuestion>

<QuizQuestion
  :number="13"
  question="灯台の歴史の質問に答えるプロンプトがあります。評価の 60 問は、今の版も、直した 3 つの候補も、すべて合格します。問題と採点に誤りがないことは、確かめてあります。利用者からは、2 つ以上の灯台を比べる質問で誤りが多いと報告がありますが、60 問に、その種類の問題はありません。比べる質問に強くなり、今できている質問も壊さない候補を、公開の前に選ぶには、どうしますか。"
  :choices="['60 問と同じ種類の問題を 300 問に増やし、4 つの版を測り直す', '60 問は残し、今の版が誤る、灯台を比べる問題で別の評価を作り、両方で候補を測る', '60 問をやめて、灯台を比べる問題だけの評価に入れ替え、最も点の高い候補を選ぶ', '60 問の採点を、合格と不合格から 5 段階に変え、合計の点が最も高い候補を選ぶ']"
  answer="B"
>

- **A（誤り）**：偶然による点のぶれは小さくなりますが、比べる質問は入らないままです。
- **B（正解）**：比べる質問で良くなったかを新しい評価で、今できている質問が壊れていないかを 60 問で確かめられます。
- **C（誤り）**：比べる質問の差は見えますが、今できている質問が壊れても気づけません。
- **D（誤り）**：60 問の答えの質の差は見えますが、比べる質問に強いかは分かりません。

</QuizQuestion>

## まとめ

- 合格の条件を測れる形で書き、実際の失敗から 20〜50 問で始める。するべき場面と、してはいけない場面の両方を入れる。
- 採点は、コード、Claude、人の順に考える。Claude の採点器は、人のラベルと比べて調整してから使う。
- judge には、比べるもの（模範解答、または資料とルーブリック）を渡す。答えを作ったものとは別のモデルと、採点用の指示で判定する。
- 発言ではなく、最終の状態を見る。偏ったデータで、正解率だけを見ない。
- 結果は実行のたびに変わるので、1 つのタスクを k 回試す。1 回でも成功なら pass@k、全部成功なら pass^k。値は、k と一緒に示す。毎回同じ判定が要る仕事では、pass^k で割れるタスクを見つけ、その記録を読む。
- 評価の点が本番より高いなら、問題がプロンプトの例と重なっていないか、本番の入力を代表しているかを調べる。
- 変更のたびに回帰テストを流す。本番の失敗は、問題に加える。
- どの版も満点なら、今の評価は回帰評価として残し、今の版が失敗する問題で能力の評価を作る。能力で上がり、回帰で下がらない候補を選ぶ。
- 診断は、終わり方、届いた入力、生の出力、あとの処理の順に見る。最初に違った場所を直す。
- 引数が正しく、裏側で見つかっていて、`tool_result` が空なら、統合レイヤーの問題。結果が要る処理は、`await` で待ってから返す。
- 履歴は、古い順に並べて送る。直近の N 件は、新しい順で取り出してから、古い順に並べ直す。
- ある操作でだけ失敗するなら、正しく動く操作とリクエストを並べ、違う項目を探す。組み立ては 1 つの関数にまとめる。

## 確認の記録

- [Claude Certified Developer – Foundations 試験ガイド（日本語版、Version 1.1、2026 年 12 月 7 日発効）](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946795/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7_Japanese.pdf)：分野 4 の出題目標
- [Define success criteria and build evaluations（Claude API Docs）](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)（成功の基準、問題の作り方、3 種類の採点、模範解答を渡す採点の例、別のモデルで採点すること、実際の仕事での割合を反映すること、取り置きの問題での評価）
- Claude Academy「評価（Evals）入門」の [実用最小限の評価（eval）を構築する](https://academy.claude.com/ja/courses/introduction-to-evals/build-a-minimum-viable-eval)（資料とルーブリックを渡し、期待する答えは渡さない形と、その理由）と [本番環境での Eval](https://academy.claude.com/ja/courses/introduction-to-evals/evals-in-production)（本番の回答を、期待する答えなしで採点すること）
- [Demystifying evals for AI agents（Anthropic Engineering）](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)（20〜50 問、あいまいでないタスクの条件、最終の状態、試行、pass@k と pass^k、能力の評価と回帰、評価の飽和、採点器の調整）
- [Writing effective tools for agents（Anthropic Engineering）](https://www.anthropic.com/engineering/writing-tools-for-agents)（直すために使った評価に合わせすぎていないかを、取り置きの問題で確かめたこと）
- [Pricing（Claude API Docs）](https://platform.claude.com/docs/en/about-claude/pricing)（演習の費用の計算に使った、Claude Haiku 5.5 の料金）
- [τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains（arXiv）](https://arxiv.org/abs/2406.12045)（pass^k を提案した論文）
- [Reduce hallucinations（Claude API Docs）](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations) と [Increase output consistency（Claude API Docs）](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency)
- [Refusals and fallback（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback)（`refusal` の見え方と対策）
- [Troubleshooting tool use（Claude API Docs）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/troubleshooting-tool-use)（ツールの症状と原因）
- [Prompting best practices（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)（行動を促す書き方、使いすぎの直し方）
- [Handling stop reasons（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)
- [Using the Messages API（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/working-with-messages)（既定では前のリクエストを覚えていないこと、履歴を毎回送ること、`system` の場所）
- [Effort（Claude API Docs）](https://platform.claude.com/docs/en/build-with-claude/effort)（モデルによっては、エフォートを変えても回答の長さが確実には変わらないこと）
- [コルーチンとタスク（Python のドキュメント）](https://docs.python.org/ja/3/library/asyncio-task.html)（呼び出しただけでは実行されないこと、`await`、`create_task` と参照の保存、`gather`、`TaskGroup`）

| 項目 | 内容 |
|---|---|
| 最終確認日 | 2027 年 1 月 1 日 |
| 検証の状況 | 試験ガイドの出題目標と、公式ドキュメントの内容をもとに書いている。「演習：返品の判定を、pass@5 と pass^5 で評価する」は、claude-haiku-5-5（エフォートは指定なし）と anthropic 2.25.0 で、2026 年 12 月 30 日と 31 日に 1 回ずつ動かした結果を載せている。ほかには、評価を実際に動かした結果は載せていない。非同期処理のコードの例は、Python 3.13 で、模擬の検索を使って動かし、誤った例が空の一覧を返すことを確かめた。リクエストを比べるコードと、履歴を並べ直すコードの出力も、Python 3.13 で動かした結果。この 3 つは、Claude の API とは、つないでいない |
| 確かめていない内容 | 「飽和したときの流れ」の順番と、飽和の「代わりにならない方法」は、公式の記述をもとにこのサイトで整理したもので、楽譜の例の数字は、説明のために作ったもの。試験ガイドには、pass@k と pass^k という言葉は出てこない。4 つのタスクの記録は、数え方を示すためにこのサイトで作った例で、合格の線を別に決めることと、全試行の成功率を一緒に見ることも、このサイトで整理したもの。判定のプロンプトの 2 つの例は、公式の例をもとにこのサイトで組み立てたもので、実際に採点させてはいない。もっともらしい誤りを見逃す原因の説明と、効かない直し方の理由も、公式の記述をもとにこのサイトで整理したもの。「評価の点が、本番より高く出るとき」の、2 つの原因の分け方、直し方の順番、原因に届かない対策は、公式の記述をもとにこのサイトで整理したもので、落とし物の例の数字は、説明のために作ったもの。「ゴールデンセット」の意味は、公式ドキュメントに定義が見つからなかったので、一般的な意味で書いている。適合率と再現率の説明、人のラベルとの比べ方の細かい手順、切り分けの図の順番、ツールの結果が空のときの切り分けの表、リクエストを比べて調べる順番と、組み立てを 1 つの関数にまとめる直し方、履歴の並び順の直し方と、効かない対策の理由も、一般的な知識をもとにこのサイトで整理したもの |
