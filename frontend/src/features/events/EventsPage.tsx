import { useSearchParams } from 'react-router'
import { useEvents } from './api/useEvents'
import { EventResults } from './EventResults'
import { EMPTY_FILTERS, hasFilters, readFilters, writeFilters, type EventFilters } from './filters'
import { SearchPanel } from './SearchPanel'

export function EventsPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const filters = readFilters(searchParams)
  const eventsQuery = useEvents(filters)

  function applyFilters(next: EventFilters) {
    setSearchParams(writeFilters(next))
  }

  function clearFilters() {
    applyFilters(EMPTY_FILTERS)
  }

  return (
    <div className="flex flex-col gap-10">
      <section className="relative overflow-hidden rounded-ticket bg-brand-800 px-5 py-10 text-white shadow-ticket sm:px-10 sm:py-14">
        <div
          aria-hidden="true"
          className="absolute inset-0 bg-[radial-gradient(circle_at_85%_15%,rgb(255_122_89/0.5),transparent_45%),radial-gradient(circle_at_10%_100%,rgb(150_112_251/0.55),transparent_50%)]"
        />
        <div className="relative flex flex-col gap-6">
          <div>
            <p className="text-sm font-semibold tracking-widest text-accent-300 uppercase">Encore</p>
            <h1 className="mt-2 max-w-2xl text-4xl font-extrabold sm:text-5xl">
              Your next night out starts here
            </h1>
            <p className="mt-3 max-w-xl text-brand-100">
              Concerts, conferences, sports and theatre. Find it, book it, done.
            </p>
          </div>
          <SearchPanel
            key={searchParams.toString()}
            filters={filters}
            onApply={applyFilters}
            onClear={clearFilters}
          />
        </div>
      </section>
      <section aria-labelledby="upcoming-heading" className="flex flex-col gap-4">
        <h2 id="upcoming-heading" className="text-2xl font-bold">
          Upcoming events
        </h2>
        <EventResults query={eventsQuery} isFiltered={hasFilters(filters)} onClear={clearFilters} />
      </section>
    </div>
  )
}
