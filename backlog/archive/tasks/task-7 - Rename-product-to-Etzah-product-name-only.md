---
id: TASK-7
title: Rename product to Etzah (product name only)
status: Done
assignee:
  - council
created_date: '2026-11-29T20:02:00Z'
updated_date: '2026-12-03T22:06:00Z'
labels: []
dependencies: []
priority: low
ordinal: 7000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Lila 11-29 (Deck session 96a99c2b, via AskUserQuestion): rename Council to the Hebrew name Etzah (עצה, counsel). Scope she chose: PRODUCT NAME ONLY. Rename the GitHub repo lbds137/council-mcp-server, the local folder (seyag:rename-recovery skill for the session/worktree move), package name, README, the fleet role (roles/council-mcp-server.md, fleet ROLE label) and memory mentions. KEEP the MCP server key 'council' in ~/.claude.json so mcp__council__* tool names, rules, skills, hooks and permissions keep working. [SUPERSEDED 12-03 17:02: Lila ruled the key switch yes — see the Done paragraph's closing sentence.] Prose 'council' in other repos and seyag stays. Any ~/.claude/CLAUDE.md edit needs her yes.

Done 12-03 17:06: shipped 155bcff (PR #52; review Lows folded via PRs #53/#54 → bb9ab26). Machine half by Deck on Lila's AUQ: install.sh from 155bcff into ~/.claude-mcp-servers/etzah, keys.cred copied mode 600 (credential name council-keys unchanged), .env COUNCIL_*→ETZAH_*, ~/.claude.json 'council' command repointed (key stays council; backup ~/.claude.json.pre-etzah-2026-12-03), probe clean (18 tools, 20 models). Local folder moved council-mcp-server → etzah-mcp-server with seyag:rename-recovery (transcripts moved; 2 stale done-job state files left in ~/.claude/jobs for Lila to patch or rm — agent writes there are harness-blocked). Memory side by Deck (memory bc1b53e): role file → roles/etzah-mcp-server.md, Charter paths, MEMORY.md pointer. Remaining deck-platform rows (agy/gates file, project-names.tsv, RESTORE/env-doc) are DP's own task, routed by Deck. Fleet role NAME → Etzah (Lila ruled both optional renames yes 12-03 17:02, quoted by Deck; label renamed by Deck, memory fc22889). Version bump rides TASK-8's completing PR per the TASK-8 note (Versioning 12-03). MCP key switch also done 12-03 17:02 (same Lila ruling; by Deck: claude mcp add etzah -s user, council removed, backup ~/.claude.json.pre-etzah-key-2026-12-03; repo-side mcp__council__ refs are TASK-8's remaining scope).
<!-- SECTION:DESCRIPTION:END -->
