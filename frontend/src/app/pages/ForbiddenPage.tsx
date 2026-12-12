import { StatusPage } from './StatusPage'

export function ForbiddenPage() {
  return (
    <StatusPage
      code="403"
      title="You don't have access to this page"
      description="This area is for event organisers only."
    />
  )
}
