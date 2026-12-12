import { screen, waitFor, within } from '@testing-library/react'
import { HttpResponse, http } from 'msw'
import { beforeEach, describe, expect, it } from 'vitest'
import type { MyBooking } from '../../api/types'
import { CANCELLED_BOOKING, PAST_BOOKING, UPCOMING_BOOKING } from '../../test/bookings'
import { deferred } from '../../test/deferred'
import { ADA } from '../../test/fixtures'
import { meHandler } from '../../test/handlers'
import { renderApp, storeSession } from '../../test/renderApp'
import { TEST_API_URL, server } from '../../test/server'

const ALL = [UPCOMING_BOOKING, PAST_BOOKING, CANCELLED_BOOKING]

function serveBookings(bookings: MyBooking[]) {
  let current = bookings
  server.use(http.get(`${TEST_API_URL}/api/bookings/me`, () => HttpResponse.json(current)))
  return (next: MyBooking[]) => {
    current = next
  }
}

function cancelled(booking: MyBooking): MyBooking {
  return { ...booking, status: 'cancelled', cancelled_at: new Date().toISOString() }
}

describe('my bookings', () => {
  beforeEach(() => {
    storeSession(ADA)
    server.use(meHandler(ADA))
  })

  it('shows a loading state, then upcoming bookings with their details', async () => {
    serveBookings(ALL)
    renderApp('/bookings')

    expect(await screen.findByRole('status', { name: 'Loading bookings' })).toBeInTheDocument()
    const card = await screen.findByRole('article', { name: 'Jazz Night' })
    expect(within(card).getByText('Confirmed')).toBeInTheDocument()
    expect(within(card).getByText('2 tickets')).toBeInTheDocument()
    expect(within(card).getByText('$50.00')).toBeInTheDocument()
    expect(within(card).getByText(/Booked on/)).toBeInTheDocument()
    expect(screen.getByRole('tab', { name: 'Upcoming' })).toHaveAttribute('aria-selected', 'true')
    expect(screen.getAllByRole('article')).toHaveLength(1)
  })

  it('splits bookings into upcoming, past and cancelled tabs', async () => {
    serveBookings(ALL)
    const { user } = renderApp('/bookings')
    await screen.findByRole('article', { name: 'Jazz Night' })

    await user.click(screen.getByRole('tab', { name: 'Past' }))
    const past = screen.getByRole('article', { name: 'Opera Gala' })
    expect(within(past).queryByRole('button', { name: 'Cancel booking' })).not.toBeInTheDocument()

    await user.click(screen.getByRole('tab', { name: 'Cancelled' }))
    const gone = screen.getByRole('article', { name: 'DevConf' })
    expect(within(gone).getByText('Cancelled')).toBeInTheDocument()
    expect(within(gone).queryByRole('button', { name: 'Cancel booking' })).not.toBeInTheDocument()
  })

  it('cancels after confirming and moves the booking to the cancelled tab', async () => {
    const setBookings = serveBookings([UPCOMING_BOOKING])
    let requests = 0
    server.use(
      http.post(`${TEST_API_URL}/api/bookings/10/cancel`, () => {
        requests += 1
        setBookings([cancelled(UPCOMING_BOOKING)])
        return HttpResponse.json(cancelled(UPCOMING_BOOKING))
      }),
    )
    const { user } = renderApp('/bookings')
    const card = await screen.findByRole('article', { name: 'Jazz Night' })

    await user.click(within(card).getByRole('button', { name: 'Cancel booking' }))
    const dialog = await screen.findByRole('dialog', { name: 'Cancel your Jazz Night booking?' })
    await user.click(within(dialog).getByRole('button', { name: 'Yes, cancel booking' }))

    expect(await screen.findByText('Booking cancelled. 2 seats returned.')).toBeInTheDocument()
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(await screen.findByText('No upcoming bookings')).toBeInTheDocument()
    await user.click(screen.getByRole('tab', { name: 'Cancelled' }))
    expect(screen.getByRole('article', { name: 'Jazz Night' })).toBeInTheDocument()
    expect(requests).toBe(1)
  })

  it('keeps the booking when the user changes their mind', async () => {
    serveBookings([UPCOMING_BOOKING])
    let requests = 0
    server.use(
      http.post(`${TEST_API_URL}/api/bookings/10/cancel`, () => {
        requests += 1
        return HttpResponse.json(cancelled(UPCOMING_BOOKING))
      }),
    )
    const { user } = renderApp('/bookings')
    const card = await screen.findByRole('article', { name: 'Jazz Night' })

    await user.click(within(card).getByRole('button', { name: 'Cancel booking' }))
    await user.click(await screen.findByRole('button', { name: 'Keep booking' }))

    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(requests).toBe(0)
  })

  it('sends one cancel request for a double click and disables the button meanwhile', async () => {
    serveBookings([UPCOMING_BOOKING])
    const gate = deferred()
    let requests = 0
    server.use(
      http.post(`${TEST_API_URL}/api/bookings/10/cancel`, async () => {
        requests += 1
        await gate.promise
        return HttpResponse.json(cancelled(UPCOMING_BOOKING))
      }),
    )
    const { user } = renderApp('/bookings')
    const card = await screen.findByRole('article', { name: 'Jazz Night' })
    await user.click(within(card).getByRole('button', { name: 'Cancel booking' }))
    const confirm = await screen.findByRole('button', { name: 'Yes, cancel booking' })

    await user.dblClick(confirm)

    await waitFor(() => expect(confirm).toBeDisabled())
    expect(requests).toBe(1)
    gate.resolve()
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(requests).toBe(1)
  })

  it('shows the server message when cancelling fails', async () => {
    serveBookings([UPCOMING_BOOKING])
    server.use(
      http.post(`${TEST_API_URL}/api/bookings/10/cancel`, () =>
        HttpResponse.json(
          { error: 'EVENT_ALREADY_STARTED', message: 'This event has already started.' },
          { status: 400 },
        ),
      ),
    )
    const { user } = renderApp('/bookings')
    const card = await screen.findByRole('article', { name: 'Jazz Night' })
    await user.click(within(card).getByRole('button', { name: 'Cancel booking' }))
    await user.click(await screen.findByRole('button', { name: 'Yes, cancel booking' }))

    expect(await screen.findByText('This event has already started.')).toBeInTheDocument()
  })

  it('shows an empty state with a way to browse events', async () => {
    serveBookings([])
    renderApp('/bookings')

    expect(await screen.findByText('No upcoming bookings')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Browse events' })).toHaveAttribute('href', '/')
  })

  it('shows an error with a retry', async () => {
    let attempts = 0
    server.use(
      http.get(`${TEST_API_URL}/api/bookings/me`, () => {
        attempts += 1
        if (attempts === 1) {
          return HttpResponse.json(
            { error: 'VALIDATION_ERROR', message: 'Bookings could not be loaded.' },
            { status: 422 },
          )
        }
        return HttpResponse.json([UPCOMING_BOOKING])
      }),
    )
    const { user } = renderApp('/bookings')

    expect(await screen.findByRole('alert')).toHaveTextContent('Bookings could not be loaded.')
    await user.click(screen.getByRole('button', { name: 'Try again' }))

    expect(await screen.findByRole('article', { name: 'Jazz Night' })).toBeInTheDocument()
  })
})
