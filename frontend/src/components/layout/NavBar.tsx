import { NavLink } from 'react-router'
import { useAuth } from '../../features/auth/authContext'
import { Button } from '../ui/Button'

function linkClasses({ isActive }: { isActive: boolean }): string {
  const base = 'rounded-full px-3.5 py-2 text-sm font-medium transition'
  if (isActive) {
    return `${base} bg-brand-100 text-brand-800 dark:bg-brand-900 dark:text-brand-100`
  }
  return `${base} text-ink-600 hover:bg-ink-100 hover:text-ink-900 dark:text-ink-300 dark:hover:bg-ink-800`
}

export function NavBar() {
  const { user, isAdmin, logout } = useAuth()
  if (!user) {
    return (
      <nav aria-label="Main" className="flex items-center gap-1">
        <NavLink to="/login" className={linkClasses}>
          Log in
        </NavLink>
        <NavLink to="/register" className={linkClasses}>
          Sign up
        </NavLink>
      </nav>
    )
  }
  return (
    <div className="flex items-center gap-3">
      <nav aria-label="Main" className="flex items-center gap-1">
        <NavLink to="/" end className={linkClasses}>
          Events
        </NavLink>
        <NavLink to="/bookings" className={linkClasses}>
          My bookings
        </NavLink>
        {isAdmin && (
          <NavLink to="/admin/events" className={linkClasses}>
            Admin
          </NavLink>
        )}
      </nav>
      <span className="hidden text-sm font-medium text-ink-700 md:inline dark:text-ink-200">
        {user.name}
      </span>
      <Button variant="secondary" className="px-4 py-2" onClick={() => logout()}>
        Log out
      </Button>
    </div>
  )
}
