import { useId } from 'react'

type QuantityStepperProps = {
  value: string
  maximum: number
  error?: string
  onChange: (value: string) => void
}

const STEP_BUTTON =
  'flex size-11 items-center justify-center rounded-full border border-ink-200 text-xl font-semibold text-ink-700 transition hover:border-brand-400 hover:text-brand-700 disabled:cursor-not-allowed disabled:opacity-40 dark:border-ink-700 dark:text-ink-100'

export function QuantityStepper({ value, maximum, error, onChange }: QuantityStepperProps) {
  const id = useId()
  const errorId = `${id}-error`
  const count = Number(value) || 0

  return (
    <div className="flex flex-col gap-2">
      <label htmlFor={id} className="text-sm font-medium text-ink-700 dark:text-ink-200">
        Tickets
      </label>
      <div className="flex items-center gap-3">
        <button type="button" aria-label="Remove a ticket" disabled={count <= 1} onClick={() => onChange(String(count - 1))} className={STEP_BUTTON}>
          −
        </button>
        <input
          id={id}
          data-autofocus
          type="number"
          inputMode="numeric"
          min={1}
          max={maximum}
          value={value}
          aria-invalid={error ? true : undefined}
          aria-describedby={error ? errorId : undefined}
          onChange={(event) => onChange(event.target.value)}
          className="w-20 rounded-xl border border-ink-200 bg-white py-2.5 text-center text-lg font-semibold focus:border-brand-500 focus:ring-2 focus:ring-brand-200 focus:outline-none aria-invalid:border-danger-500 dark:border-ink-700 dark:bg-ink-950"
        />
        <button type="button" aria-label="Add a ticket" disabled={count >= maximum} onClick={() => onChange(String(count + 1))} className={STEP_BUTTON}>
          +
        </button>
      </div>
      {error && (
        <p id={errorId} className="text-sm text-danger-700 dark:text-red-400">
          {error}
        </p>
      )}
    </div>
  )
}
