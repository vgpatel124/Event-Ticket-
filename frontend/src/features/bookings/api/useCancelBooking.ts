import { useMutation, useQueryClient } from '@tanstack/react-query'
import type { Booking } from '../../../api/types'
import { useApiClient } from '../../auth/authContext'
import { EVENTS_KEY } from '../../events/api/useEvents'
import { BOOKINGS_KEY } from './keys'

export function useCancelBooking() {
  const api = useApiClient()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (bookingId: number) => api.post<Booking>(`/api/bookings/${bookingId}/cancel`),
    onSettled: () =>
      Promise.all([
        queryClient.invalidateQueries({ queryKey: BOOKINGS_KEY }),
        queryClient.invalidateQueries({ queryKey: EVENTS_KEY }),
      ]),
  })
}
