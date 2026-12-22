import { ref, watchEffect } from 'vue'
import { read, save } from '@/storage'

const saved = read('theme')
const theme = ref(['light', 'dark'].includes(saved)
  ? saved
  : window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')

watchEffect(() => { document.documentElement.dataset.theme = theme.value })

export function useTheme() {
  function toggleTheme() {
    theme.value = theme.value === 'dark' ? 'light' : 'dark'
    save('theme', theme.value)
  }
  return { theme, toggleTheme }
}
