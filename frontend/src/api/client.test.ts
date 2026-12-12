import { HttpResponse, http } from 'msw'
import { describe, expect, it, vi } from 'vitest'
import { TEST_API_URL, server } from '../test/server'
import { buildUrl, createApiClient } from './client'
import { ApiError } from './errors'

function buildClient(token: string | null = 'token-123') {
  const onUnauthorized = vi.fn()
  const client = createApiClient({
    baseUrl: TEST_API_URL,
    getToken: () => token,
    onUnauthorized,
  })
  return { client, onUnauthorized }
}

describe('createApiClient', () => {
  it('sends the bearer token and parses the JSON response', async () => {
    let authorization: string | null = null
    server.use(
      http.get(`${TEST_API_URL}/api/events`, ({ request }) => {
        authorization = request.headers.get('Authorization')
        return HttpResponse.json([{ id: 1 }])
      }),
    )

    const events = await buildClient().client.get<{ id: number }[]>('/api/events')

    expect(events).toEqual([{ id: 1 }])
    expect(authorization).toBe('Bearer token-123')
  })

  it('sends no Authorization header without a token', async () => {
    let authorization: string | null = 'unset'
    server.use(
      http.post(`${TEST_API_URL}/api/auth/login`, ({ request }) => {
        authorization = request.headers.get('Authorization')
        return HttpResponse.json({ ok: true })
      }),
    )

    await buildClient(null).client.post('/api/auth/login', { email: 'a@b.c' })

    expect(authorization).toBeNull()
  })

  it('sends the body as JSON', async () => {
    let received: unknown = null
    server.use(
      http.post(`${TEST_API_URL}/api/events/1/book`, async ({ request }) => {
        received = await request.json()
        return HttpResponse.json({ id: 9 }, { status: 201 })
      }),
    )

    await buildClient().client.post('/api/events/1/book', { tickets: 2 })

    expect(received).toEqual({ tickets: 2 })
  })

  it('turns the backend error body into an ApiError', async () => {
    server.use(
      http.post(`${TEST_API_URL}/api/events/1/book`, () =>
        HttpResponse.json(
          { error: 'INSUFFICIENT_SEATS', message: 'Not enough seats.' },
          { status: 409 },
        ),
      ),
    )

    const failure = buildClient().client.post('/api/events/1/book', { tickets: 50 })

    await expect(failure).rejects.toEqual(new ApiError(409, 'INSUFFICIENT_SEATS', 'Not enough seats.'))
    await expect(failure).rejects.toMatchObject({ status: 409, code: 'INSUFFICIENT_SEATS' })
  })

  it('calls the unauthorized handler on a 401', async () => {
    server.use(
      http.get(`${TEST_API_URL}/api/auth/me`, () =>
        HttpResponse.json({ error: 'INVALID_TOKEN', message: 'Expired.' }, { status: 401 }),
      ),
    )
    const { client, onUnauthorized } = buildClient()

    await expect(client.get('/api/auth/me')).rejects.toBeInstanceOf(ApiError)
    expect(onUnauthorized).toHaveBeenCalledOnce()
  })

  it('returns nothing for a 204 response', async () => {
    server.use(
      http.delete(`${TEST_API_URL}/api/events/1`, () => new HttpResponse(null, { status: 204 })),
    )

    await expect(buildClient().client.remove('/api/events/1')).resolves.toBeUndefined()
  })

  it('reports a network failure with a friendly message', async () => {
    server.use(http.get(`${TEST_API_URL}/api/events`, () => HttpResponse.error()))

    await expect(buildClient().client.get('/api/events')).rejects.toMatchObject({
      status: 0,
      code: 'NETWORK_ERROR',
    })
  })

  it('falls back to the status text when the error is not JSON', async () => {
    server.use(
      http.get(`${TEST_API_URL}/api/events`, () =>
        new HttpResponse('oops', { status: 502, statusText: 'Bad Gateway' }),
      ),
    )

    await expect(buildClient().client.get('/api/events')).rejects.toMatchObject({
      status: 502,
      code: 'UNKNOWN_ERROR',
      message: 'Bad Gateway',
    })
  })
})

describe('buildUrl', () => {
  it('skips empty and missing query params', () => {
    const url = buildUrl(TEST_API_URL, '/api/events/search', {
      name: 'jazz',
      venue: '',
      min_price: 1000,
      category: undefined,
    })

    expect(url).toBe(`${TEST_API_URL}/api/events/search?name=jazz&min_price=1000`)
  })
})
