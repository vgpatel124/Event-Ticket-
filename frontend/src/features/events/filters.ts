import type { Category } from '../../api/types'
import type { QueryParams } from '../../api/client'

export type EventFilters = {
  name: string
  venue: string
  category: Category | ''
  dateFrom: string
  dateTo: string
  minPrice: string
  maxPrice: string
}

export const EMPTY_FILTERS: EventFilters = {
  name: '',
  venue: '',
  category: '',
  dateFrom: '',
  dateTo: '',
  minPrice: '',
  maxPrice: '',
}

export function readFilters(_params: URLSearchParams): EventFilters {
  return EMPTY_FILTERS
}

export function writeFilters(_filters: EventFilters): URLSearchParams {
  return new URLSearchParams()
}

export function hasFilters(_filters: EventFilters): boolean {
  return false
}

export function toSearchParams(_filters: EventFilters): QueryParams {
  return {}
}

export type FilterErrors = Partial<Record<'dateTo' | 'maxPrice', string>>

export function checkFilters(_filters: EventFilters): FilterErrors {
  return {}
}
