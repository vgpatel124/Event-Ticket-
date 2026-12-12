import type { Category, EventItem } from '../../api/types'
import { isCategory } from '../events/categories'

export type EventFormValues = {
  code: string
  name: string
  venue: string
  category: Category | ''
  startsAt: string
  price: string
  seats: string
}

export type EventFormErrors = Partial<Record<keyof EventFormValues, string>>

export type EventRequest = {
  code: string
  name: string
  venue: string
  category: Category
  starts_at: string
  ticket_price_cents: number
  seats_available: number
}

export const EMPTY_EVENT_FORM: EventFormValues = {
  code: '',
  name: '',
  venue: '',
  category: '',
  startsAt: '',
  price: '',
  seats: '',
}

export const FIELD_ORDER = Object.keys(EMPTY_EVENT_FORM) as (keyof EventFormValues)[]

const CENTS_PER_UNIT = 100

const REQUIRED_MESSAGES: Record<keyof EventFormValues, string> = {
  code: 'Code is required',
  name: 'Name is required',
  venue: 'Venue is required',
  category: 'Category is required',
  startsAt: 'Start time is required',
  price: 'Price is required',
  seats: 'Seats are required',
}

function pad(value: number): string {
  return String(value).padStart(2, '0')
}

export function toLocalInput(iso: string): string {
  const date = new Date(iso)
  const day = `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
  return `${day}T${pad(date.getHours())}:${pad(date.getMinutes())}`
}

export function toFormValues(event: EventItem): EventFormValues {
  return {
    code: event.code,
    name: event.name,
    venue: event.venue,
    category: event.category,
    startsAt: toLocalInput(event.starts_at),
    price: (event.ticket_price_cents / CENTS_PER_UNIT).toFixed(2),
    seats: String(event.seats_available),
  }
}

function numberError(key: 'price' | 'seats', value: string): string | undefined {
  const number = Number(value)
  if (key === 'price') {
    return Number.isNaN(number) || number < 0 ? 'Price cannot be negative' : undefined
  }
  return Number.isInteger(number) && number >= 0 ? undefined : 'Seats must be a whole number, 0 or more'
}

export function checkEventForm(values: EventFormValues): EventFormErrors {
  const errors: EventFormErrors = {}
  FIELD_ORDER.forEach((key) => {
    if (values[key].trim() === '') {
      errors[key] = REQUIRED_MESSAGES[key]
    }
  })
  ;(['price', 'seats'] as const).forEach((key) => {
    const problem = errors[key] ? undefined : numberError(key, values[key])
    if (problem) {
      errors[key] = problem
    }
  })
  if (!errors.category && !isCategory(values.category)) {
    errors.category = REQUIRED_MESSAGES.category
  }
  return errors
}

export function toEventRequest(values: EventFormValues): EventRequest {
  return {
    code: values.code.trim(),
    name: values.name.trim(),
    venue: values.venue.trim(),
    category: values.category as Category,
    starts_at: new Date(values.startsAt).toISOString(),
    ticket_price_cents: Math.round(Number(values.price) * CENTS_PER_UNIT),
    seats_available: Number(values.seats),
  }
}
