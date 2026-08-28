import { createApp } from 'vue'
import App from '@/App.vue'
import { i18n } from '@/plugins/i18n'
import { pinia } from '@/plugins/pinia'
import { vuetify } from '@/plugins/vuetify'
import { router } from '@/router'
import 'vuetify/styles'
import '@mdi/font/css/materialdesignicons.css'

createApp(App).use(pinia).use(router).use(i18n).use(vuetify).mount('#app')
