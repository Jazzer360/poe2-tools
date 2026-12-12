"""Locate the Path of Exile 2 user folder (filters, build planner files, settings)."""

import os
from dataclasses import dataclass
from pathlib import Path

from platformdirs import user_documents_dir

DOCUMENTS_OVERRIDE_ENV = "POE2_DOCUMENTS_DIR"


@dataclass(frozen=True)
class GamePaths:
    """Folders the game reads user files from."""

    documents_dir: Path

    @property
    def filters_dir(self) -> Path:
        """Item filters (*.filter) live directly in the documents folder."""
        return self.documents_dir

    @property
    def build_planner_dir(self) -> Path:
        """In-game Build Planner reads *.build files from here."""
        return self.documents_dir / "BuildPlanner"


def default_documents_dir(documents: Path | None = None) -> Path:
    """PoE2 folder inside Documents: <Documents>/My Games/Path of Exile 2.

    Documents comes from the OS (Windows Known Folder), so OneDrive-redirected Documents works.
    """
    base_documents = documents if documents is not None else Path(user_documents_dir())
    return base_documents / "My Games" / "Path of Exile 2"


def resolve_game_paths(environment: dict[str, str] | None = None) -> GamePaths:
    """Resolve game paths, honoring the POE2_DOCUMENTS_DIR override (OneDrive-redirected Documents, tests)."""
    variables = environment if environment is not None else dict(os.environ)
    override = variables.get(DOCUMENTS_OVERRIDE_ENV)
    if override:
        return GamePaths(documents_dir=Path(override))
    return GamePaths(documents_dir=default_documents_dir())
