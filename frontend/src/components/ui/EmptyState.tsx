import type { ReactNode } from 'react'

type EmptyStateProps = {
  title: string
  description: string
  action?: ReactNode
}

export function EmptyState({ title, description, action }: EmptyStateProps) {
  return (
    <section className="flex flex-col items-center gap-3 rounded-ticket border-2 border-dashed border-ink-200 px-6 py-14 text-center dark:border-ink-700">
      <p aria-hidden="true" className="text-4xl">🎟️</p>
      <h2 className="text-xl font-bold">{title}</h2>
      <p className="max-w-sm text-ink-500 dark:text-ink-400">{description}</p>
      {action}
    </section>
  )
}
