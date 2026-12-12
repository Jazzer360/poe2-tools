from pathlib import Path

from poe2_tools.filters.catalog import build_catalog
from poe2_tools.filters.model import parse_filter

FIXTURE = Path(__file__).parent / "fixtures" / "neversink_excerpt.filter"


def test_catalog_entries_from_excerpt() -> None:
    entries = build_catalog(parse_filter(FIXTURE.read_text(encoding="utf-8")))
    huge_gold = entries[0]
    assert huge_gold.key == "gold/stack3"
    assert huge_gold.section == "[0100] Gold"
    assert huge_gold.conditions == ["StackSize >= 5000", 'BaseType == "Gold"']
    assert huge_gold.actions["SetFontSize"] == "40"
    assert huge_gold.actions["MinimapIcon"] == "1 Yellow Cross"
    decorator = next(entry for entry in entries if entry.key == "decorators->rareeg/basicraredecorator")
    assert decorator.is_continue
    assert decorator.section == "[0500] Rare Item Decorators"
    hidden = next(entry for entry in entries if entry.key == "specialcurrency->wombgifts/exhide")
    assert hidden.visibility == "Hide"
