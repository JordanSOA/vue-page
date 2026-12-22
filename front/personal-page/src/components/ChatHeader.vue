<script setup>
import { useI18n } from 'vue-i18n'
import { useTheme } from '@/composables/useTheme'
import { setLocale } from '@/i18n'

const { t, locale } = useI18n()
const { toggleTheme } = useTheme()
const toggleLocale = () => setLocale(locale.value === 'en' ? 'fr' : 'en')
</script>

<template>
  <header class="gutter">
    <p><strong>{{ t('header.name') }}</strong><small>{{ t('header.disclosure') }}</small></p>
    <div class="actions">
      <button type="button" data-test="lang" :aria-label="t('header.switchLang')" @click="toggleLocale">{{ locale === 'en' ? 'FR' : 'EN' }}</button>
      <button type="button" data-test="theme" :aria-label="t('header.switchTheme')" @click="toggleTheme">
        <svg aria-hidden="true" width="20" height="20" viewBox="0 0 20 20">
          <circle cx="10" cy="10" r="7" fill="none" stroke="currentColor" stroke-width="2" /><path d="M10 3a7 7 0 0 1 0 14z" fill="currentColor" />
        </svg>
      </button>
    </div>
  </header>
</template>

<style scoped>
header { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 68px; border-bottom: 1px solid var(--line); }
p { line-height: 1.3; }
small { display: block; font-size: 14px; color: var(--soft); }
.actions { display: flex; gap: 8px; flex: none; }
button { display: grid; place-items: center; width: 44px; height: 44px; border: 1px solid var(--edge); border-radius: 8px; background: none; color: inherit; font-weight: 700; }
</style>
