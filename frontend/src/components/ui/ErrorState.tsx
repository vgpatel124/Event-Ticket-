import { Button } from './Button'

type ErrorStateProps = {
  message: string
  onRetry: () => void
}

export function ErrorState({ message, onRetry }: ErrorStateProps) {
  return (
    <section className="flex flex-col items-center gap-4 rounded-ticket bg-danger-100/60 px-6 py-12 text-center dark:bg-danger-500/10">
      <p role="alert" className="font-medium text-danger-700 dark:text-red-300">
        {message}
      </p>
      <Button variant="secondary" onClick={onRetry}>
        Try again
      </Button>
    </section>
  )
}
