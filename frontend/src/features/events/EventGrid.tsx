import { useState } from 'react'
import type { EventItem } from '../../api/types'
import { BookingDialog } from '../bookings/BookingDialog'
import { BookAction } from './BookAction'
import { EventCard } from './EventCard'

export function EventGrid({ events }: { events: EventItem[] }) {
  const [selected, setSelected] = useState<EventItem | null>(null)
  return (
    <>
      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {events.map((event) => (
          <EventCard key={event.id} event={event} action={<BookAction event={event} onBook={setSelected} />} />
        ))}
      </div>
      {selected && <BookingDialog event={selected} onClose={() => setSelected(null)} />}
    </>
  )
}
