import type { MyBooking } from '../api/types'
import { inDays } from './events'

export function buildBooking(overrides: Partial<MyBooking> = {}): MyBooking {
  return {
    id: 10,
    event_id: 1,
    tickets: 2,
    unit_price_cents: 2500,
    total_price_cents: 5000,
    status: 'confirmed',
    booked_at: inDays(-2),
    cancelled_at: null,
    event: {
      id: 1,
      code: 'JAZZ-01',
      name: 'Jazz Night',
      venue: 'Blue Note Hall',
      category: 'concert',
      starts_at: inDays(3),
    },
    ...overrides,
  }
}

export const UPCOMING_BOOKING = buildBooking()

export const PAST_BOOKING = buildBooking({
  id: 11,
  event_id: 4,
  tickets: 1,
  unit_price_cents: 6000,
  total_price_cents: 6000,
  booked_at: inDays(-30),
  event: {
    id: 4,
    code: 'OPERA',
    name: 'Opera Gala',
    venue: 'Grand Theatre',
    category: 'theatre',
    starts_at: inDays(-5),
  },
})

export const CANCELLED_BOOKING = buildBooking({
  id: 12,
  event_id: 2,
  tickets: 3,
  unit_price_cents: 9900,
  total_price_cents: 29700,
  status: 'cancelled',
  cancelled_at: inDays(-1),
  event: {
    id: 2,
    code: 'DEV-24',
    name: 'DevConf',
    venue: 'Expo Centre',
    category: 'conference',
    starts_at: inDays(10),
  },
})
