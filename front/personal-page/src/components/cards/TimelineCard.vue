<script setup>
import { useI18n } from 'vue-i18n'
import { TIMELINE } from '@/data/profile'

const { t } = useI18n()
</script>

<template>
  <ol class="rows">
    <li v-for="{ id, url } in TIMELINE" :key="id">
      <span class="label">{{ t(`timeline.${id}.when`) }}</span>
      <div>
        <strong>{{ t(`timeline.${id}.title`) }}</strong>
        <p>{{ t(`timeline.${id}.text`) }}</p>
        <a :href="url" target="_blank" rel="noopener">{{ t(`timeline.${id}.link`) }}</a>
      </div>
    </li>
  </ol>
</template>

<style scoped>
a { display: inline-block; padding: 8px 0; color: var(--accent); font-weight: 600; }
</style>
