import { useQueryClient } from '@tanstack/react-query'
import {
  useCallback,
  useEffect,
  useMemo,
  useState,
  useSyncExternalStore,
  type ReactNode,
} from 'react'
import { createApiClient, type ApiClient } from '../../api/client'
import type { User } from '../../api/types'
import { useToast } from '../../components/ui/toastContext'
import { AuthContext } from './authContext'
import { SESSION_STORAGE_KEY, hasExpired, tokenExpiresAt, type StoredSession } from './session'
import { createSessionStore, type SessionStore } from './sessionStore'
import { SplashScreen } from './SplashScreen'

export const EXPIRED_MESSAGE = 'Your session has expired. Please log in again.'

function createSessionClient(baseUrl: string, store: SessionStore): ApiClient {
  return createApiClient({
    baseUrl,
    getToken: () => store.read()?.token ?? null,
    onUnauthorized: () => {
      if (store.read()) {
        store.end(EXPIRED_MESSAGE)
      }
    },
  })
}

type AuthProviderProps = {
  baseUrl: string
  children: ReactNode
}

export function AuthProvider({ baseUrl, children }: AuthProviderProps) {
  const queryClient = useQueryClient()
  const { notify } = useToast()
  const [store] = useState(createSessionStore)
  const [api] = useState(() => createSessionClient(baseUrl, store))
  const session = useSyncExternalStore(store.subscribe, store.read)
  const [verifiedToken, setVerifiedToken] = useState<string | null>(null)
  const isRestoring = session !== null && session.token !== verifiedToken

  const login = useCallback(
    (next: StoredSession) => {
      store.start(next)
      setVerifiedToken(next.token)
    },
    [store],
  )

  const logout = useCallback((message?: string) => store.end(message), [store])

  useEffect(
    () =>
      store.onEnd((message) => {
        queryClient.clear()
        if (message) {
          notify(message, 'info')
        }
      }),
    [store, queryClient, notify],
  )

  useEffect(() => {
    const stored = store.read()
    if (!stored) {
      return
    }
    if (hasExpired(stored.token)) {
      store.end(EXPIRED_MESSAGE)
      return
    }
    api
      .get<User>('/api/auth/me')
      .then((user) => login({ token: stored.token, user }))
      .catch(() => setVerifiedToken(stored.token))
  }, [api, store, login])

  useEffect(() => {
    const expiresAt = session ? tokenExpiresAt(session.token) : null
    if (expiresAt === null) {
      return
    }
    const timer = setTimeout(() => logout(EXPIRED_MESSAGE), Math.max(expiresAt - Date.now(), 0))
    return () => clearTimeout(timer)
  }, [session, logout])

  useEffect(() => {
    function syncWithOtherTabs(event: StorageEvent) {
      if (event.key !== SESSION_STORAGE_KEY) {
        return
      }
      store.reload()
      setVerifiedToken(store.read()?.token ?? null)
      if (!store.read()) {
        queryClient.clear()
      }
    }
    window.addEventListener('storage', syncWithOtherTabs)
    return () => window.removeEventListener('storage', syncWithOtherTabs)
  }, [store, queryClient])

  const auth = useMemo(
    () => ({
      user: session?.user ?? null,
      isAdmin: session?.user.role === 'admin',
      api,
      login,
      logout,
    }),
    [session, api, login, logout],
  )

  if (isRestoring) {
    return <SplashScreen />
  }
  return <AuthContext.Provider value={auth}>{children}</AuthContext.Provider>
}
