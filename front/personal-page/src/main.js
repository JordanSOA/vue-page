import { createApp } from 'vue'
import '@fontsource-variable/archivo/standard.css'
import App from './App.vue'
import { i18n } from './i18n'
import './styles.css'

createApp(App).use(i18n).mount('#app')
