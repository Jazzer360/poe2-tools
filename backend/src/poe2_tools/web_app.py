"""FastAPI app: JSON API under /api plus the built React frontend."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from poe2_tools import __version__
from poe2_tools.filters.files import FilterFileInfo, list_filter_files
from poe2_tools.game_paths import GamePaths, resolve_game_paths

FRONTEND_DIST_DIR = Path(__file__).resolve().parents[3] / "frontend" / "dist"


class HealthResponse(BaseModel):
    """Liveness plus where the toolkit thinks the game folder is."""

    status: str
    version: str
    documents_dir: str
    documents_dir_exists: bool


def create_app(game_paths: GamePaths | None = None, frontend_dir: Path | None = FRONTEND_DIST_DIR) -> FastAPI:
    """Build the app; paths are injectable for tests."""
    paths = game_paths if game_paths is not None else resolve_game_paths()
    app = FastAPI(title="PoE2 Tools", version=__version__)

    @app.get("/api/health")
    def health() -> HealthResponse:
        return HealthResponse(
            status="ok",
            version=__version__,
            documents_dir=str(paths.documents_dir),
            documents_dir_exists=paths.documents_dir.is_dir(),
        )

    @app.get("/api/filters")
    def filters() -> list[FilterFileInfo]:
        return list_filter_files(paths.filters_dir)

    if frontend_dir is not None and frontend_dir.is_dir():
        app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")

    return app
