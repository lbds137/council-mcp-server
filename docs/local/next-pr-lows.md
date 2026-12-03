# Carried lows (ride the next PR in the same area)

- install.sh prints the `claude mcp add` line with unquoted `$VENV_DIR`/`$MCP_DIR` — breaks if an install path contains spaces (pre-existing; council review of the etzah-product-rename branch, scripts/ area).
- `ModelManager.__init__` docstring says timeout is "in seconds" while `ETZAH_TIMEOUT` is milliseconds and `ETZAH_CLI_TIMEOUT` is seconds — state units beside each env name (pre-existing units mismatch, preserved by the rename; src/etzah/manager.py + docs env table).
