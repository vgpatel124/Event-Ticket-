export function formatPrice(cents: number): string {
  return String(cents)
}

export function startsLabel(startsAt: string, now: Date = new Date()): string {
  return `${startsAt}${now.toISOString()}`
}
