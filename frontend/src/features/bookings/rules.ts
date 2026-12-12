import type { MyBooking } from '../../api/types'
import { hasStarted, plural } from '../events/format'

export type BookingGroup = 'upcoming' | 'past' | 'cancelled'

export const MINIMUM_TICKETS = 1

export function ticketError(value: string, seats: number): string | undefined {
  const count = Number(value)
  if (value.trim() === '' || count < MINIMUM_TICKETS) {
    return 'Choose at least 1 ticket'
  }
  if (!Number.isInteger(count)) {
    return 'Whole tickets only'
  }
  if (count > seats) {
    return `Only ${plural(seats, 'seat')} left`
  }
  return undefined
}

export function bookingGroup(booking: MyBooking, now: Date = new Date()): BookingGroup {
  if (booking.status === 'cancelled') {
    return 'cancelled'
  }
  return hasStarted(booking.event.starts_at, now) ? 'past' : 'upcoming'
}
