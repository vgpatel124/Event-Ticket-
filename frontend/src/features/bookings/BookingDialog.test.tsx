import { screen, waitFor, within } from '@testing-library/react'
import { HttpResponse, http } from 'msw'
import { beforeEach, describe, expect, it } from 'vitest'
import type { EventItem } from '../../api/types'
import { DERBY, DEVCONF, JAZZ, buildEvent, inDays } from '../../test/events'
import { deferred } from '../../test/deferred'
import { ADA } from '../../test/fixtures'
import { meHandler } from '../../test/handlers'
import { renderApp, storeSession } from '../../test/renderApp'
import { TEST_API_URL, server } from '../../test/server'

const STARTED = buildEvent({ id: 5, name: 'Morning Run', category: 'sports', starts_at: inDays(-1) })

function serveEvents(events: EventItem[]) {
  let current = events
  server.use(http.get(`${TEST_API_URL}/api/events`, () => HttpResponse.json(current)))
  return (next: EventItem[]) => {
    current = next
  }
}

async function openBooking(eventName: string) {
  const view = renderApp('/')
  const card = await screen.findByRole('article', { name: eventName })
  await view.user.click(within(card).getByRole('button', { name: 'Book' }))
  const dialog = await screen.findByRole('dialog', { name: `Book ${eventName}` })
  return { ...view, card, dialog }
}

describe('booking from an event card', () => {
  beforeEach(() => {
    storeSession(ADA)
    server.use(meHandler(ADA))
  })

  it('disables booking with a visible reason when sold out or started', async () => {
    serveEvents([DERBY, STARTED])
    renderApp('/')

    const derby = await screen.findByRole('article', { name: 'City Derby' })
    expect(within(derby).getByRole('button', { name: 'Sold out' })).toBeDisabled()
    const run = screen.getByRole('article', { name: 'Morning Run' })
    expect(within(run).getByRole('button', { name: 'Event started' })).toBeDisabled()
  })

  it('opens a dialog with one ticket, the live total and focus on the quantity', async () => {
    serveEvents([JAZZ])
    const { dialog, user } = await openBooking('Jazz Night')

    const tickets = within(dialog).getByLabelText('Tickets')
    expect(tickets).toHaveValue(1)
    expect(tickets).toHaveFocus()
    expect(within(dialog).getByTestId('booking-total')).toHaveTextContent('$25.00')

    await user.click(within(dialog).getByRole('button', { name: 'Add a ticket' }))

    expect(tickets).toHaveValue(2)
    expect(within(dialog).getByTestId('booking-total')).toHaveTextContent('$50.00')
  })

  it('keeps the stepper between 1 and the seats available', async () => {
    serveEvents([DEVCONF])
    const { dialog, user } = await openBooking('DevConf')
    const add = within(dialog).getByRole('button', { name: 'Add a ticket' })
    const remove = within(dialog).getByRole('button', { name: 'Remove a ticket' })

    expect(remove).toBeDisabled()
    await user.click(add)
    await user.click(add)

    expect(within(dialog).getByLabelText('Tickets')).toHaveValue(3)
    expect(add).toBeDisabled()
  })

  it('validates a typed quantity inline and blocks confirm', async () => {
    serveEvents([DEVCONF])
    const { dialog, user } = await openBooking('DevConf')
    const tickets = within(dialog).getByLabelText('Tickets')
    const confirm = within(dialog).getByRole('button', { name: 'Confirm booking' })

    await user.clear(tickets)
    await user.type(tickets, '7')
    expect(within(dialog).getByText('Only 3 seats left')).toBeInTheDocument()
    expect(tickets).toHaveAttribute('aria-invalid', 'true')
    expect(confirm).toBeDisabled()

    await user.clear(tickets)
    await user.type(tickets, '0')
    expect(within(dialog).getByText('Choose at least 1 ticket')).toBeInTheDocument()
    expect(confirm).toBeDisabled()
  })

  it('books, confirms, shows a toast and updates seats on screen', async () => {
    const setEvents = serveEvents([JAZZ])
    let sent: unknown = null
    server.use(
      http.post(`${TEST_API_URL}/api/events/1/book`, async ({ request }) => {
        sent = await request.json()
        setEvents([{ ...JAZZ, seats_available: 118 }])
        return HttpResponse.json({ id: 50, event_id: 1, tickets: 2 }, { status: 201 })
      }),
    )
    const { dialog, card, user } = await openBooking('Jazz Night')

    await user.click(within(dialog).getByRole('button', { name: 'Add a ticket' }))
    await user.click(within(dialog).getByRole('button', { name: 'Confirm booking' }))

    expect(await within(dialog).findByRole('heading', { name: "You're going!" })).toBeInTheDocument()
    expect(within(dialog).getByRole('link', { name: 'View my bookings' })).toHaveAttribute('href', '/bookings')
    expect(screen.getByText('Booked 2 tickets for Jazz Night')).toBeInTheDocument()
    expect(sent).toEqual({ tickets: 2 })
    expect(await within(card).findByText('118 seats left')).toBeInTheDocument()
  })

  it('sends one request for a double click and disables confirm until it settles', async () => {
    serveEvents([JAZZ])
    const gate = deferred()
    let requests = 0
    server.use(
      http.post(`${TEST_API_URL}/api/events/1/book`, async () => {
        requests += 1
        await gate.promise
        return HttpResponse.json({ id: 50 }, { status: 201 })
      }),
    )
    const { dialog, user } = await openBooking('Jazz Night')
    const confirm = within(dialog).getByRole('button', { name: 'Confirm booking' })

    await user.dblClick(confirm)

    await waitFor(() => expect(confirm).toBeDisabled())
    expect(requests).toBe(1)
    gate.resolve()
    expect(await within(dialog).findByRole('heading', { name: "You're going!" })).toBeInTheDocument()
    expect(requests).toBe(1)
  })

  it('shows the server message when booking fails', async () => {
    serveEvents([JAZZ])
    server.use(
      http.post(`${TEST_API_URL}/api/events/1/book`, () =>
        HttpResponse.json(
          { error: 'INSUFFICIENT_SEATS', message: 'Only 1 seat is left for this event.' },
          { status: 409 },
        ),
      ),
    )
    const { dialog, user } = await openBooking('Jazz Night')

    await user.click(within(dialog).getByRole('button', { name: 'Confirm booking' }))

    expect(await within(dialog).findByRole('alert')).toHaveTextContent(
      'Only 1 seat is left for this event.',
    )
    expect(within(dialog).getByRole('button', { name: 'Confirm booking' })).toBeEnabled()
  })

  it('closes on Escape without booking', async () => {
    serveEvents([JAZZ])
    const { user } = await openBooking('Jazz Night')

    await user.keyboard('{Escape}')

    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
  })
})
