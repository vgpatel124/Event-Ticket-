import { useState, type FormEvent } from 'react'
import type { Category } from '../../api/types'
import { Button } from '../../components/ui/Button'
import { TextField } from '../../components/ui/TextField'
import { CategoryChips } from './CategoryChips'
import { checkFilters, hasFilters, type EventFilters, type FilterErrors } from './filters'

type SearchPanelProps = {
  filters: EventFilters
  onApply: (filters: EventFilters) => void
  onClear: () => void
}

export function SearchPanel({ filters, onApply, onClear }: SearchPanelProps) {
  const [draft, setDraft] = useState(filters)
  const [errors, setErrors] = useState<FilterErrors>({})

  function update(key: keyof EventFilters, value: string) {
    setDraft((current) => ({ ...current, [key]: value }))
  }

  function apply(next: EventFilters) {
    const found = checkFilters(next)
    setErrors(found)
    if (Object.keys(found).length === 0) {
      onApply(next)
    }
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    apply(draft)
  }

  function selectCategory(category: Category | '') {
    apply({ ...draft, category })
  }

  return (
    <form onSubmit={submit} role="search" aria-label="Find events" className="flex flex-col gap-5">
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
          className="flex-1 rounded-full border-0 bg-white px-5 py-3.5 text-ink-900 shadow-lift placeholder:text-ink-400 focus:ring-4 focus:ring-accent-400/50 focus:outline-none"
        />
        <Button type="submit" className="bg-accent-500 px-8 py-3.5 text-base hover:bg-accent-600 dark:bg-accent-500 dark:hover:bg-accent-600">
          Search
        </Button>
      </div>
      <CategoryChips selected={filters.category} onSelect={selectCategory} />
      <div className="grid gap-4 rounded-2xl bg-white/95 p-4 text-ink-900 sm:grid-cols-2 lg:grid-cols-5 dark:bg-ink-900/95">
        <TextField label="Venue" value={draft.venue} onChange={(event) => update('venue', event.target.value)} />
        <TextField label="From date" type="date" value={draft.dateFrom} onChange={(event) => update('dateFrom', event.target.value)} />
        <TextField label="To date" type="date" error={errors.dateTo} value={draft.dateTo} onChange={(event) => update('dateTo', event.target.value)} />
        <TextField label="Min price" type="number" min={0} step="0.01" inputMode="decimal" value={draft.minPrice} onChange={(event) => update('minPrice', event.target.value)} />
        <TextField label="Max price" type="number" min={0} step="0.01" inputMode="decimal" error={errors.maxPrice} value={draft.maxPrice} onChange={(event) => update('maxPrice', event.target.value)} />
      </div>
      {hasFilters(filters) && (
        <button type="button" onClick={onClear} className="self-start text-sm font-semibold text-white underline-offset-4 hover:underline">
          Clear filters
        </button>
      )}
    </form>
  )
}
