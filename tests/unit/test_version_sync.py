"""Test that setup.py's declared version matches etzah.__version__."""

import re
from pathlib import Path

import etzah

REPO = Path(__file__).resolve().parents[2]


def test_setup_py_version_matches_package():
    setup_py = (REPO / "setup.py").read_text(encoding="utf-8")
    match = re.search(r'^\s*version="([^"]+)",\s*$', setup_py, re.MULTILINE)
    assert match, "no version= line found in setup.py"
    assert match.group(1) == etzah.__version__
