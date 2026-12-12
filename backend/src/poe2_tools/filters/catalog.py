"""Tier catalog: one entry per tagged block, with its section, conditions and effective style, for UI and MCP."""

import re

from pydantic import BaseModel

from poe2_tools.filters.model import FilterBlock, FilterDocument, TextLine, Visibility

ACTION_KEYWORDS = frozenset(
    {
        "SetFontSize", "SetTextColor", "SetBorderColor", "SetBackgroundColor", "PlayAlertSound",
        "PlayAlertSoundPositional", "CustomAlertSound", "CustomAlertSoundOptional", "PlayEffect", "MinimapIcon",
        "DisableDropSound", "EnableDropSound", "DisableDropSoundIfAlertSound", "EnableDropSoundIfAlertSound",
        "Continue", "AlwaysShow",
    }
)  # fmt: skip
_SECTION_PATTERN = re.compile(r"^#\s*\[\[(?P<number>\d+)\]\]\s*(?P<title>.+?)\s*$")
_SUBSECTION_PATTERN = re.compile(r"^#\s*\[(?P<number>\d+)\]\s*(?P<title>.+?)\s*$")


class TierEntry(BaseModel):
    """A tagged block as shown to the user. `actions` maps action keyword to its argument text."""

    key: str
    type_path: str
    tier: str
    section: str | None
    visibility: Visibility
    conditions: list[str]
    actions: dict[str, str]
    is_continue: bool


def _entry(block: FilterBlock, key: str, section: str | None) -> TierEntry:
    tags = block.tags
    conditions: list[str] = []
    actions: dict[str, str] = {}
    for directive in block.directives:
        if directive.keyword is None:
            continue
        if directive.keyword in ACTION_KEYWORDS:
            actions.setdefault(directive.keyword, directive.arguments)
        else:
            conditions.append(f"{directive.keyword} {directive.arguments}".strip())
    return TierEntry(
        key=key,
        type_path=tags.type_path or "",
        tier=tags.tier or "",
        section=section,
        visibility=block.visibility,
        conditions=conditions,
        actions=actions,
        is_continue="Continue" in actions,
    )


def build_catalog(document: FilterDocument) -> list[TierEntry]:
    """Entries in file order; section comes from the nearest preceding `# [[NNNN]] Title` / `# [NNNN] Title`."""
    entries: list[TierEntry] = []
    section: str | None = None
    for element in document.elements:
        if isinstance(element, TextLine):
            match = _SECTION_PATTERN.match(element.raw) or _SUBSECTION_PATTERN.match(element.raw)
            if match is not None:
                section = f"[{match.group('number')}] {match.group('title')}"
            continue
        key = element.tags.key
        if key is not None:
            entries.append(_entry(element, key, section))
    return entries
