import type { Location } from 'react-router'

const HOME_PATH = '/'

export function returnPath(state: unknown): string {
  const from = (state as { from?: Location } | null)?.from
  if (!from) {
    return HOME_PATH
  }
  return `${from.pathname}${from.search}`
}
