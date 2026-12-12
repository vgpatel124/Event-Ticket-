import { useRef } from 'react'
import { errorMessage } from '../../api/errors'
import type { EventItem } from '../../api/types'
import { Button } from '../../components/ui/Button'
import { Dialog } from '../../components/ui/Dialog'
import { useToast } from '../../components/ui/toastContext'
import { useDeleteEvent } from './api/useAdminEvents'

type DeleteEventDialogProps = {
  event: EventItem
  onClose: () => void
}

export function DeleteEventDialog({ event, onClose }: DeleteEventDialogProps) {
  const deletion = useDeleteEvent()
  const { notify } = useToast()
  const isSending = useRef(false)

  function confirm() {
    if (isSending.current) {
      return
    }
    isSending.current = true
    deletion.mutate(event.id, {
      onSuccess: () => notify(`${event.name} deleted`, 'success'),
      onError: (error) => notify(errorMessage(error), 'error'),
      onSettled: () => {
        isSending.current = false
        onClose()
      },
    })
  }

  return (
    <Dialog title={`Delete ${event.name}?`} onClose={onClose}>
      <p className="text-ink-600 dark:text-ink-300">
        It will disappear from the events list. Events with confirmed bookings cannot be deleted until those bookings are cancelled.
      </p>
      <div className="mt-6 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
        <Button variant="secondary" data-autofocus onClick={onClose}>
          Keep event
        </Button>
        <Button variant="danger" onClick={confirm} isLoading={deletion.isPending}>
          Yes, delete event
        </Button>
      </div>
    </Dialog>
  )
}
