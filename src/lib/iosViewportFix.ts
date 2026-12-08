/**
 * Works around an iOS home-screen (standalone) web app bug: after the on-screen
 * keyboard closes, WebKit can keep the viewport shorter than the screen, so the
 * fixed tab bar floats above the bottom with a dead band under it until the app
 * is force-quit. When that happens, briefly hide and re-show the page to make
 * WebKit re-measure the viewport.
 */
export function installIosViewportFix() {
  const standalone =
    window.matchMedia?.('(display-mode: standalone)').matches || (navigator as Navigator & { standalone?: boolean }).standalone === true
  const ios = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)
  if (!standalone || !ios) return

  let peak = window.innerHeight
  window.addEventListener('resize', () => {
    peak = Math.max(peak, window.innerHeight)
  })
  window.addEventListener('orientationchange', () => {
    peak = 0
    setTimeout(() => (peak = window.innerHeight), 500)
  })

  const repair = () => {
    if (peak - window.innerHeight <= 4) return
    if (document.activeElement instanceof HTMLInputElement || document.activeElement instanceof HTMLTextAreaElement) return
    const y = window.scrollY
    const body = document.body
    body.style.display = 'none'
    void body.offsetHeight // force a synchronous reflow
    body.style.display = ''
    window.scrollTo(0, y)
  }

  document.addEventListener('focusout', (e) => {
    const t = e.target
    if (t instanceof HTMLInputElement || t instanceof HTMLTextAreaElement || (t instanceof HTMLElement && t.isContentEditable)) {
      setTimeout(repair, 150)
      setTimeout(repair, 500)
    }
  })
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') setTimeout(repair, 150)
  })
}
