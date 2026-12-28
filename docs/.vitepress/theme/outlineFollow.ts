// 右の「このページの内容」が画面より長いとき、読んでいる見出しが見える位置まで動かす。
import { onMounted, onUnmounted } from 'vue'

export function useOutlineFollow() {
  let timer: ReturnType<typeof setTimeout> | undefined

  function follow() {
    const box = document.querySelector<HTMLElement>('.VPDoc .aside-container')
    const link = box?.querySelector<HTMLElement>('.outline-link.active')
    if (!box || !link || box.scrollHeight <= box.clientHeight) return
    const boxRect = box.getBoundingClientRect()
    const linkRect = link.getBoundingClientRect()
    const top = linkRect.top - boxRect.top
    // 上はヘッダー、下はぼかしに隠れるので、その分の余白を取る
    if (top < 140 || top > box.clientHeight - 80) {
      box.scrollTo({ top: box.scrollTop + top - box.clientHeight / 2 })
    }
  }

  // 標準の処理が、今の見出しに印を付けたあとに動かす
  function onScroll() {
    clearTimeout(timer)
    timer = setTimeout(follow, 200)
  }

  onMounted(() => window.addEventListener('scroll', onScroll, { passive: true }))
  onUnmounted(() => {
    clearTimeout(timer)
    window.removeEventListener('scroll', onScroll)
  })
}
