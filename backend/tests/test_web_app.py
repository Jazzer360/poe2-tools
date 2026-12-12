from pathlib import Path

from fastapi.testclient import TestClient

from poe2_tools.game_paths import GamePaths
from poe2_tools.web_app import create_app


def make_client(documents_dir: Path) -> TestClient:
    return TestClient(create_app(GamePaths(documents_dir=documents_dir), frontend_dir=None))


def test_health_reports_documents_dir(tmp_path: Path) -> None:
    response = make_client(tmp_path).get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["documents_dir_exists"] is True


def test_filters_lists_only_filter_files(tmp_path: Path) -> None:
    (tmp_path / "b.filter").write_text("Show\n", encoding="utf-8")
    (tmp_path / "A.filter").write_text("Hide\n", encoding="utf-8")
    (tmp_path / "production_Config.ini").write_text("", encoding="utf-8")
    names = [entry["name"] for entry in make_client(tmp_path).get("/api/filters").json()]
    assert names == ["A.filter", "b.filter"]


def test_filters_empty_when_folder_missing(tmp_path: Path) -> None:
    assert make_client(tmp_path / "missing").get("/api/filters").json() == []
