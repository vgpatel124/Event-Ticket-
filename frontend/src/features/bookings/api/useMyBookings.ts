import { useQuery } from '@tanstack/react-query'
import type { MyBooking } from '../../../api/types'
import { useApiClient } from '../../auth/authContext'
import { BOOKINGS_KEY } from './keys'

export function useMyBookings() {
  const api = useApiClient()
  return useQuery({
    queryKey: [...BOOKINGS_KEY, 'me'],
    queryFn: () => api.get<MyBooking[]>('/api/bookings/me'),
  })
}
