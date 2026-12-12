import { createApiClient, type ApiClient } from '../../api/client'
import type { User } from '../../api/types'

export type AuthState = {
  user: User | null
  logout: () => void
}

export function useAuth(): AuthState {
  return { user: null, logout: () => undefined }
}

export function useApiClient(): ApiClient {
  return createApiClient({ baseUrl: 'http://api.test', getToken: () => null, onUnauthorized: () => undefined })
}
