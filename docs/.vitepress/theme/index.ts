// VitePress の標準のテーマを土台にして、このサイト独自の部品を追加する。
import type { Theme } from 'vitepress'
import DefaultTheme from 'vitepress/theme'

import HomeShelf from './components/HomeShelf.vue'
import QuizQuestion from './components/QuizQuestion.vue'
import './custom.css'
import { useOutlineFollow } from './outlineFollow'

export default {
  extends: DefaultTheme,
  setup() {
    useOutlineFollow()
  },
  enhanceApp({ app }) {
    // Markdown の中で <QuizQuestion> と書けば使えるようにする
    app.component('QuizQuestion', QuizQuestion)
    // トップページの「ノートの棚」
    app.component('HomeShelf', HomeShelf)
  },
} satisfies Theme
