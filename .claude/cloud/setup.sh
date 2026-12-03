#!/usr/bin/env bash
# Cloud VM setup for the etzah-mcp-server repo (cloud suite adoption), run once by
# .claude/cloud/step0.md. Builds the repo venv (uv-managed python 3.13 when available,
# else the VM's python3), installs the package editable with the dev extras, and
# smoke-imports it. No seyag clone and no API keys are needed: provider calls are
# patched in the tests. Exit 0 = venv ready; 1 = venv/install/import failed;
# 2 = refused (the dev machine's hostname, or a path under the owner's home there).
set -u
local_host=${CLOUD_SETUP_LOCAL_HOST:-steamdeck}
owner_user=${CLOUD_SETUP_OWNER_USER:-deck}   # the dev machine's username; its home must never be a repo path here
deck_home="/home/$owner_user"
case "$(uname -n)" in "$local_host") echo "cloud setup: refusing on the dev machine ($(uname -n))" >&2; exit 2 ;; esac
for p in "$(pwd -P)"; do
  case "$p" in "$deck_home"|"$deck_home"/*) echo "cloud setup: refusing a path under the owner's home ($deck_home)" >&2; exit 2 ;; esac
done

echo "== host"
uname -n; nproc
. /etc/os-release 2>/dev/null && echo "$PRETTY_NAME"
echo "python3: $(command -v python3 || echo MISSING)"
echo "git: $(command -v git || echo MISSING)"
echo "uv: $(command -v uv || echo MISSING)"

echo "== venv"
if [ -x .venv/bin/python ]; then
  echo "venv exists; reusing"
elif command -v uv >/dev/null 2>&1; then
  uv venv --managed-python --python 3.13 --seed .venv || { echo "venv: FAILED (uv)"; exit 1; }
else
  python3 -m venv .venv || { echo "venv: FAILED (python3 -m venv)"; exit 1; }
fi
.venv/bin/pip install --quiet --upgrade pip
.venv/bin/pip install --quiet -e ".[dev]" || { echo "install: FAILED"; exit 1; }
.venv/bin/python -c "import etzah.main" || { echo "import: FAILED"; exit 1; }
echo "venv: ok"
.venv/bin/python --version
