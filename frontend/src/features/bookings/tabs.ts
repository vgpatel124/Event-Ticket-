import type { BookingGroup } from './rules'

export const TABS: { group: BookingGroup; label: string }[] = [
  { group: 'upcoming', label: 'Upcoming' },
  { group: 'past', label: 'Past' },
  { group: 'cancelled', label: 'Cancelled' },
]

export function tabId(group: BookingGroup): string {
  return `bookings-tab-${group}`
}
