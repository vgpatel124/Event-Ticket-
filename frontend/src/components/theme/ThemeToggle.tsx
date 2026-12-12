import { useState } from 'react'
import { readTheme, saveTheme, type Theme } from './theme'

function opposite(theme: Theme): Theme {
  return theme === 'dark' ? 'light' : 'dark'
}

export function ThemeToggle() {
  const [theme, setTheme] = useState(readTheme)
  const next = opposite(theme)

  function toggle() {
    saveTheme(next)
    setTheme(next)
  }

  return (
    <button
      type="button"
      onClick={toggle}
      aria-label={`Switch to ${next} mode`}
      title={`Switch to ${next} mode`}
      className="flex size-10 items-center justify-center rounded-full text-ink-600 transition hover:bg-ink-100 hover:text-ink-900 dark:text-ink-300 dark:hover:bg-ink-800 dark:hover:text-white"
    >
      <span aria-hidden="true" className="text-lg">
        {theme === 'dark' ? '☀︎' : '☾'}
      </span>
    </button>
  )
}
