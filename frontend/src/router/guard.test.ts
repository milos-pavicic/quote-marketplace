import { describe, expect, it } from 'vitest'

import type { UserRead } from '../api/types'
import { resolveRoute } from './guard'

const homeowner: UserRead = { id: 1, email: 'owner@x.com', name: 'Owner', role: 'homeowner' }
const installer: UserRead = { id: 2, email: 'installer@x.com', name: 'Installer', role: 'installer' }

describe('resolveRoute', () => {
  it.each([
    ['guest on a homeowner route goes to login', { role: 'homeowner' as const }, null, '/login'],
    ['homeowner on an installer route goes home', { role: 'installer' as const }, homeowner, '/projects'],
    ['installer on a homeowner route goes home', { role: 'homeowner' as const }, installer, '/marketplace'],
    ['homeowner on a homeowner route stays', { role: 'homeowner' as const }, homeowner, true],
    ['logged-in user on the login page goes home', { role: 'guest' as const }, homeowner, '/projects'],
    ['guest on the login page stays', { role: 'guest' as const }, null, true],
  ])('%s', (_name, meta, user, expected) => {
    expect(resolveRoute(meta, user)).toBe(expected)
  })
})
