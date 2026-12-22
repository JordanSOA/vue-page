<script setup>
import { useI18n } from 'vue-i18n'
import { PROJECT_DEMO } from '@/data/profile'

const { t } = useI18n()
</script>

<template>
  <article>
    <svg role="img" :aria-label="t('project.picture')" viewBox="0 0 280 200" preserveAspectRatio="xMidYMin slice">
      <path class="court" d="M20 200V40a120 120 0 0 1 240 0v160M100 200v-88h80v88M100 112a40 40 0 0 1 80 0" />
      <path class="pin" d="M140 114c-22-28-32-42-32-58a32 32 0 0 1 64 0c0 16-10 30-32 58z" />
      <circle class="hole" cx="140" cy="56" r="11" />
    </svg>
    <div>
      <h3>GotHoops</h3>
      <p>{{ t('project.text') }}</p>
      <a class="primary" :href="PROJECT_DEMO" target="_blank" rel="noopener">{{ t('project.demo') }}</a>
    </div>
  </article>
</template>

<style scoped>
article { width: 100%; display: flex; flex-wrap: wrap; flex: none; border-radius: 12px; overflow: hidden; background: var(--chip); }
svg { flex: 1 1 240px; height: 210px; background: var(--gold); }
.court { fill: none; stroke: var(--purple); stroke-width: 4; }
.pin { fill: var(--purple); }
.hole { fill: var(--gold); }
div { flex: 1 1 260px; padding: 20px 24px; }
h3 { font-size: 24px; font-stretch: 112%; }
p { margin: 6px 0 14px; }
a { display: inline-flex; align-items: center; min-height: 44px; padding: 0 18px; border-radius: 8px; text-decoration: none; }
@media (max-width: 820px) { svg { height: 140px; } }
</style>
