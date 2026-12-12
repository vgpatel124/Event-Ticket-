import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { describe, expect, it, vi } from 'vitest'
import { Dialog } from './Dialog'

function DialogWithOpener() {
  const [isOpen, setIsOpen] = useState(false)
  return (
    <>
      <button type="button" onClick={() => setIsOpen(true)}>
        Open dialog
      </button>
      {isOpen && (
        <Dialog title="Confirm" onClose={() => setIsOpen(false)}>
          <input aria-label="Note" data-autofocus />
          <button type="button">Save</button>
        </Dialog>
      )}
    </>
  )
}

describe('Dialog', () => {
  it('moves focus to the autofocus field when it opens', async () => {
    const user = userEvent.setup()
    render(<DialogWithOpener />)

    await user.click(screen.getByRole('button', { name: 'Open dialog' }))

    expect(screen.getByRole('dialog', { name: 'Confirm' })).toBeInTheDocument()
    expect(screen.getByLabelText('Note')).toHaveFocus()
  })

  it('keeps keyboard focus inside the dialog in both directions', async () => {
    const user = userEvent.setup()
    render(<DialogWithOpener />)
    await user.click(screen.getByRole('button', { name: 'Open dialog' }))

    await user.click(screen.getByRole('button', { name: 'Save' }))
    await user.tab()
    expect(screen.getByRole('button', { name: 'Close' })).toHaveFocus()

    await user.tab({ shift: true })
    expect(screen.getByRole('button', { name: 'Save' })).toHaveFocus()

    screen.getByRole('button', { name: 'Close' }).focus()
    await user.tab()
    expect(screen.getByLabelText('Note')).toHaveFocus()

    await user.tab({ shift: true })
    expect(screen.getByRole('button', { name: 'Close' })).toHaveFocus()
  })

  it('closes on Escape and returns focus to the button that opened it', async () => {
    const user = userEvent.setup()
    render(<DialogWithOpener />)
    const opener = screen.getByRole('button', { name: 'Open dialog' })
    await user.click(opener)

    await user.keyboard('{Escape}')

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    expect(opener).toHaveFocus()
  })

  it('closes when the backdrop is clicked', async () => {
    const user = userEvent.setup()
    const onClose = vi.fn()
    render(
      <Dialog title="Confirm" onClose={onClose}>
        <p>Body</p>
      </Dialog>,
    )

    const backdrop = document.querySelector('[aria-hidden="true"]')
    if (backdrop) {
      await user.click(backdrop)
    }

    expect(onClose).toHaveBeenCalledOnce()
  })
})
