---
applyTo: "deploy/chart/**"
---

# Helm chart rules

Source: moved from the previous `AGENTS.md` "Code documentation".

- Document each configurable `values.yaml` property with a comment starting with its name.
- Put implementation notes in Helm template comments (`{{/* ... */}}`), not rendered YAML comments.
- Images are multi-arch (amd64/arm64) and run as non-root. Secrets are referenced, never inlined.

## References

- Helm values documentation: https://helm.sh/docs/chart_best_practices/values/
- Helm template comments: https://helm.sh/docs/chart_best_practices/templates/
- Path-specific instructions: https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions
