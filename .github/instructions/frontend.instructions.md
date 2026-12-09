---
applyTo: "frontend/**"
---

# Frontend rules (TypeScript, React)

Source: moved from the previous `AGENTS.md` "Code documentation".

- Use TSDoc `/** ... */` for reusable exported components, hooks, utilities, and non-obvious props
  (semantics, defaults, units, constraints, side effects). Keep types in TypeScript, not JSDoc.
- No boilerplate docs on trivial components. Keep styling simple and easy to restyle
  ([guidance/0013](../../guidance/0013-simple-beta-frontend.md)).

## References

- TSDoc: https://tsdoc.org/
- Path-specific instructions: https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions
