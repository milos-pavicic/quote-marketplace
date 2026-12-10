<script setup lang="ts">
import Button from 'primevue/button'
import InputText from 'primevue/inputtext'
import Message from 'primevue/message'
import Password from 'primevue/password'
import SelectButton from 'primevue/selectbutton'
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import { errorMessage, fieldErrors } from '../api/errors'
import type { Role } from '../api/types'
import { getHomePath } from '../router/guard'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const form = ref({ name: '', email: '', password: '', role: 'homeowner' as Role })
const roles = [
  { label: 'Homeowner', value: 'homeowner' },
  { label: 'Installer', value: 'installer' },
]
const MIN_PASSWORD_LENGTH = 8
const fieldErrorsByName = ref<Record<string, string>>({})
const formError = ref('')

async function submit() {
  fieldErrorsByName.value = {}
  formError.value = ''
  // Same rule as the server (RegisterRequest), checked here first so the user gets instant feedback.
  if (form.value.password.length < MIN_PASSWORD_LENGTH) {
    fieldErrorsByName.value = { password: `At least ${MIN_PASSWORD_LENGTH} characters` }
    return
  }
  try {
    await auth.register(form.value)
    await router.push(getHomePath(auth.user!))
  } catch (e) {
    fieldErrorsByName.value = fieldErrors(e)
    if (Object.keys(fieldErrorsByName.value).length === 0) formError.value = errorMessage(e)
  }
}
</script>

<template>
  <form
    class="auth-form"
    @submit.prevent="submit"
  >
    <h1>Create an account</h1>
    <Message
      v-if="formError"
      severity="error"
    >
      {{ formError }}
    </Message>
    <label id="role-label">I am a</label>
    <SelectButton
      v-model="form.role"
      fluid
      :options="roles"
      option-label="label"
      option-value="value"
      :allow-empty="false"
      aria-labelledby="role-label"
    />
    <label for="name">Name</label>
    <InputText
      id="name"
      v-model="form.name"
      fluid
      required
    />
    <small
      v-if="fieldErrorsByName.name"
      class="field-error"
    >{{ fieldErrorsByName.name }}</small>
    <label for="email">Email</label>
    <InputText
      id="email"
      v-model="form.email"
      fluid
      type="email"
      autocomplete="email"
      required
    />
    <small
      v-if="fieldErrorsByName.email"
      class="field-error"
    >{{ fieldErrorsByName.email }}</small>
    <label for="password">Password (at least {{ MIN_PASSWORD_LENGTH }} characters)</label>
    <Password
      v-model="form.password"
      fluid
      input-id="password"
      :feedback="false"
      toggle-mask
      autocomplete="new-password"
      required
    />
    <small
      v-if="fieldErrorsByName.password"
      class="field-error"
    >{{ fieldErrorsByName.password }}</small>
    <Button
      type="submit"
      label="Create account"
    />
    <p>Already registered? <RouterLink to="/login">Log in</RouterLink></p>
  </form>
</template>

<style scoped>
.field-error {
  color: var(--p-red-500);
}
</style>
