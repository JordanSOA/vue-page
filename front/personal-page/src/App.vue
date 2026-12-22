<script setup>
import ChatComposer from './components/ChatComposer.vue'
import ChatHeader from './components/ChatHeader.vue'
import ChatLog from './components/ChatLog.vue'
import ProfilePanel from './components/ProfilePanel.vue'
import { useChat } from './composables/useChat'

const { messages, busy, suggestions, showTopic, ask, retry } = useChat()
</script>

<template>
  <div class="layout">
    <ProfilePanel />
    <main class="chat">
      <ChatHeader />
      <ChatLog :messages="messages" :busy="busy" @retry="retry" />
      <ChatComposer :suggestions="suggestions" :busy="busy" @topic="showTopic" @ask="ask" />
    </main>
  </div>
</template>

<style scoped>
.layout { display: flex; height: 100vh; height: 100dvh; }
.chat { flex: 1; min-width: 0; min-height: 0; display: flex; flex-direction: column; }
@media (max-width: 820px) { .layout { flex-direction: column; } }
</style>
