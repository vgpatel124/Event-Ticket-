import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import type { EventItem } from '../../../api/types'
import { useApiClient } from '../../auth/authContext'
import { EVENTS_KEY } from '../../events/api/useEvents'
import type { EventRequest } from '../eventFormRules'

function useRefreshEvents() {
  const queryClient = useQueryClient()
  return () => queryClient.invalidateQueries({ queryKey: EVENTS_KEY })
}

export function useEventDetails(eventId: number) {
  const api = useApiClient()
  return useQuery({
    queryKey: [...EVENTS_KEY, 'detail', eventId],
    queryFn: () => api.get<EventItem>(`/api/events/${eventId}`),
  })
}

export function useSaveEvent(eventId?: number) {
  const api = useApiClient()
  const refreshEvents = useRefreshEvents()
  return useMutation({
    mutationFn: (request: EventRequest) =>
      eventId === undefined
        ? api.post<EventItem>('/api/events', request)
        : api.put<EventItem>(`/api/events/${eventId}`, request),
    onSuccess: refreshEvents,
  })
}

export function useDeleteEvent() {
  const api = useApiClient()
  const refreshEvents = useRefreshEvents()
  return useMutation({
    mutationFn: (eventId: number) => api.remove(`/api/events/${eventId}`),
    onSettled: refreshEvents,
  })
}

export function useAddSeats(eventId: number) {
  const api = useApiClient()
  const refreshEvents = useRefreshEvents()
  return useMutation({
    mutationFn: (seats: number) => api.post<EventItem>(`/api/events/${eventId}/add-seats`, { seats }),
    onSuccess: refreshEvents,
  })
}
