<script setup lang="ts">
import Button from 'primevue/button'
import InputNumber from 'primevue/inputnumber'
import InputText from 'primevue/inputtext'
import Textarea from 'primevue/textarea'
import { useForm } from 'vee-validate'
import { watch } from 'vue'

import type { QuoteCreate } from '../api/types'
import FormField from './FormField.vue'

// One form for submitting and editing a quote. The parent sends the request and passes back
// the API's field errors.
const props = defineProps<{
  initial?: QuoteCreate
  errors: Record<string, string>
  submitLabel: string
  loading?: boolean
}>()
const emit = defineEmits<{ submit: [body: QuoteCreate] }>()

type QuoteFormValues = {
  systemSizeKw: number | null
  totalPrice: number | null
  panelManufacturer: string
  panelCount: number | null
  warrantyYears: number | null
  annualProductionKwh: number | null
  message: string
}

function toNumber(value: number | string | undefined): number | null {
  return value === undefined ? null : Number(value)
}

// Rules also run with undefined when the form unmounts (vee-validate drops the fields), so
// they must not crash on a missing value.
const isPositive = (value: number | null) => (value ?? 0) > 0 || 'Must be greater than 0'

// Same rules as QuoteCreate in schemas.py, so most mistakes show up without a request.
const { handleSubmit, setErrors } = useForm<QuoteFormValues>({
  initialValues: {
    systemSizeKw: toNumber(props.initial?.systemSizeKw),
    totalPrice: toNumber(props.initial?.totalPrice),
    panelManufacturer: props.initial?.panelManufacturer ?? '',
    panelCount: props.initial?.panelCount ?? null,
    warrantyYears: props.initial?.warrantyYears ?? null,
    annualProductionKwh: props.initial?.annualProductionKwh ?? null,
    message: props.initial?.message ?? '',
  },
  validationSchema: {
    systemSizeKw: isPositive,
    totalPrice: isPositive,
    panelManufacturer: (value?: string) => !!value?.trim() || 'Enter the panel manufacturer',
    panelCount: isPositive,
    warrantyYears: isPositive,
    annualProductionKwh: isPositive,
  },
})

watch(() => props.errors, setErrors)

const submit = handleSubmit((values) => {
  // The rules ruled out the nulls. Decimals go out as strings with 2 places: money is never a float.
  emit('submit', {
    systemSizeKw: values.systemSizeKw!.toFixed(2),
    totalPrice: values.totalPrice!.toFixed(2),
    panelManufacturer: values.panelManufacturer,
    panelCount: values.panelCount!,
    warrantyYears: values.warrantyYears!,
    annualProductionKwh: values.annualProductionKwh!,
    message: values.message || null,
  })
})
</script>

<template>
  <form
    class="quote-form"
    @submit="submit"
  >
    <div class="row">
      <FormField
        v-slot="{ field }"
        name="systemSizeKw"
        label="System size (kW) *"
      >
        <InputNumber
          v-bind="field"
          :max-fraction-digits="2"
          fluid
        />
      </FormField>
      <FormField
        v-slot="{ field }"
        name="totalPrice"
        label="Total price *"
      >
        <InputNumber
          v-bind="field"
          mode="currency"
          currency="USD"
          locale="en-US"
          fluid
        />
      </FormField>
    </div>
    <div class="row">
      <FormField
        v-slot="{ field }"
        name="panelManufacturer"
        label="Panel manufacturer *"
      >
        <InputText
          v-bind="field"
          fluid
        />
      </FormField>
      <FormField
        v-slot="{ field }"
        name="panelCount"
        label="Number of panels *"
      >
        <InputNumber
          v-bind="field"
          fluid
        />
      </FormField>
    </div>
    <div class="row">
      <FormField
        v-slot="{ field }"
        name="warrantyYears"
        label="Warranty (years) *"
      >
        <InputNumber
          v-bind="field"
          fluid
        />
      </FormField>
      <FormField
        v-slot="{ field }"
        name="annualProductionKwh"
        label="Annual production (kWh) *"
      >
        <InputNumber
          v-bind="field"
          fluid
        />
      </FormField>
    </div>
    <FormField
      v-slot="{ field }"
      name="message"
      label="Message to the homeowner"
    >
      <Textarea
        v-bind="field"
        rows="3"
        fluid
      />
    </FormField>
    <Button
      type="submit"
      :label="submitLabel"
      :loading="loading"
    />
  </form>
</template>

<style scoped>
.quote-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}
.quote-form button {
  align-self: flex-start;
}
.row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}
</style>
