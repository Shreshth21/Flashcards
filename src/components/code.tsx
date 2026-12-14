import { highlightCode, highlightJava, highlightPseudo } from './highlight'

/** Editor-style code block: highlighted, with line numbers. Pseudocode wraps; code (Java, SQL, TypeScript) scrolls sideways. */
export function CodeBlock({ code, lang }: { code: string; lang: 'java' | 'pseudo' | 'sql' | 'ts' }) {
  const html = lang === 'java' ? highlightJava(code) : lang === 'pseudo' ? highlightPseudo(code) : highlightCode(code, lang)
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
