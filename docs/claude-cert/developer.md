# Developer – Foundations：概要と出題分野

Claude Certified Developer – Foundations（CCDV-F）の試験の概要と、このテーマでのページの構成です。4 つの資格に共通することは、[Claude 認定資格](./)のページにまとめています。

**最初に読むページ**：[用語集](./developer-glossary)。組織、ワークスペース、API キー、コンテンツブロックなどの用語を、順に説明しています。

## 試験の概要

[公式の試験ガイド（Version 1.1、2026 年 12 月 7 日発効。日本語版の PDF）](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946795/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7_Japanese.pdf)による内容です。

| 項目 | 内容 |
|---|---|
| 問題数 | 70 問。60 問が採点の対象で、10 問は採点されない。どれが採点されない問題かは示されない |
| 出題の形 | 場面（シナリオ）を示す選択式。選ぶ数は、問題ごとに書かれている |
| 試験時間 | 120 分 |
| 合格点 | 100〜1,000 点の換算点で 720 点 |
| 受験料 | 125 米ドル |
| 前提の資格 | なし |
| 有効期間 | 認定の日から 12 か月 |
| 想定している受験者 | エージェントやワークフローを作り、Claude をアプリケーションに組み込んで公開する開発者。ソフトウェア開発の経験 1〜5 年と、Claude の実務経験 6 か月以上。Python か TypeScript、REST API、JSON、コマンドラインの道具を使える |

## 出題分野

| 出題分野 | 比重 | 問題数の目安 | 主な内容 |
|---|---|---|---|
| 1. [エージェントとワークフロー](./developer-1-agents) | 17% | 約 10 問 | ワークフローとエージェントの選び方、Agent SDK とフック、エージェントの不調の診断 |
| 2. [アプリケーションと統合](./developer-2-integration) | 20% | 約 12 問 | Messages API の仕組み、動かす場所による違い、設定と CI、エラーへの備え |
| 3. [Claude Code](./developer-3-claude-code) | 8% | 約 5 問 | 操作、設定、拡張手段の選び方と配布 |
| 4. [評価、テスト、デバッグ](./developer-4-evals) | 10% | 約 6 問 | 評価の作り方、不調の原因の切り分け |
| 5. [モデルの選択と最適化](./developer-5-models-optimization) | 12% | 約 7 問 | 生成の仕組み、モデルの選び方、費用の診断とプロンプトキャッシュ |
| 6. [プロンプトとコンテキストのエンジニアリング](./developer-6-prompt-context) | 15% | 約 9 問 | 長いセッションの管理、プロンプトの直し方、構造化出力、出典の引用 |
| 7. [セキュリティと安全性](./developer-7-security) | 8% | 約 5 問 | プロンプトインジェクションへの防御、ガードレール、API キーの扱い |
| 8. [ツールと MCP](./developer-8-tools-mcp) | 10% | 約 6 問 | ツールの設計、MCP サーバー、機能の届け方の選択 |

- 問題数の目安は、採点される 60 問に比重を掛けて、このサイトで計算したものです。比重は「おおよその割合」なので、実際の問題数は前後します。
- 出題分野の名前は、日本語版の試験ガイドに合わせています。主な内容は、このサイトでの要約です。

## 出題目標の一覧

試験ガイドは、8 つの出題分野に、全部で 24 の出題目標を挙げています。「2.1」のような番号は、このサイトで付けたものです（試験ガイドには番号がありません）。

| 番号 | 出題目標 | 求められること（要約） | ページ |
|---|---|---|---|
| 1.1 | アーキテクチャとランタイムの選択 | 要件、許せる誤り、監査の条件から、ワークフローかエージェントか、どこで動かすかを選ぶ | [分野 1](./developer-1-agents) |
| 1.2 | Agent SDK による構築とフック | エージェント定義、ループ、フックを作り、必要な動作を必ず実行させる | [分野 1](./developer-1-agents) |
| 1.3 | エージェントパターンの診断 | 記録（トレース）から、欠けている設計パターンを見つけて直す | [分野 1](./developer-1-agents) |
| 2.1 | Messages API の仕組み | メッセージ、ツール、ストリーミング、画像、思考、停止理由などを使い分ける | [分野 2](./developer-2-integration) |
| 2.2 | アプリケーション境界とサーフェスごとの動作 | 指示が場所ごとにどう読まれ、何が境界を越えるかを判断する | [分野 2](./developer-2-integration) |
| 2.3 | 設定と SDLC への統合 | 設定の変更が、開発から CI、本番までの環境にどう影響するかを評価する | [分野 2](./developer-2-integration) |
| 2.4 | 統合のレジリエンス | 壊れた統合コードの欠陥を見つけ、エラーの意味に合う直し方を選ぶ | [分野 2](./developer-2-integration) |
| 3.1 | Claude Code の操作 | CLI、デスクトップ、IDE、ウェブ、モバイルで正しく操作する | [分野 3](./developer-3-claude-code) |
| 3.2 | Claude Code のカスタマイズと拡張 | 繰り返す仕事に合う拡張手段を選び、作り、配布する | [分野 3](./developer-3-claude-code) |
| 4.1 | 評価の設計 | 品質の目標を測る評価を作り、妥当な指標を選ぶ | [分野 4](./developer-4-evals) |
| 4.2 | 障害モードの診断 | 失敗の種類を見分け、統合の側かモデルの側かを切り分ける | [分野 4](./developer-4-evals) |
| 5.1 | 生成の仕組みとモデルのオプション | トークン、揺らぎ、思考、エフォートから動作を予測し、制御する | [分野 5](./developer-5-models-optimization) |
| 5.2 | モデルティアの選択とリリース計画 | 品質、速さ、費用でモデルを選び、更新に備える | [分野 5](./developer-5-models-optimization) |
| 5.3 | コストの診断と最適化 | 使用量から主な費用を見つけ、合う対策と効果を示す | [分野 5](./developer-5-models-optimization) |
| 6.1 | 長時間実行セッションのコンテキスト管理 | 肥大化やドリフトに合う対策を選ぶ | [分野 6](./developer-6-prompt-context) |
| 6.2 | プロンプトの改訂 | 評価で見つかった差を、プロンプトの改訂で埋める | [分野 6](./developer-6-prompt-context) |
| 6.3 | 構造化出力と防御的パース | 想定外の出力から、後ろのコードを守る | [分野 6](./developer-6-prompt-context) |
| 6.4 | グラウンディングと出典の引用 | 資料に基づいて答え、出典を示し、なければ「ない」と返す | [分野 6](./developer-6-prompt-context) |
| 7.1 | プロンプトインジェクションとジェイルブレイクへの防御 | 信頼できない内容を扱うエージェントを、何重にも守る | [分野 7](./developer-7-security) |
| 7.2 | 決定論的なガードレールと最小権限 | 悪意のある指示を受けても、壊す操作が動かないようにする | [分野 7](./developer-7-security) |
| 7.3 | API キーと認証情報の取り扱い | キーを、決めた範囲の外に出さない | [分野 7](./developer-7-security) |
| 8.1 | ツールの設計とレスポンスの整形 | 正しく呼ばれ、必要な結果だけを返すツールを作る | [分野 8](./developer-8-tools-mcp) |
| 8.2 | MCP サーバーの開発と統合 | リソース、ツール、プロンプト、通信方式、認証を選んで作る | [分野 8](./developer-8-tools-mcp) |
| 8.3 | 機能の提供手段の選択 | 組み込みツール、カスタムツール、Skills、MCP から選ぶ | [分野 8](./developer-8-tools-mcp) |

## Architect – Foundations との関係

分野 1、3、6、8 は、[Architect – Foundations](./architect) と重なる内容が多くあります。重なる内容は、Architect のページの節へのリンクで済ませ、Developer で新しく要る内容だけを書きます。分野 2、4、5、7 は、新しい内容が中心です。

| Developer の分野 | 先に読むと役立つ Architect のページ |
|---|---|
| 1 | [分野 1：エージェントの設計と協調](./architect-1-agents) |
| 3 | [分野 3：Claude Code の設定と使い方](./architect-3-claude-code) |
| 6 | [分野 4：プロンプトと構造化した出力](./architect-4-prompt-output)、[分野 5：コンテキストの管理と信頼性](./architect-5-context-reliability) |
| 8 | [分野 2：ツールの設計と MCP](./architect-2-mcp) |

問題文の読み解き方は、[問題文の読み方](./architect-question-reading)にまとめています。

## 試験ガイドが勧める準備

- 出題目標ごとに、自分で説明できるかを確かめる。
- Claude Developer Platform、Claude Code、MCP の公式ドキュメントを読む。Anthropic の API と、クラウド（Amazon Bedrock など）で使うときの違いも確かめる。
- ツールを使うエージェントかワークフローを、少なくとも 1 つ作って公開する。カスタムツールか MCP サーバー、構造化出力、プロンプトキャッシュ、ゴールデンセットでの評価、必ず働くガードレールを含める。

受講が必須のコースはありません。

## 確認の記録

- [Claude Certified Developer – Foundations 試験ガイド（日本語版、Version 1.1、2026 年 12 月 7 日発効）](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946795/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7_Japanese.pdf)：1〜6 章

最終確認日：2026 年 12 月 26 日
