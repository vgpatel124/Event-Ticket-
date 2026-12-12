import { useMutation } from '@tanstack/react-query'
import type { TokenResponse, User } from '../../../api/types'
import { useAuth } from '../authContext'

export type Registration = {
  name: string
  email: string
  password: string
}

export function useRegister() {
  const { api, login } = useAuth()
  return useMutation({
    mutationFn: async (registration: Registration) => {
      await api.post<User>('/api/auth/register', registration)
      return api.post<TokenResponse>('/api/auth/login', {
        email: registration.email,
        password: registration.password,
      })
    },
    onSuccess: (response) => login({ token: response.access_token, user: response.user }),
  })
}
