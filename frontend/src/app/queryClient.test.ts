import { describe, expect, it } from 'vitest'
import { ApiError } from '../api/errors'
import { shouldRetry } from './queryClient'

describe('shouldRetry', () => {
  it('never retries a client error', () => {
    expect(shouldRetry(0, new ApiError(404, 'EVENT_NOT_FOUND', 'Missing'))).toBe(false)
  })

  it('retries network and server errors twice', () => {
    const offline = new ApiError(0, 'NETWORK_ERROR', 'Offline')

    expect(shouldRetry(1, offline)).toBe(true)
    expect(shouldRetry(2, offline)).toBe(false)
  })
})
