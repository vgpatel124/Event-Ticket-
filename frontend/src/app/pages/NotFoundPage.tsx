import { StatusPage } from './StatusPage'

export function NotFoundPage() {
  return (
    <StatusPage
      code="404"
      title="Page not found"
      description="This page took an early exit. Let's get you back to the show."
    />
  )
}
