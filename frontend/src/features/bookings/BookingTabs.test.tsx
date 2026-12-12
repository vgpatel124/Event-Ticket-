import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { describe, expect, it } from 'vitest'
import { BookingTabs } from './BookingTabs'
import type { BookingGroup } from './rules'

function TabsWithState() {
  const [selected, setSelected] = useState<BookingGroup>('upcoming')
  return <BookingTabs selected={selected} counts={{ upcoming: 2, past: 0, cancelled: 1 }} onSelect={setSelected} />
}

describe('BookingTabs', () => {
  it('moves to the next tab with the right arrow and wraps around', async () => {
    const user = userEvent.setup()
    render(<TabsWithState />)
    await user.click(screen.getByRole('tab', { name: /Upcoming/ }))

    await user.keyboard('{ArrowRight}')
    expect(screen.getByRole('tab', { name: /Past/ })).toHaveAttribute('aria-selected', 'true')
    expect(screen.getByRole('tab', { name: /Past/ })).toHaveFocus()

    await user.keyboard('{ArrowRight}{ArrowRight}')
    expect(screen.getByRole('tab', { name: /Upcoming/ })).toHaveAttribute('aria-selected', 'true')
  })

  it('moves to the previous tab with the left arrow and wraps around', async () => {
    const user = userEvent.setup()
    render(<TabsWithState />)
    await user.click(screen.getByRole('tab', { name: /Upcoming/ }))

    await user.keyboard('{ArrowLeft}')

    expect(screen.getByRole('tab', { name: /Cancelled/ })).toHaveAttribute('aria-selected', 'true')
    expect(screen.getByRole('tab', { name: /Cancelled/ })).toHaveFocus()
  })

  it('ignores other keys and keeps only the selected tab in the tab order', async () => {
    const user = userEvent.setup()
    render(<TabsWithState />)
    await user.click(screen.getByRole('tab', { name: /Upcoming/ }))

    await user.keyboard('{ArrowDown}')

    expect(screen.getByRole('tab', { name: /Upcoming/ })).toHaveAttribute('tabindex', '0')
    expect(screen.getByRole('tab', { name: /Past/ })).toHaveAttribute('tabindex', '-1')
  })
})
