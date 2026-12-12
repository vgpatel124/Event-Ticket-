import { setupServer } from 'msw/node'

export const TEST_API_URL = 'http://api.test'

export const server = setupServer()
