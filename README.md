# Nailed It Kitchen

A simple recipe app: browse, search and read ingredients followed by cooking instructions.
The first usable release is the **beta**; advanced recipe grids and other extras come later.

**URL:** https://naileditkitchen.dylanlabs.dev (not live yet)

> **Status:** the beta application is built: browsing, keyword search, recipe pages, the
> paste/preview submission page, the recipe PR publisher, migrations/seed, recipe sync, the Helm
> chart and automated releases. The GitHub App publisher is verified. The site is not live yet:
> first production onboarding and a verified restore remain ([operations](docs/operations.md)).
> GitHub has one Beta delivery epic and a separate Post-beta backlog. Follow actual prerequisites
> and native issue dependencies, not legacy phase or sequence numbers.

## Team

- [@dylanwhitetech](https://github.com/dylanwhitetech)
- [@ArthurW2](https://github.com/ArthurW2), Principal Engineer (frontend)

Both of us own the whole repo (see `CODEOWNERS`). Issues are unassigned; pick any ready issue whose
actual prerequisites are complete.

> **Contributions:** this repo is public but does not accept outside issues or PRs.
> Recipe submissions go through the app's [submission page](docs/submissions.md) once its
> publishing and verification dependencies are configured; feedback is Post-beta. See
> [CONTRIBUTING.md](CONTRIBUTING.md) for the collaborator workflow.

## Architecture

```mermaid
flowchart LR
  U[User] --> CF[Cloudflare edge + Turnstile] --> T[cloudflared tunnel] --> NG[ingress-nginx]
  NG -->|/| WEB[web: nginx + React/Vite build]
  NG -->|/api| API[api: FastAPI]
  API --> PG[(Postgres via CloudNativePG)]
  API -->|validated submission + GitHub App| PR[PR adds one recipes/*.yaml file]
  PR --> CI[CI validates plain recipe schema] --> MERGE[human merge]
  MERGE --> BUNDLE[recipes-* bundle release] --> SYNC[recipe sync CronJob, every 5 min] --> PG
  MERGE --> REL[release-please + GHCR images + Helm chart] --> FLUX[Flux in k3s-infrastructure]
  FLUX --> SEED[ordered Alembic migration + recipe seed Job]
  PG -.nightly pg_dump.-> NFS[(ssd-nfs PVC)]
```

It runs on a 3-node Raspberry Pi 4 (arm64) k3s cluster managed with Flux in
[dylanwhitetech/k3s-infrastructure](https://github.com/dylanwhitetech/k3s-infrastructure).

## Decisions & why

| Area | Decision | Why |
|------|----------|-----|
| Frontend | React + Vite + TypeScript, Oxlint, Vitest | React is the most common UI library, so help and components are easy to find. Vite gives instant dev reloads and simple builds. TypeScript catches mistakes early. Oxlint and Vitest are fast and fit Vite. |
| Backend | FastAPI (Python 3.12), Ruff, pytest | Typed and fast, generates OpenAPI docs automatically, and Python keeps the API simple. Ruff and pytest are the standard fast lint/test tools. |
| Database | PostgreSQL via CloudNativePG, SQLAlchemy + Alembic | Store plain recipes and durable view counts with built-in keyword search. Later fields use ordinary migrations rather than speculative tables. |
| DB storage | `local-path` volume pinned to one node + nightly `pg_dump` to NFS | Running Postgres directly on NFS risks corruption. Local disk is safe and fast; the nightly dump on the NFS share is the backup. |
| Recipe format | Reviewed YAML: slug, title, ingredient text lines and ordered instruction text steps, plus optional plain-text source and notes ([format](docs/recipe-format.md)) | A small JSON Schema keeps storage, submissions and rendering consistent. No grid/DAG model in beta. |
| Recipe submissions | Paste template → editable preview → protected API → one recipe PR → CI → human merge | Deterministic parsing, no AI provider or intermediate issue. GitHub supplies review and history. |
| Popularity | Approximate detail-view counts in Postgres | Most-viewed on the landing page without accounts, visitor identities or a separate analytics service. |
| Accounts | None in beta; Turnstile, rate limits and server validation protect submissions | A small audience is not a security boundary. Ratings, comments and feedback forms are Post-beta. |
| Photos | Post-beta | Text-only recipes keep storage and moderation simple. |
| Containers | Docker Desktop for local dev; multi-arch (amd64/arm64) images on GHCR; k3s runs them with containerd | The same images run on laptops, in CI and on the Pis. Compose starts locally with one command. |
| Hosting | Helm chart → OCI on GHCR → Flux in k3s-infrastructure; Cloudflare Tunnel → ingress-nginx | GitOps: the cluster state is in git and every change is a reviewed PR. The tunnel avoids opening home ports and Cloudflare handles TLS. |
| GitHub from the API | GitHub App `naileditkitchen-bot` with Contents and Pull requests write (verified) | Short-lived repository-scoped tokens; the API never requests the extra Issues write grant. |
| Styling | Simple CSS, small React components and original NIK branding | Clean beta first; Arthur can restyle it later without a design-system dependency. |
| AI-first | `AGENTS.md` rules plus Copilot agents, skills and instructions in `.github/`; decisions in `guidance/` | Copilot follows the same rules as humans, and anyone can hand it an issue. |

## How recipe submission works

This beta flow is implemented ([recipe format](docs/recipe-format.md),
[recipe submissions](docs/submissions.md)); production use waits for the owner verification gates
in [operations](docs/operations.md#pause-or-resume-submissions):

1. Paste one recipe using the template below. Deterministic parsing produces an editable preview.
2. Confirm the preview after the form warns that the submission will be public on GitHub.
3. The server validates the recipe, verifies Turnstile, enforces per-client and aggregate rate limits,
   and uses `naileditkitchen-bot` to add one new recipe file in a PR. No intermediate issue or AI step.
4. CI validates the file as data; a CODEOWNER reviews and merges. Recipe PRs never merge automatically.
5. CI publishes the merged recipes as a versioned bundle release, and within about five minutes the
   chart's recipe sync verifies and applies it to Postgres. Recipes do not need an app release
   ([recipe sync](docs/deployment.md#recipe-sync)).

```text
Recipe title

Ingredients
- First ingredient
- Second ingredient

Instructions
1. First cooking instruction.
2. Second cooking instruction.
```

An optional `Source:` line after the title and an optional `Notes` section after the instructions
are also accepted.

The submission switch defaults on in the API and the Helm chart. Submissions stay unavailable
until Turnstile and GitHub publishing are configured. Disabling submissions leaves
browsing/search available; the server-side switch, not hiding the form, is what pauses them
([emergency disable](docs/operations.md#pause-or-resume-submissions)). Requests are
limited to 32 KiB and recipe content to 20,000 characters; text is validated, safely serialized and
rendered as text, never executed. Malformed or ambiguous recipes must be corrected rather than
guessed at. Human review still matters.

## Beta scope

**In:** clean mobile-friendly UI and NIK logo, most-viewed section, paginated A-Z browsing, keyword
search across title/ingredients/instructions, plain recipe pages, protected recipe PR submissions,
durable Postgres data, repeatable release/deployment, backups and a verified restore.

**Post-beta:** grid/DAG recipes, tags and richer metadata/filtering, semantic search, ratings,
"I made this", feedback forms, visual polish/design systems, accounts, photos, comments, servings
scaling, print view and AI conversion. Optional Copilot tooling does not block beta.

## Run & test locally (Docker)

**Do this before every push.** Run commands from the repository root. Docker provides Python
and Node for the checks below; host installations are optional.

**Upgrading from PostgreSQL 16?** Stop the old stack with `docker compose down` before
switching. PostgreSQL 17 starts with a fresh `postgres-17-data` volume and seeds the reviewed
recipes. The old `postgres-data` volume stays intact. Local changes such as view counts do
not transfer automatically. To keep them, [dump the old database and restore it](https://www.postgresql.org/docs/17/upgrading.html#UPGRADING-VIA-PGDUMP)
into an empty PostgreSQL 17 database before starting the API. Start only the new database
with `docker compose up -d --wait db` for the restore. Keep the old volume until verified.

1. Install and start **Docker Desktop**. Check it works: `docker compose version`.
2. Copy `.env.example` to `.env`: `cp .env.example .env` (PowerShell:
   `Copy-Item .env.example .env`). The supplied values are disposable local credentials and
   official Turnstile test keys. No GitHub credentials are needed, so publishing stays unavailable.
3. Start everything: `docker compose up --build`
   - Web: http://localhost:8080
   - API: http://localhost:8000 (docs at http://localhost:8000/api/docs)
   - Postgres: `localhost:5432`
4. In a second terminal, check the frontend-origin API:
   `curl --fail http://localhost:8080/api/healthz` and
   `curl --fail http://localhost:8080/api/readyz` (PowerShell: use `curl.exe`).
   Both return `{"status":"ok"}`. Inspect seeded recipes:
   `docker compose exec db psql -U nik -d nik -c "SELECT slug, title FROM recipes ORDER BY slug;"`
   (substitute your `.env` user/database if changed). Reviewed recipes are stored in Postgres;
   use `curl --fail http://localhost:8080/api/recipes` to browse the API. See
   [backend](docs/backend.md) for browsing and search.
5. Run backend lint, format, tests (including real migrations/seed and recipe validation):
   `docker compose --profile checks run --build --rm backend-checks`.
   Run frontend lint, type check, tests and production build:
   `docker compose --profile checks run --build --rm frontend-checks`.
   Backend tests use a separate disposable database, not browsing data.
   Native alternatives are in [backend](docs/backend.md), [frontend](docs/frontend.md) and
   [recipe](docs/recipe-format.md#validate-recipes-locally) docs. [CI](docs/ci.md) runs
   checks on every pull request and lists their local equivalents. Agents follow the
   `local-validate` skill to pick and run the checks for a change.
6. Stop while retaining data: `docker compose --profile checks down`.
   Start again with `docker compose up --build`; migrations and seed rerun idempotently,
   retaining recipe identity and view counts.
7. Reset: `docker compose --profile checks down -v` (deletes local volumes and their data).
   `docker compose down -v` also resets the app database when no check services are running.
   Start again with `docker compose up --build` for a fresh migration and seed.

Postgres must be healthy before API startup. Each API start runs
`python -m backend.app.manage` before starting Uvicorn; migration or seed failure exits nonzero
and prevents the web service starting. Inspect failures with `docker compose logs api db`.
For background startup use `docker compose up --build --wait` (waits for all health checks).
Ports bind only to loopback; ensure 8080, 8000 and 5432 are free. Compose mounts a local-only
nginx config to proxy `/api` through the web origin; the production image still leaves `/api`
to ingress. Do not use these local credentials or Compose configuration for deployment.

## AI-first workflow

Everything Copilot needs is in the repo, so it works the same in VS Code, the GitHub Copilot app,
the Copilot CLI and the Copilot cloud agent on GitHub.

| File | What it does |
|------|--------------|
| `AGENTS.md` | Short router: task → agent/skill/guidance, plus hard rules. `.github/copilot-instructions.md` points to it. |
| `guidance/` | Lasting decisions (architecture, stack, deployment). Check before new work; update in the same PR. |
| `.github/instructions/*.instructions.md` | Rules for certain paths: backend, frontend, Helm chart, engineering standards, code review, agentic structure, Copilot authoring. |
| `.github/agents/naileditkitchen-main.agent.md` | **Main (development) agent: select it for each session.** Plans, implements, and delegates. |
| `.github/agents/naileditkitchen-test.agent.md` | Tests and verifies development changes, usually in a separate session. |
| `.github/agents/naileditkitchen-deploy.agent.md` | Local deployment for testing; production releases via promotion PRs to k3s-infrastructure, with read-only rollout checks. |
| `.github/skills/local-validate/` | Picks and runs the local checks for the changed paths, including Docker and Windows notes. |
| `.github/skills/release-promote/` | Release and GitOps promotion steps, linking the k3s-infrastructure promotion contract. |
| `.github/skills/session-handoff/` | Hands work to the test or deploy agent, sends revisions, and checks that parallel work composes. |
| `.github/skills/kickoff-batch/` | Creates child sessions as few batched assignments that inherit the selected model baseline, with bounded escalation. |
| `.github/skills/child-report/` | One final handoff per child session, no progress messages. |
| `.github/skills/recipe-import/` | Bulk recipe import and removal with `scripts/import_recipes.py`. |
| `.github/skills/pr-status/` | PR, review-thread and release status with `scripts/pr_status.py` and `scripts/release_verify.py`. |
| `.github/skills/gh-issue-drafter/` | Drafts from the target repo's actual issue form and reconciles labels, epics, dependencies, and Project fields. |
| `.github/skills/gh-pr-drafter/` | Issue-prefixed branch/PR names, Conventional Commit messages, and the PR template. |
| `.github/skills/visual-explanation/` | Explains a topic with a concise visual or focused, accessible HTML artifact. |
| `.github/skills/field-notes/` | Records agentic learnings/blockers in the session folder (never the repo) for a curator. |
| `.github/skills/copilot-authoring/` | Standards and the "where does this go" table for agents, skills, instructions and templates, plus the resource catalogue `references.md`. |
| `scripts/check_agentic_structure.py` | CI checks required agent/skill frontmatter, guidance Status, and resolvable paths; reports optional size and workflow-structure recommendations. |

Code review uses the built-in Copilot code review on GitHub, guided by
`.github/instructions/code-review.instructions.md`.

Engineering standards and code-documentation rules (Google-style Python docstrings, TSDoc for
reusable TypeScript/React APIs, intentional FastAPI/Helm documentation) live in the path-specific
`.github/instructions/` files. Git conventions live in the `gh-pr-drafter` skill.
Branch names use `<type>/<issue-number>-<short-hyphenated-description>`
(e.g. `feat/1234-add-feature-x`), with only `feat`, `fix`, `cicd`, or `chore`.
Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).
Existing session-managed branches are not renamed. PR titles are free-form; a merge cuts a
release only when its title starts with `feat:` or `fix:` ([releases](docs/releases.md#versions)).

### Selecting the main agent

No automatic repository default for `naileditkitchen-main` has been established. The agent sets
`disable-model-invocation: true` to prevent automatic selection by Copilot in the cloud. Select it
per session on a supported surface:

| Surface | How |
|---------|-----|
| GitHub Copilot app | Agent picker in the prompt box, or type `/agent` and choose `naileditkitchen-main`. |
| Copilot CLI | `copilot --agent naileditkitchen-main`, or `/agent` inside a session. |
| VS Code | Agent dropdown in Copilot Chat. |
| Cloud agent on GitHub.com | Pick it from the agent dropdown in the agents panel/tab, or when assigning an issue to Copilot (only after the file is on the default branch). |

**New to agentic work? Try this:**

1. **VS Code:** open the repo, open Copilot Chat, pick **naileditkitchen-main** from the agent dropdown, and say
   "Work on issue #<n>". It reads the issue and guidance, writes code, and delegates tests to `naileditkitchen-test`.
2. **GitHub Copilot app / CLI:** open the repo, select the `naileditkitchen-main` agent (`/agent`), and give it the issue.
3. **Cloud agent on GitHub:** on an issue marked `Copilot-ready? yes`, assign it to **Copilot** and pick `naileditkitchen-main`. It opens a PR for you to review.
4. Always review the PR yourself. Copilot code review also comments automatically.
## Repo layout

Currently present:

```text
frontend/        React/Vite web app and its nginx image (see docs/frontend.md)
backend/         FastAPI, migrations, recipe seeder and API image (see docs/backend.md)
compose.yaml     Local web/API/Postgres stack and opt-in checks
recipes/*.yaml   Reviewed plain-text recipes (docs/recipe-format.md)
recipes/schema/  Recipe JSON Schema; recipes/validate.py validates and extracts
recipes/source/  Original recipes used as test fixtures
deploy/chart/    Helm chart and its kind smoke test (see docs/deployment.md)
docs/            Contributor, CI, deployment, operations, releases and recipe format
guidance/        Lasting decisions (one record per decision)
.github/         Copilot agents, skills, instructions, templates, workflows
```

## Related repos

- [dylanwhitetech/k3s-infrastructure](https://github.com/dylanwhitetech/k3s-infrastructure): cluster, Flux, Cloudflare Tunnel, CloudNativePG, secrets
