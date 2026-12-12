const PRICE_LOCALE = 'en-US'
const CURRENCY = 'USD'
const CENTS_PER_UNIT = 100
const MINUTE = 60 * 1000
const HOUR = 60 * MINUTE
const DAY = 24 * HOUR

const priceFormat = new Intl.NumberFormat(PRICE_LOCALE, { style: 'currency', currency: CURRENCY })

const dateTimeFormat = new Intl.DateTimeFormat(undefined, {
  weekday: 'short',
  day: 'numeric',
  month: 'short',
  year: 'numeric',
  hour: 'numeric',
  minute: '2-digit',
})

const dateFormat = new Intl.DateTimeFormat(undefined, {
  day: 'numeric',
  month: 'short',
  year: 'numeric',
})

export function formatPrice(cents: number): string {
  if (cents === 0) {
    return 'Free'
  }
  return priceFormat.format(cents / CENTS_PER_UNIT)
}

export function formatDateTime(iso: string): string {
  return dateTimeFormat.format(new Date(iso))
}

export function formatDate(iso: string): string {
  return dateFormat.format(new Date(iso))
}

export function plural(count: number, unit: string): string {
  return `${count} ${unit}${count === 1 ? '' : 's'}`
}

export function startsLabel(startsAt: string, now: Date = new Date()): string {
  const remaining = new Date(startsAt).getTime() - now.getTime()
  if (remaining <= 0) {
    return 'Already started'
  }
  if (remaining < HOUR) {
    return `Starts in ${plural(Math.max(Math.round(remaining / MINUTE), 1), 'minute')}`
  }
  if (remaining < DAY) {
    return `Starts in ${plural(Math.floor(remaining / HOUR), 'hour')}`
  }
  const days = Math.floor(remaining / DAY)
  return days === 1 ? 'Starts tomorrow' : `Starts in ${plural(days, 'day')}`
}

export function hasStarted(startsAt: string, now: Date = new Date()): boolean {
  return new Date(startsAt).getTime() <= now.getTime()
}
