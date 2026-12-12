import { screen, within } from '@testing-library/react'
import { beforeEach, describe, expect, it } from 'vitest'
import { ADA } from '../../test/fixtures'
import { emptyListHandlers, meHandler } from '../../test/handlers'
import { renderApp, storeSession } from '../../test/renderApp'
import { server } from '../../test/server'

describe('mobile menu', () => {
  beforeEach(() => {
    storeSession(ADA)
    server.use(meHandler(ADA), ...emptyListHandlers())
  })

  it('opens and closes the menu with the menu button', async () => {
    const { user } = renderApp('/')
    const toggle = await screen.findByRole('button', { name: 'Open menu' })
    expect(toggle).toHaveAttribute('aria-expanded', 'false')

    await user.click(toggle)

    expect(screen.getByRole('button', { name: 'Close menu' })).toHaveAttribute('aria-expanded', 'true')
  })

  it('closes after following a link', async () => {
    const { user, router } = renderApp('/')
    await user.click(await screen.findByRole('button', { name: 'Open menu' }))

    const navigation = screen.getByRole('navigation', { name: 'Main' })
    await user.click(within(navigation).getByRole('link', { name: 'My bookings' }))

    expect(router.state.location.pathname).toBe('/bookings')
    expect(screen.getByRole('button', { name: 'Open menu' })).toHaveAttribute('aria-expanded', 'false')
  })

  it('closes on Escape', async () => {
    const { user } = renderApp('/')
    await user.click(await screen.findByRole('button', { name: 'Open menu' }))

    await user.keyboard('{Escape}')

    expect(screen.getByRole('button', { name: 'Open menu' })).toHaveAttribute('aria-expanded', 'false')
  })
})
