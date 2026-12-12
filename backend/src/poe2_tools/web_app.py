"""FastAPI app: JSON API under /api plus the built React frontend."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from poe2_tools import __version__
from poe2_tools.filters.files import FilterFileInfo, list_filter_files
from poe2_tools.filters.neversink import BASE_STYLES, STRICTNESS_LEVELS, BaseStyle, Strictness
from poe2_tools.filters.overrides import TierOverride
from poe2_tools.filters.project import FilterProject
from poe2_tools.filters.service import BaseStatus, FilterService, TierView, WriteResult
from poe2_tools.game_paths import GamePaths, resolve_game_paths
from poe2_tools.workspace import Workspace, resolve_workspace

FRONTEND_DIST_DIR = Path(__file__).resolve().parents[3] / "frontend" / "dist"


class HealthResponse(BaseModel):
    """Liveness plus where the toolkit thinks the game folder is."""

    status: str
    version: str
    documents_dir: str
    documents_dir_exists: bool
    data_dir: str


class FilterProjectState(BaseModel):
    """Project plus base-filter status and the choices the UI can offer."""

    project: FilterProject
    base: BaseStatus
    strictness_levels: list[Strictness]
    base_styles: list[BaseStyle]


def create_app(
    game_paths: GamePaths | None = None,
    workspace: Workspace | None = None,
    filter_service: FilterService | None = None,
    frontend_dir: Path | None = FRONTEND_DIST_DIR,
) -> FastAPI:
    """Build the app; dependencies are injectable for tests."""
    paths = game_paths if game_paths is not None else resolve_game_paths()
    data = workspace if workspace is not None else resolve_workspace()
    filters = filter_service if filter_service is not None else FilterService(paths, data)
    app = FastAPI(title="PoE2 Tools", version=__version__)

    def project_state() -> FilterProjectState:
        return FilterProjectState(
            project=filters.project(),
            base=filters.base_status(),
            strictness_levels=list(STRICTNESS_LEVELS),
            base_styles=list(BASE_STYLES),
        )

    @app.get("/api/health")
    def health() -> HealthResponse:
        return HealthResponse(
            status="ok",
            version=__version__,
            documents_dir=str(paths.documents_dir),
            documents_dir_exists=paths.documents_dir.is_dir(),
            data_dir=str(data.root),
        )

    @app.get("/api/filters")
    def filter_files() -> list[FilterFileInfo]:
        return list_filter_files(paths.filters_dir)

    @app.get("/api/filter-project")
    def get_filter_project() -> FilterProjectState:
        return project_state()

    @app.put("/api/filter-project")
    def put_filter_project(project: FilterProject) -> FilterProjectState:
        filters.save_project(project)
        return project_state()

    @app.post("/api/filter-project/refresh-base")
    def refresh_base() -> BaseStatus:
        return filters.refresh_base()

    @app.get("/api/filter-project/tiers")
    def tiers(search: str | None = None) -> list[TierView]:
        return filters.tiers(search)

    @app.put("/api/filter-project/overrides")
    def set_override(override: TierOverride) -> FilterProject:
        return filters.set_override(override)

    @app.delete("/api/filter-project/overrides")
    def clear_override(key: str) -> FilterProject:
        return filters.clear_override(key)

    @app.post("/api/filter-project/write")
    def write() -> WriteResult:
        return filters.write()

    if frontend_dir is not None and frontend_dir.is_dir():
        app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")

    return app
