import { QueryClient, useMutation, useQuery } from '@tanstack/vue-query'
import { toValue, type MaybeRefOrGetter } from 'vue'

import { api } from './client'
import type { ProjectCreate, QuoteSort, SortOrder } from './types'

// One shared client, so logout can clear every cached response.
export const queryClient = new QueryClient()

type Id = MaybeRefOrGetter<number>

// Everything about projects starts with 'projects', so invalidating ['projects'] refreshes it all.
export const queryKeys = {
  projects: () => ['projects'] as const,
  project: (id: Id) => ['projects', id] as const,
  projectQuotes: (id: Id, sort: MaybeRefOrGetter<QuoteSort>, order: MaybeRefOrGetter<SortOrder>) =>
    ['projects', id, 'quotes', sort, order] as const,
}

/** openapi-fetch returns { data, error }; vue-query wants a value or a thrown error. */
async function unwrap<T>(request: Promise<{ data?: T; error?: unknown }>): Promise<T> {
  const { data, error } = await request
  if (error) throw error
  return data as T
}

export function useProjects() {
  return useQuery({
    queryKey: queryKeys.projects(),
    queryFn: () => unwrap(api.GET('/api/projects')),
  })
}

export function useProject(id: Id) {
  return useQuery({
    queryKey: queryKeys.project(id),
    queryFn: () =>
      unwrap(api.GET('/api/projects/{project_id}', { params: { path: { project_id: toValue(id) } } })),
  })
}

export function useCreateProject() {
  return useMutation({
    mutationFn: (body: ProjectCreate) => unwrap(api.POST('/api/projects', { body })),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: queryKeys.projects() }),
  })
}

export function useProjectQuotes(
  id: Id,
  sort: MaybeRefOrGetter<QuoteSort>,
  order: MaybeRefOrGetter<SortOrder>,
) {
  return useQuery({
    queryKey: queryKeys.projectQuotes(id, sort, order),
    queryFn: () =>
      unwrap(
        api.GET('/api/projects/{project_id}/quotes', {
          params: {
            path: { project_id: toValue(id) },
            query: { sort: toValue(sort), order: toValue(order) },
          },
        }),
      ),
  })
}

export function useAcceptQuote(projectId: Id) {
  return useMutation({
    mutationFn: (quoteId: number) =>
      unwrap(
        api.POST('/api/projects/{project_id}/quotes/{quote_id}/accept', {
          params: { path: { project_id: toValue(projectId), quote_id: quoteId } },
        }),
      ),
    // All of 'projects': the project, its quotes and the list's status column all change.
    onSuccess: () => queryClient.invalidateQueries({ queryKey: queryKeys.projects() }),
  })
}
