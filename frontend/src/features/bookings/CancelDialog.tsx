import { useRef } from 'react'
import { errorMessage } from '../../api/errors'
import type { MyBooking } from '../../api/types'
import { Button } from '../../components/ui/Button'
import { Dialog } from '../../components/ui/Dialog'
import { useToast } from '../../components/ui/toastContext'
import { plural } from '../events/format'
import { useCancelBooking } from './api/useCancelBooking'

type CancelDialogProps = {
  booking: MyBooking
  onClose: () => void
}

export function CancelDialog({ booking, onClose }: CancelDialogProps) {
  const cancellation = useCancelBooking()
  const { notify } = useToast()
  const isSending = useRef(false)

  function confirm() {
    if (isSending.current) {
      return
    }
    isSending.current = true
    cancellation.mutate(booking.id, {
      onSuccess: () => notify(`Booking cancelled. ${plural(booking.tickets, 'seat')} returned.`, 'success'),
      onError: (error) => notify(errorMessage(error), 'error'),
      onSettled: () => {
        isSending.current = false
        onClose()
      },
    })
  }

  return (
    <Dialog title={`Cancel your ${booking.event.name} booking?`} onClose={onClose}>
      <p className="text-ink-600 dark:text-ink-300">
        Your {plural(booking.tickets, 'ticket')} will be released for other people to book. This cannot be undone.
      </p>
      <div className="mt-6 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
        <Button variant="secondary" data-autofocus onClick={onClose}>
          Keep booking
        </Button>
        <Button variant="danger" onClick={confirm} isLoading={cancellation.isPending}>
          Yes, cancel booking
        </Button>
      </div>
    </Dialog>
  )
}
