#!/usr/bin/env node
/**
 * el and en are both base locales: neither may drift from the other.
 *
 * Shape taken from party/frontend/scripts/check-i18n.mjs, which already does
 * exactly this. Greek is the language the domain is thought in; English is what
 * makes the repo contributable. Letting either fall behind quietly is how a
 * project ends up bilingual in name only.
 */
import { readFileSync, existsSync } from 'node:fs'
import { join } from 'node:path'
import { fail } from './_walk.mjs'

const LOCALES = join(new URL('..', import.meta.url).pathname, 'src/locales')
const BASE = ['el', 'en']

const flatten = (obj, prefix = '') =>
  Object.entries(obj).flatMap(([k, v]) =>
    v && typeof v === 'object' && !Array.isArray(v)
      ? flatten(v, `${prefix}${k}.`)
      : [`${prefix}${k}`],
  )

const keys = {}
for (const loc of BASE) {
  const path = join(LOCALES, `${loc}.json`)
  if (!existsSync(path)) fail([`check-i18n: missing ${loc}.json`])
  keys[loc] = new Set(flatten(JSON.parse(readFileSync(path, 'utf8'))))
}

const problems = []
for (const a of BASE) {
  for (const b of BASE) {
    if (a === b) continue
    const missing = [...keys[a]].filter((k) => !keys[b].has(k))
    if (missing.length) problems.push(`${b}.json is missing ${missing.length}: ${missing.slice(0, 10).join(', ')}`)
  }
}

if (problems.length) fail(['check-i18n: locales have drifted.', ...problems.map((p) => `  ${p}`)])
console.log(`check-i18n: ok (${keys.el.size} keys in ${BASE.join(', ')})`)
