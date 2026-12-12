import { useState } from 'react'
import { Link } from 'react-router'
import { errorMessage } from '../../api/errors'
import type { MyBooking } from '../../api/types'
import { EmptyState } from '../../components/ui/EmptyState'
import { ErrorState } from '../../components/ui/ErrorState'
import { useMyBookings } from './api/useMyBookings'
import { BookingCard } from './BookingCard'
import { BookingTabs } from './BookingTabs'
import { CancelDialog } from './CancelDialog'
import { bookingGroup, type BookingGroup } from './rules'
import { TABS, tabId } from './tabs'

function groupBookings(bookings: MyBooking[]): Record<BookingGroup, MyBooking[]> {
  const groups: Record<BookingGroup, MyBooking[]> = { upcoming: [], past: [], cancelled: [] }
  bookings.forEach((booking) => groups[bookingGroup(booking)].push(booking))
  return groups
}

function BookingListSkeleton() {
  return (
    <div role="status" aria-label="Loading bookings" className="flex flex-col gap-4">
      {[0, 1, 2].map((row) => (
        <div key={row} className="h-32 animate-shimmer rounded-ticket bg-[linear-gradient(90deg,var(--color-ink-100)_25%,var(--color-ink-50)_50%,var(--color-ink-100)_75%)] bg-[length:200%_100%] dark:bg-[linear-gradient(90deg,var(--color-ink-900)_25%,var(--color-ink-800)_50%,var(--color-ink-900)_75%)]" />
      ))}
    </div>
  )
}

export function MyBookingsPage() {
  const bookingsQuery = useMyBookings()
  const [selected, setSelected] = useState<BookingGroup>('upcoming')
  const [cancelling, setCancelling] = useState<MyBooking | null>(null)

  return (
    <section className="flex flex-col gap-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-3xl font-bold">My bookings</h1>
          <p className="mt-1 text-ink-500 dark:text-ink-400">Every ticket you have booked, in one place.</p>
        </div>
      </div>
      {bookingsQuery.isPending && <BookingListSkeleton />}
      {bookingsQuery.isError && (
        <ErrorState message={errorMessage(bookingsQuery.error)} onRetry={() => bookingsQuery.refetch()} />
      )}
      {bookingsQuery.isSuccess && (
        <BookingPanel groups={groupBookings(bookingsQuery.data)} selected={selected} onSelect={setSelected} onCancel={setCancelling} />
      )}
      {cancelling && <CancelDialog booking={cancelling} onClose={() => setCancelling(null)} />}
    </section>
  )
}

type BookingPanelProps = {
  groups: Record<BookingGroup, MyBooking[]>
  selected: BookingGroup
  onSelect: (group: BookingGroup) => void
  onCancel: (booking: MyBooking) => void
}

function BookingPanel({ groups, selected, onSelect, onCancel }: BookingPanelProps) {
  const counts = { upcoming: groups.upcoming.length, past: groups.past.length, cancelled: groups.cancelled.length }
  const shown = groups[selected]
  const label = TABS.find((tab) => tab.group === selected)?.label.toLowerCase()
  return (
    <>
      <BookingTabs selected={selected} counts={counts} onSelect={onSelect} />
      <div id="bookings-panel" role="tabpanel" aria-labelledby={tabId(selected)} className="flex flex-col gap-4">
        {shown.length === 0 ? (
          <EmptyState
            title={`No ${label} bookings`}
            description="When you book tickets they will show up here."
            action={
              <Link to="/" className="rounded-full bg-brand-700 px-5 py-2.5 text-sm font-semibold text-white hover:bg-brand-800">
                Browse events
              </Link>
            }
          />
        ) : (
          shown.map((booking) => <BookingCard key={booking.id} booking={booking} onCancel={onCancel} />)
        )}
      </div>
    </>
  )
}
