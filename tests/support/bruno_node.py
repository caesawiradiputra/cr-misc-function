"""Run generated Bruno scripts under Node with a mock `bru` and `req`."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

MOCK = Path(__file__).resolve().parent / "bru_mock.js"
needs_node = pytest.mark.skipif(
    shutil.which("node") is None, reason="node is not installed"
)


def run_pipeline(scripts, url: str = "", iterations: int = 1):
    """Run scripts in order on one state; an item may be {"code": ..., "readonly": bool}.

    Returns one dict per iteration: vars, body and url after the last script.
    """
    payload = json.dumps({"scripts": scripts, "url": url, "iterations": iterations})
    done = subprocess.run(
        ["node", str(MOCK)], input=payload, capture_output=True, text=True, timeout=60
    )
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)
