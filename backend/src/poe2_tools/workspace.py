"""The toolkit's own data folder (settings, caches, backups), separate from the game's folder."""

import os
from dataclasses import dataclass
from pathlib import Path

from platformdirs import user_data_dir

DATA_DIR_OVERRIDE_ENV = "POE2_TOOLS_DATA_DIR"


@dataclass(frozen=True)
class Workspace:
    """Paths inside the toolkit data folder. Directories are created on demand by callers."""

    root: Path

    @property
    def cache_dir(self) -> Path:
        """Downloaded upstream data (base filters, tree export)."""
        return self.root / "cache"

    @property
    def backups_dir(self) -> Path:
        """Copies of game-folder files taken before the toolkit overwrites them."""
        return self.root / "backups"

    @property
    def filter_project_file(self) -> Path:
        """Saved filter base selection + overrides."""
        return self.root / "filter_project.json"


def resolve_workspace(environment: dict[str, str] | None = None) -> Workspace:
    """Use POE2_TOOLS_DATA_DIR if set, else the OS per-user data dir (e.g. %LOCALAPPDATA%\\poe2-tools)."""
    variables = environment if environment is not None else dict(os.environ)
    override = variables.get(DATA_DIR_OVERRIDE_ENV)
    if override:
        return Workspace(root=Path(override))
    return Workspace(root=Path(user_data_dir("poe2-tools", appauthor=False)))
