<!-- this_file: README.md -->

# html22text

Convert HTML to well-formatted Markdown or clean plain text.

Built on [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/) and
[html2text](https://github.com/Alir3z4/html2text), `html22text` adds smart
link resolution, CSS-selector content filtering, and configurable quoting.

**What it does:**

- **HTML to Markdown** — preserves headers, lists, code blocks, tables, links
- **HTML to plain text** — strips markup, preserves readable structure
- **Smart link handling** — rewrites relative `.html` links to the converted
  files, resolves relative image URLs, converts IRIs to URIs without
  double-encoding
- **Content filtering** — remove any elements by CSS selector (`kill_tags`)

See [docs/preserving-stripping.md](docs/preserving-stripping.md) for a full
table of what each mode keeps and drops.

## Installation

```bash
pip install html22text        # into the current environment
uv tool install html22text    # as a command-line tool
uvx html22text --help         # run without installing
```

The latest development version installs straight from GitHub:

```bash
pip install git+https://github.com/twardoch/html22text
```

Requires Python 3.10 or later.

## Command-line usage

```bash
# Plain text from an HTML file
html22text page.html --is_input_path

# Markdown from a string
html22text "<p>Hello <b>World</b></p>" --markdown

# Markdown with link rewriting and tag removal
html22text page.html --is_input_path \
    --markdown \
    --base_url "http://example.com/" \
    --file_ext_override md \
    --kill_tags "script,nav,.ads"

# Chain a Python str method (powered by python-fire)
html22text "<p>HELLO</p>" - lower
```

Full option list: `html22text --help`

## Python API

```python
from html22text import html22text

# Markdown
md = html22text(
    "<h1>Title</h1><p><a href='page.html'>link</a></p>",
    markdown=True,
    base_url="https://example.com/",
    file_ext_override="md",
    kill_tags=["script", "style"],  # list or comma-separated string
)

# Plain text with custom quoting
txt = html22text(
    "<p>Text</p><blockquote>A quote.</blockquote>",
    markdown=False,
    block_quote=True,
    open_quote="« ",
    close_quote=" »",
)
```

### Parameters

| Parameter            | Type                           | Default  | Description                                                               |
| -------------------- | ------------------------------ | -------- | ------------------------------------------------------------------------- |
| `html_content`       | `str`                          | —        | HTML string or file path                                                  |
| `is_input_path`      | `bool`                         | `False`  | Treat `html_content` as the path of a UTF-8 file                          |
| `markdown`           | `bool`                         | `False`  | `True` → Markdown; `False` → plain text                                   |
| `selector`           | `str`                          | `"html"` | Convert only the first match of this CSS selector; everything if none     |
| `base_url`           | `str`                          | `""`     | Markdown: base URL for relative image URLs                                |
| `open_quote`         | `str`                          | `"“"`    | Opening quote for `<q>`                                                   |
| `close_quote`        | `str`                          | `"”"`    | Closing quote for `<q>`                                                   |
| `block_quote`        | `bool`                         | `False`  | Plain text: treat `<blockquote>` like `<q>`                               |
| `default_image_alt`  | `str`                          | `""`     | Markdown: alt text for images that have none                              |
| `kill_strikethrough` | `bool`                         | `False`  | Remove `<s>`, `<strike>` and `<del>` with their content                   |
| `kill_tags`          | `str \| Sequence[str] \| None` | `None`   | CSS selectors to remove, comma-separated or as a list                     |
| `kill_images`        | `bool`                         | `False`  | Markdown: remove images (plain text never has any)                        |
| `file_ext_override`  | `str`                          | `""`     | Markdown: extension that replaces `.html` in relative links, default `md` |

## Documentation

- [What gets preserved and what gets stripped](docs/preserving-stripping.md)
- [Changelog](CHANGELOG.md)
- [Contributing](CONTRIBUTING.md): development setup and releases

## License

MIT License — see [LICENSE](LICENSE).
