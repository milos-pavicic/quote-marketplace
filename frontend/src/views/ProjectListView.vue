<script setup lang="ts">
import Button from 'primevue/button'
import Column from 'primevue/column'
import DataTable from 'primevue/datatable'

import { useProjects } from '../api/queries'
import StatusTag from '../components/StatusTag.vue'
import { formatDate, formatMoney, formatRoofType } from '../format'

const projects = useProjects()
</script>

<template>
  <div class="page-header">
    <h1>My projects</h1>
    <Button
      as="router-link"
      to="/projects/new"
      label="New project"
    />
  </div>
  <DataTable
    :value="projects.data.value"
    :loading="projects.isPending.value"
  >
    <template #empty>
      No projects yet. Post one to start getting quotes.
    </template>
    <Column header="Address">
      <template #body="{ data }">
        <RouterLink :to="`/projects/${data.id}`">
          {{ data.streetAddress }}, {{ data.state }} {{ data.zipCode }}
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
    <Column header="Status">
      <template #body="{ data }">
        <StatusTag :status="data.status" />
      </template>
    </Column>
  </DataTable>
</template>
