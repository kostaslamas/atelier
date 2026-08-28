#!/usr/bin/env node
/**
 * The file-size ceiling, enforced.
 *
 * Two numbers per file: code lines (blank and comment lines stripped) and total
 * lines. Long explanatory comments are welcome here, so a rule that counted them
 * would just be gamed. eslint's max-lines covers the code column in the editor;
 * this covers the total column, plus the rule that no directory holds more than
 * MAX_PER_DIR files - the direct antidote to 21 flat .vue files in one folder.
 */
import { readFileSync, readdirSync, statSync } from 'node:fs'
import { join, relative } from 'node:path'
import { walk, fail } from './_walk.mjs'

const ROOT = new URL('..', import.meta.url).pathname
const SRC = join(ROOT, 'src')
const MAX_PER_DIR = 12
const MAX_EXEMPTIONS = 3
const EXEMPT = /size-exempt:/

// Most specific prefix wins. [code, total]
const CEILINGS = [
  ['src/components/addons/fields', 60, 90],
  ['src/api/types', 400, 500],
  ['src/api/endpoints', 80, 120],
  ['src/views', 120, 170],
  ['src/components', 180, 250],
  ['src/composables', 120, 170],
  ['src/stores', 150, 210],
  ['src/lib', 150, 210],
  ['src', 200, 280],
]

/** Strip blank lines, // and /* *\/ and <!-- --> comments. */
function codeLines(text) {
  const stripped = text
    .replace(/\/\*[\s\S]*?\*\//g, '')
    .replace(/<!--[\s\S]*?-->/g, '')
    .split('\n')
    .filter((l) => l.trim() && !l.trim().startsWith('//'))
  return stripped.length
}

function ceilingFor(rel) {
  const hit = CEILINGS.filter(([p]) => rel.startsWith(p)).sort((a, b) => b[0].length - a[0].length)[0]
  return hit ? [hit[1], hit[2]] : [200, 280]
}

const problems = []
const exemptions = []

for (const file of walk(SRC, ['.vue', '.ts'])) {
  const rel = relative(ROOT, file)
  const text = readFileSync(file, 'utf8')
  if (EXEMPT.test(text.slice(0, 400))) {
    exemptions.push(rel)
    continue
  }
  const [maxCode, maxTotal] = ceilingFor(rel)
  const total = text.split('\n').length
  const code = codeLines(text)
  if (code > maxCode) problems.push(`${rel}: ${code} code lines, ceiling ${maxCode}`)
  else if (total > maxTotal) problems.push(`${rel}: ${total} total lines, ceiling ${maxTotal}`)
}

function countDirs(dir) {
  const entries = readdirSync(dir)
  const files = entries.filter((e) => !statSync(join(dir, e)).isDirectory())
  if (files.length > MAX_PER_DIR) {
    problems.push(`${relative(ROOT, dir)}/ holds ${files.length} files, limit ${MAX_PER_DIR} - add a sub-directory`)
  }
  for (const e of entries) {
    const full = join(dir, e)
    if (statSync(full).isDirectory() && e !== 'node_modules') countDirs(full)
  }
}
countDirs(SRC)

if (exemptions.length > MAX_EXEMPTIONS) {
  problems.push(`${exemptions.length} size exemptions, limit ${MAX_EXEMPTIONS}: ${exemptions.join(', ')}`)
}

if (problems.length) {
  fail(['check-size: over the ceiling.', ...problems.map((p) => `  ${p}`),
    '  Split the file, or add a `size-exempt: <reason>` comment near the top.'])
}
if (exemptions.length) console.log(`check-size: ok (${exemptions.length} exemption(s): ${exemptions.join(', ')})`)
else console.log('check-size: ok')
