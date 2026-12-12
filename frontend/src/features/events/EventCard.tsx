import { useId, type ReactNode } from 'react'
import type { EventItem } from '../../api/types'
import { categoryStyle } from './categories'
import { formatDateTime, formatPrice, startsLabel } from './format'
import { SeatsMeter } from './SeatsMeter'

type EventCardProps = {
  event: EventItem
  action?: ReactNode
}

export function EventCard({ event, action }: EventCardProps) {
  const titleId = useId()
  const category = categoryStyle(event.category)
  return (
    <article
      aria-labelledby={titleId}
      className="ticket group flex flex-col bg-white shadow-ticket transition duration-200 hover:-translate-y-1 hover:shadow-lift dark:bg-ink-900"
    >
      <div className="flex flex-1 flex-col gap-3 p-5">
        <div className="flex items-start justify-between gap-3">
          <span
            className={`-rotate-3 rounded-md border-2 px-2 py-0.5 text-[0.7rem] font-bold tracking-widest uppercase ${category.stampClass}`}
          >
            {category.label}
          </span>
          <span className="rounded-full bg-brand-50 px-2.5 py-1 text-xs font-medium text-brand-700 dark:bg-brand-900/60 dark:text-brand-200">
            {startsLabel(event.starts_at)}
          </span>
        </div>
        <h3 id={titleId} className="text-xl leading-snug font-bold text-ink-900 dark:text-white">
          {event.name}
        </h3>
        <dl className="flex flex-col gap-1 text-sm text-ink-600 dark:text-ink-300">
          <div className="flex gap-2">
            <dt className="sr-only">Venue</dt>
            <dd>{event.venue}</dd>
          </div>
          <div className="flex gap-2">
            <dt className="sr-only">Starts</dt>
            <dd>
              <time dateTime={event.starts_at}>{formatDateTime(event.starts_at)}</time>
            </dd>
          </div>
        </dl>
      </div>
      <div className="ticket-stub flex items-end justify-between gap-4 px-5 pt-4 pb-5">
        <div className="flex flex-1 flex-col gap-3">
          <p className="font-display text-2xl font-bold text-brand-800 dark:text-brand-200">
            {formatPrice(event.ticket_price_cents)}
          </p>
          <SeatsMeter seats={event.seats_available} />
        </div>
        {action}
      </div>
    </article>
  )
}
