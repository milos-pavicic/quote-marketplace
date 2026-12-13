import { QueryClient, useMutation, useQuery } from '@tanstack/vue-query'
import { toValue, type MaybeRefOrGetter } from 'vue'

import { api } from './client'
import type { ProjectCreate, QuoteCreate, QuoteSort, QuoteUpdate, SortOrder, UsState } from './types'

// One shared client, so logout can clear every cached response.
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      // Retry only network failures (fetch throws TypeError). A 404 won't change, so show it at once.
      retry: (failureCount, error) => error instanceof TypeError && failureCount < 3,
    },
  },
})

type Id = MaybeRefOrGetter<number>

// Everything about projects starts with 'projects', so invalidating ['projects'] refreshes it all.
export const queryKeys = {
  projects: () => ['projects'] as const,
  project: (id: Id) => ['projects', id] as const,
  projectQuotes: (id: Id, sort: MaybeRefOrGetter<QuoteSort>, order: MaybeRefOrGetter<SortOrder>) =>
    ['projects', id, 'quotes', sort, order] as const,
  marketplace: (state: MaybeRefOrGetter<UsState | null>) => ['marketplace', state] as const,
  marketplaceProject: (id: Id) => ['marketplace', id] as const,
  myQuotes: () => ['quotes'] as const,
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
    onSettled: () => queryClient.invalidateQueries({ queryKey: queryKeys.projects() }),
  })
}

export function useMarketplace(state: MaybeRefOrGetter<UsState | null>) {
  return useQuery({
    queryKey: queryKeys.marketplace(state),
    queryFn: () =>
      unwrap(api.GET('/api/marketplace/projects', { params: { query: { state: toValue(state) ?? undefined } } })),
  })
}

export function useMarketplaceProject(id: Id) {
  return useQuery({
    queryKey: queryKeys.marketplaceProject(id),
    queryFn: () =>
      unwrap(api.GET('/api/marketplace/projects/{project_id}', { params: { path: { project_id: toValue(id) } } })),
  })
}

export function useMyQuotes() {
  return useQuery({
    queryKey: queryKeys.myQuotes(),
    queryFn: () => unwrap(api.GET('/api/quotes')),
  })
}

// A quote change shows up in My quotes and on the marketplace project page.
// onSettled, not onSuccess: a 409 means the screen is out of date (e.g. the project closed
// meanwhile), so refetch after failures too.
function invalidateQuotes() {
  return Promise.all([
    queryClient.invalidateQueries({ queryKey: queryKeys.myQuotes() }),
    queryClient.invalidateQueries({ queryKey: ['marketplace'] }),
  ])
}

export function useCreateQuote(projectId: Id) {
  return useMutation({
    mutationFn: (body: QuoteCreate) =>
      unwrap(
        api.POST('/api/marketplace/projects/{project_id}/quotes', {
          params: { path: { project_id: toValue(projectId) } },
          body,
        }),
      ),
    onSettled: invalidateQuotes,
  })
}

export function useUpdateQuote() {
  return useMutation({
    mutationFn: ({ quoteId, body }: { quoteId: number; body: QuoteUpdate }) =>
      unwrap(api.PATCH('/api/quotes/{quote_id}', { params: { path: { quote_id: quoteId } }, body })),
    onSettled: invalidateQuotes,
  })
}

export function useWithdrawQuote() {
  return useMutation({
    mutationFn: (quoteId: number) =>
      unwrap(api.POST('/api/quotes/{quote_id}/withdraw', { params: { path: { quote_id: quoteId } } })),
    onSettled: invalidateQuotes,
  })
}
