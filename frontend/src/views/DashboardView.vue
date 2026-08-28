<script setup lang="ts">
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
</script>

<template>
  <v-container>
    <h1 class="text-h5 mb-2">{{ t('nav.dashboard') }}</h1>
    <p class="text-medium-emphasis">{{ t('app.tagline') }}</p>
  </v-container>
</template>
