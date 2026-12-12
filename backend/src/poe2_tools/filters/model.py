"""Item filter document model: parse a .filter file into blocks and text, and render it back byte-for-byte.

Grammar (PoE item filters): a block starts with a visibility keyword line (`Show`, `Hide`, `Minimal`) and owns
every following line up to the next block header. Lines before the first block, and trailing blank/comment lines
after a block's last directive, are kept as top-level text so section banners stay outside blocks.

NeverSink-generated filters tag each block header comment, e.g.
`Show # %D7 $type->gold $tier->stack3 !gold_pilehuge`; those tags are parsed into `BlockTags`.
"""

import re
from dataclasses import dataclass, field
from typing import Literal

Visibility = Literal["Show", "Hide", "Minimal"]
VISIBILITY_KEYWORDS: tuple[Visibility, ...] = ("Show", "Hide", "Minimal")
_VISIBILITY_BY_NAME: dict[str, Visibility] = {keyword: keyword for keyword in VISIBILITY_KEYWORDS}

_HEADER_PATTERN = re.compile(r"^(?P<visibility>Show|Hide|Minimal)\b(?P<rest>.*)$")
_DIRECTIVE_PATTERN = re.compile(r"^\s*(?P<keyword>[A-Za-z]+)\b\s*(?P<arguments>.*?)\s*$")
_TYPE_TAG_PATTERN = re.compile(r"\$type->(?P<value>\S+)")
_TIER_TAG_PATTERN = re.compile(r"\$tier->(?P<value>\S+)")
_STYLE_TAG_PATTERN = re.compile(r"(?:^|\s)!(?P<value>\S+)")
_DISPLAY_CODE_PATTERN = re.compile(r"(?:^|\s)%(?P<value>[A-Z]\d+)")


@dataclass(frozen=True)
class BlockTags:
    """NeverSink header tags. `type_path` is the `$type->a->b` value as a string ("a->b")."""

    type_path: str | None = None
    tier: str | None = None
    style: str | None = None
    display_codes: tuple[str, ...] = ()

    @property
    def key(self) -> str | None:
        """Stable identity for overrides: "type_path/tier", or None when the block is untagged."""
        if self.type_path is None or self.tier is None:
            return None
        return f"{self.type_path}/{self.tier}"


def parse_tags(comment: str) -> BlockTags:
    """Extract NeverSink tags from a header comment (text after '#')."""
    type_match = _TYPE_TAG_PATTERN.search(comment)
    tier_match = _TIER_TAG_PATTERN.search(comment)
    style_match = _STYLE_TAG_PATTERN.search(comment)
    return BlockTags(
        type_path=type_match.group("value") if type_match else None,
        tier=tier_match.group("value") if tier_match else None,
        style=style_match.group("value") if style_match else None,
        display_codes=tuple(match.group("value") for match in _DISPLAY_CODE_PATTERN.finditer(comment)),
    )


@dataclass
class Directive:
    """One line inside a block: a condition/action (`keyword` set) or a comment/blank (`keyword` None)."""

    raw: str
    keyword: str | None
    arguments: str

    @classmethod
    def parse(cls, raw: str) -> "Directive":
        """Classify a raw body line. Commented-out lines (`#\tPlayAlertSound ...`) count as comments."""
        if raw.lstrip().startswith("#") or not raw.strip():
            return cls(raw=raw, keyword=None, arguments="")
        match = _DIRECTIVE_PATTERN.match(raw)
        if match is None:
            return cls(raw=raw, keyword=None, arguments="")
        return cls(raw=raw, keyword=match.group("keyword"), arguments=match.group("arguments"))


@dataclass
class FilterBlock:
    """A Show/Hide/Minimal block. `header_rest` is everything after the keyword (usually ` # tags`)."""

    visibility: Visibility
    header_rest: str
    directives: list[Directive] = field(default_factory=list["Directive"])

    @property
    def header_comment(self) -> str:
        """Header text after '#', or empty."""
        _, separator, comment = self.header_rest.partition("#")
        return comment.strip() if separator else ""

    @property
    def tags(self) -> BlockTags:
        """Parsed NeverSink tags for this block."""
        return parse_tags(self.header_comment)

    def find(self, keyword: str) -> Directive | None:
        """First active directive with this keyword."""
        return next((directive for directive in self.directives if directive.keyword == keyword), None)

    def render_lines(self) -> list[str]:
        """Lines for this block, header first."""
        return [f"{self.visibility}{self.header_rest}", *(directive.raw for directive in self.directives)]


@dataclass
class TextLine:
    """A top-level line outside any block (banner, comment, blank)."""

    raw: str


FilterElement = FilterBlock | TextLine


@dataclass
class FilterDocument:
    """A whole filter file. `newline` and `ends_with_newline` preserve the source's line ending style."""

    elements: list[FilterElement]
    newline: str = "\n"
    ends_with_newline: bool = True

    @property
    def blocks(self) -> list[FilterBlock]:
        """All blocks in file order."""
        return [element for element in self.elements if isinstance(element, FilterBlock)]

    def render(self) -> str:
        """Serialize back to filter text."""
        lines: list[str] = []
        for element in self.elements:
            if isinstance(element, FilterBlock):
                lines.extend(element.render_lines())
            else:
                lines.append(element.raw)
        text = self.newline.join(lines)
        return text + self.newline if self.ends_with_newline else text


def _is_disabled_directive(line: str) -> bool:
    """`#\tKeyword ...` or an indented comment: a directive switched off inside a block."""
    return line.startswith("#\t") or (line[:1].isspace() and line.lstrip().startswith("#"))


def _split_trailing_text(body: list[str]) -> tuple[list[str], list[str]]:
    """Split a block body into (block lines, trailing top-level lines).

    A block owns everything through its last active directive, plus disabled directives directly after it
    (`#\tPlayAlertSound ...`). The rest (blank lines, banners, commented-out blocks) is top-level text.
    """
    last_owned_index = -1
    for index, line in enumerate(body):
        if line.strip() and not line.lstrip().startswith("#"):
            last_owned_index = index
    while last_owned_index + 1 < len(body) and _is_disabled_directive(body[last_owned_index + 1]):
        last_owned_index += 1
    return body[: last_owned_index + 1], body[last_owned_index + 1 :]


def parse_filter(text: str) -> FilterDocument:
    """Parse filter text. `parse_filter(text).render() == text` for any input."""
    newline = "\r\n" if "\r\n" in text else "\n"
    ends_with_newline = text.endswith(newline)
    body_text = text[: -len(newline)] if ends_with_newline else text
    lines = body_text.split(newline) if body_text else []

    elements: list[FilterElement] = []
    current_header: tuple[Visibility, str] | None = None
    current_body: list[str] = []

    def flush() -> None:
        if current_header is None:
            return
        owned, trailing = _split_trailing_text(current_body)
        visibility, header_rest = current_header
        elements.append(FilterBlock(visibility, header_rest, [Directive.parse(line) for line in owned]))
        elements.extend(TextLine(line) for line in trailing)

    for line in lines:
        header_match = _HEADER_PATTERN.match(line)
        if header_match is not None:
            flush()
            current_header = (_VISIBILITY_BY_NAME[header_match.group("visibility")], header_match.group("rest"))
            current_body = []
        elif current_header is None:
            elements.append(TextLine(line))
        else:
            current_body.append(line)
    flush()
    return FilterDocument(elements=elements, newline=newline, ends_with_newline=ends_with_newline)
