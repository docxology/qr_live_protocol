"""Exercise overlay expiry in JavaScript with a deterministic clock."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest


def test_overlay_expiry():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is required for the overlay browser-script test")
    subprocess.run(
        [node, str(Path(__file__).with_name("overlay_expiry.cjs"))],
        env={**os.environ, "TZ": "America/Los_Angeles"},
        check=True,
        timeout=10,
    )
