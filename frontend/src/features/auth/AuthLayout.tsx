import type { ReactNode } from 'react'

type AuthLayoutProps = {
  title: string
  subtitle: string
  children: ReactNode
  footer: ReactNode
}

export function AuthLayout({ title, subtitle, children, footer }: AuthLayoutProps) {
  return (
    <section className="mx-auto grid max-w-4xl overflow-hidden rounded-ticket bg-white shadow-ticket md:grid-cols-[1fr_1.1fr] dark:bg-ink-900">
      <div className="relative hidden flex-col justify-between bg-brand-800 p-8 text-white md:flex">
        <div
          aria-hidden="true"
          className="absolute inset-0 bg-[radial-gradient(circle_at_20%_20%,rgb(255_122_89/0.45),transparent_55%),radial-gradient(circle_at_80%_90%,rgb(150_112_251/0.6),transparent_50%)]"
        />
        <p className="relative font-display text-3xl leading-tight font-bold">
          Live music, big games, bright ideas.
        </p>
        <p className="relative text-brand-100">One account, every ticket in one place.</p>
      </div>
      <div className="p-6 sm:p-10">
        <h1 className="text-3xl font-bold text-ink-900 dark:text-white">{title}</h1>
        <p className="mt-2 text-ink-500 dark:text-ink-400">{subtitle}</p>
        <div className="mt-8">{children}</div>
        <p className="mt-6 text-sm text-ink-500 dark:text-ink-400">{footer}</p>
      </div>
    </section>
  )
}
