import type { QueryParams } from '../../api/client'
import type { Category } from '../../api/types'
import { isCategory } from './categories'

export type EventFilters = {
  name: string
  venue: string
  category: Category | ''
  dateFrom: string
  dateTo: string
  minPrice: string
  maxPrice: string
}

export type FilterErrors = Partial<Record<'dateTo' | 'maxPrice', string>>

export const EMPTY_FILTERS: EventFilters = {
  name: '',
  venue: '',
  category: '',
  dateFrom: '',
  dateTo: '',
  minPrice: '',
  maxPrice: '',
}

const FILTER_KEYS = Object.keys(EMPTY_FILTERS) as (keyof EventFilters)[]
const CENTS_PER_UNIT = 100

export function readFilters(params: URLSearchParams): EventFilters {
  const category = params.get('category') ?? ''
  const filters = { ...EMPTY_FILTERS }
  FILTER_KEYS.forEach((key) => {
    filters[key] = (params.get(key) ?? '') as never
  })
  return { ...filters, category: isCategory(category) ? category : '' }
}

export function writeFilters(filters: EventFilters): URLSearchParams {
  const params = new URLSearchParams()
  FILTER_KEYS.forEach((key) => {
    const value = filters[key].trim()
    if (value) {
      params.set(key, value)
    }
  })
  return params
}

export function hasFilters(filters: EventFilters): boolean {
  return FILTER_KEYS.some((key) => filters[key].trim() !== '')
}

function toCents(price: string): number | undefined {
  return price.trim() === '' ? undefined : Math.round(Number(price) * CENTS_PER_UNIT)
}

function textOrNothing(value: string): string | undefined {
  return value.trim() || undefined
}

export function toSearchParams(filters: EventFilters): QueryParams {
  const params: QueryParams = {
    name: textOrNothing(filters.name),
    venue: textOrNothing(filters.venue),
    category: textOrNothing(filters.category),
    date_from: textOrNothing(filters.dateFrom),
    date_to: textOrNothing(filters.dateTo),
    min_price: toCents(filters.minPrice),
    max_price: toCents(filters.maxPrice),
  }
  return Object.fromEntries(Object.entries(params).filter(([, value]) => value !== undefined))
}

function priceError(filters: EventFilters): string | undefined {
  const lowest = toCents(filters.minPrice)
  const highest = toCents(filters.maxPrice)
  if ((lowest ?? 0) < 0 || (highest ?? 0) < 0) {
    return 'Prices cannot be negative'
  }
  if (lowest !== undefined && highest !== undefined && lowest > highest) {
    return 'Max price must be at least the min price'
  }
  return undefined
}

function dateError(filters: EventFilters): string | undefined {
  if (filters.dateFrom && filters.dateTo && filters.dateFrom > filters.dateTo) {
    return 'To date must be on or after the from date'
  }
  return undefined
}

export function checkFilters(filters: EventFilters): FilterErrors {
  const errors: FilterErrors = {}
  const dateTo = dateError(filters)
  const maxPrice = priceError(filters)
  if (dateTo) {
    errors.dateTo = dateTo
  }
  if (maxPrice) {
    errors.maxPrice = maxPrice
  }
  return errors
}
