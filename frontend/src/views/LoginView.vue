<script setup lang="ts">
import Button from 'primevue/button'
import InputText from 'primevue/inputtext'
import Message from 'primevue/message'
import Password from 'primevue/password'
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import { errorMessage } from '../api/errors'
import { getHomePath } from '../router/guard'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const email = ref('')
const password = ref('')
const error = ref('')

async function submit() {
  error.value = ''
  try {
    await auth.login(email.value, password.value)
    await router.push(getHomePath(auth.user!))
  } catch (e) {
    error.value = errorMessage(e)
  }
}
</script>

<template>
  <form
    class="auth-form"
    @submit.prevent="submit"
  >
    <h1>Log in</h1>
    <Message
      v-if="error"
      severity="error"
    >
      {{ error }}
    </Message>
    <label for="email">Email</label>
    <InputText
      id="email"
      v-model="email"
      fluid
      type="email"
      autocomplete="email"
      required
    />
    <label for="password">Password</label>
    <Password
      v-model="password"
      fluid
      input-id="password"
      :feedback="false"
      toggle-mask
      autocomplete="current-password"
      required
    />
    <Button
      type="submit"
      label="Log in"
    />
    <p>No account? <RouterLink to="/register">Register</RouterLink></p>
  </form>
</template>
