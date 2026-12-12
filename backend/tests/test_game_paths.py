from pathlib import Path

import pytest

from poe2_tools import game_paths
from poe2_tools.game_paths import DOCUMENTS_OVERRIDE_ENV, default_documents_dir, resolve_game_paths


def test_default_documents_dir_is_under_my_games() -> None:
    documents = Path("/home/exile/Documents")
    assert default_documents_dir(documents) == documents / "My Games" / "Path of Exile 2"


def test_default_follows_redirected_documents_folder(monkeypatch: pytest.MonkeyPatch) -> None:
    """Windows Documents is often redirected (OneDrive); the OS Known Folder wins over ~/Documents."""
    redirected = Path("C:/Users/exile/OneDrive/Documents")
    monkeypatch.setattr(game_paths, "user_documents_dir", lambda: str(redirected))
    assert resolve_game_paths({}).documents_dir == redirected / "My Games" / "Path of Exile 2"


def test_override_env_wins(tmp_path: Path) -> None:
    paths = resolve_game_paths({DOCUMENTS_OVERRIDE_ENV: str(tmp_path)})
    assert paths.documents_dir == tmp_path
    assert paths.filters_dir == tmp_path
    assert paths.build_planner_dir == tmp_path / "BuildPlanner"
