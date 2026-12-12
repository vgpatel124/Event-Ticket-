import { useMutation } from '@tanstack/react-query'
import type { TokenResponse } from '../../../api/types'
import { useAuth } from '../authContext'

export type Credentials = {
  email: string
  password: string
}

export function useLogin() {
  const { api, login } = useAuth()
  return useMutation({
    mutationFn: (credentials: Credentials) =>
      api.post<TokenResponse>('/api/auth/login', credentials),
    onSuccess: (response) => login({ token: response.access_token, user: response.user }),
  })
}
