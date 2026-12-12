import { clearSession, readSession, saveSession, type StoredSession } from './session'

type Listener = () => void
type EndListener = (message?: string) => void

export type SessionStore = {
  read: () => StoredSession | null
  start: (session: StoredSession) => void
  end: (message?: string) => void
  reload: () => void
  subscribe: (listener: Listener) => () => void
  onEnd: (listener: EndListener) => () => void
}

export function createSessionStore(): SessionStore {
  let current = readSession()
  const listeners = new Set<Listener>()
  const endListeners = new Set<EndListener>()

  function publish(next: StoredSession | null) {
    current = next
    listeners.forEach((listener) => listener())
  }

  return {
    read: () => current,
    start: (session) => {
      saveSession(session)
      publish(session)
    },
    end: (message) => {
      clearSession()
      publish(null)
      endListeners.forEach((listener) => listener(message))
    },
    reload: () => publish(readSession()),
    subscribe: (listener) => {
      listeners.add(listener)
      return () => listeners.delete(listener)
    },
    onEnd: (listener) => {
      endListeners.add(listener)
      return () => endListeners.delete(listener)
    },
  }
}
