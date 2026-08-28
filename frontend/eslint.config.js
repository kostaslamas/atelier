import js from '@eslint/js'
import pluginVue from 'eslint-plugin-vue'
import tseslint from 'typescript-eslint'

/** Per-glob max-lines mirrors scripts/check-size.mjs, minus the total column. */
const ceiling = (files, max) => ({
  files,
  rules: { 'max-lines': ['error', { max, skipBlankLines: true, skipComments: true }] },
})

export default [
  { ignores: ['dist/**', 'node_modules/**', 'dev-dist/**'] },
  js.configs.recommended,
  ...tseslint.configs.recommended,
  ...pluginVue.configs['flat/recommended'],
  {
    files: ['**/*.vue'],
    languageOptions: { parserOptions: { parser: tseslint.parser } },
  },
  {
    // Build scripts are Node programs, not browser modules.
    files: ['scripts/**/*.mjs', 'vite.config.ts', 'eslint.config.js'],
    languageOptions: { globals: { console: 'readonly', process: 'readonly', URL: 'readonly' } },
    rules: { 'no-control-regex': 'off' },
  },
  ceiling(['src/views/**/*.vue'], 120),
  ceiling(['src/components/addons/fields/*.vue'], 60),
  ceiling(['src/components/**/*.vue'], 180),
  ceiling(['src/composables/*.ts'], 120),
  ceiling(['src/stores/*.ts'], 150),
  ceiling(['src/api/endpoints/*.ts'], 80),
  {
    rules: {
      'vue/multi-word-component-names': 'off',
      // Formatting opinions belong to a formatter, not to review noise.
      'vue/singleline-html-element-content-newline': 'off',
      'vue/max-attributes-per-line': 'off',
      '@typescript-eslint/consistent-type-imports': 'error',
    },
  },
]
