import { useId, useState, type KeyboardEvent } from 'react'
import { NavLink, useLocation } from 'react-router'
import { useAuth } from '../../features/auth/authContext'
import { ThemeToggle } from '../theme/ThemeToggle'
import { Button } from '../ui/Button'

function linkClasses({ isActive }: { isActive: boolean }): string {
  const base = 'rounded-full px-3.5 py-2 text-sm font-medium transition'
  if (isActive) {
    return `${base} bg-brand-100 text-brand-800 dark:bg-brand-900 dark:text-brand-100`
  }
  return `${base} text-ink-600 hover:bg-ink-100 hover:text-ink-900 dark:text-ink-300 dark:hover:bg-ink-800 dark:hover:text-white`
}

function GuestLinks() {
  return (
    <>
      <NavLink to="/login" className={linkClasses}>
        Log in
      </NavLink>
      <NavLink to="/register" className={linkClasses}>
        Sign up
      </NavLink>
    </>
  )
}

function MemberLinks({ isAdmin }: { isAdmin: boolean }) {
  return (
    <>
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
    </>
  )
}

export function NavBar() {
  const { user, isAdmin, logout } = useAuth()
  const location = useLocation()
  const menuId = useId()
  const [openOnPath, setOpenOnPath] = useState<string | null>(null)
  const isOpen = openOnPath === location.pathname

  function closeOnEscape(event: KeyboardEvent<HTMLDivElement>) {
    if (event.key === 'Escape') {
      setOpenOnPath(null)
    }
  }

  return (
    <div className="flex items-center gap-1" onKeyDown={closeOnEscape}>
      <ThemeToggle />
      <button
        type="button"
        aria-expanded={isOpen}
        aria-controls={menuId}
        aria-label={isOpen ? 'Close menu' : 'Open menu'}
        onClick={() => setOpenOnPath(isOpen ? null : location.pathname)}
        className="flex size-10 items-center justify-center rounded-full text-xl text-ink-700 hover:bg-ink-100 md:hidden dark:text-ink-200 dark:hover:bg-ink-800"
      >
        <span aria-hidden="true">{isOpen ? '✕' : '☰'}</span>
      </button>
      <div
        id={menuId}
        className={`${isOpen ? 'flex' : 'hidden'} absolute inset-x-0 top-16 flex-col gap-2 border-b border-ink-200 bg-white p-4 shadow-lift md:static md:flex md:flex-row md:items-center md:gap-3 md:border-0 md:bg-transparent md:p-0 md:shadow-none dark:border-ink-800 dark:bg-ink-950 md:dark:bg-transparent`}
      >
        <nav aria-label="Main" className="flex flex-col gap-1 md:flex-row md:items-center">
          {user ? <MemberLinks isAdmin={isAdmin} /> : <GuestLinks />}
        </nav>
        {user && (
          <div className="flex items-center justify-between gap-3 border-t border-ink-100 pt-3 md:border-0 md:pt-0 dark:border-ink-800">
            <span className="text-sm font-medium text-ink-700 dark:text-ink-200">{user.name}</span>
            <Button variant="secondary" className="px-4 py-2" onClick={() => logout()}>
              Log out
            </Button>
          </div>
        )}
      </div>
    </div>
  )
}
