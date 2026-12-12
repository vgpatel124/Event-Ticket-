export function FormAlert({ message }: { message: string }) {
  return (
    <p role="alert" className="rounded-xl bg-danger-100 px-4 py-3 text-sm text-danger-700">
      {message}
    </p>
  )
}
