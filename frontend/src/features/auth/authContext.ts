import { createContext, useContext } from 'react'
import type { ApiClient } from '../../api/client'
import type { User } from '../../api/types'
import type { StoredSession } from './session'

export type AuthState = {
  user: User | null
  isAdmin: boolean
  api: ApiClient
  login: (session: StoredSession) => void
  logout: (message?: string) => void
}

export const AuthContext = createContext<AuthState | null>(null)

export function useAuth(): AuthState {
  const auth = useContext(AuthContext)
  if (!auth) {
    throw new Error('useAuth must be used inside AuthProvider')
  }
  return auth
}

export function useApiClient(): ApiClient {
  return useAuth().api
}
