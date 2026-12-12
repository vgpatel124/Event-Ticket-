import { describe, expect, it } from 'vitest'
import { JAZZ } from '../../test/events'
import { EMPTY_EVENT_FORM, checkEventForm, toFormValues } from './eventFormRules'

describe('event form rules', () => {
  it('requires every field', () => {
    expect(Object.keys(checkEventForm(EMPTY_EVENT_FORM))).toHaveLength(7)
  })

  it('rejects fractional seats', () => {
    const values = { ...toFormValues(JAZZ), seats: '2.5' }

    expect(checkEventForm(values)).toEqual({ seats: 'Seats must be a whole number, 0 or more' })
  })

  it('accepts a complete event', () => {
    expect(checkEventForm(toFormValues(JAZZ))).toEqual({})
  })
})
