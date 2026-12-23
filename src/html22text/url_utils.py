# this_file: src/html22text/url_utils.py
"""URL helpers that prepare the links of an HTML document for Markdown output."""

import contextlib
from pathlib import PurePosixPath
from urllib.parse import quote, urljoin, urlsplit

from bs4 import BeautifulSoup

_HTML_SUFFIXES = {".html", ".htm"}

# Characters allowed in a URL path. "%" is included so that sequences that are already
# percent-encoded are not encoded twice.
_SAFE_PATH_CHARS = "/:@-._~!$&'()*+,;=%"


def _encode_netloc(netloc: str) -> str:
    """Convert the host in `netloc` to Punycode; keep any credentials and port."""
    userinfo, at, host_port = netloc.rpartition("@")
    if host_port.startswith("["):  # IPv6 literal
        return netloc
    host, colon, port = host_port.partition(":")
    try:
        host = host.lower().encode("idna").decode("ascii")
    except UnicodeError:  # not a valid domain name: leave it alone
        return netloc
    return f"{userinfo}{at}{host}{colon}{port}"


def iri_to_uri(iri: str) -> str:
    """Convert an IRI to a URI: Punycode host, percent-encoded path."""
    parts = urlsplit(iri)
    return parts._replace(
        netloc=_encode_netloc(parts.netloc),
        path=quote(parts.path, safe=_SAFE_PATH_CHARS),
    ).geturl()


def is_doc(href: str) -> bool:
    """Tell whether `href` is a relative link to an HTML file.

    Such files are assumed to be converted as well, so links to them are rewritten.
    A query or fragment after the file name is allowed.
    """
    parts = urlsplit(href)
    return (
        not parts.scheme
        and not parts.netloc
        and not parts.path.startswith("/")
        and PurePosixPath(parts.path).suffix.lower() in _HTML_SUFFIXES
    )


def rel_txt_href(href: str, file_ext: str = "txt") -> str:
    """Replace the extension of a relative HTML link; return other links unchanged.

    Args:
        href: The link to convert.
        file_ext: The new extension, with or without the leading dot.
    """
    if not is_doc(href):
        return href
    parts = urlsplit(href)
    path = PurePosixPath(parts.path).with_suffix(f".{file_ext.lstrip('.')}")
    return iri_to_uri(parts._replace(path=str(path)).geturl())


def abs_asset_href(href: str, base_url: str) -> str:
    """Resolve a relative asset URL against `base_url`.

    URLs with a scheme and root-relative paths are only converted to URIs.
    """
    if urlsplit(href).scheme or href.startswith("/"):
        return iri_to_uri(href)
    return iri_to_uri(urljoin(base_url, href))


def prep_doc(soup: BeautifulSoup, base_url: str, file_ext: str = "txt") -> None:
    """Rewrite document links and resolve image URLs in `soup`, in place.

    Malformed URLs are left as they are, so one bad link cannot stop a conversion.

    Args:
        soup: The parsed HTML to modify.
        base_url: Base URL for relative `src` attributes.
        file_ext: Extension that replaces `.html` in relative links.
    """
    for tag in soup.select("a[href]"):
        with contextlib.suppress(ValueError):
            tag["href"] = rel_txt_href(str(tag["href"]), file_ext)
    for tag in soup.select("[src]"):
        with contextlib.suppress(ValueError):
            tag["src"] = abs_asset_href(str(tag["src"]), base_url)
