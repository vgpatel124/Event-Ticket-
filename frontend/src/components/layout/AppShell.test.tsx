import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { AppShell } from './AppShell'

describe('AppShell', () => {
  it('renders the brand, a skip link and the page content in main', () => {
    render(
      <AppShell>
        <p>Page content</p>
      </AppShell>,
    )

    expect(screen.getByText('Encore')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Skip to content' })).toHaveAttribute('href', '#main')
    expect(screen.getByRole('main')).toHaveTextContent('Page content')
  })
})
