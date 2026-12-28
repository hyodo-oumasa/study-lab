import { defineConfig } from 'vitepress'

// GitHub Pages では https://hyodo-oumasa.github.io/study-lab/ で公開されるため、
// サイトのルートを repo 名のサブパスに合わせる。
export default defineConfig({
  base: '/study-lab/',
  lang: 'ja-JP',
  title: 'study-lab',
  description: '個人の勉強で得た知見をまとめる学習ナレッジサイト',
  lastUpdated: true,

  markdown: {
    config(md) {
      // frontmatter に sectionNumbers: true があるページで、「## 2.1 …」の下の見出しに
      // 2.1.1、2.1.1.1 の番号を付ける。見出しの ID を決めたあとに足すので、URL は変わらない
      md.core.ruler.push('section_numbers', (state) => {
        if (!state.env.frontmatter?.sectionNumbers) return
        let base = ''
        let h3 = 0
        let h4 = 0
        state.tokens.forEach((token, i) => {
          if (token.type !== 'heading_open' || token.level !== 0) return
          const inline = state.tokens[i + 1]
          if (token.tag === 'h2') {
            base = inline.content.match(/^\d+\.\d+(?=\s)/)?.[0] ?? ''
            h3 = h4 = 0
            return
          }
          if (!base) return
          let number = ''
          if (token.tag === 'h3') {
            number = `${base}.${++h3}`
            h4 = 0
          } else if (token.tag === 'h4' && h3 > 0) {
            number = `${base}.${h3}.${++h4}`
          }
          if (!number) return
          const label = new state.Token('html_inline', '', 0)
          label.content = `<span class="section-number">${number}</span> `
          inline.children?.unshift(label)
        })
      })
    },
  },

  // トップページの「ノートの棚」で使う書体（本文：BIZ UDPゴシック、見出し：Klee One）
  head: [
    ['link', { rel: 'preconnect', href: 'https://fonts.googleapis.com' }],
    ['link', { rel: 'preconnect', href: 'https://fonts.gstatic.com', crossorigin: '' }],
    [
      'link',
      {
        rel: 'stylesheet',
        href: 'https://fonts.googleapis.com/css2?family=BIZ+UDPGothic:wght@400;700&family=Klee+One:wght@600&display=swap',
      },
    ],
  ],

  themeConfig: {
    nav: [
      { text: 'ホーム', link: '/' },
      { text: 'GH-300', link: '/gh-300/' },
      { text: '統計検定2級', link: '/stats-2/' },
      { text: 'Claude Code', link: '/claude-code/' },
      { text: 'Claude 認定資格', link: '/claude-cert/' },
      { text: 'Vue', link: '/vue/' },
      { text: 'Python ライブラリ', link: '/python-libs/' },
      { text: 'CI/CD', link: '/cicd/' },
    ],

    sidebar: [
      {
        text: 'テーマ',
        items: [
          { text: 'GH-300（GitHub Copilot）', link: '/gh-300/' },
          { text: '統計検定2級', link: '/stats-2/' },
          { text: 'Claude Code', link: '/claude-code/' },
          { text: 'Claude 認定資格', link: '/claude-cert/' },
          { text: 'Vue', link: '/vue/' },
          { text: 'Python ライブラリ', link: '/python-libs/' },
        ],
      },
      {
        text: 'GH-300（GitHub Copilot）',
        items: [
          { text: '概要とページの一覧', link: '/gh-300/' },
          { text: '03. 責任ある AI の 6 つの原則', link: '/gh-300/03-responsible-ai-principles' },
          { text: '10. プロンプトエンジニアリングの基本', link: '/gh-300/10-prompt-engineering-basics' },
          { text: '12. GitHub Copilot の仕組みとデータフロー', link: '/gh-300/12-copilot-data-flow' },
          { text: '13. GitHub Copilot のプライバシーとデータ保護', link: '/gh-300/13-privacy-and-content-exclusion' },
          { text: '14. 生成コードの著作権と安全対策', link: '/gh-300/14-ip-and-safeguards' },
        ],
      },
      {
        text: 'Claude Code',
        items: [
          { text: '概要とページの一覧', link: '/claude-code/' },
          { text: '01. Claude Code とは何か', link: '/claude-code/01-what-is-claude-code' },
          { text: '02. Claude Code を使う場所', link: '/claude-code/02-where-to-use' },
          { text: '03. 権限モードと、確認を減らす方法', link: '/claude-code/03-permission-modes' },
          { text: '04. 設定ファイルの仕組み', link: '/claude-code/04-settings-files' },
          { text: '05. CLAUDE.md とメモリ', link: '/claude-code/05-claude-md-and-memory' },
          { text: '06. Skills', link: '/claude-code/06-skills' },
          { text: '07. MCP とコネクター', link: '/claude-code/07-mcp-and-connectors' },
          { text: '08. MCP サーバーを自作する', link: '/claude-code/08-build-an-mcp-server' },
          { text: '09. Hooks', link: '/claude-code/09-hooks' },
          { text: '10. Plugins と「カスタマイズ」', link: '/claude-code/10-plugins' },
          { text: '11. Artifacts', link: '/claude-code/11-artifacts' },
        ],
      },
      {
        text: 'Claude 認定資格',
        items: [
          { text: '概要と学び方', link: '/claude-cert/' },
          {
            text: 'Associate – Foundations',
            collapsed: false,
            items: [
              { text: '概要と出題分野', link: '/claude-cert/associate' },
              { text: '分野 1：プロンプト作成とタスク実行', link: '/claude-cert/associate-1-prompting' },
              { text: '分野 2：出力の評価と検証', link: '/claude-cert/associate-2-output-evaluation' },
              { text: '分野 3：製品とモデルの選択', link: '/claude-cert/associate-3-product-model-selection' },
              { text: '分野 4：ワークフロー統合とソリューション設計', link: '/claude-cert/associate-4-workflow-integration' },
              { text: '分野 5：設定とナレッジ管理', link: '/claude-cert/associate-5-configuration-knowledge' },
              { text: '分野 6：ガバナンス、リスク、責任ある利用', link: '/claude-cert/associate-6-governance' },
              { text: '分野 7：トラブルシューティングと最適化', link: '/claude-cert/associate-7-troubleshooting' },
            ],
          },
          {
            text: 'Architect – Foundations',
            collapsed: true,
            items: [
              { text: '概要と出題分野', link: '/claude-cert/architect' },
              { text: '問題文の読み方', link: '/claude-cert/architect-question-reading' },
              { text: '分野 1：エージェントの設計と協調', link: '/claude-cert/architect-1-agents' },
              { text: '分野 2：ツールの設計と MCP', link: '/claude-cert/architect-2-mcp' },
              {
                text: '分野 3：Claude Code の設定と使い方',
                link: '/claude-cert/architect-3-claude-code',
                items: [
                  { text: '3.1 CLAUDE.md の階層と整理', link: '/claude-cert/architect-3-1-claude-md' },
                ],
              },
              { text: '分野 4：プロンプトと構造化した出力', link: '/claude-cert/architect-4-prompt-output' },
              { text: '分野 5：コンテキストの管理と信頼性', link: '/claude-cert/architect-5-context-reliability' },
              { text: '合格までの振り返り', link: '/claude-cert/architect-retrospective' },
            ],
          },
          {
            text: 'Developer – Foundations',
            collapsed: true,
            items: [
              { text: '概要と出題分野', link: '/claude-cert/developer' },
              { text: '用語集', link: '/claude-cert/developer-glossary' },
              { text: '分野 1：エージェントとワークフロー', link: '/claude-cert/developer-1-agents' },
              { text: '分野 2：アプリケーションと統合', link: '/claude-cert/developer-2-integration' },
              { text: '分野 3：Claude Code', link: '/claude-cert/developer-3-claude-code' },
              { text: '分野 4：評価、テスト、デバッグ', link: '/claude-cert/developer-4-evals' },
              { text: '分野 5：モデルの選択と最適化', link: '/claude-cert/developer-5-models-optimization' },
              { text: '分野 6：プロンプトとコンテキストのエンジニアリング', link: '/claude-cert/developer-6-prompt-context' },
              { text: '分野 7：セキュリティと安全性', link: '/claude-cert/developer-7-security' },
              { text: '分野 8：ツールと MCP', link: '/claude-cert/developer-8-tools-mcp' },
            ],
          },
        ],
      },
      {
        text: 'Python ライブラリ',
        items: [
          { text: '概要とライブラリ一覧', link: '/python-libs/' },
          { text: 'sentence-transformers と pgvector でメモを意味検索', link: '/python-libs/semantic-note-search' },
          { text: 'メモの検索を MCP サーバーにして Claude から呼ぶ', link: '/python-libs/notes-search-mcp' },
        ],
      },
      {
        text: 'GitHub Actions / CI/CD',
        items: [
          { text: '概要', link: '/cicd/' },
          { text: 'このサイトが公開されるまで', link: '/cicd/pages-deploy' },
          { text: 'Dependabot を導入して脆弱性を直すまで', link: '/cicd/dependabot' },
          { text: 'ブランチ保護（ルールセット）で main を守る', link: '/cicd/branch-protection' },
          { text: 'PR の承認の仕組みと、AI が作る PR', link: '/cicd/pr-approval-and-ai' },
          { text: 'Python のテストと lint を CI で自動実行する', link: '/cicd/python-ci' },
          { text: '通信するプログラムを、テストしやすく作る', link: '/cicd/testable-python' },
        ],
      },
    ],

    socialLinks: [
      { icon: 'github', link: 'https://github.com/hyodo-oumasa/study-lab' },
    ],

    search: {
      provider: 'local',
    },

    outline: {
      label: 'このページの内容',
    },
    docFooter: {
      prev: '前のページ',
      next: '次のページ',
    },
    lastUpdated: {
      text: '最終更新',
    },
  },
})
