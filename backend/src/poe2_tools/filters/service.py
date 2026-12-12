"""Filter workflow shared by the web API and the MCP server, so the UI and Claude see identical state."""

from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import httpx
from pydantic import BaseModel

from poe2_tools.filters.catalog import TierEntry, build_catalog
from poe2_tools.filters.model import Visibility, parse_filter
from poe2_tools.filters.neversink import parse_version, read_cached_base, refresh_cached_base
from poe2_tools.filters.overrides import ApplyReport, TierOverride, apply_overrides
from poe2_tools.filters.project import FilterProject, generate_filter, load_project, save_project, write_filter
from poe2_tools.game_paths import GamePaths
from poe2_tools.workspace import Workspace


class BaseStatus(BaseModel):
    """Whether the selected base filter is downloaded, and its version."""

    downloaded: bool
    version: str | None


class TierView(TierEntry):
    """Catalog entry with override state. Fields describe the effective (overridden) block."""

    overridden: bool
    base_visibility: Visibility


class WriteResult(BaseModel):
    """Outcome of writing the generated filter into the game folder."""

    path: str
    base_version: str | None
    report: ApplyReport
    reload_hint: str = "In game: Options > Game > Item Filter > press the refresh button (or reselect the filter)."


class FilterService:
    """Stateless facade over the saved project, base cache and game folder."""

    def __init__(
        self,
        game_paths: GamePaths,
        workspace: Workspace,
        client_factory: Callable[[], httpx.Client] = httpx.Client,
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        self._game_paths = game_paths
        self._workspace = workspace
        self._client_factory = client_factory
        self._clock = clock

    def project(self) -> FilterProject:
        """Current saved project (defaults if none)."""
        return load_project(self._workspace.filter_project_file)

    def save_project(self, project: FilterProject) -> FilterProject:
        """Persist and return the project."""
        save_project(self._workspace.filter_project_file, project)
        return project

    def base_status(self) -> BaseStatus:
        """Download state of the project's base filter."""
        project = self.project()
        text = read_cached_base(self._workspace.cache_dir, project.strictness, project.style)
        return BaseStatus(downloaded=text is not None, version=parse_version(text) if text is not None else None)

    def refresh_base(self) -> BaseStatus:
        """Re-download the project's base filter from NeverSink's GitHub."""
        project = self.project()
        with self._client_factory() as client:
            text = refresh_cached_base(client, self._workspace.cache_dir, project.strictness, project.style)
        return BaseStatus(downloaded=True, version=parse_version(text))

    def _base_text(self, project: FilterProject) -> str:
        cached = read_cached_base(self._workspace.cache_dir, project.strictness, project.style)
        if cached is not None:
            return cached
        with self._client_factory() as client:
            return refresh_cached_base(client, self._workspace.cache_dir, project.strictness, project.style)

    def tiers(self, search: str | None = None) -> list[TierView]:
        """Effective tiers; `search` filters case-insensitively on key, section and conditions."""
        project = self.project()
        base_document = parse_filter(self._base_text(project))
        base_visibility: dict[str, Visibility] = {entry.key: entry.visibility for entry in build_catalog(base_document)}
        effective_document, _ = apply_overrides(base_document, project.overrides)
        overridden_keys = {override.key for override in project.overrides.overrides}
        needle = search.lower() if search else None
        views: list[TierView] = []
        for entry in build_catalog(effective_document):
            haystack = " ".join([entry.key, entry.section or "", *entry.conditions]).lower()
            if needle is not None and needle not in haystack:
                continue
            views.append(
                TierView(
                    **entry.model_dump(),
                    overridden=entry.key in overridden_keys,
                    base_visibility=base_visibility.get(entry.key, entry.visibility),
                )
            )
        return views

    def set_override(self, override: TierOverride) -> FilterProject:
        """Add or replace the override for `override.key`."""
        project = self.project()
        remaining = [existing for existing in project.overrides.overrides if existing.key != override.key]
        project.overrides.overrides = [*remaining, override]
        return self.save_project(project)

    def clear_override(self, key: str) -> FilterProject:
        """Remove the override for `key` (no-op if absent)."""
        project = self.project()
        project.overrides.overrides = [existing for existing in project.overrides.overrides if existing.key != key]
        return self.save_project(project)

    def write(self) -> WriteResult:
        """Generate the filter and write it into the game folder (backing up the previous output)."""
        project = self.project()
        generated = generate_filter(project, self._base_text(project))
        path: Path = write_filter(
            self._game_paths.filters_dir,
            self._workspace.backups_dir,
            project.output_file_name,
            generated.text,
            self._clock(),
        )
        return WriteResult(path=str(path), base_version=generated.base_version, report=generated.report)
