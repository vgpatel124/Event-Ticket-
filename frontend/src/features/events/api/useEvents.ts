import { keepPreviousData, useQuery } from '@tanstack/react-query'
import type { EventItem } from '../../../api/types'
import { useApiClient } from '../../auth/authContext'
import { hasFilters, toSearchParams, type EventFilters } from '../filters'

export const EVENTS_KEY = ['events'] as const

export function useEvents(filters: EventFilters) {
  const api = useApiClient()
  const isSearch = hasFilters(filters)
  const params = toSearchParams(filters)
  return useQuery({
    queryKey: [...EVENTS_KEY, params],
    queryFn: () =>
      isSearch
        ? api.get<EventItem[]>('/api/events/search', params)
        : api.get<EventItem[]>('/api/events'),
    placeholderData: keepPreviousData,
  })
}
