"""Read and list item filter files in the game's documents folder."""

from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel

FILTER_SUFFIX = ".filter"


class FilterFileInfo(BaseModel):
    """Summary of one .filter file on disk."""

    name: str
    size_bytes: int
    modified_at: datetime


def list_filter_files(filters_dir: Path) -> list[FilterFileInfo]:
    """List .filter files sorted by name; an absent folder yields an empty list."""
    if not filters_dir.is_dir():
        return []
    infos: list[FilterFileInfo] = []
    for path in sorted(filters_dir.iterdir(), key=lambda candidate: candidate.name.lower()):
        if path.is_file() and path.suffix.lower() == FILTER_SUFFIX:
            stat = path.stat()
            infos.append(
                FilterFileInfo(
                    name=path.name,
                    size_bytes=stat.st_size,
                    modified_at=datetime.fromtimestamp(stat.st_mtime, tz=UTC),
                )
            )
    return infos
