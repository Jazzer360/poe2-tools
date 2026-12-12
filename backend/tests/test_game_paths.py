from pathlib import Path

from poe2_tools.game_paths import DOCUMENTS_OVERRIDE_ENV, default_documents_dir, resolve_game_paths


def test_default_documents_dir_is_under_my_games() -> None:
    home = Path("/home/exile")
    assert default_documents_dir(home) == home / "Documents" / "My Games" / "Path of Exile 2"


def test_override_env_wins(tmp_path: Path) -> None:
    paths = resolve_game_paths({DOCUMENTS_OVERRIDE_ENV: str(tmp_path)})
    assert paths.documents_dir == tmp_path
    assert paths.filters_dir == tmp_path
    assert paths.build_planner_dir == tmp_path / "BuildPlanner"
