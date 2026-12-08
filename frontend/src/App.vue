<script setup lang="ts">
import { onMounted, ref } from 'vue'

const status = ref('loading…')

onMounted(async () => {
  const response = await fetch('/api/health')
  status.value = response.ok ? (await response.json()).status : `error ${response.status}`
})
</script>

<template>
  <main>
    <h1>SolarMatch</h1>
    <p>API status: {{ status }}</p>
  </main>
</template>
