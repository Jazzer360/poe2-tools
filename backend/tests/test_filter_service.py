from datetime import datetime
from pathlib import Path

import httpx

from poe2_tools.filters.overrides import TierOverride, TierStyle
from poe2_tools.filters.service import FilterService
from poe2_tools.game_paths import GamePaths
from poe2_tools.workspace import Workspace

FIXTURE = Path(__file__).parent / "fixtures" / "neversink_excerpt.filter"


def make_service(tmp_path: Path) -> tuple[FilterService, list[str]]:
    requests: list[str] = []
    base_text = "# VERSION: 9.9.9\n" + FIXTURE.read_text(encoding="utf-8")

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(str(request.url))
        return httpx.Response(200, text=base_text)

    service = FilterService(
        GamePaths(documents_dir=tmp_path / "game"),
        Workspace(root=tmp_path / "data"),
        client_factory=lambda: httpx.Client(transport=httpx.MockTransport(handler)),
        clock=lambda: datetime(2026, 12, 12),
    )
    return service, requests


def test_tiers_download_base_once(tmp_path: Path) -> None:
    service, requests = make_service(tmp_path)
    assert not service.base_status().downloaded
    assert len(service.tiers()) > 0
    service.tiers()
    assert len(requests) == 1
    assert service.base_status().version == "9.9.9"


def test_search(tmp_path: Path) -> None:
    service, _ = make_service(tmp_path)
    keys = {view.key for view in service.tiers("wombgift")}
    assert keys
    assert all("wombgifts" in key for key in keys)


def test_override_flow_and_write(tmp_path: Path) -> None:
    service, _ = make_service(tmp_path)
    service.set_override(TierOverride(key="gold/any", visibility="Hide", style=TierStyle(font_size=20)))
    service.set_override(TierOverride(key="gold/any", visibility="Hide", style=TierStyle(font_size=25)))
    assert len(service.project().overrides.overrides) == 1
    view = next(view for view in service.tiers() if view.key == "gold/any")
    assert view.overridden
    assert view.visibility == "Hide"
    assert view.base_visibility == "Show"
    assert view.actions["SetFontSize"] == "25"

    result = service.write()
    written = Path(result.path)
    assert written == tmp_path / "game" / "PoE2Tools.filter"
    assert "Hide # %H3 $type->gold $tier->any" in written.read_text(encoding="utf-8")
    assert result.report.matched_block_counts == {"gold/any": 1}

    service.clear_override("gold/any")
    assert service.project().overrides.overrides == []
