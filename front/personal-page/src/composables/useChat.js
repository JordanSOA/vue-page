import { computed, ref } from 'vue'
import { TOPICS } from '@/data/profile'
import { askTwin } from '@/services/chatApi'

/**
 * Message kinds:
 * - question: typed by the visitor, holds text
 * - topic-question / topic: a suggested question and its local answer, hold a topic
 * - answer: from the AI, holds text
 * - error: the AI failed, holds the question to retry
 */
export function useChat() {
  const sessionId = globalThis.crypto?.randomUUID?.() ?? `session_${Date.now()}_${Math.random().toString(36).slice(2)}`
  const messages = ref([])
  const busy = ref(false)
  let nextId = 0

  const add = (message) => messages.value.push({ id: nextId++, ...message })

  const suggestions = computed(() => {
    const last = messages.value.at(-1)
    return TOPICS.filter((topic) => topic !== last?.topic)
  })

  function showTopic(topic) {
    if (busy.value) return
    add({ kind: 'topic-question', topic })
    add({ kind: 'topic', topic })
  }

  async function request(question) {
    busy.value = true
    try {
      add({ kind: 'answer', text: await askTwin(question, sessionId) })
    } catch (error) {
      console.error(error)
      add({ kind: 'error', question })
    } finally {
      busy.value = false
    }
  }

  async function ask(text) {
    const question = text.trim()
    if (!question || busy.value) return
    add({ kind: 'question', text: question })
    await request(question)
  }

  async function retry(message) {
    if (busy.value) return
    messages.value = messages.value.filter(({ id }) => id !== message.id)
    await request(message.question)
  }

  return { messages, busy, suggestions, showTopic, ask, retry }
}
