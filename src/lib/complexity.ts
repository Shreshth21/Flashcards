/** Split a complexity label at its spaces, keeping everything inside brackets together: "add O(26 · L)" → ["add", "O(26 · L)"]. */
export function splitComplexity(value: string): string[] {
  const parts: string[] = []
  let depth = 0
  let part = ''
  for (const ch of value) {
    if (ch === '(') depth++
    if (ch === ')') depth--
    if (ch === ' ' && depth === 0) {
      if (part) parts.push(part)
      part = ''
    } else part += ch
  }
  if (part) parts.push(part)
  return parts
}
