/**
 * A store must never hold a credential.
 *
 * Pinia state is a reactive proxy: visible in devtools, observable by any
 * watcher, and it survives navigation. The one place a vault passphrase is
 * allowed to live is a closure inside useUnlock.ts. This plugin makes the rule
 * fail loudly in development instead of quietly in production.
 */
import { createPinia } from 'pinia'
import type { PiniaPluginContext } from 'pinia'

const FORBIDDEN = /pass|passphrase|master|secretvalue|credential/i

function guard({ store }: PiniaPluginContext): void {
  store.$subscribe((_mutation, state) => {
    for (const key of Object.keys(state as object)) {
      if (FORBIDDEN.test(key)) {
        throw new Error(
          `store "${store.$id}" holds a key named "${key}". ` +
            'Credentials never live in a store - see src/composables/useUnlock.ts.',
        )
      }
    }
  })
}

export const pinia = createPinia()
if (import.meta.env.DEV) pinia.use(guard)
