import { describe, expect, it } from 'vitest'
import { CANCELLED_BOOKING, PAST_BOOKING, UPCOMING_BOOKING } from '../../test/bookings'
import { bookingGroup, ticketError } from './rules'

describe('ticketError', () => {
  it('accepts a whole number within the seats left', () => {
    expect(ticketError('3', 3)).toBeUndefined()
  })

  it('rejects empty, zero, fractional and too many tickets', () => {
    expect(ticketError('', 3)).toBe('Choose at least 1 ticket')
    expect(ticketError('0', 3)).toBe('Choose at least 1 ticket')
    expect(ticketError('1.5', 3)).toBe('Whole tickets only')
    expect(ticketError('2', 1)).toBe('Only 1 seat left')
  })
})

describe('bookingGroup', () => {
  it('sorts bookings into upcoming, past and cancelled', () => {
    expect(bookingGroup(UPCOMING_BOOKING)).toBe('upcoming')
    expect(bookingGroup(PAST_BOOKING)).toBe('past')
    expect(bookingGroup(CANCELLED_BOOKING)).toBe('cancelled')
  })
})
