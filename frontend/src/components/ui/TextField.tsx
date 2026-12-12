import { useId, type InputHTMLAttributes } from 'react'

type TextFieldProps = InputHTMLAttributes<HTMLInputElement> & {
  label: string
  error?: string
  hint?: string
}

export function TextField({ label, error, hint, className = '', ...props }: TextFieldProps) {
  const id = useId()
  const messageId = `${id}-message`
  const message = error ?? hint
  return (
    <div className={`flex flex-col gap-1.5 ${className}`}>
      <label htmlFor={id} className="text-sm font-medium text-ink-700 dark:text-ink-200">
        {label}
      </label>
      <input
        id={id}
        aria-invalid={error ? true : undefined}
        aria-describedby={message ? messageId : undefined}
        className="rounded-xl border border-ink-200 bg-white px-3.5 py-2.5 text-ink-900 shadow-sm transition placeholder:text-ink-500 focus:border-brand-500 focus:ring-2 focus:ring-brand-200 focus:outline-none aria-invalid:border-danger-500 aria-invalid:ring-danger-100 dark:border-ink-700 dark:bg-ink-900 dark:text-ink-50"
        {...props}
      />
      {message && (
        <p
          id={messageId}
          className={`text-sm ${error ? 'text-danger-700 dark:text-red-400' : 'text-ink-500 dark:text-ink-400'}`}
        >
          {message}
        </p>
      )}
    </div>
  )
}
