import { useId, useState, type FormEvent, type KeyboardEvent } from 'react'
import type { Category } from '../../api/types'
import { Button } from '../../components/ui/Button'
import { TextField } from '../../components/ui/TextField'
import { CategoryChips } from './CategoryChips'
import { checkFilters, hasFilters, type EventFilters, type FilterErrors } from './filters'

const PANEL_FIELDS = ['venue', 'dateFrom', 'dateTo', 'minPrice', 'maxPrice'] as const

function countPanelFilters(filters: EventFilters): number {
  return PANEL_FIELDS.filter((key) => filters[key].trim() !== '').length
}

type SearchPanelProps = {
  filters: EventFilters
  onApply: (filters: EventFilters) => void
  onClear: () => void
}

export function SearchPanel({ filters, onApply, onClear }: SearchPanelProps) {
  const [draft, setDraft] = useState(filters)
  const [errors, setErrors] = useState<FilterErrors>({})
  const [isPanelOpen, setIsPanelOpen] = useState(false)
  const panelId = useId()
  const activeCount = countPanelFilters(filters)

  function update(key: keyof EventFilters, value: string) {
    setDraft((current) => ({ ...current, [key]: value }))
  }

  function apply(next: EventFilters) {
    const found = checkFilters(next)
    setErrors(found)
    if (Object.keys(found).length === 0) {
      setIsPanelOpen(false)
      onApply(next)
    }
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    apply(draft)
  }

  function closeOnEscape(event: KeyboardEvent<HTMLFormElement>) {
    if (event.key === 'Escape' && isPanelOpen) {
      setIsPanelOpen(false)
    }
  }

  function selectCategory(category: Category | '') {
    apply({ ...draft, category })
  }

  return (
    <form onSubmit={submit} onKeyDown={closeOnEscape} role="search" aria-label="Find events" className="flex flex-col gap-5">
      <div className="flex flex-col gap-3 sm:flex-row">
        <label htmlFor="event-search" className="sr-only">
          Search events
        </label>
        <input
          id="event-search"
          type="search"
          placeholder="Search by event name"
          value={draft.name}
          onChange={(event) => update('name', event.target.value)}
          className="flex-1 rounded-full border-0 bg-white px-5 py-3.5 text-ink-900 shadow-lift placeholder:text-ink-500 focus:ring-4 focus:ring-accent-400/50 focus:outline-none"
        />
        <Button type="submit" variant="accent" className="px-8 py-3.5 text-base">
          Search
        </Button>
      </div>
      <CategoryChips selected={filters.category} onSelect={selectCategory} />
      <button
        type="button"
        aria-expanded={isPanelOpen}
        aria-controls={panelId}
        onClick={() => setIsPanelOpen(true)}
        className="flex items-center gap-2 self-start rounded-full border border-white/40 px-4 py-2 text-sm font-semibold text-white md:hidden"
      >
        Filters{' '}
        {activeCount > 0 && <span className="rounded-full bg-accent-400 px-2 text-xs text-ink-950">{activeCount}</span>}
      </button>
      {isPanelOpen && <div aria-hidden="true" onClick={() => setIsPanelOpen(false)} className="fixed inset-0 z-40 bg-ink-950/60 md:hidden" />}
      <div
        id={panelId}
        className={`${isPanelOpen ? 'fixed inset-y-0 right-0 z-50 flex w-[88%] max-w-sm animate-[slide-in_200ms_ease-out] flex-col overflow-y-auto shadow-lift' : 'hidden'} gap-4 bg-white p-5 text-ink-900 md:static md:z-auto md:grid md:w-auto md:max-w-none md:animate-none md:grid-cols-2 md:rounded-2xl md:bg-white/95 md:p-4 md:shadow-none lg:grid-cols-5 dark:bg-ink-900 md:dark:bg-ink-900/95`}
      >
        <div className="flex items-center justify-between md:hidden">
          <h2 className="text-xl font-bold">Filters</h2>
          <button type="button" aria-label="Close filters" onClick={() => setIsPanelOpen(false)} className="rounded-full p-2 text-ink-500 hover:bg-ink-100 dark:hover:bg-ink-800">
            ✕
          </button>
        </div>
        <TextField label="Venue" value={draft.venue} onChange={(event) => update('venue', event.target.value)} />
        <TextField label="From date" type="date" value={draft.dateFrom} onChange={(event) => update('dateFrom', event.target.value)} />
        <TextField label="To date" type="date" error={errors.dateTo} value={draft.dateTo} onChange={(event) => update('dateTo', event.target.value)} />
        <TextField label="Min price" type="number" min={0} step="0.01" inputMode="decimal" value={draft.minPrice} onChange={(event) => update('minPrice', event.target.value)} />
        <TextField label="Max price" type="number" min={0} step="0.01" inputMode="decimal" error={errors.maxPrice} value={draft.maxPrice} onChange={(event) => update('maxPrice', event.target.value)} />
        <Button type="submit" className="mt-auto md:hidden">
          Show results
        </Button>
      </div>
      {hasFilters(filters) && (
        <button type="button" onClick={onClear} className="self-start text-sm font-semibold text-white underline-offset-4 hover:underline">
          Clear filters
        </button>
      )}
    </form>
  )
}
