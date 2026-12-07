import hljs from 'highlight.js/lib/core'
import java from 'highlight.js/lib/languages/java'

hljs.registerLanguage('java', java)

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')

const PSEUDO_KEYWORDS = new Set([
  'for', 'while', 'if', 'else', 'return', 'in', 'and', 'or', 'not', 'break', 'continue', 'do', 'repeat', 'times',
  'from', 'down', 'to', 'loop', 'each', 'of', 'is', 'until', 'skip', 'continue', 'new', 'empty', 'add', 'all',
])
const PSEUDO_LITERALS = new Set(['true', 'false', 'null', 'none', 'inf', '-inf', 'infinity'])
const PSEUDO_BUILTINS = new Set([
  'min', 'max', 'len', 'sort', 'sorted', 'reverse', 'push', 'pop', 'peek', 'abs', 'sum', 'int', 'map', 'set', 'list',
  'stack', 'queue', 'heap', 'deque', 'swap', 'print', 'join', 'append', 'top',
])

/**
 * Tiny highlighter for our pseudocode: comments, strings, numbers, keywords, literals,
 * built-ins and function calls. Emits the same class names as highlight.js so one theme covers both.
 */
export function highlightPseudo(code: string): string {
  const re = /(\/\/.*$)|("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')|(\b\d+(?:\.\d+)?\b)|([A-Za-z_][A-Za-z0-9_]*)(\s*\()?|([^A-Za-z0-9_"'/]+|\/)/gm
  let out = ''
  let m: RegExpExecArray | null
  while ((m = re.exec(code))) {
    const [all, comment, str, num, word, call, other] = m
    if (comment) out += `<span class="hljs-comment">${esc(comment)}</span>`
    else if (str) out += `<span class="hljs-string">${esc(str)}</span>`
    else if (num) out += `<span class="hljs-number">${num}</span>`
    else if (word) {
      const lw = word.toLowerCase()
      if (PSEUDO_KEYWORDS.has(lw)) out += `<span class="hljs-keyword">${word}</span>`
      else if (PSEUDO_LITERALS.has(lw)) out += `<span class="hljs-literal">${word}</span>`
      else if (call && PSEUDO_BUILTINS.has(lw)) out += `<span class="hljs-built_in">${word}</span>`
      else if (call) out += `<span class="hljs-title function_">${word}</span>`
      else out += esc(word)
      if (call) out += esc(call)
    } else if (other) out += esc(other)
    else out += esc(all)
  }
  return out
}

export function highlightJava(code: string): string {
  return hljs.highlight(code, { language: 'java', ignoreIllegals: true }).value
}

/** Editor-style code block: highlighted, with line numbers. Pseudocode wraps; Java scrolls sideways. */
export function CodeBlock({ code, lang }: { code: string; lang: 'java' | 'pseudo' }) {
  const html = lang === 'java' ? highlightJava(code) : highlightPseudo(code)
  const lines = html.split('\n')
  return (
    <div className={`code-editor ${lang === 'pseudo' ? 'code-editor-wrap' : ''}`}>
      <pre className="m-0">
        <code className="hljs">
          {lines.map((l, i) => (
            <span key={i} className="code-line">
              <span className="code-ln" aria-hidden="true">
                {i + 1}
              </span>
              <span className="code-text" dangerouslySetInnerHTML={{ __html: l || ' ' }} />
            </span>
          ))}
        </code>
      </pre>
    </div>
  )
}
