import createClient from 'openapi-fetch'

import type { paths } from './schema'

// credentials: send the session cookie with every request.
export const api = createClient<paths>({ baseUrl: '/', credentials: 'include' })
