import { render } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { RouterProvider, createMemoryRouter } from 'react-router'
import type { User } from '../api/types'
import { AppProviders } from '../app/AppProviders'
import { routes } from '../app/routes'
import { SESSION_STORAGE_KEY } from '../features/auth/session'
import { TEST_API_URL } from './server'
import { makeToken } from './tokens'

export function storeSession(user: User, secondsLeft = 3600): string {
  const token = makeToken(secondsLeft, user.id)
  localStorage.setItem(SESSION_STORAGE_KEY, JSON.stringify({ token, user }))
  return token
}

export function renderApp(path = '/') {
  const router = createMemoryRouter(routes, { initialEntries: [path] })
  const view = render(
    <AppProviders baseUrl={TEST_API_URL}>
      <RouterProvider router={router} />
    </AppProviders>,
  )
  return { ...view, router, user: userEvent.setup() }
}
