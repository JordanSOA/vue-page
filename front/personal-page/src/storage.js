// Storage can be missing or blocked, for example in private browsing.
export function read(key) {
  try { return localStorage.getItem(key) } catch { return null }
}

export function save(key, value) {
  try { localStorage.setItem(key, value) } catch { /* The choice lasts until reload. */ }
}
