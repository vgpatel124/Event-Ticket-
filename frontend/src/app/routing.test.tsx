import { screen, waitFor, within } from '@testing-library/react'
import { beforeEach, describe, expect, it } from 'vitest'
import { ADA, GRACE } from '../test/fixtures'
import { emptyListHandlers, loginHandler, meHandler } from '../test/handlers'
import { renderApp, storeSession } from '../test/renderApp'
import { server } from '../test/server'

describe('routing and guards', () => {
  beforeEach(() => {
    server.use(...emptyListHandlers())
  })

  it('sends a guest from /bookings to login and back to /bookings after logging in', async () => {
    server.use(loginHandler(ADA))
    const { user, router } = renderApp('/bookings')

    expect(await screen.findByRole('heading', { name: 'Welcome back' })).toBeInTheDocument()
    await user.type(screen.getByLabelText('Email'), ADA.email)
    await user.type(screen.getByLabelText('Password'), 'correct-horse')
    await user.click(screen.getByRole('button', { name: 'Log in' }))

    expect(await screen.findByRole('heading', { name: 'My bookings' })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe('/bookings')
  })

  it('goes to the events page after logging in when no page was requested', async () => {
    server.use(loginHandler(ADA))
    const { user, router } = renderApp('/login')

    await user.type(await screen.findByLabelText('Email'), ADA.email)
    await user.type(screen.getByLabelText('Password'), 'correct-horse')
    await user.click(screen.getByRole('button', { name: 'Log in' }))

    expect(await screen.findByRole('heading', { name: 'Upcoming events' })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe('/')
  })

  it('shows the 403 page to a normal user on an admin page', async () => {
    storeSession(ADA)
    server.use(meHandler(ADA))
    renderApp('/admin/events')

    expect(
      await screen.findByRole('heading', { name: "You don't have access to this page" }),
    ).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Back to events' })).toHaveAttribute('href', '/')
  })

  it('lets an admin open the lazy loaded admin page', async () => {
    storeSession(GRACE)
    server.use(meHandler(GRACE))
    renderApp('/admin/events')

    expect(await screen.findByRole('heading', { name: 'Manage events' })).toBeInTheDocument()
  })

  it('sends a logged in user away from /login to the events page', async () => {
    storeSession(ADA)
    server.use(meHandler(ADA))
    const { router } = renderApp('/login')

    expect(await screen.findByRole('heading', { name: 'Upcoming events' })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe('/')
  })

  it('shows a 404 page for an unknown path', async () => {
    renderApp('/no-such-page')

    expect(await screen.findByRole('heading', { name: 'Page not found' })).toBeInTheDocument()
  })

  it('shows the admin link only to admins and marks the active link', async () => {
    storeSession(ADA)
    server.use(meHandler(ADA))
    renderApp('/bookings')

    const navigation = await screen.findByRole('navigation', { name: 'Main' })
    expect(within(navigation).getByRole('link', { name: 'My bookings' })).toHaveAttribute(
      'aria-current',
      'page',
    )
    expect(within(navigation).queryByRole('link', { name: 'Admin' })).not.toBeInTheDocument()
  })

  it('shows the admin link to an admin', async () => {
    storeSession(GRACE)
    server.use(meHandler(GRACE))
    renderApp('/')

    const navigation = await screen.findByRole('navigation', { name: 'Main' })
    await waitFor(() =>
      expect(within(navigation).getByRole('link', { name: 'Admin' })).toBeInTheDocument(),
    )
  })
})
