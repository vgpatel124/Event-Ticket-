import { describe, expect, it } from 'vitest'
import { formatPrice, startsLabel } from './format'

const NOW = new Date('2027-03-01T12:00:00Z')

describe('formatPrice', () => {
  it('formats cents as dollars', () => {
    expect(formatPrice(2500)).toBe('$25.00')
    expect(formatPrice(123456)).toBe('$1,234.56')
  })

  it('shows Free for a zero price', () => {
    expect(formatPrice(0)).toBe('Free')
  })
})

describe('startsLabel', () => {
  it('counts days ahead', () => {
    expect(startsLabel('2027-03-04T12:00:00Z', NOW)).toBe('Starts in 3 days')
  })

  it('says tomorrow for the next day', () => {
    expect(startsLabel('2027-03-02T13:00:00Z', NOW)).toBe('Starts tomorrow')
  })

  it('counts hours on the same day', () => {
    expect(startsLabel('2027-03-01T14:30:00Z', NOW)).toBe('Starts in 2 hours')
  })

  it('counts minutes in the last hour', () => {
    expect(startsLabel('2027-03-01T12:20:00Z', NOW)).toBe('Starts in 20 minutes')
  })

  it('says started once the time has passed', () => {
    expect(startsLabel('2027-03-01T11:00:00Z', NOW)).toBe('Already started')
  })
})
