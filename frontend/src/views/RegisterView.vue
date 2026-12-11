<script setup lang="ts">
import Button from 'primevue/button'
import InputText from 'primevue/inputtext'
import Message from 'primevue/message'
import Password from 'primevue/password'
import SelectButton from 'primevue/selectbutton'
import { useForm } from 'vee-validate'
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import { errorMessage, fieldErrors } from '../api/errors'
import type { RegisterRequest } from '../api/types'
import FormField from '../components/FormField.vue'
import { getHomePath } from '../router/guard'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const roles = [
  { label: 'Homeowner', value: 'homeowner' },
  { label: 'Installer', value: 'installer' },
]
const MIN_PASSWORD_LENGTH = 8

// Same rules as RegisterRequest in schemas.py, so most mistakes show up without a request.
// The ?. guards: rules also run with undefined when the form unmounts after a successful submit.
const { handleSubmit, setErrors, isSubmitting } = useForm<RegisterRequest>({
  initialValues: { role: 'homeowner', name: '', email: '', password: '' },
  validationSchema: {
    name: (value?: string) => !!value?.trim() || 'Enter your name',
    email: (value?: string) => !!value?.includes('@') || 'Enter a valid email',
    password: (value?: string) =>
      (value?.length ?? 0) >= MIN_PASSWORD_LENGTH || `At least ${MIN_PASSWORD_LENGTH} characters`,
  },
})

const formError = ref('')

const submit = handleSubmit(async (values) => {
  formError.value = ''
  try {
    await auth.register(values)
    await router.push(getHomePath(auth.user!))
  } catch (e) {
    const apiFieldErrors = fieldErrors(e)
    setErrors(apiFieldErrors)
    if (Object.keys(apiFieldErrors).length === 0) formError.value = errorMessage(e)
  }
})
</script>

<template>
  <form
    class="auth-form"
    @submit="submit"
  >
    <h1>Create an account</h1>
    <Message
      v-if="formError"
      severity="error"
    >
      {{ formError }}
    </Message>
    <FormField
      v-slot="{ field }"
      name="role"
      label="I am a"
    >
      <SelectButton
        v-bind="field"
        :options="roles"
        option-label="label"
        option-value="value"
        :allow-empty="false"
        fluid
      />
    </FormField>
    <FormField
      v-slot="{ field }"
      name="name"
      label="Name"
    >
      <InputText
        v-bind="field"
        autocomplete="name"
        fluid
      />
    </FormField>
    <FormField
      v-slot="{ field }"
      name="email"
      label="Email"
    >
      <InputText
        v-bind="field"
        type="email"
        autocomplete="email"
        fluid
      />
    </FormField>
    <FormField
      v-slot="{ field }"
      name="password"
      :label="`Password (at least ${MIN_PASSWORD_LENGTH} characters)`"
    >
      <Password
        v-bind="field"
        :feedback="false"
        toggle-mask
        autocomplete="new-password"
        fluid
      />
    </FormField>
    <Button
      type="submit"
      label="Create account"
      :loading="isSubmitting"
    />
    <p>Already registered? <RouterLink to="/login">Log in</RouterLink></p>
  </form>
</template>
