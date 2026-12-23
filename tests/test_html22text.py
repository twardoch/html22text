# this_file: tests/test_html22text.py
"""Tests of the conversion itself."""

from pathlib import Path

import pytest

from html22text import html22text

DATA = Path(__file__).parent / "data"


# --- Whole documents ---------------------------------------------------------------


@pytest.mark.parametrize("suffix", ["md", "txt"])
def test_sample_document_matches_the_expected_output(suffix: str) -> None:
    actual = html22text(
        str(DATA / "sample.html"),
        is_input_path=True,
        markdown=suffix == "md",
        base_url="https://example.com/docs/",
        kill_tags="title",
    )
    expected = (DATA / f"sample.{suffix}").read_text(encoding="utf-8")
    assert actual == expected


@pytest.mark.parametrize("markdown", [True, False])
@pytest.mark.parametrize("html", ["", "   \n\t  ", "<p> </p>", "<!-- note -->"])
def test_when_no_content_then_empty_string(html: str, markdown: bool) -> None:
    assert html22text(html, markdown=markdown) == ""


@pytest.mark.parametrize("markdown", [True, False])
def test_when_html_malformed_then_text_survives(markdown: bool) -> None:
    result = html22text(
        "<h1>One<p>Two<div><span>Three</div><li>Four", markdown=markdown
    )
    assert all(word in result for word in ("One", "Two", "Three", "Four"))


def test_large_document() -> None:
    result = html22text("<p>Some <b>bold</b> text.</p>" * 1000, markdown=True)
    assert result.count("Some **bold** text.") == 1000  # noqa: PLR2004


def test_when_file_missing_then_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        html22text(str(tmp_path / "missing.html"), is_input_path=True)


def test_when_path_is_a_directory_then_raises(tmp_path: Path) -> None:
    # IsADirectoryError on POSIX, PermissionError on Windows.
    with pytest.raises(OSError, match=str(tmp_path.name)):
        html22text(str(tmp_path), is_input_path=True)


# --- Elements ----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("html", "markdown", "text"),
    [
        ("<p>Hello <b>world</b></p>", "Hello **world**\n", "Hello world\n"),
        ("<p>So <em>it</em> is</p>", "So _it_ is\n", "So it is\n"),
        ("<h2>Title</h2>", "## Title\n", "## Title\n"),
        (
            '<p>A <a href="http://example.com">link</a></p>',
            "A [link](<http://example.com>)\n",
            "A link\n",
        ),
        ('<a href="#part">x</a>', "[x](<#part>)\n", "x\n"),
        (
            "<ul><li>One</li><li>Two</li></ul>",
            "  - One\n  - Two\n\n\n",
            "   One\n   Two\n\n\n",
        ),
        ("<blockquote>Quote</blockquote>", "> Quote\n", "> Quote\n"),
        ("<p><q>Quote</q></p>", "“Quote”\n", "“Quote”\n"),
        ("<p><mark>a <kbd>b</kbd></mark> c</p>", "a b c\n", "a b c\n"),
        (
            "<pre><code>x = 1</code></pre>",
            "\n[code]\n    x = 1\n[/code]\n",
            "\n    x = 1\n",
        ),
        ("<p>&lt;b&gt; &amp; &copy; &#8364;</p>", "<b> & © €\n", "<b> & © €\n"),
        ("<p>世界 🌍 мир ∑</p>", "世界 🌍 мир ∑\n", "世界 🌍 мир ∑\n"),
        ("a<script>x()</script><style>y</style>", "a\n", "a\n"),
    ],
)
def test_element(html: str, markdown: str, text: str) -> None:
    assert html22text(html, markdown=True) == markdown
    assert html22text(html) == text


# --- Links and images --------------------------------------------------------------


@pytest.mark.parametrize(
    ("href", "expected"),
    [
        ("page.html", "page.md"),
        ("dir/page.html#part", "dir/page.md#part"),
        ("a%20b.html", "a%20b.md"),
        ("a&amp;b.html", "a&b.md"),
        ("file?q=1&amp;r=2", "file?q=1&r=2"),
        ("http://example.com/page.html", "http://example.com/page.html"),
        ("http://[bad", r"http://\[bad"),  # malformed; html2text escapes the bracket
    ],
)
def test_markdown_link_target(href: str, expected: str) -> None:
    html = f'<a href="{href}">x</a>'
    assert html22text(html, markdown=True) == f"[x](<{expected}>)\n"


def test_file_ext_override() -> None:
    html = '<a href="page.html">x</a>'
    result = html22text(html, markdown=True, file_ext_override=".rst")
    assert result == "[x](<page.rst>)\n"


def test_base_url_resolves_images_but_not_links() -> None:
    html = '<a href="p.html">x</a> <img src="i.png" alt="Alt">'
    result = html22text(html, markdown=True, base_url="http://example.com/")
    assert result == "[x](<p.md>) ![Alt](http://example.com/i.png)\n"


def test_default_image_alt_fills_in_missing_alt_text() -> None:
    html = '<img src="a.png"><img src="b.png" alt="B">'
    result = html22text(html, markdown=True, default_image_alt="image")
    assert result == "![image](a.png)![B](b.png)\n"


def test_images_are_dropped_from_plain_text() -> None:
    html = '<p>a<img src="a.png" alt="A"></p>'
    assert html22text(html, default_image_alt="image") == "a\n"


def test_kill_images() -> None:
    html = '<p>a<img src="a.png" alt="A"></p>'
    assert html22text(html, markdown=True, kill_images=True) == "a\n"


# --- Selecting and removing --------------------------------------------------------


def test_selector_converts_only_the_first_match() -> None:
    html = "<p>out</p><div>one</div><div>two</div>"
    assert html22text(html, selector="div") == "one\n"


@pytest.mark.parametrize("selector", ["main", "p[["])
def test_when_selector_is_unmatched_or_invalid_then_converts_everything(
    selector: str,
) -> None:
    assert html22text("<p>all</p>", selector=selector) == "all\n"


@pytest.mark.parametrize(
    "kill_tags",
    [
        "nav,.ad",
        " nav , , .ad, ",
        ":is(nav, .ad)",
        ["nav", ".ad"],
        ("nav", "", " .ad "),
        ["nav, .ad"],
        "nav, nav b, .ad",  # a match inside an element that is removed too
    ],
)
def test_kill_tags(kill_tags: str | list[str] | tuple[str, ...]) -> None:
    html = '<nav>Menu <b>x</b></nav><p>Keep<i class="ad">Ad</i></p>'
    assert html22text(html, kill_tags=kill_tags).strip() == "Keep"


@pytest.mark.parametrize("kill_tags", ['[title="a,,b"]', ["[title='a,,b']"]])
def test_kill_tags_keeps_commas_in_quoted_values(kill_tags: str | list[str]) -> None:
    html = '<p title="a,,b">Ad</p><p title="a,b">Keep</p>'
    assert html22text(html, kill_tags=kill_tags).strip() == "Keep"


@pytest.mark.parametrize("kill_tags", [None, "", " , ", []])
def test_when_kill_tags_is_empty_then_removes_nothing(
    kill_tags: str | list[str] | None,
) -> None:
    assert html22text("<p>Keep</p>", kill_tags=kill_tags) == "Keep\n"


def test_kill_tags_keeps_commas_after_an_escaped_quote() -> None:
    html = '<p title="a&quot;,,b">Ad</p><p title="a&quot;,b">Keep</p>'
    assert html22text(html, kill_tags=r'[title="a\",,b"]').strip() == "Keep"


def test_kill_tags_list_matches_like_a_string() -> None:
    html = "<nav>Menu</nav><p>Ad</p><p>Keep</p>"
    assert html22text(html, kill_tags=["nav", "nav + p"]).strip() == "Keep"


def test_kill_tags_sees_the_original_html() -> None:
    # <kbd> is unwrapped, links are rewritten and quotes are wrapped in <p> later on.
    html = '<p>a<kbd>b</kbd></p><a href="p.html">c</a>'
    result = html22text(html, markdown=True, kill_tags='kbd, a[href$=".html"]')
    assert result == "a\n"
    quote = "<blockquote>q</blockquote>"
    assert "“q”" in html22text(quote, block_quote=True, kill_tags="p")


@pytest.mark.parametrize("markdown", [True, False])
@pytest.mark.parametrize("tag", ["s", "strike", "del"])
def test_kill_strikethrough(tag: str, markdown: bool) -> None:
    html = f"<p>new<{tag}>old</{tag}></p>"
    assert "old" in html22text(html, markdown=markdown)
    result = html22text(html, markdown=markdown, kill_strikethrough=True)
    assert result == "new\n"


# --- Quotes ------------------------------------------------------------------------


def test_block_quote_uses_the_quote_characters() -> None:
    html = "<blockquote>Block</blockquote>"
    result = html22text(html, block_quote=True, open_quote="«", close_quote="»")
    assert result == "«Block»\n"


def test_block_quote_does_not_affect_markdown() -> None:
    html = "<blockquote>Block</blockquote>"
    assert html22text(html, markdown=True, block_quote=True) == "> Block\n"
