<script setup lang="ts">
import Message from 'primevue/message'
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'

import { errorMessage, fieldErrors } from '../api/errors'
import { useCreateQuote, useMarketplaceProject, useMyQuotes } from '../api/queries'
import type { QuoteCreate } from '../api/types'
import QuoteForm from '../components/QuoteForm.vue'
import StatusTag from '../components/StatusTag.vue'
import { formatDate, formatMoney, formatPricePerWatt, formatRoofType } from '../format'

const props = defineProps<{ id: number }>()

const router = useRouter()
const project = useMarketplaceProject(() => props.id)
const createQuote = useCreateQuote(() => props.id)
const myQuotes = useMyQuotes()
// So the installer doesn't send the same quote twice by accident (alternatives are allowed).
const quotesOnProject = computed(() =>
  (myQuotes.data.value ?? []).filter((quote) => quote.projectId === props.id),
)
const apiFieldErrors = ref<Record<string, string>>({})
const formError = ref('')

async function submitQuote(body: QuoteCreate) {
  formError.value = ''
  try {
    await createQuote.mutateAsync(body)
    await router.push('/quotes')
  } catch (e) {
    apiFieldErrors.value = fieldErrors(e)
    if (Object.keys(apiFieldErrors.value).length === 0) formError.value = errorMessage(e)
  }
}
</script>

<template>
  <RouterLink
    to="/marketplace"
    class="back-link"
  >
    ← Marketplace
  </RouterLink>
  <!-- Up here, not in the form: after "Project is closed" the page refetches, which hides the form. -->
  <Message
    v-if="formError"
    severity="error"
  >
    {{ formError }}
  </Message>
  <Message
    v-if="project.isError.value"
    severity="error"
  >
    {{ errorMessage(project.error.value) }}
  </Message>
  <template v-else-if="project.data.value">
    <div class="page-header">
      <!-- The street address only comes back once this installer's quote won. -->
      <h1>
        <template v-if="'streetAddress' in project.data.value">
          {{ project.data.value.streetAddress }},
        </template>
        {{ project.data.value.state }} {{ project.data.value.zipCode }}
      </h1>
      <StatusTag :status="project.data.value.status" />
    </div>
    <dl class="facts">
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

    <template v-if="quotesOnProject.length">
      <h2>Your quotes on this project</h2>
      <ul class="my-quotes">
        <li
          v-for="quote in quotesOnProject"
          :key="quote.id"
        >
          {{ formatMoney(quote.totalPrice) }} · {{ formatPricePerWatt(quote.pricePerWatt) }} ·
          {{ quote.systemSizeKw }} kW · {{ quote.warrantyYears }} years
          <StatusTag :status="quote.status" />
        </li>
      </ul>
      <RouterLink to="/quotes">
        Edit or withdraw in My quotes
      </RouterLink>
    </template>

    <template v-if="project.data.value.status === 'open'">
      <h2>Submit a quote</h2>
      <QuoteForm
        :errors="apiFieldErrors"
        submit-label="Submit quote"
        :loading="createQuote.isPending.value"
        @submit="submitQuote"
      />
    </template>
  </template>
</template>

<style scoped>
.my-quotes {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  padding: 0;
  list-style: none;
}
.my-quotes li {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
</style>
