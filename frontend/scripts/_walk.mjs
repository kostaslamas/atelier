import { readdirSync, statSync } from 'node:fs'
import { join } from 'node:path'

/** Every file under `dir` matching one of `exts`, sorted, node_modules skipped. */
export function walk(dir, exts, out = []) {
  for (const name of readdirSync(dir).sort()) {
    if (name === 'node_modules' || name === 'dist' || name.startsWith('.')) continue
    const full = join(dir, name)
    if (statSync(full).isDirectory()) walk(full, exts, out)
    else if (exts.some((e) => name.endsWith(e))) out.push(full)
  }
  return out
}

export function fail(lines) {
  for (const line of lines) console.error(line)
  process.exit(1)
}
