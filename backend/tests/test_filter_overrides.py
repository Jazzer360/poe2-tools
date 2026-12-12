from pathlib import Path

from poe2_tools.filters.model import parse_filter
from poe2_tools.filters.overrides import (
    AlertSound,
    Color,
    FilterOverrides,
    LightBeam,
    MinimapIcon,
    TierOverride,
    TierStyle,
    apply_overrides,
)

FIXTURE = Path(__file__).parent / "fixtures" / "neversink_excerpt.filter"


def block_lines(rendered: str, header_prefix: str) -> list[str]:
    lines = rendered.split("\n")
    start = next(index for index, line in enumerate(lines) if line.startswith(header_prefix))
    end = next(index for index in range(start + 1, len(lines)) if not lines[index].strip())
    return lines[start:end]


def test_no_overrides_renders_identically() -> None:
    text = FIXTURE.read_text(encoding="utf-8")
    result, report = apply_overrides(parse_filter(text), FilterOverrides())
    assert result.render() == text
    assert report.unmatched_keys == []


def test_hide_and_restyle_tier() -> None:
    document = parse_filter(FIXTURE.read_text(encoding="utf-8"))
    overrides = FilterOverrides(
        overrides=[
            TierOverride(
                key="gold/stack1",
                visibility="Hide",
                style=TierStyle(font_size=30, text_color=Color(red=1, green=2, blue=3)),
            )
        ]
    )
    result, report = apply_overrides(document, overrides)
    lines = block_lines(result.render(), "Hide # %D5 $type->gold $tier->stack1 ")
    assert "\tSetFontSize 30" in lines
    assert "\tSetTextColor 1 2 3 255" in lines
    assert lines.count("\tSetTextColor 1 2 3 255") == 1
    assert report.matched_block_counts == {"gold/stack1": 1}
    # input untouched
    assert document.blocks[2].visibility == "Show"


def test_new_actions_go_before_continue() -> None:
    document = parse_filter(FIXTURE.read_text(encoding="utf-8"))
    overrides = FilterOverrides(
        overrides=[
            TierOverride(
                key="decorators->rareeg/basicraredecorator",
                style=TierStyle(alert_sound=AlertSound(sound_id=3, volume=200)),
            )
        ]
    )
    result, _ = apply_overrides(document, overrides)
    lines = block_lines(result.render(), "Show # $type->decorators->rareeg $tier->basicraredecorator")
    assert lines[-2:] == ["\tPlayAlertSound 3 200", "\tContinue"]


def test_remove_and_replace_effects() -> None:
    document = parse_filter(FIXTURE.read_text(encoding="utf-8"))
    overrides = FilterOverrides(
        overrides=[
            TierOverride(key="gold/stack3", style=TierStyle(remove=["MinimapIcon"])),
            TierOverride(
                key="gold/stack2",
                style=TierStyle(
                    light_beam=LightBeam(color="Red", temporary=False),
                    minimap_icon=MinimapIcon(size=0, color="Red", shape="Star"),
                ),
            ),
        ]
    )
    rendered = apply_overrides(document, overrides)[0].render()
    huge = block_lines(rendered, "Show # %D7 $type->gold $tier->stack3")
    assert not any("MinimapIcon" in line for line in huge)
    large = block_lines(rendered, "Show # %D6 $type->gold $tier->stack2")
    assert "\tPlayEffect Red" in large
    assert "\tMinimapIcon 0 Red Star" in large


def test_unmatched_key_reported() -> None:
    document = parse_filter("Show # $type->a $tier->b\n\tRarity Normal\n")
    _, report = apply_overrides(document, FilterOverrides(overrides=[TierOverride(key="gone/tier", visibility="Hide")]))
    assert report.unmatched_keys == ["gone/tier"]
