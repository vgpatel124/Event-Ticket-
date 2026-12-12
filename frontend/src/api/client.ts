import { ApiError, NETWORK_ERROR, UNAUTHORIZED_STATUS, UNKNOWN_ERROR, isErrorBody } from './errors'

export type QueryParams = Record<string, string | number | undefined>

export type ApiClientOptions = {
  baseUrl: string
  getToken: () => string | null
  onUnauthorized: () => void
}

export type ApiClient = {
  get: <T>(path: string, params?: QueryParams) => Promise<T>
  post: <T>(path: string, body?: unknown) => Promise<T>
  put: <T>(path: string, body: unknown) => Promise<T>
  remove: (path: string) => Promise<void>
}

const NO_CONTENT_STATUS = 204
const OFFLINE_MESSAGE = 'Could not reach the server. Check your connection and try again.'

export function buildUrl(baseUrl: string, path: string, params?: QueryParams): string {
  const url = new URL(path, baseUrl)
  Object.entries(params ?? {}).forEach(([key, value]) => {
    if (value !== undefined && value !== '') {
      url.searchParams.set(key, String(value))
    }
  })
  return url.toString()
}

async function readError(response: Response): Promise<ApiError> {
  const body: unknown = await response.json().catch(() => null)
  if (isErrorBody(body)) {
    return new ApiError(response.status, body.error, body.message)
  }
  return new ApiError(response.status, UNKNOWN_ERROR, response.statusText || 'Request failed')
}

export function createApiClient(options: ApiClientOptions): ApiClient {
  async function send<T>(method: string, url: string, body?: unknown): Promise<T> {
    const headers = new Headers({ Accept: 'application/json' })
    const token = options.getToken()
    if (token) {
      headers.set('Authorization', `Bearer ${token}`)
    }
    if (body !== undefined) {
      headers.set('Content-Type', 'application/json')
    }
    const response = await fetch(url, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    }).catch(() => {
      throw new ApiError(0, NETWORK_ERROR, OFFLINE_MESSAGE)
    })
    if (response.status === UNAUTHORIZED_STATUS) {
      options.onUnauthorized()
    }
    if (!response.ok) {
      throw await readError(response)
    }
    if (response.status === NO_CONTENT_STATUS) {
      return undefined as T
    }
    return (await response.json()) as T
  }

  return {
    get: (path, params) => send('GET', buildUrl(options.baseUrl, path, params)),
    post: (path, body) => send('POST', buildUrl(options.baseUrl, path), body),
    put: (path, body) => send('PUT', buildUrl(options.baseUrl, path), body),
    remove: (path) => send('DELETE', buildUrl(options.baseUrl, path)),
  }
}
