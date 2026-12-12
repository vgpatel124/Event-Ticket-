import { Link, useNavigate, useParams } from 'react-router'
import { errorMessage } from '../../api/errors'
import { FormAlert } from '../../components/ui/FormAlert'
import { useToast } from '../../components/ui/toastContext'
import { RouteLoading } from '../../app/pages/RouteLoading'
import { useEventDetails, useSaveEvent } from './api/useAdminEvents'
import { EventForm } from './EventForm'
import { EMPTY_EVENT_FORM, toFormValues, type EventRequest } from './eventFormRules'

const MANAGE_PATH = '/admin/events'

function useSaveAndReturn(eventId: number | undefined, verb: string) {
  const save = useSaveEvent(eventId)
  const navigate = useNavigate()
  const { notify } = useToast()
  function saveEvent(request: EventRequest) {
    save.mutate(request, {
      onSuccess: () => {
        notify(`${request.name} ${verb}`, 'success')
        navigate(MANAGE_PATH)
      },
    })
  }
  return { save, saveEvent }
}

function PageHeader({ title }: { title: string }) {
  return (
    <div className="flex flex-col gap-1">
      <Link to={MANAGE_PATH} className="text-sm font-semibold text-brand-700 hover:underline dark:text-brand-300">
        ← All events
      </Link>
      <h1 className="text-3xl font-bold">{title}</h1>
    </div>
  )
}

function NewEventPage() {
  const { save, saveEvent } = useSaveAndReturn(undefined, 'created')
  return (
    <section className="mx-auto flex max-w-3xl flex-col gap-6">
      <PageHeader title="New event" />
      <EventForm initial={EMPTY_EVENT_FORM} submitLabel="Create event" isSaving={save.isPending} saveError={save.error} onSave={saveEvent} />
    </section>
  )
}

function EditEventPage({ eventId }: { eventId: number }) {
  const details = useEventDetails(eventId)
  const { save, saveEvent } = useSaveAndReturn(eventId, 'updated')
  return (
    <section className="mx-auto flex max-w-3xl flex-col gap-6">
      <PageHeader title={details.data ? `Edit ${details.data.name}` : 'Edit event'} />
      {details.isPending && <RouteLoading />}
      {details.isError && <FormAlert message={errorMessage(details.error)} />}
      {details.isSuccess && (
        <EventForm key={details.dataUpdatedAt} initial={toFormValues(details.data)} submitLabel="Save changes" isSaving={save.isPending} saveError={save.error} onSave={saveEvent} />
      )}
    </section>
  )
}

export function EventFormPage() {
  const { id } = useParams()
  if (id === undefined) {
    return <NewEventPage />
  }
  return <EditEventPage eventId={Number(id)} />
}
