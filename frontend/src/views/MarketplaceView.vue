<script setup lang="ts">
import Column from 'primevue/column'
import DataTable from 'primevue/datatable'
import Select from 'primevue/select'
import { ref } from 'vue'

import { useMarketplace } from '../api/queries'
import type { UsState } from '../api/types'
import { formatDate, formatMoney, formatRoofType } from '../format'
import { usStates } from '../states'

const state = ref<UsState | null>(null)
const projects = useMarketplace(state)
</script>

<template>
  <div class="page-header">
    <h1>Marketplace</h1>
    <Select
      v-model="state"
      :options="usStates"
      placeholder="All states"
      aria-label="Filter by state"
      show-clear
      filter
    />
  </div>
  <DataTable
    :value="projects.data.value"
    :loading="projects.isPending.value"
  >
    <template #empty>
      No open projects{{ state ? ` in ${state}` : '' }}.
    </template>
    <Column header="Location">
      <template #body="{ data }">
        <RouterLink :to="`/marketplace/${data.id}`">
          {{ data.state }} {{ data.zipCode }}
        </RouterLink>
      </template>
    </Column>
    <Column header="Monthly bill">
      <template #body="{ data }">
        {{ formatMoney(data.monthlyBill) }}
      </template>
    </Column>
    <Column header="Roof">
      <template #body="{ data }">
        {{ formatRoofType(data.roofType) }}
      </template>
    </Column>
    <Column header="Posted">
      <template #body="{ data }">
        {{ formatDate(data.createdAt) }}
      </template>
    </Column>
  </DataTable>
</template>
