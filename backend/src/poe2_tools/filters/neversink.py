"""NeverSink's PoE2 filter (MIT) as the base for generated filters: URLs, download, cache."""

import re
from pathlib import Path
from typing import Literal
from urllib.parse import quote

import httpx

Strictness = Literal[
    "0-SOFT", "1-REGULAR", "2-SEMI-STRICT", "3-STRICT", "4-VERY-STRICT", "5-UBER-STRICT", "6-UBER-PLUS-STRICT"
]  # fmt: skip
STRICTNESS_LEVELS: tuple[Strictness, ...] = (
    "0-SOFT", "1-REGULAR", "2-SEMI-STRICT", "3-STRICT", "4-VERY-STRICT", "5-UBER-STRICT", "6-UBER-PLUS-STRICT",
)  # fmt: skip
BaseStyle = Literal["DEFAULT", "DARKMODE"]
BASE_STYLES: tuple[BaseStyle, ...] = ("DEFAULT", "DARKMODE")

RAW_BASE_URL = "https://raw.githubusercontent.com/NeverSinkDev/NeverSink-Filter-for-PoE2/main"
REQUEST_TIMEOUT_SECONDS = 30.0
_VERSION_PATTERN = re.compile(r"^#\s*VERSION:\s*(?P<version>\S+)", re.MULTILINE)


def repository_path(strictness: Strictness, style: BaseStyle) -> str:
    """Path of the filter file inside NeverSink's repo (style variants live in '(STYLE) X/' folders)."""
    if style == "DEFAULT":
        return f"NeverSink's filter 2 - {strictness}.filter"
    return f"(STYLE) {style}/NeverSink's filter 2 - {strictness} ({style.lower()}) .filter"


def download_url(strictness: Strictness, style: BaseStyle) -> str:
    """raw.githubusercontent.com URL for a base filter."""
    return f"{RAW_BASE_URL}/{quote(repository_path(strictness, style))}"


def parse_version(filter_text: str) -> str | None:
    """The `# VERSION: x` header value, if present."""
    match = _VERSION_PATTERN.search(filter_text)
    return match.group("version") if match else None


def cache_path(cache_dir: Path, strictness: Strictness, style: BaseStyle) -> Path:
    """Where a downloaded base filter is cached."""
    return cache_dir / "neversink" / f"{strictness}-{style}.filter"


def download_base_filter(client: httpx.Client, strictness: Strictness, style: BaseStyle) -> str:
    """Fetch the current base filter text from GitHub."""
    response = client.get(download_url(strictness, style), timeout=REQUEST_TIMEOUT_SECONDS, follow_redirects=True)
    response.raise_for_status()
    return response.text


def refresh_cached_base(client: httpx.Client, cache_dir: Path, strictness: Strictness, style: BaseStyle) -> str:
    """Download and cache a base filter; returns its text."""
    text = download_base_filter(client, strictness, style)
    target = cache_path(cache_dir, strictness, style)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="")
    return text


def read_cached_base(cache_dir: Path, strictness: Strictness, style: BaseStyle) -> str | None:
    """Cached base filter text, or None if not downloaded yet."""
    target = cache_path(cache_dir, strictness, style)
    return target.read_text(encoding="utf-8", newline="") if target.is_file() else None
