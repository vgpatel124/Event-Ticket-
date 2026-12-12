import { act, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { HttpResponse, http } from 'msw'
import { beforeEach, describe, expect, it } from 'vitest'
import { AppProviders } from '../../app/AppProviders'
import { ADA } from '../../test/fixtures'
import { emptyListHandlers, meHandler } from '../../test/handlers'
import { renderApp, storeSession } from '../../test/renderApp'
import { TEST_API_URL, server } from '../../test/server'
import { useApiClient, useAuth } from './authContext'
import { SESSION_STORAGE_KEY } from './session'

function SessionProbe() {
  const auth = useAuth()
  const api = useApiClient()
  return (
    <div>
      <p>{auth.user ? `Signed in as ${auth.user.name}` : 'Signed out'}</p>
      <button type="button" onClick={() => api.get('/api/bookings/me').catch(() => undefined)}>
        Load
      </button>
    </div>
  )
}

describe('session', () => {
  beforeEach(() => {
    server.use(...emptyListHandlers())
  })

  it('shows a loading state, then restores the session from GET /api/auth/me', async () => {
    storeSession(ADA)
    server.use(meHandler(ADA))
    renderApp('/')

    expect(screen.getByRole('status', { name: 'Loading your session' })).toBeInTheDocument()
    expect(await screen.findByText('Ada Lovelace')).toBeInTheDocument()
  })

  it('logs out when the stored token is rejected on start', async () => {
    storeSession(ADA)
    server.use(
      http.get(`${TEST_API_URL}/api/auth/me`, () =>
        HttpResponse.json({ error: 'INVALID_TOKEN', message: 'Bad token.' }, { status: 401 }),
      ),
    )
    renderApp('/')

    expect(await screen.findByRole('heading', { name: 'Welcome back' })).toBeInTheDocument()
    expect(localStorage.getItem(SESSION_STORAGE_KEY)).toBeNull()
  })

  it('logs out when any API call returns 401', async () => {
    storeSession(ADA)
    server.use(
      meHandler(ADA),
      http.get(`${TEST_API_URL}/api/bookings/me`, () =>
        HttpResponse.json({ error: 'INVALID_TOKEN', message: 'Expired.' }, { status: 401 }),
      ),
    )
    render(
      <AppProviders baseUrl={TEST_API_URL}>
        <SessionProbe />
      </AppProviders>,
    )
    expect(await screen.findByText('Signed in as Ada Lovelace')).toBeInTheDocument()

    await userEvent.setup().click(screen.getByRole('button', { name: 'Load' }))

    expect(await screen.findByText('Signed out')).toBeInTheDocument()
    expect(localStorage.getItem(SESSION_STORAGE_KEY)).toBeNull()
  })

  it('logs out with a message when the stored token has already expired', async () => {
    storeSession(ADA, -10)
    renderApp('/')

    expect(await screen.findByRole('heading', { name: 'Welcome back' })).toBeInTheDocument()
    expect(
      await screen.findByText('Your session has expired. Please log in again.'),
    ).toBeInTheDocument()
  })

  it('logs out automatically when the token expires during use', { timeout: 8000 }, async () => {
    storeSession(ADA, 2)
    server.use(meHandler(ADA))
    renderApp('/')
    expect(await screen.findByText('Ada Lovelace')).toBeInTheDocument()

    expect(
      await screen.findByRole('heading', { name: 'Welcome back' }, { timeout: 4000 }),
    ).toBeInTheDocument()
    expect(screen.getByText('Your session has expired. Please log in again.')).toBeInTheDocument()
  })

  it('logout clears the user from the screen and storage', async () => {
    storeSession(ADA)
    server.use(meHandler(ADA))
    const { user } = renderApp('/')
    expect(await screen.findByText('Ada Lovelace')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Log out' }))

    expect(await screen.findByRole('heading', { name: 'Welcome back' })).toBeInTheDocument()
    expect(screen.queryByText('Ada Lovelace')).not.toBeInTheDocument()
    expect(localStorage.getItem(SESSION_STORAGE_KEY)).toBeNull()
  })

  it('logs out when another tab logs out', async () => {
    storeSession(ADA)
    server.use(meHandler(ADA))
    renderApp('/')
    expect(await screen.findByText('Ada Lovelace')).toBeInTheDocument()

    act(() => {
      localStorage.removeItem(SESSION_STORAGE_KEY)
      window.dispatchEvent(
        new StorageEvent('storage', { key: SESSION_STORAGE_KEY, newValue: null }),
      )
    })

    await waitFor(() => expect(screen.queryByText('Ada Lovelace')).not.toBeInTheDocument())
    expect(await screen.findByRole('heading', { name: 'Welcome back' })).toBeInTheDocument()
  })
})
