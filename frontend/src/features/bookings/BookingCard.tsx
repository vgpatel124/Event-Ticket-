import { useId } from 'react'
import type { MyBooking } from '../../api/types'
import { Button } from '../../components/ui/Button'
import { categoryStyle } from '../events/categories'
import { formatDate, formatDateTime, formatPrice, plural } from '../events/format'
import { bookingGroup } from './rules'

type BookingCardProps = {
  booking: MyBooking
  onCancel: (booking: MyBooking) => void
}

const STATUS_BADGE = {
  confirmed: { label: 'Confirmed', className: 'bg-success-100 text-success-700' },
  cancelled: { label: 'Cancelled', className: 'bg-ink-100 text-ink-500 dark:bg-ink-800 dark:text-ink-300' },
}

export function BookingCard({ booking, onCancel }: BookingCardProps) {
  const titleId = useId()
  const badge = STATUS_BADGE[booking.status]
  const category = categoryStyle(booking.event.category)
  const isCancellable = bookingGroup(booking) === 'upcoming'
  return (
    <article aria-labelledby={titleId} className="flex flex-col gap-4 rounded-ticket bg-white p-5 shadow-ticket sm:flex-row sm:items-center sm:justify-between dark:bg-ink-900">
      <div className="flex flex-col gap-2">
        <div className="flex flex-wrap items-center gap-2">
          <span className={`-rotate-2 rounded-md border-2 px-2 py-0.5 text-[0.65rem] font-bold tracking-widest uppercase ${category.stampClass}`}>
            {category.label}
          </span>
          <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${badge.className}`}>{badge.label}</span>
        </div>
        <h3 id={titleId} className={`text-xl font-bold ${booking.status === 'cancelled' ? 'text-ink-500 line-through decoration-2' : ''}`}>
          {booking.event.name}
        </h3>
        <p className="text-sm text-ink-600 dark:text-ink-300">
          {booking.event.venue} · <time dateTime={booking.event.starts_at}>{formatDateTime(booking.event.starts_at)}</time>
        </p>
        <p className="text-xs text-ink-500 dark:text-ink-400">
          Booked on {formatDate(booking.booked_at)}
          {booking.cancelled_at && ` · Cancelled on ${formatDate(booking.cancelled_at)}`}
        </p>
      </div>
      <div className="flex items-end justify-between gap-6 border-t-2 border-dashed border-ink-200 pt-4 sm:flex-col sm:items-end sm:border-t-0 sm:border-l-2 sm:pt-0 sm:pl-6 dark:border-ink-700">
        <dl className="text-left sm:text-right">
          <dt className="sr-only">Tickets</dt>
          <dd className="text-sm text-ink-500 dark:text-ink-400">{plural(booking.tickets, 'ticket')}</dd>
          <dt className="text-xs text-ink-500 dark:text-ink-400">Total paid</dt>
          <dd className="font-display text-2xl font-bold text-brand-800 dark:text-brand-200">{formatPrice(booking.total_price_cents)}</dd>
        </dl>
        {isCancellable && (
          <Button variant="secondary" className="px-4 py-2" onClick={() => onCancel(booking)}>
            Cancel booking
          </Button>
        )}
      </div>
    </article>
  )
}
