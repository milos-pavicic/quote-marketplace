<script setup lang="ts">
import { useField } from 'vee-validate'
import { computed, useId } from 'vue'

// Label, input (from the slot) and error for one field of the surrounding useForm.
const props = defineProps<{ name: string; label: string }>()

const labelId = useId()
// any: one component serves every field type; the form's own values stay typed in useForm.
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const { value, errorMessage, handleChange, handleBlur } = useField<any>(() => props.name, undefined, {
  validateOnValueUpdate: false,
})

// v-bind this onto any PrimeVue input. It checks the field when the user leaves it; once it shows
// an error, it re-checks on every change too, so the error clears as soon as it's fixed.
const field = computed(() => ({
  modelValue: value.value,
  'onUpdate:modelValue': (newValue: unknown) => handleChange(newValue, Boolean(errorMessage.value)),
  onBlur: (event: Event) => handleBlur(event, true),
  invalid: Boolean(errorMessage.value),
  'aria-labelledby': labelId,
}))
</script>

<template>
  <div class="form-field">
    <label :id="labelId">{{ label }}</label>
    <slot :field="field" />
    <small
      v-if="errorMessage"
      class="field-error"
    >{{ errorMessage }}</small>
  </div>
</template>

<style scoped>
.form-field {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
label {
  font-weight: 500;
}
</style>
