<script setup lang="ts">
import Button from 'primevue/button'
import Column from 'primevue/column'
import ConfirmDialog from 'primevue/confirmdialog'
import DataTable, { type DataTableSortEvent } from 'primevue/datatable'
import Message from 'primevue/message'
import { useConfirm } from 'primevue/useconfirm'
import { ref } from 'vue'

import { errorMessage } from '../api/errors'
import { useAcceptQuote, useProject, useProjectQuotes } from '../api/queries'
import type { QuoteRead, QuoteSort, SortOrder } from '../api/types'
import StatusTag from '../components/StatusTag.vue'
import { formatDate, formatMoney, formatPricePerWatt, formatRoofType } from '../format'

const props = defineProps<{ id: number }>()

const sort = ref<QuoteSort>('pricePerWatt')
const order = ref<SortOrder>('asc')
const project = useProject(() => props.id)
const quotes = useProjectQuotes(() => props.id, sort, order)
const acceptQuote = useAcceptQuote(() => props.id)
const confirm = useConfirm()

// lazy sort: the table only reports the clicked column; the API does the sorting.
function changeSort(event: DataTableSortEvent) {
  sort.value = event.sortField as QuoteSort
  order.value = event.sortOrder === -1 ? 'desc' : 'asc'
}

function confirmAccept(quote: QuoteRead) {
  confirm.require({
    header: 'Accept this quote?',
    message: `Accept ${quote.installerName}'s quote for ${formatMoney(quote.totalPrice)}? All other quotes will be declined and the project closes.`,
    acceptProps: { label: 'Accept' },
    rejectProps: { label: 'Cancel', severity: 'secondary' },
    accept: () => acceptQuote.mutate(quote.id),
  })
}
</script>

<template>
  <ConfirmDialog />
  <RouterLink
    to="/projects"
    class="back-link"
  >
    ← My projects
  </RouterLink>
  <Message
    v-if="project.isError.value"
    severity="error"
  >
    {{ errorMessage(project.error.value) }}
  </Message>
  <template v-if="project.data.value">
    <div class="page-header">
      <h1>{{ project.data.value.streetAddress }}</h1>
      <StatusTag :status="project.data.value.status" />
    </div>
    <dl class="facts">
      <dt>Location</dt>
      <dd>{{ project.data.value.state }} {{ project.data.value.zipCode }}</dd>
      <dt>Monthly bill</dt>
      <dd>{{ formatMoney(project.data.value.monthlyBill) }}</dd>
      <dt>Roof</dt>
      <dd>{{ formatRoofType(project.data.value.roofType) }}</dd>
      <dt>Posted</dt>
      <dd>{{ formatDate(project.data.value.createdAt) }}</dd>
      <template v-if="project.data.value.note">
        <dt>Note</dt>
        <dd>{{ project.data.value.note }}</dd>
      </template>
    </dl>

    <h2>Quotes</h2>
    <Message
      v-if="acceptQuote.isError.value"
      severity="error"
    >
      {{ errorMessage(acceptQuote.error.value) }}
    </Message>
    <DataTable
      :value="quotes.data.value"
      :loading="quotes.isPending.value"
      lazy
      :sort-field="sort"
      :sort-order="order === 'asc' ? 1 : -1"
      @sort="changeSort"
    >
      <template #empty>
        No quotes yet.
      </template>
      <Column
        header="Installer"
        sort-field="installer"
        sortable
      >
        <template #body="{ data }">
          <strong>{{ data.installerName }}</strong>
          <div
            v-if="data.message"
            class="quote-detail"
          >
            {{ data.message }}
          </div>
        </template>
      </Column>
      <Column
        header="System size (kW)"
        sort-field="systemSize"
        sortable
      >
        <template #body="{ data }">
          {{ data.systemSizeKw }} kW · {{ data.panelCount }} × {{ data.panelManufacturer }}
          <div class="quote-detail">
            {{ data.annualProductionKwh.toLocaleString('en-US') }} kWh/year
          </div>
        </template>
      </Column>
      <Column
        header="Total price"
        sort-field="totalPrice"
        sortable
      >
        <template #body="{ data }">
          {{ formatMoney(data.totalPrice) }}
        </template>
      </Column>
      <Column
        header="Price per watt"
        sort-field="pricePerWatt"
        sortable
      >
        <template #body="{ data }">
          {{ formatPricePerWatt(data.pricePerWatt) }}
        </template>
      </Column>
      <Column
        header="Warranty"
        sort-field="warranty"
        sortable
      >
        <template #body="{ data }">
          {{ data.warrantyYears }} years
        </template>
      </Column>
      <Column
        header="Status"
        sort-field="status"
        sortable
      >
        <template #body="{ data }">
          <StatusTag :status="data.status" />
        </template>
      </Column>
      <Column v-if="project.data.value.status === 'open'">
        <template #body="{ data }">
          <Button
            v-if="data.status === 'pending'"
            label="Accept"
            size="small"
            :loading="acceptQuote.isPending.value"
            @click="confirmAccept(data)"
          />
        </template>
      </Column>
    </DataTable>
  </template>
</template>

<style scoped>
.back-link {
  display: inline-block;
  margin-bottom: 0.5rem;
}
.facts {
  display: grid;
  grid-template-columns: max-content 1fr;
  gap: 0.25rem 1.5rem;
  margin: 0 0 2rem;
}
.facts dt {
  font-weight: 500;
}
.facts dd {
  margin: 0;
}
.quote-detail {
  font-size: 0.875rem;
  color: var(--p-surface-500);
}
</style>
