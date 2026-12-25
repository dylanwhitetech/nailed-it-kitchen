# 0026: Plan local PostgreSQL major upgrades manually

## Status
Accepted

## Context
Compose persists browsing data across restarts. A major image bump can leave that data
unreadable, and CI tests its own PostgreSQL image independently of Compose.

## Decision
Keep both Compose databases on the same PostgreSQL major as CI and the Helm chart.
Exclude only major updates for the Compose `postgres` image from Dependabot.
This narrows the major update rule in [0014](0014-beta-dependency-and-security-checks.md).

## Consequences
- Review major upgrades alongside CI and chart compatibility, storage paths and data transfer.
- Use a fresh volume per major so the previous database remains available for recovery.
- Pull the floating `17-alpine` tag to receive maintenance releases.

## References
- [Local setup](../README.md#run--test-locally-docker)
- [Dependabot configuration](../.github/dependabot.yml)
- [PostgreSQL upgrades](https://www.postgresql.org/docs/17/upgrading.html)
