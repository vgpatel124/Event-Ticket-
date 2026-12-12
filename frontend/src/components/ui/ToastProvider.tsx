import { useCallback, useMemo, useState, type ReactNode } from 'react'
import { ToastContext, type ToastTone } from './toastContext'

type Toast = {
  id: number
  message: string
  tone: ToastTone
}

const TOAST_DURATION_MILLISECONDS = 5000

const TONE_CLASSES: Record<ToastTone, string> = {
  success: 'border-success-500/40 bg-success-100 text-ink-900',
  error: 'border-danger-500/40 bg-danger-100 text-ink-900',
  info: 'border-brand-300 bg-white text-ink-900 dark:bg-ink-800 dark:text-ink-50',
}

let nextToastId = 0

export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([])

  const dismiss = useCallback((id: number) => {
    setToasts((current) => current.filter((toast) => toast.id !== id))
  }, [])

  const notify = useCallback(
    (message: string, tone: ToastTone = 'info') => {
      nextToastId += 1
      const id = nextToastId
      setToasts((current) => [...current, { id, message, tone }])
      setTimeout(() => dismiss(id), TOAST_DURATION_MILLISECONDS)
    },
    [dismiss],
  )

  const toastApi = useMemo(() => ({ notify }), [notify])

  return (
    <ToastContext.Provider value={toastApi}>
      {children}
      <div
        aria-live="polite"
        className="pointer-events-none fixed inset-x-0 bottom-4 z-50 flex flex-col items-center gap-2 px-4 sm:items-end sm:pr-6"
      >
        {toasts.map((toast) => (
          <div
            key={toast.id}
            className={`pointer-events-auto flex w-full max-w-sm animate-pop-in items-start gap-3 rounded-2xl border px-4 py-3 text-sm shadow-lift ${TONE_CLASSES[toast.tone]}`}
          >
            <p className="flex-1">{toast.message}</p>
            <button
              type="button"
              onClick={() => dismiss(toast.id)}
              aria-label="Dismiss notification"
              className="rounded-full px-1 text-ink-500 hover:text-ink-900"
            >
              ×
            </button>
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  )
}
