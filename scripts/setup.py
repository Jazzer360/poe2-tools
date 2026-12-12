# /// script
# requires-python = ">=3.13"
# dependencies = []
# ///
"""One-time/refresh setup: install backend and frontend dependencies.

Run: uv run scripts/setup.py (or python scripts/setup.py).
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
# `uv run scripts/x.py` sets VIRTUAL_ENV to the script's own env; child `uv run` calls must use backend/.venv.
CHILD_ENV = {key: value for key, value in os.environ.items() if key != "VIRTUAL_ENV"}


def run(command: list[str], working_dir: Path) -> None:
    """Run a command, resolving the executable so npm.cmd works on Windows."""
    executable = shutil.which(command[0])
    if executable is None:
        sys.exit(f"Missing required tool: {command[0]}")
    print(f"> {' '.join(command)}  (in {working_dir.name})", flush=True)
    subprocess.run([executable, *command[1:]], cwd=working_dir, env=CHILD_ENV, check=True)


def main() -> None:
    """Install locked dependencies for both halves of the app."""
    run(["uv", "sync", "--locked"], REPO_ROOT / "backend")
    run(["npm", "ci"], REPO_ROOT / "frontend")


if __name__ == "__main__":
    main()
