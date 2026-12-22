import { expect, it } from 'vitest'
import en from '@/locales/en.json'
import fr from '@/locales/fr.json'

const keys = (value, path = '') => typeof value === 'object'
  ? Object.entries(value).flatMap(([key, child]) => keys(child, `${path}.${key}`))
  : [path]

it('has the same texts in English and French', () => {
  expect(keys(fr)).toEqual(keys(en))
})
