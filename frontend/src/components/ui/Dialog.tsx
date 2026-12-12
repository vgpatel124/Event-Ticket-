import { useEffect, useId, useRef, type KeyboardEvent, type ReactNode } from 'react'
import { createPortal } from 'react-dom'

type DialogProps = {
  title: string
  onClose: () => void
  children: ReactNode
}

const FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]), select, textarea, [tabindex]:not([tabindex="-1"])'

function focusableIn(container: HTMLElement): HTMLElement[] {
  return Array.from(container.querySelectorAll<HTMLElement>(FOCUSABLE))
}

function keepFocusInside(event: KeyboardEvent<HTMLDialogElement>) {
  const items = focusableIn(event.currentTarget)
  const first = items[0]
  const last = items.at(-1)
  if (!first || !last) {
    return
  }
  if (event.shiftKey && document.activeElement === first) {
    event.preventDefault()
    last.focus()
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault()
    first.focus()
  }
}

export function Dialog({ title, onClose, children }: DialogProps) {
  const titleId = useId()
  const panel = useRef<HTMLDialogElement>(null)

  useEffect(() => {
    const opener = document.activeElement as HTMLElement | null
    const container = panel.current
    if (container) {
      const preferred = container.querySelector<HTMLElement>('[data-autofocus]')
      ;(preferred ?? focusableIn(container)[0])?.focus()
    }
    return () => opener?.focus()
  }, [])

  function handleKeys(event: KeyboardEvent<HTMLDialogElement>) {
    if (event.key === 'Escape') {
      event.preventDefault()
      onClose()
      return
    }
    if (event.key === 'Tab') {
      keepFocusInside(event)
    }
  }

  return createPortal(
    <div className="fixed inset-0 z-40 flex items-end justify-center p-4 sm:items-center">
      <div aria-hidden="true" onClick={onClose} className="absolute inset-0 animate-[fade-in_150ms_ease-out] bg-ink-950/60 backdrop-blur-sm" />
      <dialog
        open
        ref={panel}
        aria-modal="true"
        aria-labelledby={titleId}
        onKeyDown={handleKeys}
        className="relative m-0 w-full max-w-md animate-pop-in rounded-ticket bg-white p-6 text-ink-900 shadow-lift sm:p-8 dark:bg-ink-900 dark:text-ink-50"
      >
        <h2 id={titleId} className="pr-8 text-2xl font-bold">
          {title}
        </h2>
        <button
          type="button"
          onClick={onClose}
          aria-label="Close"
          className="absolute top-4 right-4 rounded-full p-2 text-ink-500 hover:bg-ink-100 dark:hover:bg-ink-800"
        >
          ✕
        </button>
        <div className="mt-5">{children}</div>
      </dialog>
    </div>,
    document.body,
  )
}
