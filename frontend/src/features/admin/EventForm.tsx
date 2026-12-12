import { useState, type FormEvent } from 'react'
import { Link } from 'react-router'
import { ApiError, errorMessage } from '../../api/errors'
import { Button } from '../../components/ui/Button'
import { FormAlert } from '../../components/ui/FormAlert'
import { SelectField } from '../../components/ui/SelectField'
import { TextField } from '../../components/ui/TextField'
import { CATEGORIES } from '../events/categories'
import {
  FIELD_ORDER,
  checkEventForm,
  toEventRequest,
  type EventFormErrors,
  type EventFormValues,
  type EventRequest,
} from './eventFormRules'

const DUPLICATE_CODE = 'DUPLICATE_EVENT_CODE'
const CATEGORY_OPTIONS = CATEGORIES.map((category) => ({ value: category.value, label: category.label }))

type EventFormProps = {
  initial: EventFormValues
  submitLabel: string
  isSaving: boolean
  saveError: unknown
  onSave: (request: EventRequest) => void
}

function focusFirstError(form: HTMLFormElement, errors: EventFormErrors) {
  const first = FIELD_ORDER.find((key) => errors[key])
  const field = first ? form.elements.namedItem(first) : null
  if (field instanceof HTMLElement) {
    field.focus()
  }
}

export function EventForm({ initial, submitLabel, isSaving, saveError, onSave }: EventFormProps) {
  const [values, setValues] = useState(initial)
  const [errors, setErrors] = useState<EventFormErrors>({})
  const isDuplicate = saveError instanceof ApiError && saveError.code === DUPLICATE_CODE
  const codeError = errors.code ?? (isDuplicate ? errorMessage(saveError) : undefined)

  function update(key: keyof EventFormValues, value: string) {
    setValues((current) => ({ ...current, [key]: value }))
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const found = checkEventForm(values)
    setErrors(found)
    if (Object.keys(found).length > 0) {
      focusFirstError(event.currentTarget, found)
      return
    }
    onSave(toEventRequest(values))
  }

  return (
    <form noValidate onSubmit={submit} className="grid gap-5 rounded-ticket bg-white p-6 shadow-ticket sm:grid-cols-2 sm:p-8 dark:bg-ink-900">
      <TextField name="code" label="Code" hint="Unique, for example JAZZ-2027." error={codeError} value={values.code} onChange={(event) => update('code', event.target.value)} />
      <SelectField name="category" label="Category" placeholder="Choose a category" options={CATEGORY_OPTIONS} error={errors.category} value={values.category} onChange={(event) => update('category', event.target.value)} />
      <TextField name="name" label="Name" className="sm:col-span-2" error={errors.name} value={values.name} onChange={(event) => update('name', event.target.value)} />
      <TextField name="venue" label="Venue" className="sm:col-span-2" error={errors.venue} value={values.venue} onChange={(event) => update('venue', event.target.value)} />
      <TextField name="startsAt" label="Starts at" type="datetime-local" hint="Your local time." error={errors.startsAt} value={values.startsAt} onChange={(event) => update('startsAt', event.target.value)} />
      <div className="grid grid-cols-2 gap-4">
        <TextField name="price" label="Ticket price" type="number" min={0} step="0.01" inputMode="decimal" error={errors.price} value={values.price} onChange={(event) => update('price', event.target.value)} />
        <TextField name="seats" label="Seats" type="number" min={0} step={1} inputMode="numeric" error={errors.seats} value={values.seats} onChange={(event) => update('seats', event.target.value)} />
      </div>
      {Boolean(saveError) && !isDuplicate && (
        <div className="sm:col-span-2">
          <FormAlert message={errorMessage(saveError)} />
        </div>
      )}
      <div className="flex flex-col-reverse gap-2 sm:col-span-2 sm:flex-row sm:justify-end">
        <Link to="/admin/events" className="rounded-full px-5 py-2.5 text-center text-sm font-semibold text-ink-600 hover:bg-ink-100 dark:text-ink-300 dark:hover:bg-ink-800">
          Cancel
        </Link>
        <Button type="submit" isLoading={isSaving}>
          {submitLabel}
        </Button>
      </div>
    </form>
  )
}
