# /// script
# requires-python = ">=3.13"
# dependencies = []
# ///
"""One-click launcher: install deps if missing, rebuild the UI if stale, start the server, open the browser.

Run: uv run scripts/start.py (the Windows desktop shortcut runs exactly this).
Close the window to stop the app.
"""

import contextlib
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND = REPO_ROOT / "backend"
FRONTEND = REPO_ROOT / "frontend"
APP_URL = "http://127.0.0.1:8765"
HEALTH_URL = f"{APP_URL}/api/health"
STARTUP_TIMEOUT_SECONDS = 60
# Inputs whose change means frontend/dist must be rebuilt.
FRONTEND_BUILD_INPUTS = [
    "src",
    "index.html",
    "package.json",
    "package-lock.json",
    "vite.config.ts",
    "public",
]
# `uv run scripts/x.py` sets VIRTUAL_ENV to the script's own env; child `uv run` calls must use backend/.venv.
CHILD_ENV = {key: value for key, value in os.environ.items() if key != "VIRTUAL_ENV"}


def newest_modification_time(paths: list[Path]) -> float:
    """Latest mtime among the given files and everything under the given directories (0 if none exist)."""
    newest = 0.0
    for path in paths:
        if path.is_dir():
            for child in path.rglob("*"):
                if child.is_file():
                    newest = max(newest, child.stat().st_mtime)
        elif path.is_file():
            newest = max(newest, path.stat().st_mtime)
    return newest


def frontend_build_is_stale(frontend_dir: Path) -> bool:
    """True when dist/index.html is missing or older than any build input."""
    built_index = frontend_dir / "dist" / "index.html"
    if not built_index.is_file():
        return True
    inputs = [frontend_dir / name for name in FRONTEND_BUILD_INPUTS]
    return newest_modification_time(inputs) > built_index.stat().st_mtime


def server_is_up() -> bool:
    """True when something answers the toolkit's health endpoint."""
    try:
        with urllib.request.urlopen(HEALTH_URL, timeout=1) as response:
            return response.status == 200
    except OSError:
        return False


def run(command: list[str], working_dir: Path) -> None:
    """Run a command to completion, resolving the executable so npm.cmd works on Windows."""
    executable = shutil.which(command[0])
    if executable is None:
        sys.exit(f"Missing required tool: {command[0]}")
    print(f"> {' '.join(command)}  (in {working_dir.name})", flush=True)
    subprocess.run([executable, *command[1:]], cwd=working_dir, env=CHILD_ENV, check=True)


def open_browser_when_ready() -> None:
    """Poll health until the server answers, then open the UI once."""
    deadline = time.monotonic() + STARTUP_TIMEOUT_SECONDS
    while time.monotonic() < deadline:
        if server_is_up():
            webbrowser.open(APP_URL)
            return
        time.sleep(0.5)
    print(f"Server did not answer within {STARTUP_TIMEOUT_SECONDS}s; open {APP_URL} manually.", flush=True)


def main() -> None:
    """Prepare and launch the app; if it is already running, just open the browser."""
    if server_is_up():
        print(f"Already running at {APP_URL}", flush=True)
        webbrowser.open(APP_URL)
        return
    if not (BACKEND / ".venv").is_dir() or not (FRONTEND / "node_modules").is_dir():
        run(["uv", "run", str(REPO_ROOT / "scripts" / "setup.py")], REPO_ROOT)
    if frontend_build_is_stale(FRONTEND):
        run(["npm", "run", "build"], FRONTEND)
    threading.Thread(target=open_browser_when_ready, daemon=True).start()
    print(f"Starting PoE2 Tools at {APP_URL} - close this window (or Ctrl+C) to stop.", flush=True)
    uv_executable = shutil.which("uv")
    if uv_executable is None:
        sys.exit("Missing required tool: uv")
    with contextlib.suppress(KeyboardInterrupt):
        subprocess.run([uv_executable, "run", "poe2-tools", "serve"], cwd=BACKEND, env=CHILD_ENV, check=False)


if __name__ == "__main__":
    main()
