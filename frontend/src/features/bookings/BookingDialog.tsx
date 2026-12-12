import { useRef, useState } from 'react'
import { Link } from 'react-router'
import { errorMessage } from '../../api/errors'
import type { EventItem } from '../../api/types'
import { Button } from '../../components/ui/Button'
import { Dialog } from '../../components/ui/Dialog'
import { FormAlert } from '../../components/ui/FormAlert'
import { useToast } from '../../components/ui/toastContext'
import { formatDateTime, formatPrice, plural } from '../events/format'
import { useBookTickets } from './api/useBookTickets'
import { QuantityStepper } from './QuantityStepper'
import { ticketError } from './rules'

type BookingDialogProps = {
  event: EventItem
  onClose: () => void
}

export function BookingDialog({ event, onClose }: BookingDialogProps) {
  const booking = useBookTickets(event.id)
  const { notify } = useToast()
  const [quantity, setQuantity] = useState('1')
  const [bookedTickets, setBookedTickets] = useState<number | null>(null)
  const isSending = useRef(false)
  const error = ticketError(quantity, event.seats_available)
  const tickets = Number(quantity)

  function confirm() {
    if (error || isSending.current) {
      return
    }
    isSending.current = true
    booking.mutate(tickets, {
      onSuccess: () => {
        setBookedTickets(tickets)
        notify(`Booked ${plural(tickets, 'ticket')} for ${event.name}`, 'success')
      },
      onSettled: () => {
        isSending.current = false
      },
    })
  }

  if (bookedTickets !== null) {
    return (
      <Dialog title={`Book ${event.name}`} onClose={onClose}>
        <div className="flex flex-col items-center gap-3 text-center">
          <p aria-hidden="true" className="text-5xl">🎉</p>
          <h3 className="text-2xl font-bold">You're going!</h3>
          <p className="text-ink-500 dark:text-ink-400">
            {plural(bookedTickets, 'ticket')} for {event.name} on {formatDateTime(event.starts_at)}.
          </p>
          <div className="mt-3 flex w-full flex-col gap-2 sm:flex-row">
            <Link to="/bookings" onClick={onClose} className="flex-1 rounded-full bg-brand-700 px-5 py-2.5 text-sm font-semibold text-white hover:bg-brand-800">
              View my bookings
            </Link>
            <Button variant="secondary" className="flex-1" onClick={onClose}>
              Done
            </Button>
          </div>
        </div>
      </Dialog>
    )
  }

  return (
    <Dialog title={`Book ${event.name}`} onClose={onClose}>
      <div className="flex flex-col gap-6">
        <p className="text-sm text-ink-500 dark:text-ink-400">
          {event.venue} · {formatDateTime(event.starts_at)}
        </p>
        <QuantityStepper value={quantity} maximum={event.seats_available} error={error} onChange={setQuantity} />
        <div className="flex items-baseline justify-between rounded-2xl bg-ink-50 px-4 py-3 dark:bg-ink-800">
          <span className="text-sm text-ink-500 dark:text-ink-400">
            Total ({formatPrice(event.ticket_price_cents)} each)
          </span>
          <span data-testid="booking-total" aria-live="polite" className="font-display text-2xl font-bold text-brand-800 dark:text-brand-200">
            {error ? '-' : formatPrice(event.ticket_price_cents * tickets)}
          </span>
        </div>
        {booking.isError && <FormAlert message={errorMessage(booking.error)} />}
        <Button onClick={confirm} disabled={Boolean(error)} isLoading={booking.isPending}>
          Confirm booking
        </Button>
      </div>
    </Dialog>
  )
}
