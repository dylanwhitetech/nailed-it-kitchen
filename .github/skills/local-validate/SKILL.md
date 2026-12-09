---
name: local-validate
description: "Selects and runs the local checks for a Nailed It Kitchen change (Docker Compose checks, native venv/npm checks, recipe validation, agentic-structure check) and runs the stack locally for testing, then reports each command with its result. Use before pushing, when verifying a change, or for a local deployment."
---

# Local validate

Source: written from scratch; consolidates the previous `AGENTS.md` local-environment notes and
the test agent's commands. Procedures stay in their documented homes and are linked, not copied.

## Inputs

- The checkout path and the changed files: `git diff --name-only origin/main...HEAD` plus
  uncommitted changes.
- Whether a running local stack is wanted (local deployment or end-to-end check).

## Steps

1. Select checks from the changed paths; run the narrowest set, widening only on failure:

   | Changed | Run |
   | --- | --- |
   | `backend/**` | Compose `backend-checks` ([README step 5](../../../README.md#run--test-locally-docker)) or the native backend commands in [CI docs](../../../docs/ci.md#run-the-same-checks-locally) |
   | `frontend/**` | Compose `frontend-checks`, or native `npm run lint`, `npm test`, `npm run build` in `frontend/` |
   | `recipes/**` | Recipe validation and tests ([recipe format](../../../docs/recipe-format.md#validate-recipes-locally)) |
   | `compose.yaml` | `docker compose --profile checks config --quiet`, then the stack with health endpoints (step 2) and both Compose check services ([README step 5](../../../README.md#run--test-locally-docker)) |
   | `Dockerfile`s | Multi-arch `docker buildx build` ([CI docs](../../../docs/ci.md#run-the-same-checks-locally)) |
   | `AGENTS.md`, `.github/**`, `guidance/**`, `docs/**` | `python scripts/check_agentic_structure.py` and the LF check below |
   | `scripts/check_agentic_structure.py` | Also `python -m unittest discover -s scripts -p 'test_check_agentic_structure.py'` |

2. For a local deployment or end-to-end check, follow
   [README "Run & test locally (Docker)"](../../../README.md#run--test-locally-docker) steps 1–4
   and confirm both health endpoints return `{"status":"ok"}`. Stop with step 6 unless asked to
   reset; step 7 deletes local data.
3. Windows and environment notes:
   - Check the working-tree bytes (not git index state or `core.autocrlf`, e.g. `git ls-files --eol`
     showing `i/lf w/crlf`) of every touched file, including files Git wrote during a merge from
     `main`; normalize to LF, then re-run validation.
   - Quote `^{tree}` and `^{commit}` in PowerShell (unquoted `<sha>^{commit}` makes `git cat-file`
     report an unknown switch). Commit multi-line messages with `git commit -F <temp-file>` (`-F -`
     plus a here-string is parsed as a pathspec). `Set-Content -NoNewline` may be unavailable in
     Windows PowerShell; write LF files with the edit tool or Python.
   - Run venv tools as `& .\.venv\Scripts\python ...` from the active checkout with
     `backend/requirements-dev.txt` installed, never global Python.
   - Syntax-check the Compose nginx config alone with
     `docker run --rm --add-host=api:127.0.0.1 --mount ... nginx -t`.
   - Never run Compose teardown in parallel with checks that share a `COMPOSE_PROJECT_NAME`; use a
     separate project name.
   - In a non-root check image, point tool caches (`RUFF_CACHE_DIR`, pytest `cache_dir`) at `/tmp`
     and normalize copied Python file permissions to 644 rather than disabling EXE002.
   - Derive catalog-wide test expectations from validated fixtures, not hardcoded recipe counts.
4. Record every command exactly as run with its exit status.

## Output

A report that leads with pass or fail, then each exact command with its result, then each
relevant check not run and why (for example, Docker unavailable).

## Check

`pass` only when every selected command exited 0 and every unrun relevant check is named with a
reason. Never report an unrun check as passed.

## References

- About agent skills: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
- Docker Compose profiles: https://docs.docker.com/compose/how-tos/profiles/
