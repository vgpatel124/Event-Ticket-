const PLACEHOLDER_CARDS = 6

export function EventGridSkeleton() {
  return (
    <div role="status" aria-label="Loading events" className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
      {Array.from({ length: PLACEHOLDER_CARDS }, (_, index) => (
        <div
          key={index}
          className="h-64 animate-shimmer rounded-ticket bg-[linear-gradient(90deg,var(--color-ink-100)_25%,var(--color-ink-50)_50%,var(--color-ink-100)_75%)] bg-[length:200%_100%] dark:bg-[linear-gradient(90deg,var(--color-ink-900)_25%,var(--color-ink-800)_50%,var(--color-ink-900)_75%)]"
        />
      ))}
    </div>
  )
}
