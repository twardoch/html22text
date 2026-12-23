# this_file: src/html22text/html22text.py
"""The HTML to Markdown / plain-text conversion."""

import contextlib
import re
from collections.abc import Iterable, Sequence
from pathlib import Path

from bs4 import BeautifulSoup
from html2text import HTML2Text
from soupsieve import SelectorSyntaxError

from .url_utils import prep_doc

_STRIKETHROUGH_SELECTOR = "s, strike, del"

# Repeated commas, or a quoted string, in which commas must be left alone.
_QUOTED_OR_COMMAS = re.compile(
    r"""(?P<quoted>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|,(\s*,)+"""
)


def html22text(  # noqa: PLR0913, PLR0917
    html_content: str,
    is_input_path: bool = False,
    markdown: bool = False,
    selector: str = "html",
    base_url: str = "",
    open_quote: str = "“",
    close_quote: str = "”",
    block_quote: bool = False,
    default_image_alt: str = "",
    kill_strikethrough: bool = False,
    kill_tags: str | Sequence[str] | None = None,
    kill_images: bool = False,
    file_ext_override: str = "",
) -> str:
    """Convert an HTML string or file to Markdown or plain text.

    Args:
        html_content: HTML text, or a file path if `is_input_path` is set.
        is_input_path: Treat `html_content` as the path of a UTF-8 HTML file.
        markdown: Output Markdown if True, plain text if False.
        selector: CSS selector of the portion to convert. Only the first match is
            used; if nothing matches or the selector is invalid, the whole input is
            converted.
        base_url: Markdown only: base URL for resolving relative image URLs.
        open_quote: Text to output for `<q>`.
        close_quote: Text to output for `</q>`.
        block_quote: Plain text only: treat `<blockquote>` as `<q>`.
        default_image_alt: Markdown only: alt text for images that have none.
        kill_strikethrough: Remove `<s>`, `<strike>` and `<del>` with their content.
        kill_tags: CSS selectors of elements to remove with their content, as a
            comma-separated string or a list.
        kill_images: Markdown only: remove images. Plain text never has any.
        file_ext_override: Markdown only: extension that replaces `.html` in
            relative links. Defaults to "md".

    Returns:
        The converted text, or "" if it would only contain whitespace.
    """
    if is_input_path:
        html_content = Path(html_content).read_text(encoding="utf-8")

    soup = _select_portion(BeautifulSoup(html_content, "html.parser"), selector)

    # Remove unwanted elements first, while the selectors still see the original HTML.
    _remove_elements(soup, _split_selectors(kill_tags))
    if kill_strikethrough:
        _remove_elements(soup, [_STRIKETHROUGH_SELECTOR])

    if markdown:
        prep_doc(soup, base_url, file_ext_override or "md")
    elif block_quote:
        _blockquotes_to_quotes(soup)
    for tag in soup.select("mark, kbd"):
        tag.replace_with(tag.get_text())

    converter = _markdown_converter() if markdown else _plain_text_converter()
    converter.open_quote = open_quote
    converter.close_quote = close_quote
    converter.default_image_alt = default_image_alt
    if kill_images:
        converter.ignore_images = True

    result = converter.handle(str(soup))
    return result if result.strip() else ""


def _select_portion(soup: BeautifulSoup, selector: str) -> BeautifulSoup:
    """Return a new document with the first match of `selector`, or `soup` itself."""
    with contextlib.suppress(SelectorSyntaxError):
        if match := soup.select_one(selector):
            return BeautifulSoup(str(match), "html.parser")
    return soup


def _split_selectors(kill_tags: str | Sequence[str] | None) -> list[str]:
    """Normalize the `kill_tags` argument to a list of non-empty CSS selectors.

    A comma-separated string is already a valid CSS selector list, so it stays whole:
    splitting it would break selectors such as `:is(nav, footer)`. Only empty entries,
    which CSS forbids, are dropped.
    """
    if isinstance(kill_tags, str):
        collapsed = _QUOTED_OR_COMMAS.sub(lambda m: m["quoted"] or ",", kill_tags)
        kill_tags = [collapsed.strip(", \t\r\n")]
    return [item.strip() for item in kill_tags or [] if item.strip()]


def _remove_elements(soup: BeautifulSoup, selectors: Iterable[str]) -> None:
    """Remove all elements that match any of `selectors`, with their content."""
    # Find everything first: removing a match can stop a later selector from matching.
    matches = [tag for selector in selectors for tag in soup.select(selector)]
    for tag in matches:
        tag.extract()


def _blockquotes_to_quotes(soup: BeautifulSoup) -> None:
    """Turn each `<blockquote>` into a `<q>` inside its own paragraph."""
    for tag in soup.select("blockquote"):
        tag.name = "q"
        tag.wrap(soup.new_tag("p"))


def _base_converter() -> HTML2Text:
    """Create a converter with the settings shared by both output formats."""
    converter = HTML2Text()
    converter.body_width = 0  # no line wrapping
    converter.unicode_snob = True  # keep Unicode instead of ASCII approximations
    return converter


def _markdown_converter() -> HTML2Text:
    """Create a converter that outputs Markdown."""
    converter = _base_converter()
    converter.mark_code = True
    converter.pad_tables = True
    converter.protect_links = True  # wrap URLs in <> so they never break
    converter.skip_internal_links = False
    converter.ul_item_mark = "-"
    return converter


def _plain_text_converter() -> HTML2Text:
    """Create a converter that drops links, images and inline markers."""
    converter = _base_converter()
    converter.ignore_emphasis = True
    converter.ignore_images = True
    converter.ignore_links = True
    converter.ul_item_mark = ""
    return converter
