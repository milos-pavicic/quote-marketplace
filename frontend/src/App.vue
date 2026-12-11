<script setup lang="ts">
import Button from 'primevue/button'
import { useRouter } from 'vue-router'

import { useAuthStore } from './stores/auth'

const auth = useAuthStore()
const router = useRouter()

async function logout() {
  await auth.logout()
  await router.push('/login')
}
</script>

<template>
  <header
    v-if="auth.user"
    class="app-header"
  >
    <strong>SolarMatch</strong>
    <nav>
      <RouterLink
        v-if="auth.user.role === 'homeowner'"
        to="/projects"
      >My projects</RouterLink>
      <template v-else>
        <RouterLink to="/marketplace">Marketplace</RouterLink>
        <RouterLink to="/quotes">My quotes</RouterLink>
      </template>
    </nav>
    <span class="user-name">{{ auth.user.name }}</span>
    <Button
      label="Log out"
      severity="secondary"
      size="small"
      @click="logout"
    />
  </header>
  <main class="app-main">
    <RouterView />
  </main>
</template>

<style scoped>
.app-header {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  padding: 0.75rem 1.5rem;
  background: white;
  border-bottom: 1px solid var(--p-surface-200);
}
.app-header nav {
  display: flex;
  gap: 1rem;
}
.user-name {
  margin-left: auto;
}
.app-main {
  padding: 1.5rem;
  max-width: 64rem;
  margin: 0 auto;
}
</style>
