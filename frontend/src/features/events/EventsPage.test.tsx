import { screen, within } from '@testing-library/react'
import { HttpResponse, http } from 'msw'
import { beforeEach, describe, expect, it } from 'vitest'
import type { EventItem } from '../../api/types'
import { DERBY, DEVCONF, JAZZ } from '../../test/events'
import { ADA } from '../../test/fixtures'
import { meHandler } from '../../test/handlers'
import { renderApp, storeSession } from '../../test/renderApp'
import { TEST_API_URL, server } from '../../test/server'

type Captured = { searches: URLSearchParams[]; lists: number }

function eventHandlers(listed: EventItem[], found: EventItem[] = listed): Captured {
  const captured: Captured = { searches: [], lists: 0 }
  server.use(
    http.get(`${TEST_API_URL}/api/events`, () => {
      captured.lists += 1
      return HttpResponse.json(listed)
    }),
    http.get(`${TEST_API_URL}/api/events/search`, ({ request }) => {
      captured.searches.push(new URL(request.url).searchParams)
      return HttpResponse.json(found)
    }),
  )
  return captured
}

describe('events dashboard', () => {
  beforeEach(() => {
    storeSession(ADA)
    server.use(meHandler(ADA))
  })

  it('shows a loading state, then a ticket card for every upcoming event', async () => {
    eventHandlers([JAZZ, DEVCONF, DERBY])
    renderApp('/')

    expect(await screen.findByRole('status', { name: 'Loading events' })).toBeInTheDocument()
    const card = await screen.findByRole('article', { name: 'Jazz Night' })
    expect(within(card).getByText('Blue Note Hall')).toBeInTheDocument()
    expect(within(card).getByText('Concert')).toBeInTheDocument()
    expect(within(card).getByText('$25.00')).toBeInTheDocument()
    expect(within(card).getByText('Starts in 3 days')).toBeInTheDocument()
    expect(within(card).getByText('120 seats left')).toBeInTheDocument()
    expect(screen.getAllByRole('article')).toHaveLength(3)
    expect(screen.getByText('3 events')).toBeInTheDocument()
  })

  it('warns when seats are low and marks a sold out event', async () => {
    eventHandlers([DEVCONF, DERBY])
    renderApp('/')

    const devConf = await screen.findByRole('article', { name: 'DevConf' })
    expect(within(devConf).getByText('Only 3 left')).toBeInTheDocument()
    expect(within(screen.getByRole('article', { name: 'City Derby' })).getByText('Sold out')).toBeInTheDocument()
  })

  it('shows a friendly empty state when nothing is scheduled', async () => {
    eventHandlers([])
    renderApp('/')

    expect(await screen.findByText('No upcoming events yet')).toBeInTheDocument()
  })

  it('shows the server message and retries on request', async () => {
    let attempts = 0
    server.use(
      http.get(`${TEST_API_URL}/api/events`, () => {
        attempts += 1
        if (attempts === 1) {
          return HttpResponse.json(
            { error: 'VALIDATION_ERROR', message: 'Events could not be loaded.' },
            { status: 422 },
          )
        }
        return HttpResponse.json([JAZZ])
      }),
    )
    const { user } = renderApp('/')

    expect(await screen.findByRole('alert')).toHaveTextContent('Events could not be loaded.')
    await user.click(screen.getByRole('button', { name: 'Try again' }))

    expect(await screen.findByRole('article', { name: 'Jazz Night' })).toBeInTheDocument()
  })
})

describe('search and filters', () => {
  beforeEach(() => {
    storeSession(ADA)
    server.use(meHandler(ADA))
  })

  it('searches with the filters from the URL and fills the form', async () => {
    const captured = eventHandlers([JAZZ, DEVCONF], [JAZZ])
    renderApp('/?name=jazz&minPrice=10')

    expect(await screen.findByRole('article', { name: 'Jazz Night' })).toBeInTheDocument()
    expect(screen.getByLabelText('Search events')).toHaveValue('jazz')
    expect(screen.getByLabelText('Min price')).toHaveValue(10)
    expect(captured.searches.at(-1)?.toString()).toBe('name=jazz&min_price=1000')
    expect(captured.lists).toBe(0)
  })

  it('puts submitted filters in the URL and searches with prices in cents', async () => {
    const captured = eventHandlers([JAZZ, DEVCONF], [DEVCONF])
    const { user, router } = renderApp('/')
    await screen.findByRole('article', { name: 'Jazz Night' })

    await user.type(screen.getByLabelText('Search events'), 'dev')
    await user.type(screen.getByLabelText('Venue'), 'expo')
    await user.type(screen.getByLabelText('Max price'), '120')
    await user.click(screen.getByRole('button', { name: 'Search' }))

    expect(await screen.findByText('1 event')).toBeInTheDocument()
    expect(router.state.location.search).toBe('?name=dev&venue=expo&maxPrice=120')
    expect(captured.searches.at(-1)?.toString()).toBe('name=dev&venue=expo&max_price=12000')
  })

  it('filters by category straight away', async () => {
    const captured = eventHandlers([JAZZ, DEVCONF], [DEVCONF])
    const { user, router } = renderApp('/')
    await screen.findByRole('article', { name: 'Jazz Night' })

    await user.click(screen.getByRole('button', { name: 'Conference' }))

    expect(await screen.findByText('1 event')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Conference' })).toHaveAttribute('aria-pressed', 'true')
    expect(router.state.location.search).toBe('?category=conference')
    expect(captured.searches.at(-1)?.get('category')).toBe('conference')
  })

  it('blocks a reversed price range without sending a search', async () => {
    const captured = eventHandlers([JAZZ])
    const { user, router } = renderApp('/')
    await screen.findByRole('article', { name: 'Jazz Night' })

    await user.type(screen.getByLabelText('Min price'), '50')
    await user.type(screen.getByLabelText('Max price'), '10')
    await user.click(screen.getByRole('button', { name: 'Search' }))

    expect(await screen.findByText('Max price must be at least the min price')).toBeInTheDocument()
    expect(screen.getByLabelText('Max price')).toHaveAttribute('aria-invalid', 'true')
    expect(router.state.location.search).toBe('')
    expect(captured.searches).toHaveLength(0)
  })

  it('offers to clear filters when nothing matches, then lists everything again', async () => {
    const captured = eventHandlers([JAZZ, DEVCONF], [])
    const { user, router } = renderApp('/?name=opera')

    expect(await screen.findByText('No events match your filters')).toBeInTheDocument()
    const emptyState = screen.getByText('No events match your filters').closest('section')
    await user.click(within(emptyState as HTMLElement).getByRole('button', { name: 'Clear filters' }))

    expect(await screen.findByRole('article', { name: 'DevConf' })).toBeInTheDocument()
    expect(router.state.location.search).toBe('')
    expect(screen.getByLabelText('Search events')).toHaveValue('')
    expect(captured.lists).toBe(1)
  })

  it('restores the previous filters on browser back', async () => {
    eventHandlers([JAZZ, DEVCONF], [DEVCONF])
    const { user, router } = renderApp('/')
    await screen.findByRole('article', { name: 'Jazz Night' })
    await user.click(screen.getByRole('button', { name: 'Conference' }))
    await screen.findByText('1 event')

    await router.navigate(-1)

    expect(await screen.findByText('2 events')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Conference' })).toHaveAttribute('aria-pressed', 'false')
  })
})

describe('mobile filter panel', () => {
  beforeEach(() => {
    storeSession(ADA)
    server.use(meHandler(ADA))
  })

  it('shows how many filters are active and closes after applying them', async () => {
    eventHandlers([JAZZ], [JAZZ])
    const { user } = renderApp('/?venue=hall&minPrice=5')
    await screen.findByRole('article', { name: 'Jazz Night' })
    const toggle = screen.getByRole('button', { name: 'Filters 2' })
    expect(toggle).toHaveAttribute('aria-expanded', 'false')

    await user.click(toggle)
    expect(screen.getByRole('button', { name: 'Filters 2' })).toHaveAttribute('aria-expanded', 'true')
    await user.click(screen.getByRole('button', { name: 'Show results' }))

    expect(await screen.findByRole('button', { name: 'Filters 2' })).toHaveAttribute('aria-expanded', 'false')
  })

  it('closes the filter panel on Escape', async () => {
    eventHandlers([JAZZ])
    const { user } = renderApp('/')
    await screen.findByRole('article', { name: 'Jazz Night' })

    await user.click(screen.getByRole('button', { name: 'Filters' }))
    await user.click(screen.getByLabelText('Venue'))
    await user.keyboard('{Escape}')

    expect(screen.getByRole('button', { name: 'Filters' })).toHaveAttribute('aria-expanded', 'false')
  })
})
