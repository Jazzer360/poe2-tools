# /// script
# requires-python = ">=3.13"
# dependencies = []
# ///
"""Full check (what CI runs): lint, format check, type check, tests, build.

Run: uv run scripts/check.py (or python scripts/check.py).
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
# `uv run scripts/x.py` sets VIRTUAL_ENV to the script's own env; child `uv run` calls must use backend/.venv.
CHILD_ENV = {key: value for key, value in os.environ.items() if key != "VIRTUAL_ENV"}
BACKEND = REPO_ROOT / "backend"
FRONTEND = REPO_ROOT / "frontend"

STEPS: list[tuple[list[str], Path]] = [
    (["uv", "run", "--locked", "ruff", "format", "--check", ".", "../scripts"], BACKEND),
    (["uv", "run", "--locked", "ruff", "check", ".", "../scripts"], BACKEND),
    (["uv", "run", "--locked", "pyright"], BACKEND),
    (["uv", "run", "--locked", "pytest", "-m", "not local"], BACKEND),
    (["npm", "run", "gen:api"], FRONTEND),
    (["git", "diff", "--exit-code", "--", "frontend/src/api-schema.ts"], REPO_ROOT),
    (["npm", "run", "format:check"], FRONTEND),
    (["npm", "run", "lint"], FRONTEND),
    (["npm", "run", "typecheck"], FRONTEND),
    (["npm", "run", "test"], FRONTEND),
    (["npm", "run", "build"], FRONTEND),
]


def main() -> None:
    """Run every step; stop at the first failure with its exit code."""
    for command, working_dir in STEPS:
        executable = shutil.which(command[0])
        if executable is None:
            sys.exit(f"Missing required tool: {command[0]}")
        print(f"\n> {' '.join(command)}  (in {working_dir.name})", flush=True)
        result = subprocess.run([executable, *command[1:]], cwd=working_dir, env=CHILD_ENV, check=False)
        if result.returncode != 0:
            sys.exit(result.returncode)
    print("\nAll checks passed.")


if __name__ == "__main__":
    main()
