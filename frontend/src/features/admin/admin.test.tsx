import { screen, waitFor, within } from '@testing-library/react'
import { HttpResponse, http } from 'msw'
import { beforeEach, describe, expect, it } from 'vitest'
import type { EventItem } from '../../api/types'
import { DEVCONF, JAZZ } from '../../test/events'
import { GRACE } from '../../test/fixtures'
import { meHandler } from '../../test/handlers'
import { renderApp, storeSession } from '../../test/renderApp'
import { TEST_API_URL, server } from '../../test/server'

const EVENTS_URL = `${TEST_API_URL}/api/events`
const EDITABLE = { ...JAZZ, starts_at: '2027-06-10T18:00:00.000Z' }

function serveEvents(events: EventItem[]) {
  let current = events
  server.use(
    http.get(EVENTS_URL, () => HttpResponse.json(current)),
    http.get(`${EVENTS_URL}/:id`, ({ params }) => {
      const found = current.find((event) => event.id === Number(params.id))
      if (!found) {
        return HttpResponse.json({ error: 'EVENT_NOT_FOUND', message: 'Event not found.' }, { status: 404 })
      }
      return HttpResponse.json(found)
    }),
  )
  return (next: EventItem[]) => {
    current = next
  }
}

async function fillEventForm(user: ReturnType<typeof renderApp>['user']) {
  await user.type(await screen.findByLabelText('Code'), 'ROCK-27')
  await user.type(screen.getByLabelText('Name'), 'Rock Festival')
  await user.type(screen.getByLabelText('Venue'), 'Hill Park')
  await user.selectOptions(screen.getByLabelText('Category'), 'concert')
  await user.type(screen.getByLabelText('Starts at'), '2027-05-01T19:30')
  await user.type(screen.getByLabelText('Ticket price'), '25.50')
  await user.type(screen.getByLabelText('Seats'), '100')
}

describe('manage events', () => {
  beforeEach(() => {
    storeSession(GRACE)
    server.use(meHandler(GRACE))
  })

  it('lists events in a table with actions and a link to create one', async () => {
    serveEvents([JAZZ, DEVCONF])
    renderApp('/admin/events')

    const row = await screen.findByRole('row', { name: /Jazz Night/ })
    expect(within(row).getByText('JAZZ-01')).toBeInTheDocument()
    expect(within(row).getByText('$25.00')).toBeInTheDocument()
    expect(within(row).getByText('120')).toBeInTheDocument()
    expect(within(row).getByRole('link', { name: 'Edit Jazz Night' })).toHaveAttribute('href', '/admin/events/1/edit')
    expect(screen.getAllByRole('row')).toHaveLength(3)
    expect(screen.getByRole('link', { name: 'New event' })).toHaveAttribute('href', '/admin/events/new')
  })

  it('shows an empty state with a way to create the first event', async () => {
    serveEvents([])
    renderApp('/admin/events')

    expect(await screen.findByText('No events yet')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Create an event' })).toHaveAttribute('href', '/admin/events/new')
  })

  it('deletes an event after confirming', async () => {
    const setEvents = serveEvents([JAZZ, DEVCONF])
    let deleted = 0
    server.use(
      http.delete(`${EVENTS_URL}/1`, () => {
        deleted += 1
        setEvents([DEVCONF])
        return new HttpResponse(null, { status: 204 })
      }),
    )
    const { user } = renderApp('/admin/events')
    const row = await screen.findByRole('row', { name: /Jazz Night/ })

    await user.click(within(row).getByRole('button', { name: 'Delete Jazz Night' }))
    const dialog = await screen.findByRole('dialog', { name: 'Delete Jazz Night?' })
    await user.click(within(dialog).getByRole('button', { name: 'Yes, delete event' }))

    expect(await screen.findByText('Jazz Night deleted')).toBeInTheDocument()
    await waitFor(() => expect(screen.queryByRole('row', { name: /Jazz Night/ })).not.toBeInTheDocument())
    expect(deleted).toBe(1)
  })

  it('explains why an event with bookings cannot be deleted', async () => {
    serveEvents([JAZZ])
    server.use(
      http.delete(`${EVENTS_URL}/1`, () =>
        HttpResponse.json(
          { error: 'EVENT_HAS_BOOKINGS', message: 'This event has confirmed bookings and cannot be deleted.' },
          { status: 409 },
        ),
      ),
    )
    const { user } = renderApp('/admin/events')
    const row = await screen.findByRole('row', { name: /Jazz Night/ })

    await user.click(within(row).getByRole('button', { name: 'Delete Jazz Night' }))
    await user.click(await screen.findByRole('button', { name: 'Yes, delete event' }))

    expect(await screen.findByText('This event has confirmed bookings and cannot be deleted.')).toBeInTheDocument()
    expect(screen.getByRole('row', { name: /Jazz Night/ })).toBeInTheDocument()
  })

  it('adds seats from a dialog and updates the table', async () => {
    const setEvents = serveEvents([JAZZ])
    let sent: unknown = null
    server.use(
      http.post(`${EVENTS_URL}/1/add-seats`, async ({ request }) => {
        sent = await request.json()
        const updated = { ...JAZZ, seats_available: 170 }
        setEvents([updated])
        return HttpResponse.json(updated)
      }),
    )
    const { user } = renderApp('/admin/events')
    const row = await screen.findByRole('row', { name: /Jazz Night/ })

    await user.click(within(row).getByRole('button', { name: 'Add seats to Jazz Night' }))
    const dialog = await screen.findByRole('dialog', { name: 'Add seats to Jazz Night' })
    await user.type(within(dialog).getByLabelText('Seats to add'), '50')
    await user.click(within(dialog).getByRole('button', { name: 'Add seats' }))

    expect(await screen.findByText('Added 50 seats to Jazz Night')).toBeInTheDocument()
    expect(sent).toEqual({ seats: 50 })
    expect(await within(screen.getByRole('row', { name: /Jazz Night/ })).findByText('170')).toBeInTheDocument()
  })

  it('rejects adding zero seats without a request', async () => {
    serveEvents([JAZZ])
    let requests = 0
    server.use(
      http.post(`${EVENTS_URL}/1/add-seats`, () => {
        requests += 1
        return HttpResponse.json(JAZZ)
      }),
    )
    const { user } = renderApp('/admin/events')
    const row = await screen.findByRole('row', { name: /Jazz Night/ })
    await user.click(within(row).getByRole('button', { name: 'Add seats to Jazz Night' }))
    const dialog = await screen.findByRole('dialog', { name: 'Add seats to Jazz Night' })

    await user.type(within(dialog).getByLabelText('Seats to add'), '0')
    await user.click(within(dialog).getByRole('button', { name: 'Add seats' }))

    expect(within(dialog).getByText('Add at least 1 seat')).toBeInTheDocument()
    expect(requests).toBe(0)
  })
})

describe('create and edit events', () => {
  beforeEach(() => {
    storeSession(GRACE)
    server.use(meHandler(GRACE))
  })

  it('creates an event with the price in cents and the time in UTC', async () => {
    serveEvents([])
    let sent: unknown = null
    server.use(
      http.post(EVENTS_URL, async ({ request }) => {
        sent = await request.json()
        return HttpResponse.json({ ...JAZZ, id: 9 }, { status: 201 })
      }),
    )
    const { user, router } = renderApp('/admin/events/new')
    expect(await screen.findByRole('heading', { name: 'New event' })).toBeInTheDocument()

    await fillEventForm(user)
    await user.click(screen.getByRole('button', { name: 'Create event' }))

    expect(await screen.findByText('Rock Festival created')).toBeInTheDocument()
    expect(sent).toEqual({
      code: 'ROCK-27',
      name: 'Rock Festival',
      venue: 'Hill Park',
      category: 'concert',
      starts_at: new Date('2027-05-01T19:30').toISOString(),
      ticket_price_cents: 2550,
      seats_available: 100,
    })
    await waitFor(() => expect(router.state.location.pathname).toBe('/admin/events'))
  })

  it('shows inline errors and sends nothing when the form is incomplete', async () => {
    serveEvents([])
    let requests = 0
    server.use(
      http.post(EVENTS_URL, () => {
        requests += 1
        return HttpResponse.json(JAZZ, { status: 201 })
      }),
    )
    const { user } = renderApp('/admin/events/new')

    await user.type(await screen.findByLabelText('Ticket price'), '-5')
    await user.click(screen.getByRole('button', { name: 'Create event' }))

    expect(screen.getByText('Code is required')).toBeInTheDocument()
    expect(screen.getByText('Name is required')).toBeInTheDocument()
    expect(screen.getByText('Price cannot be negative')).toBeInTheDocument()
    expect(screen.getByLabelText('Code')).toHaveAttribute('aria-invalid', 'true')
    expect(screen.getByLabelText('Code')).toHaveFocus()
    expect(requests).toBe(0)
  })

  it('shows a duplicate code from the server under the code field', async () => {
    serveEvents([])
    server.use(
      http.post(EVENTS_URL, () =>
        HttpResponse.json(
          { error: 'DUPLICATE_EVENT_CODE', message: 'An event with this code already exists.' },
          { status: 409 },
        ),
      ),
    )
    const { user } = renderApp('/admin/events/new')

    await fillEventForm(user)
    await user.click(screen.getByRole('button', { name: 'Create event' }))

    expect(await screen.findByText('An event with this code already exists.')).toBeInTheDocument()
    expect(screen.getByLabelText('Code')).toHaveAttribute('aria-invalid', 'true')
  })

  it('prefills the edit form and saves changes', async () => {
    serveEvents([EDITABLE])
    const captured: { body: Record<string, unknown> } = { body: {} }
    server.use(
      http.put(`${EVENTS_URL}/1`, async ({ request }) => {
        captured.body = (await request.json()) as Record<string, unknown>
        return HttpResponse.json({ ...EDITABLE, name: 'Jazz Night Live' })
      }),
    )
    const { user, router } = renderApp('/admin/events/1/edit')

    const name = await screen.findByLabelText('Name')
    await waitFor(() => expect(name).toHaveValue('Jazz Night'))
    expect(screen.getByLabelText('Ticket price')).toHaveValue(25)
    expect(screen.getByLabelText('Code')).toHaveValue('JAZZ-01')
    await user.clear(name)
    await user.type(name, 'Jazz Night Live')
    await user.click(screen.getByRole('button', { name: 'Save changes' }))

    expect(await screen.findByText('Jazz Night Live updated')).toBeInTheDocument()
    expect(captured.body).toEqual({
      code: 'JAZZ-01',
      name: 'Jazz Night Live',
      venue: 'Blue Note Hall',
      category: 'concert',
      starts_at: EDITABLE.starts_at,
      ticket_price_cents: 2500,
      seats_available: 120,
    })
    await waitFor(() => expect(router.state.location.pathname).toBe('/admin/events'))
  })

  it('shows not found for an unknown event', async () => {
    serveEvents([JAZZ])
    renderApp('/admin/events/99/edit')

    expect(await screen.findByRole('alert')).toHaveTextContent('Event not found.')
  })
})
