/**
 * Theme and component defaults.
 *
 * Shape from party/frontend/src/plugins/vuetify.js:11-59. Two colours here are
 * not decoration: `product` and `client` are read at runtime by the graph
 * canvas, so a node in the graph can never drift from the chip on the card.
 */
import { createVuetify } from 'vuetify'
import { el, en } from 'vuetify/locale'

const shared = {
  product: '#5B8DEF',
  client: '#8A94A6',
  success: '#2E9E6B',
  warning: '#D98324',
  error: '#C7453B',
  info: '#4A8FB8',
}

export const vuetify = createVuetify({
  locale: { locale: 'el', fallback: 'en', messages: { el, en } },
  theme: {
    defaultTheme: 'atelierDark',
    themes: {
      atelierDark: {
        dark: true,
        colors: { background: '#12141A', surface: '#1A1D25', primary: '#5B8DEF', ...shared },
      },
      atelierLight: {
        dark: false,
        colors: { background: '#F7F8FA', surface: '#FFFFFF', primary: '#2F6BD8', ...shared },
      },
    },
  },
  defaults: {
    VBtn: { rounded: 'lg', class: 'text-none' },
    VCard: { rounded: 'xl', elevation: 0 },
    VTextField: { variant: 'outlined', density: 'comfortable' },
    VSelect: { variant: 'outlined', density: 'comfortable' },
  },
})
