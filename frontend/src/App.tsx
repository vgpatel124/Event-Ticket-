import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { useState } from 'react'
import { AppShell } from './components/layout/AppShell'

export default function App() {
  const [queryClient] = useState(() => new QueryClient())
  return (
    <QueryClientProvider client={queryClient}>
      <AppShell>
        <section className="rounded-ticket bg-brand-800 px-6 py-12 text-white shadow-ticket">
          <h1 className="text-4xl font-bold">Your next night out starts here</h1>
          <p className="mt-3 max-w-xl text-brand-100">
            Concerts, conferences, sports and theatre, booked in a few taps.
          </p>
        </section>
      </AppShell>
    </QueryClientProvider>
  )
}
