import { problemBySlug, problems } from '../content'

/**
 * Script the user runs in the browser console on leetcode.com (logged in). It asks LeetCode,
 * from LeetCode's own page, whether each NeetCode 150 problem is accepted, then copies the
 * solved slugs to the clipboard. Nothing is sent anywhere else.
 */
export function buildScript(): string {
  const slugs = JSON.stringify(problems.map((p) => p.slug))
  return `(async () => {
  const slugs = ${slugs};
  const q = 'query($s:String!){question(titleSlug:$s){status}}';
  const solved = [];
  for (let i = 0; i < slugs.length; i++) {
    const r = await fetch('/graphql', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ query: q, variables: { s: slugs[i] } }) });
    const d = await r.json();
    if (d?.data?.question?.status === 'ac') solved.push(slugs[i]);
    if ((i + 1) % 25 === 0) console.log('Checked ' + (i + 1) + ' / ' + slugs.length);
  }
  const out = JSON.stringify({ flashcardsImport: 1, solved });
  try { copy(out); console.log('Copied ' + solved.length + ' solved problems to the clipboard. Paste them into the Flashcards import page.'); }
  catch { console.log('Copy this line and paste it into the Flashcards import page:'); console.log(out); }
})();`
}

/** Pull known problem slugs out of whatever was pasted (the script's JSON, or a plain list). */
export function parseImport(text: string): string[] {
  const found = new Set<string>()
  try {
    const data = JSON.parse(text)
    const list: unknown = Array.isArray(data) ? data : data?.solved
    if (Array.isArray(list)) for (const s of list) if (typeof s === 'string' && problemBySlug.has(s)) found.add(s)
  } catch {
    for (const token of text.toLowerCase().match(/[a-z0-9]+(?:-[a-z0-9]+)*/g) ?? []) if (problemBySlug.has(token)) found.add(token)
  }
  return problems.filter((p) => found.has(p.slug)).map((p) => p.slug)
}
