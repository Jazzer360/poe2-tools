"""User overrides on top of a tagged base filter (NeverSink), keyed by `$type/$tier`.

An override can change a block's visibility and restyle it. Applying overrides never mutates the input document,
so the base can be re-downloaded and overrides re-applied at any time.
"""

import copy
from typing import Literal

from pydantic import BaseModel, Field

from poe2_tools.filters.model import Directive, FilterBlock, FilterDocument, Visibility

# Values observed in NeverSink's PoE2 1.0 filter; the game may accept more.
GameColor = Literal["Red", "Green", "Blue", "Brown", "White", "Yellow", "Cyan", "Grey", "Orange", "Pink", "Purple"]
IconShape = Literal[
    "Circle", "Diamond", "Hexagon", "Square", "Star", "Triangle", "Cross", "Moon", "Raindrop", "Kite", "Pentagon",
    "UpsideDownHouse",
]  # fmt: skip
RemovableAction = Literal["PlayAlertSound", "MinimapIcon", "PlayEffect"]

FONT_SIZE_MIN = 1
FONT_SIZE_MAX = 45


class Color(BaseModel):
    """RGBA colour, each channel 0-255."""

    red: int = Field(ge=0, le=255)
    green: int = Field(ge=0, le=255)
    blue: int = Field(ge=0, le=255)
    alpha: int = Field(default=255, ge=0, le=255)

    def to_filter(self) -> str:
        """Filter argument form: "R G B A"."""
        return f"{self.red} {self.green} {self.blue} {self.alpha}"


class AlertSound(BaseModel):
    """Built-in alert sound id and volume."""

    sound_id: int = Field(ge=1, le=16)
    volume: int = Field(default=300, ge=0, le=300)


class MinimapIcon(BaseModel):
    """Minimap icon: size 0 (largest) to 2 (smallest)."""

    size: int = Field(ge=0, le=2)
    color: GameColor
    shape: IconShape


class LightBeam(BaseModel):
    """`PlayEffect` beam; temporary beams only show briefly on drop."""

    color: GameColor
    temporary: bool = False


class TierStyle(BaseModel):
    """Style changes; None leaves the base filter's value unchanged."""

    font_size: int | None = Field(default=None, ge=FONT_SIZE_MIN, le=FONT_SIZE_MAX)
    text_color: Color | None = None
    border_color: Color | None = None
    background_color: Color | None = None
    alert_sound: AlertSound | None = None
    minimap_icon: MinimapIcon | None = None
    light_beam: LightBeam | None = None
    remove: list[RemovableAction] = Field(default_factory=list[RemovableAction])

    def action_lines(self) -> dict[str, str]:
        """Directive keyword -> argument text for every set field."""
        actions: dict[str, str] = {}
        if self.font_size is not None:
            actions["SetFontSize"] = str(self.font_size)
        if self.text_color is not None:
            actions["SetTextColor"] = self.text_color.to_filter()
        if self.border_color is not None:
            actions["SetBorderColor"] = self.border_color.to_filter()
        if self.background_color is not None:
            actions["SetBackgroundColor"] = self.background_color.to_filter()
        if self.alert_sound is not None:
            actions["PlayAlertSound"] = f"{self.alert_sound.sound_id} {self.alert_sound.volume}"
        if self.minimap_icon is not None:
            icon = self.minimap_icon
            actions["MinimapIcon"] = f"{icon.size} {icon.color} {icon.shape}"
        if self.light_beam is not None:
            beam = self.light_beam
            actions["PlayEffect"] = f"{beam.color} Temp" if beam.temporary else beam.color
        return actions


class TierOverride(BaseModel):
    """Override for every block whose tags match `key` ("type_path/tier", e.g. "gold/stack1")."""

    key: str
    visibility: Visibility | None = None
    style: TierStyle = Field(default_factory=TierStyle)


class FilterOverrides(BaseModel):
    """All user overrides for one generated filter."""

    overrides: list[TierOverride] = Field(default_factory=list[TierOverride])


class ApplyReport(BaseModel):
    """Which override keys matched blocks. Unmatched keys usually mean the base filter renamed a tier."""

    matched_block_counts: dict[str, int]
    unmatched_keys: list[str]


def _indent_for(block: FilterBlock) -> str:
    for directive in block.directives:
        if directive.keyword is not None:
            return directive.raw[: len(directive.raw) - len(directive.raw.lstrip())]
    return "\t"


def _set_action(block: FilterBlock, keyword: str, arguments: str) -> None:
    """Replace the first `keyword` directive, or insert it before `Continue` / at the end of the block."""
    indent = _indent_for(block)
    new_directive = Directive(raw=f"{indent}{keyword} {arguments}", keyword=keyword, arguments=arguments)
    for index, directive in enumerate(block.directives):
        if directive.keyword == keyword:
            block.directives[index] = new_directive
            return
    continue_index = next(
        (index for index, directive in enumerate(block.directives) if directive.keyword == "Continue"),
        None,
    )
    if continue_index is None:
        last_active_index = max(
            (index for index, directive in enumerate(block.directives) if directive.keyword is not None),
            default=-1,
        )
        block.directives.insert(last_active_index + 1, new_directive)
    else:
        block.directives.insert(continue_index, new_directive)


def _apply_to_block(block: FilterBlock, override: TierOverride) -> None:
    if override.visibility is not None:
        block.visibility = override.visibility
    style = override.style
    block.directives = [directive for directive in block.directives if directive.keyword not in style.remove]
    for keyword, arguments in style.action_lines().items():
        _set_action(block, keyword, arguments)


def apply_overrides(document: FilterDocument, overrides: FilterOverrides) -> tuple[FilterDocument, ApplyReport]:
    """Return a new document with overrides applied, plus a match report. Later overrides win on conflicts."""
    result = copy.deepcopy(document)
    counts: dict[str, int] = {override.key: 0 for override in overrides.overrides}
    for block in result.blocks:
        key = block.tags.key
        if key is None:
            continue
        for override in overrides.overrides:
            if override.key == key:
                _apply_to_block(block, override)
                counts[override.key] += 1
    report = ApplyReport(
        matched_block_counts={key: count for key, count in counts.items() if count > 0},
        unmatched_keys=[key for key, count in counts.items() if count == 0],
    )
    return result, report
