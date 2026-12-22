<script setup>
import { nextTick, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import ChatMessage from './ChatMessage.vue'

const props = defineProps({
  messages: { type: Array, required: true },
  busy: { type: Boolean, required: true }
})
defineEmits(['retry'])

const { t } = useI18n()
const log = ref(null)

// Keep the latest question at the top, so long answers are read from their start.
watch(() => [props.messages.length, props.busy], async () => {
  await nextTick()
  const question = [...log.value.querySelectorAll('[data-question]')].at(-1)
  if (question) log.value.scrollTop += question.getBoundingClientRect().top - log.value.getBoundingClientRect().top - 20
})
</script>

<template>
  <div ref="log" class="log gutter" role="log" tabindex="0" :aria-label="t('header.name')">
    <div class="column" :class="{ empty: !messages.length }">
      <div v-if="!messages.length">
        <h2>{{ t('chat.title') }}</h2>
        <p class="intro">{{ t('chat.intro') }}</p>
      </div>
      <ChatMessage v-for="message in messages" :key="message.id" :message="message" :busy="busy" @retry="$emit('retry', message)" />
      <p v-if="busy" class="thinking">{{ t('chat.thinking') }}</p>
    </div>
  </div>
</template>

<style scoped>
.log { flex: 1; min-height: 0; overflow-y: auto; display: flex; flex-direction: column; padding-block: 28px; }
.column { width: 100%; max-width: 760px; margin: 0 auto; display: flex; flex-direction: column; gap: 20px; }
.empty { margin-top: auto; }
h2 { font-size: clamp(30px, 4.4vw, 50px); line-height: 1.06; font-stretch: 112%; text-wrap: balance; }
.intro { margin-top: 16px; max-width: 54ch; font-size: 18px; color: var(--soft); }
.thinking { color: var(--soft); }
</style>
