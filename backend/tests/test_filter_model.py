from pathlib import Path

import pytest

from poe2_tools.filters.model import BlockTags, FilterBlock, parse_filter, parse_tags

FIXTURE = Path(__file__).parent / "fixtures" / "neversink_excerpt.filter"


def excerpt_text() -> str:
    return FIXTURE.read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "text",
    [
        "",
        "Show\n",
        "Show",
        "# only a comment\r\n\r\nHide # x\r\n\tRarity Normal\r\n",
        'Show\n\tBaseType == "Gold"\n\n\n# banner\nHide\n',
    ],
)
def test_round_trip_small_inputs(text: str) -> None:
    assert parse_filter(text).render() == text


def test_round_trip_neversink_excerpt() -> None:
    text = excerpt_text()
    assert parse_filter(text).render() == text


def test_parses_neversink_tags() -> None:
    tags = parse_tags("%D7 $type->gold $tier->stack3 !gold_pilehuge")
    assert tags == BlockTags(type_path="gold", tier="stack3", style="gold_pilehuge", display_codes=("D7",))
    assert tags.key == "gold/stack3"


def test_nested_type_path_and_untagged_block() -> None:
    assert parse_tags("$type->specialcurrency->wombgifts $tier->exhide").key == "specialcurrency->wombgifts/exhide"
    assert parse_tags("my own block").key is None


def test_block_structure_from_excerpt() -> None:
    document = parse_filter(excerpt_text())
    keys = [block.tags.key for block in document.blocks]
    assert keys[:3] == ["gold/stack3", "gold/stack2", "gold/stack1"]
    assert "specialcurrency->wombgifts/exhide" in keys
    huge_gold = document.blocks[0]
    assert huge_gold.visibility == "Show"
    stack_size = huge_gold.find("StackSize")
    assert stack_size is not None
    assert stack_size.arguments == ">= 5000"


def test_disabled_directive_stays_in_block() -> None:
    document = parse_filter("Show # $type->a $tier->b\n\tRarity Normal\n#\tPlayAlertSound 2 300\n\n# banner\n")
    block = document.blocks[0]
    assert [directive.raw for directive in block.directives] == ["\tRarity Normal", "#\tPlayAlertSound 2 300"]
    assert block.find("PlayAlertSound") is None


def test_banners_and_commented_out_blocks_stay_outside_blocks() -> None:
    document = parse_filter(excerpt_text())
    for block in document.blocks:
        assert not any(directive.raw.startswith(("#====", "#Show", "#Hide")) for directive in block.directives)


def test_commented_out_block_is_not_a_block() -> None:
    document = parse_filter(excerpt_text())
    assert all(isinstance(block, FilterBlock) for block in document.blocks)
    assert "decorators->rareeg/largerares" not in [block.tags.key for block in document.blocks]
