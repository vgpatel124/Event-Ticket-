import { useMutation, useQueryClient } from '@tanstack/react-query'
import type { Booking } from '../../../api/types'
import { useApiClient } from '../../auth/authContext'
import { EVENTS_KEY } from '../../events/api/useEvents'
import { BOOKINGS_KEY } from './keys'

export function useBookTickets(eventId: number) {
  const api = useApiClient()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (tickets: number) => api.post<Booking>(`/api/events/${eventId}/book`, { tickets }),
    onSettled: () =>
      Promise.all([
        queryClient.invalidateQueries({ queryKey: EVENTS_KEY }),
        queryClient.invalidateQueries({ queryKey: BOOKINGS_KEY }),
      ]),
  })
}
