export type Role = 'user' | 'admin'

export type Category = 'concert' | 'conference' | 'sports' | 'theatre'

export type BookingStatus = 'confirmed' | 'cancelled'

export type User = {
  id: number
  name: string
  email: string
  role: Role
}

export type TokenResponse = {
  access_token: string
  token_type: 'bearer'
  user: User
}

export type EventItem = {
  id: number
  code: string
  name: string
  venue: string
  category: Category
  starts_at: string
  ticket_price_cents: number
  seats_available: number
}

export type EventSummary = Omit<EventItem, 'ticket_price_cents' | 'seats_available'>

export type Booking = {
  id: number
  event_id: number
  tickets: number
  unit_price_cents: number
  total_price_cents: number
  status: BookingStatus
  booked_at: string
  cancelled_at: string | null
}

export type MyBooking = Booking & {
  event: EventSummary
}

export type ErrorBody = {
  error: string
  message: string
}
