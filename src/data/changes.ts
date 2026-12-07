/** Tiny pub/sub so other modules (sync) can react to the user's local edits. */
const listeners = new Set<() => void>()

export function onLocalChange(cb: () => void): () => void {
  listeners.add(cb)
  return () => listeners.delete(cb)
}

export function emitLocalChange() {
  listeners.forEach((l) => l())
}
