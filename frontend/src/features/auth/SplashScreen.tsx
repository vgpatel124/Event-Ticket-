export function SplashScreen() {
  return (
    <div
      role="status"
      aria-label="Loading your session"
      className="flex min-h-dvh flex-col items-center justify-center gap-4 bg-ink-50 dark:bg-ink-950"
    >
      <img src="/favicon.svg" alt="" className="size-14 animate-pulse" />
      <p className="font-display text-lg font-semibold text-brand-800 dark:text-brand-200">Encore</p>
    </div>
  )
}
