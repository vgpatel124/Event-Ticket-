import { QueryClient } from '@tanstack/react-query'
import { ApiError } from '../api/errors'

const MAXIMUM_RETRIES = 2
const STALE_MILLISECONDS = 30_000

function isClientError(error: unknown): boolean {
  return error instanceof ApiError && error.status >= 400 && error.status < 500
}

export function shouldRetry(failureCount: number, error: unknown): boolean {
  return !isClientError(error) && failureCount < MAXIMUM_RETRIES
}

export function createQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: { retry: shouldRetry, staleTime: STALE_MILLISECONDS, refetchOnWindowFocus: false },
      mutations: { retry: false },
    },
  })
}
