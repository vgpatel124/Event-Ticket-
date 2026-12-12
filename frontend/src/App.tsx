import { RouterProvider, createBrowserRouter } from 'react-router'
import { API_URL } from './api/config'
import { AppProviders } from './app/AppProviders'
import { routes } from './app/routes'

const router = createBrowserRouter(routes)

export default function App() {
  return (
    <AppProviders baseUrl={API_URL}>
      <RouterProvider router={router} />
    </AppProviders>
  )
}
