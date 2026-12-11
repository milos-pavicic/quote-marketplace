<script setup lang="ts">
import Button from 'primevue/button'
import InputText from 'primevue/inputtext'
import Message from 'primevue/message'
import Password from 'primevue/password'
import { useForm } from 'vee-validate'
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import { errorMessage } from '../api/errors'
import FormField from '../components/FormField.vue'
import { getHomePath } from '../router/guard'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()

const { handleSubmit, isSubmitting } = useForm({
  initialValues: { email: '', password: '' },
  validationSchema: {
    email: (value: string) => value !== '' || 'Enter your email',
    password: (value: string) => value !== '' || 'Enter your password',
  },
})

const formError = ref('')

const submit = handleSubmit(async ({ email, password }) => {
  formError.value = ''
  try {
    await auth.login(email, password)
    await router.push(getHomePath(auth.user!))
  } catch (e) {
    formError.value = errorMessage(e)
  }
})
</script>

<template>
  <form
    class="auth-form"
    @submit="submit"
  >
    <h1>Log in</h1>
    <Message
      v-if="formError"
      severity="error"
    >
      {{ formError }}
    </Message>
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
      label="Password"
    >
      <Password
        v-bind="field"
        :feedback="false"
        toggle-mask
        autocomplete="current-password"
        fluid
      />
    </FormField>
    <Button
      type="submit"
      label="Log in"
      :loading="isSubmitting"
    />
    <p>No account? <RouterLink to="/register">Register</RouterLink></p>
  </form>
</template>
