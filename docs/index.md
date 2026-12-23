---
layout: default
title: html22text
this_file: docs/index.md
---

# html22text

Convert HTML to well-formatted Markdown or clean plain text.

Built on [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/) and
[html2text](https://github.com/Alir3z4/html2text), `html22text` adds smart
link resolution, CSS-selector content filtering, and configurable quoting.

## Quick start

```bash
pip install html22text
```

```python
from html22text import html22text

# Markdown output
md = html22text("<p>Hello <b>world</b>!</p>", markdown=True)
# → "Hello **world**!\n"

# Plain-text output
txt = html22text("<p>Hello <b>world</b>!</p>", markdown=False)
# → "Hello world!\n"
```

## Pages

- [What gets preserved and what gets stripped](preserving-stripping.md)

## API reference

```python
html22text(
    html_content,              # HTML string, or a file path
    is_input_path=False,       # True: html_content is a file path
    markdown=False,            # True: Markdown; False: plain text
    selector="html",           # convert only the first match
    base_url="",               # Markdown: base for relative image URLs
    open_quote="“",            # opening quote for <q>
    close_quote="”",           # closing quote for <q>
    block_quote=False,         # plain text: treat <blockquote> like <q>
    default_image_alt="",      # Markdown: alt text for images without one
    kill_strikethrough=False,  # remove <s>, <strike> and <del>
    kill_tags=None,            # CSS selectors to remove (str or list)
    kill_images=False,         # Markdown: remove images
    file_ext_override="",      # Markdown: replaces .html in relative links ("md")
) -> str
```

Full documentation: <https://github.com/twardoch/html22text>
