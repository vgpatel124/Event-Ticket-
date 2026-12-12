import type { ReactNode } from 'react'

type AppProvidersProps = {
  baseUrl: string
  children: ReactNode
}

export function AppProviders({ children }: AppProvidersProps) {
  return <>{children}</>
}
