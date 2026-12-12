import type { User } from '../../api/types'

export const SESSION_STORAGE_KEY = 'encore.session'

const MILLISECONDS_PER_SECOND = 1000

export type StoredSession = {
  token: string
  user: User
}

export function readSession(): StoredSession | null {
  const saved = localStorage.getItem(SESSION_STORAGE_KEY)
  if (!saved) {
    return null
  }
  try {
    return JSON.parse(saved) as StoredSession
  } catch {
    return null
  }
}

export function saveSession(session: StoredSession): void {
  localStorage.setItem(SESSION_STORAGE_KEY, JSON.stringify(session))
}

export function clearSession(): void {
  localStorage.removeItem(SESSION_STORAGE_KEY)
}

function decodePart(part: string): unknown {
  const base64 = part.replaceAll('-', '+').replaceAll('_', '/')
  return JSON.parse(atob(base64))
}

export function tokenExpiresAt(token: string): number | null {
  try {
    const payload = decodePart(token.split('.')[1] ?? '') as { exp?: unknown }
    return typeof payload.exp === 'number' ? payload.exp * MILLISECONDS_PER_SECOND : null
  } catch {
    return null
  }
}

export function hasExpired(token: string, now = Date.now()): boolean {
  const expiresAt = tokenExpiresAt(token)
  return expiresAt !== null && expiresAt <= now
}
