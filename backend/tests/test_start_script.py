"""Tests for scripts/start.py (the one-click launcher): when the UI build counts as stale."""

import importlib.util
import os
from pathlib import Path
from types import ModuleType

START_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "start.py"


def load_start_script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("start_script", START_SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_frontend(root: Path, source_time: float, built_time: float | None) -> Path:
    source_file = root / "src" / "App.tsx"
    source_file.parent.mkdir(parents=True)
    source_file.write_text("export {};", encoding="utf-8")
    os.utime(source_file, (source_time, source_time))
    if built_time is not None:
        built_index = root / "dist" / "index.html"
        built_index.parent.mkdir()
        built_index.write_text("<html></html>", encoding="utf-8")
        os.utime(built_index, (built_time, built_time))
    return root


def test_missing_build_is_stale(tmp_path: Path) -> None:
    start_script = load_start_script()
    assert start_script.frontend_build_is_stale(make_frontend(tmp_path, source_time=1000, built_time=None))


def test_source_newer_than_build_is_stale(tmp_path: Path) -> None:
    start_script = load_start_script()
    assert start_script.frontend_build_is_stale(make_frontend(tmp_path, source_time=2000, built_time=1000))


def test_build_newer_than_sources_is_fresh(tmp_path: Path) -> None:
    start_script = load_start_script()
    assert not start_script.frontend_build_is_stale(make_frontend(tmp_path, source_time=1000, built_time=2000))
