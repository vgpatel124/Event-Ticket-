const SECONDS = 1000

function encode(value: object): string {
  return btoa(JSON.stringify(value)).replaceAll('=', '').replaceAll('+', '-').replaceAll('/', '_')
}

export function makeToken(secondsFromNow: number, userId = 1): string {
  const expiresAt = Math.floor(Date.now() / SECONDS) + secondsFromNow
  const header = encode({ alg: 'HS256', typ: 'JWT' })
  const payload = encode({ sub: String(userId), role: 'user', exp: expiresAt })
  return `${header}.${payload}.signature`
}
