// Facts that do not change with the language. Texts live in src/locales.
export const LINKEDIN = 'https://linkedin.com/in/jordan-soares-dev-web'
export const GITHUB = 'https://github.com/JordanSOA'
export const EMAIL = 'jordaan.soares@gmail.com'
export const PROJECT_DEMO = 'https://storage.googleapis.com/webdev_bucket/GotHoops%20-%20Light%20Demo.mp4'

export const CV = {
  en: 'https://storage.googleapis.com/webdev_bucket/23CVEN.pdf',
  fr: 'https://storage.googleapis.com/webdev_bucket/23CVFR.pdf'
}

// Each id has its texts under "timeline.<id>" in the locale files.
export const TIMELINE = [
  { id: 'start', url: 'https://simplon.co/formation/developpeur-web-et-web-mobile/11' },
  { id: 'renaultDigital', url: LINKEDIN },
  { id: 'graduated', url: PROJECT_DEMO },
  { id: 'engie', url: 'https://particuliers.engie.fr/changement-fournisseur/meteo-systeme-electrique.html' },
  { id: 'renault', url: 'https://www.simplicite.fr/' }
]

export const SKILLS = [
  { id: 'back', items: ['Java', 'Node.js', 'SQL'] },
  { id: 'front', items: ['React', 'Angular', 'Vue', 'Vuetify', 'TypeScript', 'JavaScript', 'HTML', 'CSS', 'Material Design'] },
  { id: 'tools', items: ['GitHub', 'Jira'] }
]

// Practices are translated, so they are listed by locale key.
export const PRACTICES = ['rest', 'mvc', 'testing', 'agile', 'cicd']

// Questions answered from this file, without calling the AI.
export const TOPICS = ['work', 'skills', 'project', 'contact']
