import type { EventItem } from '../api/types'

const HOUR = 60 * 60 * 1000
const DAY = 24 * HOUR

export function inDays(days: number): string {
  return new Date(Date.now() + days * DAY + HOUR).toISOString()
}

export function buildEvent(overrides: Partial<EventItem> = {}): EventItem {
  return {
    id: 1,
    code: 'JAZZ-01',
    name: 'Jazz Night',
    venue: 'Blue Note Hall',
    category: 'concert',
    starts_at: inDays(3),
    ticket_price_cents: 2500,
    seats_available: 120,
    ...overrides,
  }
}

export const JAZZ = buildEvent()

export const DEVCONF = buildEvent({
  id: 2,
  code: 'DEV-24',
  name: 'DevConf',
  venue: 'Expo Centre',
  category: 'conference',
  ticket_price_cents: 9900,
  seats_available: 3,
})

export const DERBY = buildEvent({
  id: 3,
  code: 'DERBY',
  name: 'City Derby',
  venue: 'Riverside Stadium',
  category: 'sports',
  ticket_price_cents: 4000,
  seats_available: 0,
})
