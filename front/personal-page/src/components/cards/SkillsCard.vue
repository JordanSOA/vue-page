<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { PRACTICES, SKILLS } from '@/data/profile'

const { t } = useI18n()
const groups = computed(() => [
  ...SKILLS,
  { id: 'practices', items: PRACTICES.map((id) => t(`practices.${id}`)) }
])
</script>

<template>
  <ul class="rows">
    <li v-for="group in groups" :key="group.id">
      <span class="label">{{ t(`skills.${group.id}`) }}</span>
      <div class="chips"><span v-for="item in group.items" :key="item">{{ item }}</span></div>
    </li>
  </ul>
</template>

<style scoped>
.chips { display: flex; flex-wrap: wrap; gap: 8px; }
.chips span { padding: 4px 12px; border-radius: 6px; background: var(--chip); }
</style>
