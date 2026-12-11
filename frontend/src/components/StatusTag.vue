<script setup lang="ts">
import Tag from 'primevue/tag'

import type { ProjectStatus, QuoteStatus } from '../api/types'

defineProps<{ status: ProjectStatus | QuoteStatus }>()

const severities = {
  open: 'info',
  closed: 'secondary',
  pending: 'warn',
  accepted: 'success',
  declined: 'danger',
  withdrawn: 'secondary',
} as const
</script>

<template>
  <Tag
    :value="status"
    :severity="severities[status]"
    class="status-tag"
  />
</template>

<style scoped>
.status-tag {
  text-transform: capitalize;
}
</style>
