import { Button } from '../../components/ui/Button'
import { StatusPage } from './StatusPage'

export function RouteError() {
  return (
    <StatusPage
      code="Oops"
      title="Something went wrong"
      description="This page could not be shown. Reloading usually fixes it."
      action={<Button onClick={() => window.location.reload()}>Reload page</Button>}
    />
  )
}
