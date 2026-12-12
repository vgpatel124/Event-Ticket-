import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it } from 'vitest'
import { THEME_STORAGE_KEY, applyTheme, readTheme } from './theme'
import { ThemeToggle } from './ThemeToggle'

describe('dark mode', () => {
  afterEach(() => applyTheme('light'))

  it('switches to dark mode and remembers the choice', async () => {
    render(<ThemeToggle />)

    await userEvent.setup().click(screen.getByRole('button', { name: 'Switch to dark mode' }))

    expect(document.documentElement).toHaveClass('dark')
    expect(localStorage.getItem(THEME_STORAGE_KEY)).toBe('dark')
    expect(screen.getByRole('button', { name: 'Switch to light mode' })).toBeInTheDocument()
  })

  it('starts from the saved choice', () => {
    localStorage.setItem(THEME_STORAGE_KEY, 'dark')

    render(<ThemeToggle />)

    expect(readTheme()).toBe('dark')
    expect(screen.getByRole('button', { name: 'Switch to light mode' })).toBeInTheDocument()
  })

  it('follows the system setting when nothing is saved', () => {
    expect(readTheme()).toBe('light')
  })
})
