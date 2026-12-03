Run this repo's push gate once on this VM and return the complete output through git. This is a test run, so change nothing in the repo's code: the only files you add are under `@RESULTS@/`.

1. After Step 0 the repo has `.venv` (package installed editable with the dev extras). Run all four gate stages in one Bash call (timeout 600000 ms), all output to `/tmp/suite.out 2>&1`, the aggregate exit code to `/tmp/suite.rc`:

   ```bash
   bash -c '
     rc=0
     echo "== ruff check"
     .venv/bin/python -m ruff check src/ tests/ scripts/ || rc=1
     echo "== ruff format --check"
     .venv/bin/python -m ruff format --check src/ tests/ scripts/ || rc=1
     echo "== mypy"
     .venv/bin/python -m mypy src/ || rc=1
     echo "== pytest"
     .venv/bin/python -m pytest tests/ -q || rc=1
     echo "gate rc=$rc"
     exit $rc
   ' > /tmp/suite.out 2>&1
   echo rc=$? > /tmp/suite.rc
   ```

   If the call times out, first run `pgrep -a -f pytest`: if a run is still alive, do not start another; poll `/tmp/suite.rc` every 2 minutes until it appears. Only when nothing is running and `/tmp/suite.rc` is absent, rerun the same call.
2. A stage's full output stays in `/tmp/suite.out`; the report needs each stage's result line (and, for a failed stage, its failure tail), not the whole log.
3. `mkdir -p @RESULTS@ && git rev-parse HEAD > @RESULTS@/head.txt && cp /tmp/cloud-setup.out /tmp/suite.out /tmp/suite.rc @RESULTS@/`, then save `nproc; free -g; uname -a; .venv/bin/python --version` to `@RESULTS@/host.txt`. `head.txt` must be written before any commit: it is the tree the suite ran on.
4. `git add @RESULTS@ && git commit -m "cloud-test: suite output"`, then push the branch (see Delivery). The pushed files are the deliverable: the driver reads them from git, not from your report.
5. In the report, give rc, each stage's result line, the pytest summary line (`N passed in Xs`), and every `MISSING` / `FAILED` line from setup, verbatim. Do not analyse the failures.
