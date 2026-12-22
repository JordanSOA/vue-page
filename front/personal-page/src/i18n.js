import { createI18n } from 'vue-i18n'
import en from './locales/en.json'
import fr from './locales/fr.json'
import { read, save } from './storage'

const saved = read('lang')
const browser = navigator.language?.startsWith('fr') ? 'fr' : 'en'

export const i18n = createI18n({
  legacy: false,
  locale: ['en', 'fr'].includes(saved) ? saved : browser,
  fallbackLocale: 'en',
  messages: { en, fr }
})

document.documentElement.lang = i18n.global.locale.value

export function setLocale(lang) {
  i18n.global.locale.value = lang
  document.documentElement.lang = lang
  save('lang', lang)
}
