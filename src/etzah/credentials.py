"""Load API keys stored as systemd user credentials.

Keys live in `<directory>/keys.cred`, one encrypted credential holding
NAME=value lines, written by scripts/set-secret.sh with
`systemd-creds encrypt --user`. Only this user on this machine can decrypt it,
and the key never sits in a plaintext file. One file means one decrypt
whenever the keys load: each takes about 3 seconds on the TPM, which handles
one at a time. Decryption happens when credentials are loaded, and the server
defers that to its first tool call, so an unused server never touches the TPM.

Per-key `<directory>/NAME.cred` files (the earlier layout) still load, for any
name keys.cred doesn't provide.

A keys.cred encrypted under the legacy credential name `council-keys` still
decrypts via a fallback after the new name fails; the fallback can go away
once no machine runs a council-keys bundle (re-encrypt with the current
scripts/set-secret.sh).

Every etzah process on the machine shares the TPM, so decrypts take turns
through a lock file, and a decrypt that times out leaves a marker that makes
the next few minutes of loads skip the TPM instead of queueing behind it.
A burst of headless `claude -p` runs once stacked dozens of decrypts on a
stalled TPM this way (2026-09-24).
"""

import fcntl
import logging
import os
import re
import subprocess
import tempfile
import time
from collections.abc import Set as AbstractSet
from pathlib import Path
from typing import IO

logger = logging.getLogger(__name__)

CREDENTIAL_NAME_PATTERN = re.compile(r"^[A-Z][A-Z0-9_]*$")
DECRYPT_TIMEOUT_SECONDS = 20
# Room for a few sessions starting together (about 3 s each), while wait plus
# decrypt stays under Claude Code's MCP connect timeout
LOCK_WAIT_SECONDS = 15
STALL_BACKOFF_SECONDS = 300
BUNDLE_FILE = "keys.cred"
BUNDLE_CREDENTIAL_NAME = "etzah-keys"
LEGACY_BUNDLE_CREDENTIAL_NAME = "council-keys"


def load_credentials(directory: str, overrides: AbstractSet[str] = frozenset()) -> list[str]:
    """Decrypt the stored keys into os.environ.

    A variable that is already set wins, so an explicit environment override
    still works — except for a name in `overrides`: those were introduced by a
    .env file after startup, and decryption now happens later than that load,
    so a credential must still beat them. Failures are logged and skipped;
    values are never logged.

    Args:
        directory: Directory holding keys.cred and any per-key NAME.cred files.
        overrides: Names a .env file introduced; credentials replace these.

    Returns:
        Names of the variables that were loaded.
    """
    credential_dir = Path(directory)
    if not credential_dir.is_dir():
        return []

    loaded: list[str] = []
    bundle = credential_dir / BUNDLE_FILE
    if bundle.is_file():
        text, ran_and_failed = _decrypt(bundle, BUNDLE_CREDENTIAL_NAME)
        if text is None and ran_and_failed:
            # Any real decrypt failure triggers this retry, not only a name
            # mismatch: matching systemd-creds' stderr for a name mismatch would
            # be brittle across systemd versions. Bounded: one retry per load.
            logger.info(
                f"{BUNDLE_FILE} yielded no plaintext under {BUNDLE_CREDENTIAL_NAME}; "
                f"trying the legacy name {LEGACY_BUNDLE_CREDENTIAL_NAME}"
            )
            text, _ = _decrypt(bundle, LEGACY_BUNDLE_CREDENTIAL_NAME)
        if text is not None:
            for number, line in enumerate(text.splitlines(), 1):
                if not line.strip():
                    continue
                name, separator, value = line.partition("=")
                if not separator or not CREDENTIAL_NAME_PATTERN.match(name):
                    # Name the line, never its content: it may hold a key
                    logger.warning(f"Skipping malformed line {number} in {BUNDLE_FILE}")
                    continue
                _set(name, value.strip(), loaded, overrides)

    for path in sorted(credential_dir.glob("*.cred")):
        name = path.stem
        if path.name == BUNDLE_FILE or name in loaded:
            continue
        if not CREDENTIAL_NAME_PATTERN.match(name):
            logger.warning(f"Skipping credential with invalid name: {path.name}")
            continue
        if name in os.environ and name not in overrides:
            # Checked before decrypting, which is the slow part
            logger.info(f"{name} already set in the environment; skipping its credential")
            continue
        decrypted, _ = _decrypt(path, name)
        if decrypted is not None:
            _set(name, decrypted.strip(), loaded, overrides)

    if loaded:
        logger.info(f"Loaded credentials: {', '.join(loaded)}")
    return loaded


def _set(name: str, value: str, loaded: list[str], overrides: AbstractSet[str]) -> None:
    """Export one key unless the environment already sets it (overrides always win)."""
    if name in os.environ and name not in overrides:
        logger.info(f"{name} already set in the environment; skipping its credential")
        return
    os.environ[name] = value
    loaded.append(name)


def _state_dir() -> Path:
    """Where the lock and stall marker live; the runtime dir is cleared at reboot."""
    base = os.environ.get("XDG_RUNTIME_DIR") or tempfile.gettempdir()
    state = Path(base) / "etzah"
    state.mkdir(mode=0o700, exist_ok=True)
    return state


def _decrypt(path: Path, credential_name: str) -> tuple[str | None, bool]:
    """Decrypt one credential file, taking turns on the TPM with other etzah processes.

    Returns (plaintext, ran_and_failed): ran_and_failed is true only when
    systemd-creds itself ran and exited non-zero, so a guard skip or a timeout
    is not a decrypt failure. The guard is best-effort: a file-system error in
    it falls back to an unguarded decrypt, never to a server that can't start.
    """
    try:
        state = _state_dir()
        lock = open(state / "decrypt.lock", "w")
    except OSError as e:
        logger.warning(f"No decrypt lock ({e}); decrypting unguarded")
        return _run_decrypt(path, credential_name, None)

    stall_marker = state / "tpm-stalled"
    with lock:
        # Checked again after the wait: the holder may have timed out meanwhile
        if _stalled_recently(stall_marker) or not _acquire(lock) or _stalled_recently(stall_marker):
            logger.warning(
                f"Skipping {path.name}: the TPM is busy or stuck (a decrypt timed out in "
                f"the last {STALL_BACKOFF_SECONDS // 60} min, or another etzah process "
                f"held it for {LOCK_WAIT_SECONDS} s). The next tool call retries the "
                "decrypt; a reboot clears a stuck TPM."
            )
            return None, False
        return _run_decrypt(path, credential_name, stall_marker)


def _stalled_recently(marker: Path) -> bool:
    try:
        return time.time() - marker.stat().st_mtime < STALL_BACKOFF_SECONDS
    except OSError:
        return False


def _mark(marker: Path | None, stalled: bool) -> None:
    """Set or clear the stall marker; failing to is logged, not fatal."""
    if marker is None:
        return
    try:
        if stalled:
            marker.touch()
        else:
            marker.unlink(missing_ok=True)
    except OSError as e:
        logger.warning(f"Could not update {marker}: {e}")


def _acquire(lock: IO[str]) -> bool:
    """Take the lock, waiting up to LOCK_WAIT_SECONDS. Closing the file releases it."""
    deadline = time.monotonic() + LOCK_WAIT_SECONDS
    while True:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except BlockingIOError:
            if time.monotonic() >= deadline:
                return False
            time.sleep(0.1)


def _run_decrypt(
    path: Path, credential_name: str, stall_marker: Path | None
) -> tuple[str | None, bool]:
    """Run systemd-creds once, or log why not and return (None, ran_and_failed)."""
    try:
        # stdin is the MCP server's JSON-RPC channel: keep the child off it
        result = subprocess.run(
            ["systemd-creds", "decrypt", "--user", f"--name={credential_name}", str(path), "-"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=DECRYPT_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired as e:
        logger.warning(f"Could not run systemd-creds for {path.name}: {e}")
        _mark(stall_marker, stalled=True)
        return None, False
    except OSError as e:
        logger.warning(f"Could not run systemd-creds for {path.name}: {e}")
        return None, False

    _mark(stall_marker, stalled=False)

    if result.returncode != 0:
        error = result.stderr.decode(errors="replace").strip()
        logger.warning(f"Could not decrypt credential {path.name}: {error}")
        return None, True

    try:
        return str(result.stdout.decode()), False
    except UnicodeDecodeError:
        logger.warning(f"Credential {path.name} is not valid UTF-8; skipping it")
        return None, False
