from pathlib import Path

from poe2_tools.workspace import DATA_DIR_OVERRIDE_ENV, resolve_workspace


def test_override_env(tmp_path: Path) -> None:
    workspace = resolve_workspace({DATA_DIR_OVERRIDE_ENV: str(tmp_path)})
    assert workspace.root == tmp_path
    assert workspace.filter_project_file == tmp_path / "filter_project.json"


def test_default_is_named_for_app() -> None:
    assert resolve_workspace({}).root.name == "poe2-tools"
