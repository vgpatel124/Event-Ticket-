import { Spinner } from '../../components/ui/Spinner'

export function RouteLoading() {
  return (
    <div role="status" aria-label="Loading page" className="flex justify-center py-24 text-brand-700">
      <Spinner />
    </div>
  )
}
