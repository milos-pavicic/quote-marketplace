import type { components, operations } from './schema'

type Schemas = components['schemas']

export type Role = Schemas['Role']
export type UserRead = Schemas['UserRead']
export type RegisterRequest = Schemas['RegisterRequest']
export type RoofType = Schemas['RoofType']
export type ProjectStatus = Schemas['ProjectStatus']
export type QuoteStatus = Schemas['QuoteStatus']
export type ProjectPublic = Schemas['ProjectPublic']
export type ProjectDetail = Schemas['ProjectDetail']
export type ProjectCreate = Schemas['ProjectCreate']
export type UsState = ProjectCreate['state']
export type QuoteRead = Schemas['QuoteRead']
export type QuoteCreate = Schemas['QuoteCreate']
export type QuoteUpdate = Schemas['QuoteUpdate']
export type QuoteWithProject = Schemas['QuoteWithProject']

type QuoteListQuery = operations['list_project_quotes_api_projects__project_id__quotes_get']['parameters']['query']
export type QuoteSort = QuoteListQuery['sort']
export type SortOrder = NonNullable<QuoteListQuery['order']>
