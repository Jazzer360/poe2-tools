"""One-time/refresh setup: install backend and frontend dependencies. Run: python scripts/setup.py"""

import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def run(command: list[str], working_dir: Path) -> None:
    """Run a command, resolving the executable so npm.cmd works on Windows."""
    executable = shutil.which(command[0])
    if executable is None:
        sys.exit(f"Missing required tool: {command[0]}")
    print(f"> {' '.join(command)}  (in {working_dir.name})", flush=True)
    subprocess.run([executable, *command[1:]], cwd=working_dir, check=True)


def main() -> None:
    """Install locked dependencies for both halves of the app."""
    run(["uv", "sync", "--locked"], REPO_ROOT / "backend")
    run(["npm", "ci"], REPO_ROOT / "frontend")


if __name__ == "__main__":
    main()
