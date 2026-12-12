import type { ReactNode } from 'react'

type AppShellProps = {
  navigation?: ReactNode
  children: ReactNode
}

export function AppShell({ navigation, children }: AppShellProps) {
  return (
    <div className="flex min-h-dvh flex-col">
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-50 focus:rounded-full focus:bg-white focus:px-4 focus:py-2 focus:text-brand-800"
      >
        Skip to content
      </a>
      <header className="sticky top-0 z-40 border-b border-ink-200/70 bg-white/80 backdrop-blur dark:border-ink-800 dark:bg-ink-950/80">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between gap-4 px-4 sm:px-6">
          <span className="flex items-center gap-2 font-display text-xl font-bold text-brand-800 dark:text-brand-200">
            <img src="/favicon.svg" alt="" className="size-8" />
            Encore
          </span>
          {navigation}
        </div>
      </header>
      <main id="main" className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6">
        {children}
      </main>
      <footer className="border-t border-ink-200/70 py-6 text-center text-sm text-ink-500 dark:border-ink-800">
        Encore event tickets
      </footer>
    </div>
  )
}
