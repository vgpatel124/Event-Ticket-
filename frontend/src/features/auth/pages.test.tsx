import { screen } from '@testing-library/react'
import { HttpResponse, http } from 'msw'
import { beforeEach, describe, expect, it } from 'vitest'
import { ADA } from '../../test/fixtures'
import { emptyListHandlers, loginHandler } from '../../test/handlers'
import { renderApp } from '../../test/renderApp'
import { TEST_API_URL, server } from '../../test/server'
import { SESSION_STORAGE_KEY } from './session'

describe('login page', () => {
  beforeEach(() => {
    server.use(...emptyListHandlers(), loginHandler(ADA))
  })

  it('shows the server message for wrong credentials', async () => {
    const { user } = renderApp('/login')

    await user.type(await screen.findByLabelText('Email'), ADA.email)
    await user.type(screen.getByLabelText('Password'), 'wrong-horse')
    await user.click(screen.getByRole('button', { name: 'Log in' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Email or password is incorrect.')
    expect(localStorage.getItem(SESSION_STORAGE_KEY)).toBeNull()
  })

  it('stores the session after a successful login', async () => {
    const { user } = renderApp('/login')

    await user.type(await screen.findByLabelText('Email'), ADA.email)
    await user.type(screen.getByLabelText('Password'), 'correct-horse')
    await user.click(screen.getByRole('button', { name: 'Log in' }))

    await screen.findByRole('heading', { name: 'Upcoming events' })
    expect(JSON.parse(localStorage.getItem(SESSION_STORAGE_KEY) ?? '{}').user).toEqual(ADA)
  })

  it('links to the register page', async () => {
    renderApp('/login')

    expect(await screen.findByRole('link', { name: 'Create an account' })).toHaveAttribute(
      'href',
      '/register',
    )
  })
})

describe('register page', () => {
  beforeEach(() => {
    server.use(...emptyListHandlers(), loginHandler(ADA))
  })

  async function fillForm(confirmPassword = 'correct-horse') {
    const { user, router } = renderApp('/register')
    await user.type(await screen.findByLabelText('Name'), ADA.name)
    await user.type(screen.getByLabelText('Email'), ADA.email)
    await user.type(screen.getByLabelText('Password'), 'correct-horse')
    await user.type(screen.getByLabelText('Confirm password'), confirmPassword)
    return { user, router }
  }

  it('blocks submit and sends nothing when the passwords do not match', async () => {
    let requests = 0
    server.use(
      http.post(`${TEST_API_URL}/api/auth/register`, () => {
        requests += 1
        return HttpResponse.json(ADA, { status: 201 })
      }),
    )
    const { user } = await fillForm('different-horse')

    await user.click(screen.getByRole('button', { name: 'Sign up' }))

    expect(await screen.findByText('Passwords do not match')).toBeInTheDocument()
    expect(screen.getByLabelText('Confirm password')).toHaveAttribute('aria-invalid', 'true')
    expect(requests).toBe(0)
  })

  it('registers, logs in and opens the events page', async () => {
    let sent: unknown = null
    server.use(
      http.post(`${TEST_API_URL}/api/auth/register`, async ({ request }) => {
        sent = await request.json()
        return HttpResponse.json(ADA, { status: 201 })
      }),
    )
    const { user, router } = await fillForm()

    await user.click(screen.getByRole('button', { name: 'Sign up' }))

    expect(await screen.findByRole('heading', { name: 'Upcoming events' })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe('/')
    expect(sent).toEqual({ name: ADA.name, email: ADA.email, password: 'correct-horse' })
  })

  it('shows a taken email next to the email field', async () => {
    server.use(
      http.post(`${TEST_API_URL}/api/auth/register`, () =>
        HttpResponse.json(
          { error: 'EMAIL_ALREADY_REGISTERED', message: 'An account with this email already exists.' },
          { status: 409 },
        ),
      ),
    )
    const { user } = await fillForm()

    await user.click(screen.getByRole('button', { name: 'Sign up' }))

    expect(await screen.findByText('An account with this email already exists.')).toBeInTheDocument()
    expect(screen.getByLabelText('Email')).toHaveAttribute('aria-invalid', 'true')
  })
})
