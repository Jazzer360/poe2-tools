from pathlib import Path

import httpx
from fastapi.testclient import TestClient

from poe2_tools.filters.service import FilterService
from poe2_tools.game_paths import GamePaths
from poe2_tools.web_app import create_app
from poe2_tools.workspace import Workspace

BASE = '# VERSION: 1.0.0a\nShow # $type->gold $tier->any\n\tBaseType == "Gold"\n\tSetFontSize 30\n'


def make_client(tmp_path: Path, documents_dir: Path | None = None) -> TestClient:
    paths = GamePaths(documents_dir=documents_dir if documents_dir is not None else tmp_path / "game")
    workspace = Workspace(root=tmp_path / "data")
    service = FilterService(
        paths,
        workspace,
        client_factory=lambda: httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(200, text=BASE))),
    )
    return TestClient(create_app(paths, workspace, service, frontend_dir=None))


def test_health_reports_documents_dir(tmp_path: Path) -> None:
    body = make_client(tmp_path, documents_dir=tmp_path).get("/api/health").json()
    assert body["status"] == "ok"
    assert body["documents_dir_exists"] is True


def test_filters_lists_only_filter_files(tmp_path: Path) -> None:
    (tmp_path / "b.filter").write_text("Show\n", encoding="utf-8")
    (tmp_path / "A.filter").write_text("Hide\n", encoding="utf-8")
    (tmp_path / "production_Config.ini").write_text("", encoding="utf-8")
    names = [entry["name"] for entry in make_client(tmp_path, documents_dir=tmp_path).get("/api/filters").json()]
    assert names == ["A.filter", "b.filter"]


def test_filters_empty_when_folder_missing(tmp_path: Path) -> None:
    assert make_client(tmp_path).get("/api/filters").json() == []


def test_filter_project_flow(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    state = client.get("/api/filter-project").json()
    assert state["base"]["downloaded"] is False
    assert "3-STRICT" in state["strictness_levels"]

    assert client.post("/api/filter-project/refresh-base").json()["version"] == "1.0.0a"
    tiers = client.get("/api/filter-project/tiers").json()
    assert [tier["key"] for tier in tiers] == ["gold/any"]

    override = {"key": "gold/any", "visibility": "Hide", "style": {"font_size": 20}}
    assert client.put("/api/filter-project/overrides", json=override).status_code == 200
    tier = client.get("/api/filter-project/tiers", params={"search": "gold"}).json()[0]
    assert tier["overridden"] is True
    assert tier["actions"]["SetFontSize"] == "20"

    result = client.post("/api/filter-project/write").json()
    assert Path(result["path"]).read_text(encoding="utf-8").count("Hide # $type->gold") == 1

    client.delete("/api/filter-project/overrides", params={"key": "gold/any"})
    assert client.get("/api/filter-project").json()["project"]["overrides"]["overrides"] == []


def test_invalid_override_rejected(tmp_path: Path) -> None:
    bad = {"key": "gold/any", "style": {"font_size": 999}}
    assert make_client(tmp_path).put("/api/filter-project/overrides", json=bad).status_code == 422
