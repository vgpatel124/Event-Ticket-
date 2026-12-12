import { useState } from 'react'
import { Link } from 'react-router'
import { errorMessage } from '../../api/errors'
import type { EventItem } from '../../api/types'
import { EmptyState } from '../../components/ui/EmptyState'
import { ErrorState } from '../../components/ui/ErrorState'
import { useEvents } from '../events/api/useEvents'
import { EventGridSkeleton } from '../events/EventGridSkeleton'
import { EMPTY_FILTERS } from '../events/filters'
import { AddSeatsDialog } from './AddSeatsDialog'
import { DeleteEventDialog } from './DeleteEventDialog'
import { EventsTable } from './EventsTable'

const PRIMARY_LINK = 'rounded-full bg-brand-700 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-brand-800 dark:bg-brand-500'

export function ManageEventsPage() {
  const eventsQuery = useEvents(EMPTY_FILTERS)
  const [deleting, setDeleting] = useState<EventItem | null>(null)
  const [addingSeats, setAddingSeats] = useState<EventItem | null>(null)

  return (
    <section className="flex flex-col gap-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-3xl font-bold">Manage events</h1>
          <p className="mt-1 text-ink-500 dark:text-ink-400">Create, edit and restock upcoming events.</p>
        </div>
        <Link to="/admin/events/new" className={`${PRIMARY_LINK} self-start sm:self-auto`}>
          New event
        </Link>
      </div>
      {eventsQuery.isPending && <EventGridSkeleton />}
      {eventsQuery.isError && <ErrorState message={errorMessage(eventsQuery.error)} onRetry={() => eventsQuery.refetch()} />}
      {eventsQuery.isSuccess && eventsQuery.data.length === 0 && (
        <EmptyState title="No events yet" description="Create the first event and it will show up for everyone." action={<Link to="/admin/events/new" className={PRIMARY_LINK}>Create an event</Link>} />
      )}
      {eventsQuery.isSuccess && eventsQuery.data.length > 0 && (
        <EventsTable events={eventsQuery.data} onAddSeats={setAddingSeats} onDelete={setDeleting} />
      )}
      {deleting && <DeleteEventDialog event={deleting} onClose={() => setDeleting(null)} />}
      {addingSeats && <AddSeatsDialog event={addingSeats} onClose={() => setAddingSeats(null)} />}
    </section>
  )
}
