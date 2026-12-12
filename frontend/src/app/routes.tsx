import type { RouteObject } from 'react-router'
import { MyBookingsPage } from '../features/bookings/MyBookingsPage'
import { EventsPage } from '../features/events/EventsPage'
import { GuestOnly, RequireAdmin, RequireAuth } from '../features/auth/guards'
import { LoginPage } from '../features/auth/LoginPage'
import { RegisterPage } from '../features/auth/RegisterPage'
import { NotFoundPage } from './pages/NotFoundPage'
import { RouteError } from './pages/RouteError'
import { RouteLoading } from './pages/RouteLoading'
import { RootLayout } from './RootLayout'

const routeError = <RouteError />

async function loadManageEventsPage() {
  const { ManageEventsPage } = await import('../features/admin/ManageEventsPage')
  return { Component: ManageEventsPage }
}

async function loadEventFormPage() {
  const { EventFormPage } = await import('../features/admin/EventFormPage')
  return { Component: EventFormPage }
}

export const routes: RouteObject[] = [
  {
    path: '/',
    element: <RootLayout />,
    errorElement: routeError,
    HydrateFallback: RouteLoading,
    children: [
      {
        element: <GuestOnly />,
        children: [
          { path: 'login', element: <LoginPage />, errorElement: routeError },
          { path: 'register', element: <RegisterPage />, errorElement: routeError },
        ],
      },
      {
        element: <RequireAuth />,
        children: [
          { index: true, element: <EventsPage />, errorElement: routeError },
          { path: 'bookings', element: <MyBookingsPage />, errorElement: routeError },
          {
            path: 'admin',
            element: <RequireAdmin />,
            children: [
              { path: 'events', lazy: loadManageEventsPage, errorElement: routeError },
              { path: 'events/new', lazy: loadEventFormPage, errorElement: routeError },
              { path: 'events/:id/edit', lazy: loadEventFormPage, errorElement: routeError },
            ],
          },
        ],
      },
      { path: '*', element: <NotFoundPage /> },
    ],
  },
]
