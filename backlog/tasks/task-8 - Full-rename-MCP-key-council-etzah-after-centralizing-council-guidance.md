---
id: TASK-8
title: 'Full rename: MCP key council -> etzah, after centralizing council guidance'
status: To Do
assignee: []
created_date: '2026-11-29T20:03:00Z'
labels: []
dependencies: []
priority: low
ordinal: 8000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Lila 11-29: low priority, not urgent; follows TASK-7 (product name). Measured 11-29 (git grep -c 'mcp__council', positive control seyag skills/council/SKILL.md): council-mcp-server 5 files/39 lines, seyag 3/20, deck-platform 5/7, tzurot 3/3, machloket 0; ~/.claude/settings.json 1 line, ~/.claude/CLAUDE.md 2 lines (needs her yes), memory 0. Step 1 (Lila: 'we should be centralizing guidance on how to use Council anyway'): make the seyag:council skill the one home for usage guidance and point the deck-platform/tzurot/CLAUDE.md copies at it instead of repeating tool calls. Step 2: switch the ~/.claude.json server key to etzah and update the remaining mcp__council__ references + permission entries in one pass; re-grep for mcp__council after.
<!-- SECTION:DESCRIPTION:END -->
