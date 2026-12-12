import type { ReactNode } from 'react'
import { Link } from 'react-router'

type StatusPageProps = {
  code: string
  title: string
  description: string
  action?: ReactNode
}

export function StatusPage({ code, title, description, action }: StatusPageProps) {
  return (
    <section className="mx-auto flex max-w-lg flex-col items-center py-16 text-center">
      <p className="font-display text-7xl font-extrabold text-brand-200 dark:text-brand-800">{code}</p>
      <h1 className="mt-4 text-3xl font-bold">{title}</h1>
      <p className="mt-3 text-ink-500 dark:text-ink-400">{description}</p>
      <div className="mt-8">
        {action ?? (
          <Link to="/" className="rounded-full bg-brand-700 px-5 py-2.5 text-sm font-semibold text-white hover:bg-brand-800">
            Back to events
          </Link>
        )}
      </div>
    </section>
  )
}
