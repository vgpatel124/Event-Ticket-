import type { User } from '../../api/types'

export const SESSION_STORAGE_KEY = 'encore.session'

export type StoredSession = {
  token: string
  user: User
}
