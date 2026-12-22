<script setup>
import { EMAIL, LINKEDIN } from '@/data/profile'
</script>

<template>
  <div class="contact">
    <a :href="LINKEDIN" target="_blank" rel="noopener">LinkedIn</a>
    <a :href="`mailto:${EMAIL}`">{{ EMAIL }}</a>
  </div>
</template>

<style scoped>
.contact { display: flex; flex-wrap: wrap; gap: 10px; }
a { display: inline-flex; align-items: center; min-height: 44px; padding: 0 16px; border: 2px solid var(--accent); border-radius: 8px; color: var(--accent); font-weight: 700; text-decoration: none; }
</style>
