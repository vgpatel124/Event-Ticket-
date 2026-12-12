import { useRef, useState, type FormEvent } from 'react'
import { errorMessage } from '../../api/errors'
import type { EventItem } from '../../api/types'
import { Button } from '../../components/ui/Button'
import { Dialog } from '../../components/ui/Dialog'
import { FormAlert } from '../../components/ui/FormAlert'
import { TextField } from '../../components/ui/TextField'
import { useToast } from '../../components/ui/toastContext'
import { plural } from '../events/format'
import { useAddSeats } from './api/useAdminEvents'

type AddSeatsDialogProps = {
  event: EventItem
  onClose: () => void
}

const MINIMUM_SEATS = 1

export function AddSeatsDialog({ event, onClose }: AddSeatsDialogProps) {
  const addSeats = useAddSeats(event.id)
  const { notify } = useToast()
  const [seats, setSeats] = useState('')
  const [error, setError] = useState<string>()
  const isSending = useRef(false)

  function submit(formEvent: FormEvent<HTMLFormElement>) {
    formEvent.preventDefault()
    const count = Number(seats)
    if (!Number.isInteger(count) || count < MINIMUM_SEATS) {
      setError('Add at least 1 seat')
      return
    }
    if (isSending.current) {
      return
    }
    isSending.current = true
    setError(undefined)
    addSeats.mutate(count, {
      onSuccess: () => {
        notify(`Added ${plural(count, 'seat')} to ${event.name}`, 'success')
        onClose()
      },
      onSettled: () => {
        isSending.current = false
      },
    })
  }

  return (
    <Dialog title={`Add seats to ${event.name}`} onClose={onClose}>
      <form noValidate onSubmit={submit} className="flex flex-col gap-5">
        <p className="text-sm text-ink-500 dark:text-ink-400">{plural(event.seats_available, 'seat')} available now.</p>
        <TextField label="Seats to add" type="number" min={MINIMUM_SEATS} step={1} inputMode="numeric" data-autofocus error={error} value={seats} onChange={(changeEvent) => setSeats(changeEvent.target.value)} />
        {addSeats.isError && <FormAlert message={errorMessage(addSeats.error)} />}
        <Button type="submit" isLoading={addSeats.isPending}>
          Add seats
        </Button>
      </form>
    </Dialog>
  )
}
