#!/usr/bin/env node
/**
 * No non-ASCII text outside src/locales/.
 *
 * A Greek string typed straight into a template is a string that will never be
 * translated and never be found again. This is the rule that keeps i18n honest;
 * without it the locale files slowly become decoration.
 */
import { readFileSync } from 'node:fs'
import { join, relative } from 'node:path'
import { walk, fail } from './_walk.mjs'

const ROOT = new URL('..', import.meta.url).pathname
const NON_ASCII = /[^\x00-\x7F]/
const ALLOW = /i18n-ok/

const problems = []
for (const file of walk(join(ROOT, 'src'), ['.vue', '.ts'])) {
  const rel = relative(ROOT, file)
  if (rel.startsWith('src/locales')) continue
  readFileSync(file, 'utf8')
    .split('\n')
    .forEach((line, i) => {
      if (NON_ASCII.test(line) && !ALLOW.test(line)) problems.push(`${rel}:${i + 1}  ${line.trim().slice(0, 70)}`)
    })
}

if (problems.length) {
  fail(['check-strings: non-ASCII text found outside src/locales/.',
    ...problems.map((p) => `  ${p}`),
    '  Move it to a locale file and use t("..."), or mark the line `i18n-ok`.'])
}
console.log('check-strings: ok')
