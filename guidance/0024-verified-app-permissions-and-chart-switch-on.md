# 0024: Verified App permissions and chart submission switch on

## Status
Accepted

## Context
[0012](0012-beta-recipe-pr-permissions.md) required owner approval of Contents and Pull requests
write and a real verification PR before production submissions. On 2026-12-09 the App reported
Contents, Pull requests and Issues write with Metadata read, and the publisher opened a benign
recipe-only PR that was closed unmerged and its branch deleted.
[0021](0021-default-on-submission-switch.md) left the Helm chart defaulting the switch to `false`
until the chart owner confirmed the change. The owner, the only user, decided submissions start
on and accepts the extra Issues write grant for now.

## Decision
Record the 0012 permission gate as met. Keep the 0012 capability contract: the publisher requests
only Contents and Pull requests write for this repository and never merges. Keep Issues write
for now by owner choice; removing it is optional cleanup after checking consumers.

Supersede the chart-default consequence of 0021: the chart defaults `submissions.enabled` to
`true`, matching the API. All 0015 and 0021 protections remain: missing Turnstile or publisher
configuration keeps submissions unavailable, and `false` pauses them.

## Consequences
- Production accepts submissions once Turnstile and the GitHub App secrets are configured; no
  separate switch PR is needed.
- An explicit `false` in deployment values remains the emergency pause.
- The App holds one unused permission (Issues write) until it is removed.
- Production onboarding and restore verification remain separate launch gates.

## References
- [Recipe PR permissions](0012-beta-recipe-pr-permissions.md)
- [Default-on switch](0021-default-on-submission-switch.md)
- [GitHub App](../docs/github-app.md)
- [Operations](../docs/operations.md#pause-or-resume-submissions)
