import createClient from 'openapi-fetch'

import type { paths } from './schema'

// credentials: send the session cookie with every request.
export const api = createClient<paths>({ baseUrl: '/', credentials: 'include' })

// The session ended (expired, or the database was reset) while the page was open. A full reload
// to /login clears the stale user and cached data. /api/auth/* is skipped: a wrong password and
// a guest's /me are expected 401s that their callers handle.
api.use({
  onResponse({ request, response }) {
    if (response.status === 401 && !new URL(request.url).pathname.startsWith('/api/auth/')) {
      window.location.assign('/login')
    }
  },
})
