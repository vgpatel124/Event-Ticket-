import { describe, expect, it } from 'vitest'
import { makeToken } from '../../test/tokens'
import { SESSION_STORAGE_KEY, hasExpired, readSession, tokenExpiresAt } from './session'

describe('session storage', () => {
  it('reads nothing from broken storage', () => {
    localStorage.setItem(SESSION_STORAGE_KEY, '{not json')

    expect(readSession()).toBeNull()
  })

  it('reads the expiry time from the token', () => {
    const token = makeToken(60)

    expect(tokenExpiresAt(token)).toBeGreaterThan(Date.now())
    expect(hasExpired(token)).toBe(false)
    expect(hasExpired(makeToken(-1))).toBe(true)
  })

  it('treats a token without a readable expiry as not expiring', () => {
    expect(tokenExpiresAt('not-a-token')).toBeNull()
    expect(hasExpired('not-a-token')).toBe(false)
  })
})
