import { QueryClient } from '@tanstack/vue-query'

// One shared client, so logout can clear every cached response.
export const queryClient = new QueryClient()
