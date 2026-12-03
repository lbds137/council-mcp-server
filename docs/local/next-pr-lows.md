# Carried lows (ride the next PR in the same area)

- install.sh prints the `claude mcp add` line with unquoted `$VENV_DIR`/`$MCP_DIR` — breaks if an install path contains spaces (pre-existing; council review of the etzah-product-rename branch, scripts/ area).
- `ModelManager.__init__` docstring says timeout is "in seconds" while `ETZAH_TIMEOUT` is milliseconds and `ETZAH_CLI_TIMEOUT` is seconds — state units beside each env name (pre-existing units mismatch, preserved by the rename; src/etzah/manager.py + docs env table).
- CLAUDE.md's "Adopted: cloud units" line (CLAUDE.md:141) points at nothing: "stamp" appears nowhere else in the repo, and §4 still names the pre-push hook (ruff/mypy/pytest) as the push gate — a reader finds two conflicting gates. Fix by pointing at `.claude/cloud/step0.md` + `setup.sh` + `suite.md`, stating how the cloud suite relates to `hooks/pre-push`, and naming what writes the push-gate stamp (PR #57 review Low 2; rides the versioning PR's docs touch).
