import { QueryClientProvider } from '@tanstack/react-query'
import { useState, type ReactNode } from 'react'
import { ToastProvider } from '../components/ui/ToastProvider'
import { AuthProvider } from '../features/auth/AuthProvider'
import { createQueryClient } from './queryClient'

type AppProvidersProps = {
  baseUrl: string
  children: ReactNode
}

export function AppProviders({ baseUrl, children }: AppProvidersProps) {
  const [queryClient] = useState(createQueryClient)
  return (
    <QueryClientProvider client={queryClient}>
      <ToastProvider>
        <AuthProvider baseUrl={baseUrl}>{children}</AuthProvider>
      </ToastProvider>
    </QueryClientProvider>
  )
}
