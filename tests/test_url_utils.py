# this_file: tests/test_url_utils.py
"""Tests of the URL helpers."""

import pytest
from bs4 import BeautifulSoup

from html22text.url_utils import (
    abs_asset_href,
    iri_to_uri,
    is_doc,
    prep_doc,
    rel_txt_href,
)

BASE = "http://example.com/docs/"


@pytest.mark.parametrize(
    ("iri", "uri"),
    [
        ("", ""),
        ("http://example.com/a b", "http://example.com/a%20b"),
        ("http://example.com/a%20b", "http://example.com/a%20b"),
        ("http://bücher.de/ü", "http://xn--bcher-kva.de/%C3%BC"),
        ("http://bücher.de:8080/", "http://xn--bcher-kva.de:8080/"),
        ("http://user:pw@bücher.de/", "http://user:pw@xn--bcher-kva.de/"),
        ("http://[::1]:80/a", "http://[::1]:80/a"),
        ("http://example.com:bad/", "http://example.com:bad/"),
        ("http://a..b/x y", "http://a..b/x%20y"),  # not a valid IDNA host
        ("data:image/png;base64,AA==", "data:image/png;base64,AA=="),
    ],
)
def test_iri_to_uri(iri: str, uri: str) -> None:
    assert iri_to_uri(iri) == uri


@pytest.mark.parametrize(
    "href",
    ["a.html", "a.htm", "A.HTML", "sub/a.html", "../a.html", "a.html#x", "a.html?q=1"],
)
def test_is_doc_when_relative_html_then_true(href: str) -> None:
    assert is_doc(href)


@pytest.mark.parametrize(
    "href",
    [
        "",
        "#fragment",
        "a.txt",
        "a?page=b.html",
        "/abs/a.html",
        "//example.com/a.html",
        "http://example.com/a.html",
        "mailto:someone@example.html",
    ],
)
def test_is_doc_when_anything_else_then_false(href: str) -> None:
    assert not is_doc(href)


@pytest.mark.parametrize(
    ("href", "file_ext", "expected"),
    [
        ("doc.html", "md", "doc.md"),
        ("doc.html", ".md", "doc.md"),
        ("doc.v2.html", "md", "doc.v2.md"),
        ("path/to/doc.html", "txt", "path/to/doc.txt"),
        ("a b.html", "md", "a%20b.md"),
        ("doc.html#part", "md", "doc.md#part"),
        ("doc.html?q=1#part", "md", "doc.md?q=1#part"),
        ("#part", "md", "#part"),
        ("http://example.com/doc.html", "md", "http://example.com/doc.html"),
    ],
)
def test_rel_txt_href(href: str, file_ext: str, expected: str) -> None:
    assert rel_txt_href(href, file_ext) == expected


@pytest.mark.parametrize(
    ("href", "expected"),
    [
        ("img.png", "http://example.com/docs/img.png"),
        ("../images/img.png", "http://example.com/images/img.png"),
        ("http://other.com/img.png", "http://other.com/img.png"),
        ("/abs/img.png", "/abs/img.png"),
        ("//cdn.example.com/img.png", "//cdn.example.com/img.png"),
    ],
)
def test_abs_asset_href(href: str, expected: str) -> None:
    assert abs_asset_href(href, BASE) == expected


def test_abs_asset_href_when_no_base_then_stays_relative() -> None:
    assert abs_asset_href("img.png", "") == "img.png"


def test_prep_doc_rewrites_links_and_sources() -> None:
    soup = BeautifulSoup('<a href="a.html"></a><img src="i.png"/>', "html.parser")
    prep_doc(soup, BASE, "md")
    assert str(soup) == (
        '<a href="a.md"></a><img src="http://example.com/docs/i.png"/>'
    )


def test_prep_doc_when_url_malformed_then_unchanged() -> None:
    html = '<a href="http://[bad"></a><img src="http://[bad"/>'
    soup = BeautifulSoup(html, "html.parser")
    prep_doc(soup, BASE)
    assert str(soup) == html
