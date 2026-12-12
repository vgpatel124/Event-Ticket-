import type { EventItem } from '../../api/types'
import { Button } from '../../components/ui/Button'
import { hasStarted } from './format'

type BookActionProps = {
  event: EventItem
  onBook: (event: EventItem) => void
}

export function BookAction({ event, onBook }: BookActionProps) {
  if (hasStarted(event.starts_at)) {
    return <Button disabled>Event started</Button>
  }
  if (event.seats_available === 0) {
    return <Button disabled>Sold out</Button>
  }
  return <Button onClick={() => onBook(event)}>Book</Button>
}
