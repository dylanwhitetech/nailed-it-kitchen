---
applyTo: "backend/**,frontend/**,recipes/**,deploy/**,scripts/**,compose.yaml,.github/workflows/**"
---

# Engineering rules for code and configuration

Source: moved from the previous `AGENTS.md` "Engineering standards".

- Keep changes scoped to one concern and reversible; reuse existing patterns and helpers. Prefer
  KISS, DRY, and YAGNI; avoid speculative abstractions and shared mutable state.
- Preserve existing contracts unless intentionally changing them; update user and operator docs
  with the behavior. Official docs must not reference specific issues.
- Handle errors explicitly with useful context; no broad catch-alls, silent failures, or
  success-shaped fallbacks.
- Add the smallest tests that fail without the change. Update dependencies only in focused
  security or compatibility work.
- Images are multi-arch (amd64/arm64) and run as non-root.
- Never hand-edit generated recipe data. Judge recipe completeness (amounts, methods) separately
  from preparation status; keep source fixtures in `recipes/source/` verbatim, and keep "not
  recorded" distinct from "has none".
- Comment only code that needs clarification.

## References

- Path-specific instructions: https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions
