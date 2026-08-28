/**
 * el is the language the domain is thought in; en is what makes the repo
 * contributable. check-i18n.mjs fails the build if either falls behind.
 */
import { createI18n } from 'vue-i18n'
import el from '@/locales/el.json'
import en from '@/locales/en.json'

const STORAGE_KEY = 'atelier.locale'

function initialLocale(): 'el' | 'en' {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved === 'el' || saved === 'en') return saved
  } catch {
    // A private window or blocked site data is not an error worth surfacing.
  }
  return navigator.language?.startsWith('el') ? 'el' : 'en'
}

export const i18n = createI18n({
  legacy: false,
  locale: initialLocale(),
  fallbackLocale: 'en',
  messages: { el, en },
})

export function setLocale(locale: 'el' | 'en'): void {
  i18n.global.locale.value = locale
  document.documentElement.lang = locale
  try {
    localStorage.setItem(STORAGE_KEY, locale)
  } catch {
    // Remembering the choice is a convenience, not a requirement.
  }
}
