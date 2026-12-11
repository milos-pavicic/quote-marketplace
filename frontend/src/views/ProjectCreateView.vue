<script setup lang="ts">
import Button from 'primevue/button'
import InputNumber from 'primevue/inputnumber'
import InputText from 'primevue/inputtext'
import Message from 'primevue/message'
import Select from 'primevue/select'
import Textarea from 'primevue/textarea'
import { useForm } from 'vee-validate'
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import { errorMessage, fieldErrors } from '../api/errors'
import { useCreateProject } from '../api/queries'
import type { ProjectCreate, RoofType } from '../api/types'
import FormField from '../components/FormField.vue'
import { roofTypeLabels } from '../format'

const router = useRouter()
const createProject = useCreateProject()

// The API only accepts these (UsState in schemas.py); the type check catches a typo.
const states: ProjectCreate['state'][] = [
  'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'DC', 'FL', 'GA', 'HI', 'ID',
  'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD', 'MA', 'MI', 'MN', 'MS', 'MO',
  'MT', 'NE', 'NV', 'NH', 'NJ', 'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA',
  'RI', 'SC', 'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY',
]
const roofTypes = Object.entries(roofTypeLabels).map(([value, label]) => ({ value, label }))

type ProjectForm = Omit<ProjectCreate, 'state' | 'monthlyBill' | 'roofType' | 'note'> & {
  state: ProjectCreate['state'] | null
  monthlyBill: number | null
  roofType: RoofType | null
  note: string
}

// Same rules as ProjectCreate in schemas.py, so most mistakes show up without a request.
const { handleSubmit, setErrors } = useForm<ProjectForm>({
  initialValues: { streetAddress: '', zipCode: '', state: null, monthlyBill: null, roofType: null, note: '' },
  validationSchema: {
    streetAddress: (value: string) => value !== '' || 'Enter your street address',
    zipCode: (value: string) => /^\d{5}$/.test(value) || 'Enter a 5-digit ZIP code',
    state: (value: string | null) => value !== null || 'Choose a state',
    monthlyBill: (value: number | null) => (value ?? 0) > 0 || 'Enter your average monthly bill',
    roofType: (value: RoofType | null) => value !== null || 'Choose a roof type',
  },
})

const formError = ref('')

// Only runs once every rule above passes.
const submit = handleSubmit(async (values) => {
  formError.value = ''
  try {
    // The rules ruled out the nulls, but TypeScript can't see that.
    const project = await createProject.mutateAsync({ ...values, note: values.note || null } as ProjectCreate)
    await router.push(`/projects/${project.id}`)
  } catch (e) {
    // Field errors from the API (e.g. a too-long note) go next to their inputs; anything else above the form.
    const apiFieldErrors = fieldErrors(e)
    setErrors(apiFieldErrors)
    if (Object.keys(apiFieldErrors).length === 0) formError.value = errorMessage(e)
  }
})
</script>

<template>
  <form
    class="project-form"
    @submit="submit"
  >
    <h1>New project</h1>
    <p>Fields marked * are required.</p>
    <Message
      v-if="formError"
      severity="error"
    >
      {{ formError }}
    </Message>
    <FormField
      v-slot="{ field }"
      name="streetAddress"
      label="Street address *"
    >
      <InputText
        v-bind="field"
        fluid
      />
    </FormField>
    <div class="row">
      <FormField
        v-slot="{ field }"
        name="zipCode"
        label="ZIP code *"
      >
        <InputText
          v-bind="field"
          inputmode="numeric"
          fluid
        />
      </FormField>
      <FormField
        v-slot="{ field }"
        name="state"
        label="State *"
      >
        <Select
          v-bind="field"
          :options="states"
          filter
          fluid
        />
      </FormField>
    </div>
    <FormField
      v-slot="{ field }"
      name="monthlyBill"
      label="Average monthly electricity bill *"
    >
      <InputNumber
        v-bind="field"
        mode="currency"
        currency="USD"
        locale="en-US"
        fluid
      />
    </FormField>
    <FormField
      v-slot="{ field }"
      name="roofType"
      label="Roof type *"
    >
      <Select
        v-bind="field"
        :options="roofTypes"
        option-label="label"
        option-value="value"
        fluid
      />
    </FormField>
    <FormField
      v-slot="{ field }"
      name="note"
      label="Note for installers"
    >
      <Textarea
        v-bind="field"
        rows="3"
        fluid
      />
    </FormField>
    <Button
      type="submit"
      label="Post project"
      :loading="createProject.isPending.value"
    />
  </form>
</template>

<style scoped>
.project-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  max-width: 32rem;
}
.project-form button {
  align-self: flex-start;
}
.row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}
</style>
