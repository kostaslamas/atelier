# atelier

Manage the sites you build — projects, their hierarchy, and their secrets in the
vault of *your* choice.

Built for the person who runs a handful of client sites and one or two products
of their own, and who currently keeps the important parts in a markdown file and
in their head: which site hangs off which product, when the domain expires, and
where that SSH key was last sent.

Three ways in: a Vue UI, a REST API, and an **MCP server**, so an agent can take
a project from the first conversation to a working deploy.

> **Status: milestone 0.** The skeleton, the guardrails, and the tests that keep
> them honest. Nothing user-facing works yet. See [the build order](#build-order).

## The one rule

**atelier never stores a secret value.** It stores *references* — `bw://clients/
rainbowsplash/hostinger-ssh-deploy#password` — and it reads the value from your
vault only at the moment it needs it, using a credential you supply for that one
action. The value goes to its destination and is gone.

A corollary that shapes the whole API: there is no endpoint and no MCP tool that
returns a secret value to its caller. atelier *delivers* secrets; it does not
*hand them back*. An agent that could ask for a value would put that value into
an LLM context and from there into somebody's logs.

## What it does

- **Projects as a tree.** A product like `topartaki`, and under it the client
  sites built on its API. Own products and client work are distinguishable at a
  glance, and in greyscale.
- **Secret references, with destinations.** One secret, many places it was sent —
  a GitHub Actions secret, a `.env`, a systemd `EnvironmentFile`. Rotate it and
  atelier tells you exactly which destinations went stale.
- **Deliberate absence is a fact, not a blank.** "The client uses delegated
  access; there is no separate password" is a record with a reason, visually
  distinct from "we never wrote this down". At handover time that difference is
  the whole ballgame.
- **Expiries.** Domains, hosting, certificates, and secret rotation in one feed —
  including an *unknown expiry* lane, because a date nobody filled in is a risk,
  not a zero.
- **An audit log that is evidence.** Hash-chained, append-only, never a value.
  When an agent acts on a human's approval, one row names both.

## Extending it: addons

Three categories — `vault`, `repo`, `deploy`. An addon is a folder with an
`addon.json` and one class:

```json
{ "manifest_version": 1, "name": "bitwarden", "category": "vault",
  "label": "Bitwarden", "api_version": 1, "entrypoint": "addon:BitwardenVault",
  "scheme": "bw", "capabilities": ["read", "write", "create_folder"] }
```

An addon never raises and never prompts; it returns an `AddonResult` carrying a
closed `ErrorKind` and a structured `Remediation`, so the UI can draw the right
button — *Unlock vault*, *Grant scope*, *Install `bw`* — without knowing anything
about your backend.

### Addons are trusted code

An addon runs **inside the API process**. It can reach the database session, the
encryption key, and the unlock store through the interpreter. Manifest
validation checks shape, not intent.

Treat an addon at the same trust level as the app itself. The drop-in directory
is disabled unless you set `ATELIER_ADDON_DIR_ENABLED=1`, `ATELIER_ADDON_PATH` is
empty by default, world-writable addon directories are refused, and there will
never be an "install from URL" button.

## Requirements

Postgres 16+, Python 3.12+, Node 20+. **Postgres is not optional**: row-level
security is load-bearing for tenant isolation and SQLite has none.

## Development

```sh
docker compose up -d db

cd backend
uv sync --extra dev
export DATABASE_URL=postgresql+asyncpg://atelier:atelier@localhost:5432/atelier
uv run ruff check . && uv run pytest -q
uv run uvicorn app.main:app --port 8000
# -> http://127.0.0.1:8000/api/v1/health

cd ../frontend
npm install
npm run verify     # typecheck, lint, and three guards - see below
npm run dev
```

Enable the secret-blocking commit hook once per clone:

```sh
git config core.hooksPath .githooks
```

### The guards

Small files are a stated requirement, and good intentions do not keep a codebase
small — a neighbouring project's `main.py` reached 2652 lines one reasonable
commit at a time. So the limits are tests:

| Guard | Enforces |
|---|---|
| `backend/tests/test_file_sizes.py` | No file in `app/` over 200 code lines (models 180, routers 150) |
| `backend/tests/test_no_raw_select.py` | Queries only in `app/repositories/`, where the tenant filter is applied — parsed from the AST, so prose about `select()` is fine |
| `frontend/scripts/check-size.mjs` | Per-glob line ceilings, and no more than 12 files per directory |
| `frontend/scripts/check-i18n.mjs` | `el` and `en` never drift from each other |
| `frontend/scripts/check-strings.mjs` | No non-ASCII text outside `src/locales/` |

Comments are not counted. Long explanatory comments are the point of this
codebase; a rule that punished them would only be gamed.

Each guard has a documented escape hatch (`# size-exempt:`, `# raw-select-ok`,
`i18n-ok`), and the size guards fail if exemptions accumulate.

## Build order

| | Milestone | State |
|---|---|---|
| 0 | Skeleton, guardrails, `/health` | **done** |
| 1 | Identity, tenancy, row-level security, published `openapi.json` | |
| 2 | Project tree (adjacency + closure), journal, resources | |
| 3 | Addon framework, conformance kit, `vault_local`, `repo_none` | |
| 4 | Vaults and on-demand reads: Bitwarden, 1Password, unlock sessions | |
| 5 | Destinations, sync state, hash-chained audit | |
| 6 | Provisioning pipeline with resume and compensation | |
| 7 | Expiries and reminders | |
| 8 | Handover, dossier export, markdown importer | |
| 9 | MCP server | |
| 10 | Graph view | |
| 11 | Remaining addons, hardening | |

## Licence

MIT. See [LICENSE](LICENSE).
