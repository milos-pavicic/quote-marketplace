import type { Role, UserRead } from '../api/types'

export type RouteRole = Role | 'guest'

export function getHomePath(user: UserRead): string {
  return user.role === 'homeowner' ? '/projects' : '/marketplace'
}

/** Where a user may go: true to continue, or the path to send them to instead. */
export function resolveRoute(meta: { role?: RouteRole }, user: UserRead | null): true | string {
  if (!meta.role) return true
  if (meta.role === 'guest') return user ? getHomePath(user) : true
  if (!user) return '/login'
  return user.role === meta.role ? true : getHomePath(user)
}
