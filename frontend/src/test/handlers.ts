import { HttpResponse, http } from 'msw'
import type { User } from '../api/types'
import { makeToken } from './tokens'
import { TEST_API_URL } from './server'

export const ONE_HOUR = 3600

export function meHandler(user: User) {
  return http.get(`${TEST_API_URL}/api/auth/me`, () => HttpResponse.json(user))
}

export function loginHandler(user: User, password = 'correct-horse') {
  return http.post(`${TEST_API_URL}/api/auth/login`, async ({ request }) => {
    const body = (await request.json()) as { email: string; password: string }
    if (body.email !== user.email || body.password !== password) {
      return HttpResponse.json(
        { error: 'INVALID_CREDENTIALS', message: 'Email or password is incorrect.' },
        { status: 401 },
      )
    }
    return HttpResponse.json({ access_token: makeToken(ONE_HOUR, user.id), token_type: 'bearer', user })
  })
}

export function emptyListHandlers() {
  return [
    http.get(`${TEST_API_URL}/api/events`, () => HttpResponse.json([])),
    http.get(`${TEST_API_URL}/api/events/search`, () => HttpResponse.json([])),
    http.get(`${TEST_API_URL}/api/bookings/me`, () => HttpResponse.json([])),
  ]
}
