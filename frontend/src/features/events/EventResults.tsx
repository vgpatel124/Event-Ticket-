import type { UseQueryResult } from '@tanstack/react-query'
import { errorMessage } from '../../api/errors'
import type { EventItem } from '../../api/types'
import { Button } from '../../components/ui/Button'
import { EmptyState } from '../../components/ui/EmptyState'
import { ErrorState } from '../../components/ui/ErrorState'
import { EventCard } from './EventCard'
import { EventGridSkeleton } from './EventGridSkeleton'

type EventResultsProps = {
  query: UseQueryResult<EventItem[]>
  isFiltered: boolean
  onClear: () => void
}

function countLabel(count: number): string {
  return `${count} event${count === 1 ? '' : 's'}`
}

export function EventResults({ query, isFiltered, onClear }: EventResultsProps) {
  if (query.isPending) {
    return <EventGridSkeleton />
  }
  if (query.isError) {
    return <ErrorState message={errorMessage(query.error)} onRetry={() => query.refetch()} />
  }
  if (query.data.length === 0) {
    return isFiltered ? (
      <EmptyState
        title="No events match your filters"
        description="Try a different name, a wider date range or another price."
        action={<Button variant="secondary" onClick={onClear}>Clear filters</Button>}
      />
    ) : (
      <EmptyState title="No upcoming events yet" description="New events are added all the time. Check back soon." />
    )
  }
  return (
    <div className={`flex flex-col gap-4 transition-opacity ${query.isPlaceholderData ? 'opacity-60' : ''}`}>
      <p aria-live="polite" className="text-sm font-medium text-ink-500 dark:text-ink-400">
        {countLabel(query.data.length)}
      </p>
      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {query.data.map((event) => (
          <EventCard key={event.id} event={event} />
        ))}
      </div>
    </div>
  )
}
