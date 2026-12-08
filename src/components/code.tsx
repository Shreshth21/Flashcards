import { highlightJava, highlightPseudo } from './highlight'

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
