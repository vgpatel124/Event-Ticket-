import { useState, type FormEvent } from 'react'
import { Link, useLocation } from 'react-router'
import { errorMessage } from '../../api/errors'
import { Button } from '../../components/ui/Button'
import { FormAlert } from '../../components/ui/FormAlert'
import { TextField } from '../../components/ui/TextField'
import { useLogin } from './api/useLogin'
import { AuthLayout } from './AuthLayout'

export function LoginPage() {
  const location = useLocation()
  const loginMutation = useLogin()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    loginMutation.mutate({ email, password })
  }

  return (
    <AuthLayout
      title="Welcome back"
      subtitle="Log in to book your next event."
      footer={
        <>
          New here?{' '}
          <Link to="/register" state={location.state} className="font-semibold text-brand-700 hover:underline dark:text-brand-300">
            Create an account
          </Link>
        </>
      }
    >
      <form onSubmit={submit} className="flex flex-col gap-5">
        <TextField label="Email" type="email" autoComplete="email" required value={email} onChange={(event) => setEmail(event.target.value)} />
        <TextField label="Password" type="password" autoComplete="current-password" required value={password} onChange={(event) => setPassword(event.target.value)} />
        {loginMutation.isError && <FormAlert message={errorMessage(loginMutation.error)} />}
        <Button type="submit" isLoading={loginMutation.isPending}>
          Log in
        </Button>
      </form>
    </AuthLayout>
  )
}
