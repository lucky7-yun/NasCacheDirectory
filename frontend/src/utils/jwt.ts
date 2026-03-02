export function parseJwt(token: string | null): Record<string, any> | null {
  if (!token) return null
  try {
    const parts = token.split('.')
    if (parts.length < 2) return null
    let payload = parts[1]
    // base64url -> base64
    payload = payload.replace(/-/g, '+').replace(/_/g, '/')
    while (payload.length % 4) payload += '='
    const decoded = atob(payload)
    return JSON.parse(decoded)
  } catch (e) {
    return null
  }
}

export function getCurrentUserIdFromToken(): number | null {
  const t = localStorage.getItem('token')
  const p = parseJwt(t)
  if (!p || !p.sub) return null
  const id = Number(p.sub)
  return Number.isFinite(id) ? id : null
}
