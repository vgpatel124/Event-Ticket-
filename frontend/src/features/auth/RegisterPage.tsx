import { useState, type FormEvent } from 'react'
import { Link, useLocation } from 'react-router'
import { ApiError, errorMessage } from '../../api/errors'
import { Button } from '../../components/ui/Button'
import { FormAlert } from '../../components/ui/FormAlert'
import { TextField } from '../../components/ui/TextField'
import { useRegister } from './api/useRegister'
import { AuthLayout } from './AuthLayout'

const MINIMUM_PASSWORD_LENGTH = 8
const EMAIL_TAKEN = 'EMAIL_ALREADY_REGISTERED'
const PASSWORD_MISMATCH = 'Passwords do not match'

function isEmailTaken(error: unknown): boolean {
  return error instanceof ApiError && error.code === EMAIL_TAKEN
}

export function RegisterPage() {
  const location = useLocation()
  const registerMutation = useRegister()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [hasMismatch, setHasMismatch] = useState(false)
  const error = registerMutation.error
  const emailError = isEmailTaken(error) ? errorMessage(error) : undefined

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const isMismatch = password !== confirmPassword
    setHasMismatch(isMismatch)
    if (!isMismatch) {
      registerMutation.mutate({ name, email, password })
    }
  }

  return (
    <AuthLayout
      title="Create your account"
      subtitle="It takes less than a minute."
      footer={
        <>
          Already have an account?{' '}
          <Link to="/login" state={location.state} className="font-semibold text-brand-700 hover:underline dark:text-brand-300">
            Log in
          </Link>
        </>
      }
    >
      <form onSubmit={submit} className="flex flex-col gap-5">
        <TextField label="Name" autoComplete="name" required value={name} onChange={(event) => setName(event.target.value)} />
        <TextField label="Email" type="email" autoComplete="email" required error={emailError} value={email} onChange={(event) => setEmail(event.target.value)} />
        <TextField label="Password" type="password" autoComplete="new-password" required minLength={MINIMUM_PASSWORD_LENGTH} hint="At least 8 characters." value={password} onChange={(event) => setPassword(event.target.value)} />
        <TextField label="Confirm password" type="password" autoComplete="new-password" required error={hasMismatch ? PASSWORD_MISMATCH : undefined} value={confirmPassword} onChange={(event) => setConfirmPassword(event.target.value)} />
        {error && !emailError && <FormAlert message={errorMessage(error)} />}
        <Button type="submit" isLoading={registerMutation.isPending}>
          Sign up
        </Button>
      </form>
    </AuthLayout>
  )
}
