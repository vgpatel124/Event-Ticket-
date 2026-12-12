import { Navigate, Outlet, useLocation } from 'react-router'
import { ForbiddenPage } from '../../app/pages/ForbiddenPage'
import { useAuth } from './authContext'
import { returnPath } from './returnPath'

export function RequireAuth() {
  const { user } = useAuth()
  const location = useLocation()
  if (!user) {
    return <Navigate to="/login" replace state={{ from: location }} />
  }
  return <Outlet />
}

export function RequireAdmin() {
  const { isAdmin } = useAuth()
  if (!isAdmin) {
    return <ForbiddenPage />
  }
  return <Outlet />
}

export function GuestOnly() {
  const { user } = useAuth()
  const location = useLocation()
  if (user) {
    return <Navigate to={returnPath(location.state)} replace />
  }
  return <Outlet />
}
