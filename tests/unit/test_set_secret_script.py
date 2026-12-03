"""Tests for scripts/set-secret.sh, via a shimmed systemd-creds on PATH.

The shim lets a test bind the existing keys.cred to either credential name and
observe which names the script decrypts with and which name it encrypts under.
No real TPM, key or systemd-creds is involved: every value here is a fixture
value.
"""

import os
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "set-secret.sh"

SHIM = """#!/bin/bash
# Test shim for systemd-creds. decrypt succeeds only for the name bound by the
# fixture (SHIM_BIND_NAME) on the pre-existing bundle; encrypt records the name
# and the plaintext it was given, so the test can assert both.
set -u
SHIM_DIR="${SHIM_DIR:?}"
MODE="$1"
shift
NAME=""
FILE=""
for arg in "$@"; do
    case "$arg" in
        --name=*) NAME="${arg#--name=}" ;;
        -*) ;;
        *) FILE="$arg" ;;
    esac
done
if [ "$MODE" = "decrypt" ]; then
    echo "$NAME" >> "$SHIM_DIR/decrypt-names.log"
    if [ "${FILE##*.}" = "tmp" ]; then
        # The verify step decrypts the just-encrypted temp file
        cat "$SHIM_DIR/enc-state"
        exit 0
    fi
    if [ "$NAME" = "${SHIM_BIND_NAME:?}" ]; then
        cat "$SHIM_DIR/bind-content"
        exit 0
    fi
    exit 1
fi
if [ "$MODE" = "encrypt" ]; then
    echo "$NAME" >> "$SHIM_DIR/encrypt-names.log"
    cat > "$SHIM_DIR/enc-state"
    printf 'ciphertext' > "$FILE"
    exit 0
fi
exit 2
"""


class ShimEnv:
    """A tmp credentials dir, a shimmed systemd-creds, and the run/log helpers."""

    def __init__(self, tmp_path: Path, monkeypatch) -> None:
        self.dir = tmp_path
        shim_bin = tmp_path / "bin"
        shim_bin.mkdir()
        shim = shim_bin / "systemd-creds"
        shim.write_text(SHIM)
        shim.chmod(0o755)
        self.credentials = tmp_path / "credentials"
        self.credentials.mkdir()
        self.bundle = self.credentials / "keys.cred"
        self.bundle.write_bytes(b"ciphertext")
        self.decrypt_names = tmp_path / "decrypt-names.log"
        self.encrypt_names = tmp_path / "encrypt-names.log"
        self.enc_state = tmp_path / "enc-state"
        monkeypatch.setenv("PATH", f"{shim_bin}:{os.environ['PATH']}")
        monkeypatch.setenv("SHIM_DIR", str(tmp_path))
        monkeypatch.setenv("ETZAH_CREDENTIALS_DIR", str(self.credentials))

    def bind(self, monkeypatch, name: str, content: str) -> None:
        """Bind the pre-existing bundle to a credential name with plaintext content."""
        self.dir.joinpath("bind-content").write_text(content)
        monkeypatch.setenv("SHIM_BIND_NAME", name)

    def run(self, key_name: str, key_value: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["bash", str(SCRIPT), key_name],
            input=f"{key_value}\n".encode(),
            capture_output=True,
            timeout=30,
        )

    def encrypted_names(self) -> list[str]:
        return self.encrypt_names.read_text().splitlines()

    def decrypted_names(self) -> list[str]:
        return self.decrypt_names.read_text().splitlines()

    def encrypted_content(self) -> str:
        return self.enc_state.read_text()


@pytest.fixture
def shim_env(tmp_path, monkeypatch) -> ShimEnv:
    return ShimEnv(tmp_path, monkeypatch)


def test_a_council_keys_bundle_migrates_in_one_run(shim_env, monkeypatch):
    """Test the legacy-name read succeeds, and the bundle is re-encrypted under the new name."""
    shim_env.bind(monkeypatch, "council-keys", "ZAI_CODING_API_KEY=old-value-1\n")

    result = shim_env.run("OPENROUTER_API_KEY", "new-test-value-1")

    assert result.returncode == 0, result.stderr.decode()
    # The read fell back to the legacy name before giving up
    assert "council-keys" in shim_env.decrypted_names()
    assert shim_env.encrypted_names() == ["etzah-keys"]
    # The kept line carries over, so the one run migrated the whole bundle
    assert shim_env.encrypted_content() == (
        "ZAI_CODING_API_KEY=old-value-1\nOPENROUTER_API_KEY=new-test-value-1\n"
    )
    assert "Stored OPENROUTER_API_KEY" in result.stdout.decode()


def test_an_etzah_keys_bundle_needs_no_fallback(shim_env, monkeypatch):
    """Test a bundle already under the new name decrypts without the legacy retry."""
    shim_env.bind(monkeypatch, "etzah-keys", "ZAI_CODING_API_KEY=zai-test-1\n")

    result = shim_env.run("OPENROUTER_API_KEY", "new-test-value-1")

    assert result.returncode == 0, result.stderr.decode()
    assert "council-keys" not in shim_env.decrypted_names()
    assert shim_env.encrypted_names() == ["etzah-keys"]
    assert shim_env.encrypted_content() == (
        "ZAI_CODING_API_KEY=zai-test-1\nOPENROUTER_API_KEY=new-test-value-1\n"
    )


def test_a_bundle_under_neither_name_stores_nothing(shim_env, monkeypatch):
    """Test a bundle bound to neither credential name exits 1 and leaves it untouched."""
    shim_env.bind(monkeypatch, "other-name", "ZAI_CODING_API_KEY=old-value-1\n")
    bundle_bytes = shim_env.bundle.read_bytes()

    result = shim_env.run("OPENROUTER_API_KEY", "new-test-value-1")

    assert result.returncode == 1
    assert "nothing stored" in result.stderr.decode()
    # No encrypt ever ran, so no new name was written into the log
    assert not shim_env.encrypt_names.exists()
    assert shim_env.bundle.read_bytes() == bundle_bytes
