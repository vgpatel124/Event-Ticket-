import { Outlet } from 'react-router'
import { AppShell } from '../components/layout/AppShell'
import { NavBar } from '../components/layout/NavBar'

export function RootLayout() {
  return (
    <AppShell navigation={<NavBar />}>
      <Outlet />
    </AppShell>
  )
}
