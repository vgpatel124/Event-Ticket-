import type { KeyboardEvent } from 'react'
import type { BookingGroup } from './rules'
import { TABS, tabId } from './tabs'

type BookingTabsProps = {
  selected: BookingGroup
  counts: Record<BookingGroup, number>
  onSelect: (group: BookingGroup) => void
}

export function BookingTabs({ selected, counts, onSelect }: BookingTabsProps) {
  function moveWithArrows(event: KeyboardEvent<HTMLDivElement>) {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key]
    if (!step) {
      return
    }
    const index = TABS.findIndex((tab) => tab.group === selected)
    const next = TABS[(index + step + TABS.length) % TABS.length]
    onSelect(next.group)
    document.getElementById(tabId(next.group))?.focus()
  }

  return (
    <div role="tablist" aria-label="Booking status" onKeyDown={moveWithArrows} className="inline-flex gap-1 rounded-full bg-ink-100 p-1 dark:bg-ink-800">
      {TABS.map((tab) => {
        const isSelected = tab.group === selected
        return (
          <button
            key={tab.group}
            id={tabId(tab.group)}
            type="button"
            role="tab"
            aria-selected={isSelected}
            aria-controls="bookings-panel"
            tabIndex={isSelected ? 0 : -1}
            onClick={() => onSelect(tab.group)}
            className={`flex items-center gap-2 rounded-full px-4 py-2 text-sm font-medium transition ${isSelected ? 'bg-white text-brand-800 shadow-sm dark:bg-ink-950 dark:text-brand-200' : 'text-ink-600 hover:text-ink-900 dark:text-ink-300'}`}
          >
            {tab.label}
            <span aria-hidden="true" className="rounded-full bg-ink-200/70 px-2 text-xs dark:bg-ink-700">
              {counts[tab.group]}
            </span>
          </button>
        )
      })}
    </div>
  )
}
