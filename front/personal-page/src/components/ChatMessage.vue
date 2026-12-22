<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { renderMarkdown } from '@/services/markdown'
import ContactCard from './cards/ContactCard.vue'
import ProjectCard from './cards/ProjectCard.vue'
import SkillsCard from './cards/SkillsCard.vue'
import TimelineCard from './cards/TimelineCard.vue'

const props = defineProps({
  message: { type: Object, required: true },
  busy: { type: Boolean, default: false }
})
defineEmits(['retry'])

const { t } = useI18n()
const CARDS = { work: TimelineCard, skills: SkillsCard, project: ProjectCard, contact: ContactCard }

const question = computed(() => ({
  question: props.message.text,
  'topic-question': props.message.topic && t(`topics.${props.message.topic}.question`)
})[props.message.kind])
</script>

<template>
  <p v-if="question" class="question" data-question>{{ question }}</p>

  <div v-else-if="message.kind === 'topic'" class="answer">
    <p class="text">{{ t(`topics.${message.topic}.answer`) }}</p>
    <component :is="CARDS[message.topic]" />
    <p class="source">{{ t(`topics.${message.topic}.source`) }}</p>
  </div>

  <div v-else-if="message.kind === 'error'" class="answer" data-test="error">
    <p class="text">{{ t('chat.error') }}</p>
    <ContactCard />
    <button type="button" class="retry primary" :disabled="busy" @click="$emit('retry')">{{ t('chat.retry') }}</button>
  </div>

  <!-- renderMarkdown escapes HTML, so the AI's text can't add markup of its own. -->
  <div v-else class="text markdown" v-html="renderMarkdown(message.text)" />
</template>

<style scoped>
.question { align-self: flex-end; max-width: 85%; padding: 10px 16px; border-radius: 16px 16px 4px; background: var(--strong); color: var(--on-strong); font-weight: 600; overflow-wrap: anywhere; white-space: pre-wrap; }
.answer { display: flex; flex-direction: column; align-items: flex-start; gap: 14px; }
.text { max-width: 64ch; font-size: 17px; overflow-wrap: anywhere; }
.source { font-size: 14px; color: var(--soft); }
.retry { min-height: 44px; padding: 0 18px; border-radius: 8px; }
.markdown :deep(> * + *) { margin-top: 12px; }
.markdown :deep(a) { color: var(--accent); }
.markdown :deep(:is(h1, h2, h3, h4)) { font-size: 19px; }
.markdown :deep(:is(ul, ol)) { padding-left: 24px; }
.markdown :deep(:is(pre, table)) { display: block; overflow-x: auto; }
</style>
