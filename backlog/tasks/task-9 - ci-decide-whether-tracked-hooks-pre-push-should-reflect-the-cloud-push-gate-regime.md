---
id: TASK-9
title: >-
  ci: decide whether tracked hooks/pre-push should reflect the cloud push-gate
  regime
status: Done
assignee: []
created_date: '2026-12-03T18:15:00Z'
updated_date: '2026-12-04T00:03:00Z'
labels:
  - ci
dependencies: []
priority: low
ordinal: 9000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Observed 2026-12-03 during cloud-suite adoption: the installed .git/hooks/pre-push on this machine was swapped to push-gate (the old hook kept as .git/hooks/pre-push.local-suite-retired-2026-12-03), but the TRACKED hooks/pre-push still runs ruff + mypy + the full pytest suite on every local push. That is still correct for public cloners (they have no push-gate or cloud suite), so it was deliberately left untouched in the adoption PR. Decision to make: keep it as-is and document that, or ship a generalized version (e.g. honor a PUSH_GATE=1 opt-in env). Trigger: next hooks/CI unit, or the first public contributor report about push friction. Filed at the deck session's request.

Decided 12-04: RETIRE. hooks/pre-push and scripts/install-hooks.sh are deleted (PR #63): the tracked hook served the pre-cloud-gate era, and the adoption swap made it obsolete on maintainer machines — keeping the installer risked a stray hooks/ file overwriting the machine-installed push-gate hook. The generalize option is ruled out: no public contributor has reported push friction, and public cloners lose nothing — their gate is CI on their PRs plus pre-commit at commit time, which docs/DEVELOPMENT.md and docs/TESTING.md now state explicitly.
<!-- SECTION:DESCRIPTION:END -->
