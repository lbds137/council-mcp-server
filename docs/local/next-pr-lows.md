# Carried lows (ride the next PR in the same area)

- install.sh prints the `claude mcp add` line with unquoted `$VENV_DIR`/`$MCP_DIR` — breaks if an install path contains spaces (pre-existing; council review of the etzah-product-rename branch, scripts/ area).
- `ModelManager.__init__` docstring says timeout is "in seconds" while `ETZAH_TIMEOUT` is milliseconds and `ETZAH_CLI_TIMEOUT` is seconds — state units beside each env name (pre-existing units mismatch, preserved by the rename; src/etzah/manager.py + docs env table).
- docs/DEVELOPMENT.md and docs/TESTING.md say public contributors are gated by "pre-commit's checks at commit time" — that's opt-in (only after `make install-dev`); reword to "once installed by `make install-dev`" (PR #66 review Low 1, optional; docs area).
- TASK-1/2/3 promotion line's reset time has no zone — "Thu 2026-12-10 11:46" is as `claude-usage` prints it; add the zone or UTC equivalent at promotion (PR #68 review Low 2; backlog/store area). Same string sits in .claude/dispatch/credentials-n1-bundle.md, roles/etzah-mcp-server.md and feedback-lane-posture-asking-lane.md — fix with it.
- TASK-1/2/3 promotion trigger's "Etzah's queue is empty" is undefined — add the definition (e.g. no non-Done/archived tasks in backlog/ and no open PRs in this repo) when folding (PR #68 review Low 3; backlog/store area).
- task-1..3 `updated_date` frontmatter stale at 2026-11-20 (bodies hand-edited; the CLI owns the field) — bump via `pnpm backlog task edit` on the next store touch (PR #68 review Low 1; backlog/store area).
