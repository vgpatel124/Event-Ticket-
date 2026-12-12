import { Link } from 'react-router'
import type { EventItem } from '../../api/types'
import { categoryStyle } from '../events/categories'
import { formatDateTime, formatPrice } from '../events/format'

type EventsTableProps = {
  events: EventItem[]
  onAddSeats: (event: EventItem) => void
  onDelete: (event: EventItem) => void
}

const CELL = 'flex items-center justify-between gap-4 px-4 py-2 before:text-xs before:font-semibold before:text-ink-500 before:content-[attr(data-label)] md:table-cell md:py-3 md:before:content-none'
const ACTION = 'rounded-full px-3 py-1.5 text-sm font-semibold transition'

export function EventsTable({ events, onAddSeats, onDelete }: EventsTableProps) {
  return (
    <table className="block w-full md:table md:overflow-hidden md:rounded-ticket md:bg-white md:shadow-ticket md:dark:bg-ink-900">
      <thead className="sr-only md:not-sr-only md:table-header-group md:bg-ink-50 md:dark:bg-ink-800">
        <tr className="text-left text-xs tracking-wider text-ink-500 uppercase">
          <th scope="col" className="px-4 py-3 font-semibold">Code</th>
          <th scope="col" className="px-4 py-3 font-semibold">Event</th>
          <th scope="col" className="px-4 py-3 font-semibold">Starts</th>
          <th scope="col" className="px-4 py-3 font-semibold">Price</th>
          <th scope="col" className="px-4 py-3 font-semibold">Seats</th>
          <th scope="col" className="px-4 py-3 font-semibold"><span className="sr-only">Actions</span></th>
        </tr>
      </thead>
      <tbody className="flex flex-col gap-4 md:table-row-group">
        {events.map((event) => (
          <tr key={event.id} className="block rounded-ticket bg-white py-2 shadow-ticket md:table-row md:rounded-none md:border-t md:border-ink-100 md:shadow-none dark:bg-ink-900 md:dark:border-ink-800">
            <td data-label="Code" className={`${CELL} font-mono text-sm`}>{event.code}</td>
            <td data-label="Event" className={CELL}>
              <span className="flex flex-col text-right md:text-left">
                <span className="font-semibold">{event.name}</span>
                <span className="text-xs text-ink-500">
                  {categoryStyle(event.category).label} · {event.venue}
                </span>
              </span>
            </td>
            <td data-label="Starts" className={`${CELL} text-sm`}>{formatDateTime(event.starts_at)}</td>
            <td data-label="Price" className={CELL}>{formatPrice(event.ticket_price_cents)}</td>
            <td data-label="Seats" className={CELL}>{event.seats_available}</td>
            <td className="flex flex-wrap justify-end gap-1 px-4 py-2 md:table-cell md:py-3 md:text-right">
              <Link to={`/admin/events/${event.id}/edit`} aria-label={`Edit ${event.name}`} className={`${ACTION} text-brand-700 hover:bg-brand-50 dark:text-brand-300 dark:hover:bg-brand-900`}>
                Edit
              </Link>
              <button type="button" aria-label={`Add seats to ${event.name}`} onClick={() => onAddSeats(event)} className={`${ACTION} text-ink-700 hover:bg-ink-100 dark:text-ink-200 dark:hover:bg-ink-800`}>
                Add seats
              </button>
              <button type="button" aria-label={`Delete ${event.name}`} onClick={() => onDelete(event)} className={`${ACTION} text-danger-700 hover:bg-danger-100 dark:text-red-400 dark:hover:bg-red-950`}>
                Delete
              </button>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
