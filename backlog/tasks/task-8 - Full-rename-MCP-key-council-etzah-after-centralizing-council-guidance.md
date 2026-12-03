---
id: TASK-8
title: 'Full rename: MCP key council -> etzah, after centralizing council guidance'
status: To Do
assignee: []
created_date: '2026-11-29T20:03:00Z'
updated_date: '2026-12-03T21:54:00Z'
labels: []
dependencies: []
priority: low
ordinal: 8000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Lila 11-29: low priority, not urgent; follows TASK-7 (product name). Measured 11-29 (git grep -c 'mcp__council', positive control seyag skills/council/SKILL.md): council-mcp-server 5 files/39 lines, seyag 3/20, deck-platform 5/7, tzurot 3/3, machloket 0; ~/.claude/settings.json 1 line, ~/.claude/CLAUDE.md 2 lines (needs her yes), memory 0. Step 1 (Lila: 'we should be centralizing guidance on how to use Council anyway'): make the seyag:council skill the one home for usage guidance and point the deck-platform/tzurot/CLAUDE.md copies at it instead of repeating tool calls. Step 2: switch the ~/.claude.json server key to etzah and update the remaining mcp__council__ references + permission entries in one pass; re-grep for mcp__council after.

Post-TASK-7 re-measure 12-03 (PR #52 merged as 155bcff; git grep -c 'mcp__council' in etzah-mcp-server): CLAUDE.md 28, README.md 5, docs/BUILD_YOUR_OWN_MCP_SERVER.md 4, .claude/settings.json 1, backlog/tasks 2 as measured at PR #52's merge (pre-note; this note adds one matching line, so after the note the grep returns 3) — act on these counts, not the 11-29 ones. council-keys: TASK-7 kept it verbatim everywhere (src/etzah/credentials.py, scripts/set-secret.sh:26 CRED_NAME, its test assertion); renaming it forces TPM re-encryption (set-secret.sh re-run per key) — TASK-8 decides and executes either way in the same pass. claude-review on PR #52, finding 4: a fresh install now registers as etzah (scripts/install.sh:78 prints claude mcp add etzah) so its tools are mcp__etzah__*, while the permission entry still allows mcp__council__* — step 2's one-pass switch covers exactly this. Finding 3: the keyless/manager-failed errors in src/etzah/main.py:326,333 say 'reconnect etzah' while the live key is still council — transitional until step 2 lands, no action before it. Finding 5: CLAUDE.md's delegation section still says 'Not adopted yet: cloud units (no cloud step-0 script exists...)' — false since 416ef56 adopted the cloud suite; fix the line while TASK-8 edits CLAUDE.md anyway. Status note 12-03: the ~/.claude.json machine-side switch is a Lila-yes step via Deck; TASK-7's folder move (rename-recovery) precedes or accompanies this task's machine-side half. Versioning 12-03: this task's completing PR carries the version bump and turns the CHANGELOG [Unreleased] block into its dated entry (seyag:versioning: the completing PR carries the bump; step 2's registration-key switch is semver-major). Measured: setup.py:10 is 4.0.0, the CHANGELOG has no 4.0.0 entry, and its dated history stops at 2.0.0 (2025-06-10) — the whole v3/v4 era sits under [Unreleased]; git tag -l and gh release list are both empty, so the CHANGELOG's tag compare links are dead. The tag/release question is decided at this task's planning with her (publishing is outward-facing); TASK-7's rename PR 155bcff landed without a bump — the omission's disposition is recorded here.
<!-- SECTION:DESCRIPTION:END -->
