---
applyTo: "backend/**"
---

# Backend rules (Python, FastAPI, migrations)

Source: moved from the previous `AGENTS.md` "Code documentation" and "Engineering standards".

- Google-style docstrings and PEP 257 for public modules, classes, functions, and non-obvious
  contracts (summary plus applicable `Args`, `Returns`/`Yields`, `Raises`). Explain behavior,
  constraints, and side effects; do not repeat type annotations or document trivial code.
- FastAPI endpoint docstrings become OpenAPI descriptions: describe purpose and public behavior
  for API consumers; no internals or secrets.
- Public write endpoints need Cloudflare Turnstile and rate limiting; validate all public input
  on the server.
- Database changes go through Alembic migrations with a working downgrade. In SQL and migrations,
  comment only non-obvious constraints, transformations, or rollback assumptions.
- Validate with the repo venv (`backend/requirements-dev.txt`), not global Python.

## References

- Google Python docstrings: https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings
- PEP 257: https://peps.python.org/pep-0257/
- FastAPI docstring descriptions: https://fastapi.tiangolo.com/tutorial/path-operation-configuration/#description-from-docstring
- Path-specific instructions: https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions
