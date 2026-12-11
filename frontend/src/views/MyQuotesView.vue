<script setup lang="ts">
import Button from 'primevue/button'
import Column from 'primevue/column'
import ConfirmDialog from 'primevue/confirmdialog'
import DataTable from 'primevue/datatable'
import Dialog from 'primevue/dialog'
import Message from 'primevue/message'
import { useConfirm } from 'primevue/useconfirm'
import { ref } from 'vue'

import { errorMessage, fieldErrors } from '../api/errors'
import { useMyQuotes, useUpdateQuote, useWithdrawQuote } from '../api/queries'
import type { QuoteCreate, QuoteWithProject } from '../api/types'
import QuoteForm from '../components/QuoteForm.vue'
import StatusTag from '../components/StatusTag.vue'
import { formatMoney, formatPricePerWatt } from '../format'

const quotes = useMyQuotes()
const updateQuote = useUpdateQuote()
const withdrawQuote = useWithdrawQuote()
const confirm = useConfirm()

const editingQuote = ref<QuoteWithProject | null>(null)
const apiFieldErrors = ref<Record<string, string>>({})
const editError = ref('')

function startEdit(quote: QuoteWithProject) {
  editingQuote.value = quote
  apiFieldErrors.value = {}
  editError.value = ''
}

async function saveEdit(body: QuoteCreate) {
  editError.value = ''
  try {
    await updateQuote.mutateAsync({ quoteId: editingQuote.value!.id, body })
    editingQuote.value = null
  } catch (e) {
    apiFieldErrors.value = fieldErrors(e)
    if (Object.keys(apiFieldErrors.value).length === 0) editError.value = errorMessage(e)
  }
}

function confirmWithdraw(quote: QuoteWithProject) {
  confirm.require({
    header: 'Withdraw this quote?',
    message: `Withdraw your ${formatMoney(quote.totalPrice)} quote? The homeowner will no longer see it.`,
    acceptProps: { label: 'Withdraw', severity: 'danger' },
    rejectProps: { label: 'Cancel', severity: 'secondary' },
    accept: () => withdrawQuote.mutate(quote.id),
  })
}
</script>

<template>
  <ConfirmDialog />
  <h1>My quotes</h1>
  <Message
    v-if="withdrawQuote.isError.value"
    severity="error"
  >
    {{ errorMessage(withdrawQuote.error.value) }}
  </Message>
  <DataTable
    :value="quotes.data.value"
    :loading="quotes.isPending.value"
  >
    <template #empty>
      No quotes yet. <RouterLink to="/marketplace">
        Find a project
      </RouterLink>
    </template>
    <Column header="Project">
      <template #body="{ data }">
        <RouterLink :to="`/marketplace/${data.project.id}`">
          <!-- The street address only comes back on quotes that won. -->
          <template v-if="data.project.streetAddress">
            {{ data.project.streetAddress }},
          </template>
          {{ data.project.state }} {{ data.project.zipCode }}
        </RouterLink>
      </template>
    </Column>
    <Column header="System size (kW)">
      <template #body="{ data }">
        {{ data.systemSizeKw }} kW · {{ data.panelCount }} × {{ data.panelManufacturer }}
      </template>
    </Column>
    <Column header="Total price">
      <template #body="{ data }">
        {{ formatMoney(data.totalPrice) }}
      </template>
    </Column>
    <Column header="Price per watt">
      <template #body="{ data }">
        {{ formatPricePerWatt(data.pricePerWatt) }}
      </template>
    </Column>
    <Column header="Warranty">
      <template #body="{ data }">
        {{ data.warrantyYears }} years
      </template>
    </Column>
    <Column header="Status">
      <template #body="{ data }">
        <StatusTag :status="data.status" />
      </template>
    </Column>
    <Column>
      <template #body="{ data }">
        <div
          v-if="data.status === 'pending'"
          class="actions"
        >
          <Button
            label="Edit"
            size="small"
            severity="secondary"
            @click="startEdit(data)"
          />
          <Button
            label="Withdraw"
            size="small"
            severity="danger"
            text
            @click="confirmWithdraw(data)"
          />
        </div>
      </template>
    </Column>
  </DataTable>

  <Dialog
    :visible="editingQuote !== null"
    header="Edit quote"
    modal
    :style="{ width: '40rem' }"
    @update:visible="editingQuote = null"
  >
    <Message
      v-if="editError"
      severity="error"
    >
      {{ editError }}
    </Message>
    <!-- key: a fresh form, with fresh initial values, for each quote. -->
    <QuoteForm
      v-if="editingQuote"
      :key="editingQuote.id"
      :initial="editingQuote"
      :errors="apiFieldErrors"
      submit-label="Save changes"
      :loading="updateQuote.isPending.value"
      @submit="saveEdit"
    />
  </Dialog>
</template>

<style scoped>
.actions {
  display: flex;
  gap: 0.5rem;
}
</style>
