const LOW_SEATS = 10
const METER_SCALE = 100
const PERCENT = 100

function seatsText(seats: number): string {
  if (seats === 0) {
    return 'No seats left'
  }
  if (seats <= LOW_SEATS) {
    return `Only ${seats} left`
  }
  return `${seats} seats left`
}

function barClass(seats: number): string {
  if (seats <= LOW_SEATS) {
    return 'bg-warning-500'
  }
  return 'bg-success-500'
}

export function SeatsMeter({ seats }: { seats: number }) {
  const width = `${(Math.min(seats, METER_SCALE) / METER_SCALE) * PERCENT}%`
  const isSoldOut = seats === 0
  return (
    <div className="flex flex-col gap-1.5">
      <p
        className={`text-xs font-semibold ${isSoldOut ? 'text-danger-700 dark:text-red-400' : seats <= LOW_SEATS ? 'text-warning-700 dark:text-amber-300' : 'text-ink-500 dark:text-ink-400'}`}
      >
        {seatsText(seats)}
      </p>
      <div aria-hidden="true" className="h-1.5 w-full overflow-hidden rounded-full bg-ink-100 dark:bg-ink-800">
        <div className={`h-full rounded-full ${barClass(seats)}`} style={{ width }} />
      </div>
    </div>
  )
}
