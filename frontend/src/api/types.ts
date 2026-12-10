import type { components } from './schema'

type Schemas = components['schemas']

export type Role = Schemas['Role']
export type UserRead = Schemas['UserRead']
export type RegisterRequest = Schemas['RegisterRequest']
export type ProjectPublic = Schemas['ProjectPublic']
export type ProjectDetail = Schemas['ProjectDetail']
export type ProjectCreate = Schemas['ProjectCreate']
export type QuoteRead = Schemas['QuoteRead']
export type QuoteCreate = Schemas['QuoteCreate']
export type QuoteUpdate = Schemas['QuoteUpdate']
export type QuoteWithProject = Schemas['QuoteWithProject']
