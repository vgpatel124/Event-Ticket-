import { describe, expect, it } from 'vitest'
import {
  EMPTY_FILTERS,
  checkFilters,
  hasFilters,
  readFilters,
  toSearchParams,
  writeFilters,
} from './filters'

describe('event filters', () => {
  it('reads filters from the URL and ignores an unknown category', () => {
    const filters = readFilters(new URLSearchParams('name=jazz&category=opera&minPrice=10'))

    expect(filters).toEqual({ ...EMPTY_FILTERS, name: 'jazz', minPrice: '10' })
  })

  it('writes only the filled filters to the URL', () => {
    const params = writeFilters({ ...EMPTY_FILTERS, name: ' jazz ', category: 'concert' })

    expect(params.toString()).toBe('name=jazz&category=concert')
  })

  it('knows when any filter is set', () => {
    expect(hasFilters(EMPTY_FILTERS)).toBe(false)
    expect(hasFilters({ ...EMPTY_FILTERS, venue: 'hall' })).toBe(true)
  })

  it('turns prices into cents and dates into API parameters', () => {
    const params = toSearchParams({
      ...EMPTY_FILTERS,
      name: 'jazz',
      dateFrom: '2027-03-01',
      dateTo: '2027-03-31',
      minPrice: '10',
      maxPrice: '25.50',
    })

    expect(params).toEqual({
      name: 'jazz',
      date_from: '2027-03-01',
      date_to: '2027-03-31',
      min_price: 1000,
      max_price: 2550,
    })
  })

  it('rejects a reversed price range and a reversed date range', () => {
    const errors = checkFilters({
      ...EMPTY_FILTERS,
      dateFrom: '2027-04-01',
      dateTo: '2027-03-01',
      minPrice: '50',
      maxPrice: '10',
    })

    expect(errors).toEqual({
      dateTo: 'To date must be on or after the from date',
      maxPrice: 'Max price must be at least the min price',
    })
  })

  it('rejects a negative price', () => {
    expect(checkFilters({ ...EMPTY_FILTERS, minPrice: '-5' })).toEqual({
      maxPrice: 'Prices cannot be negative',
    })
  })
})
