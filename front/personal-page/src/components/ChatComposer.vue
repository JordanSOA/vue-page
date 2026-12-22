<script setup>
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'

const props = defineProps({
  suggestions: { type: Array, required: true },
  busy: { type: Boolean, required: true }
})
const emit = defineEmits(['topic', 'ask'])

const { t } = useI18n()
const draft = ref('')

function submit() {
  if (!draft.value.trim() || props.busy) return
  emit('ask', draft.value)
  draft.value = ''
}
</script>

<template>
  <div class="composer gutter">
    <div class="column">
      <div class="suggestions" role="group" :aria-label="t('chat.suggestions')">
        <button v-for="topic in suggestions" :key="topic" type="button" :disabled="busy" @click="emit('topic', topic)">{{ t(`topics.${topic}.question`) }}</button>
      </div>
      <form @submit.prevent="submit">
        <input v-model="draft" type="text" name="question" autocomplete="off" maxlength="1000" :aria-label="t('chat.ask')" :placeholder="t('chat.ask')">
        <button type="submit" class="primary" :disabled="busy">{{ t('chat.send') }}</button>
      </form>
    </div>
  </div>
</template>

<style scoped>
.composer { padding-block: 12px 16px; }
.column { max-width: 760px; margin: 0 auto; }
.suggestions { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
.suggestions button { flex: none; min-height: 44px; padding: 0 16px; border: 1px solid var(--edge); border-radius: 22px; background: none; color: inherit; font-weight: 600; }
form { display: flex; gap: 8px; padding: 6px; border: 2px solid var(--accent); border-radius: 14px; background: var(--field); }
input { flex: 1; min-width: 0; height: 48px; padding: 0 14px; border: 0; background: none; color: inherit; font-size: 17px; }
input::placeholder { color: var(--soft); opacity: 1; }
form button { padding: 0 20px; border-radius: 9px; }
@media (max-width: 820px) {
  .suggestions { flex-wrap: nowrap; overflow-x: auto; margin-inline: -16px; padding: 4px 16px; scrollbar-width: none; }
}
</style>
