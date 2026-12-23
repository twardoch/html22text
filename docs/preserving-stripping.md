---
layout: default
title: What gets preserved and what gets stripped
this_file: docs/preserving-stripping.md
---

# What gets preserved and what gets stripped

`html22text` converts HTML to Markdown or plain text. The tables below show
which HTML constructs survive in each output mode.

______________________________________________________________________

## Markdown mode (`markdown=True`)

| HTML construct                     | Markdown output                               | Notes                                                                         |
| ---------------------------------- | --------------------------------------------- | ----------------------------------------------------------------------------- |
| `<h1>…<h6>`                        | `# …` through `###### …`                      | ATX-style headers                                                             |
| `<p>`                              | Paragraph separated by blank lines            |                                                                               |
| `<strong>`, `<b>`                  | `**…**`                                       |                                                                               |
| `<em>`, `<i>`                      | `_…_`                                         |                                                                               |
| `<a href="…">`                     | `[text](<url>)`                               | Relative `.html` links become `.md`, or `file_ext_override`                   |
| `<img src="…" alt="…">`            | `![alt](src)`                                 | Removed when `kill_images=True`; `default_image_alt` fills in a missing `alt` |
| `<code>`                           | `` `…` ``                                     | Inline code                                                                   |
| `<pre>`                            | Indented block between `[code]` and `[/code]` |                                                                               |
| `<ul>` / `<ol>` / `<li>`           | `-` or `1.` list items                        |                                                                               |
| `<blockquote>`                     | `> …` indentation                             |                                                                               |
| `<table>`                          | Pipe table with padded columns                |                                                                               |
| `<mark>`, `<kbd>`                  | Plain text content only                       | Tags stripped, text kept                                                      |
| `<s>`, `<strike>`, `<del>`         | `~~…~~`                                       | Removed when `kill_strikethrough=True`                                        |
| `<q>`                              | Wrapped with `open_quote` / `close_quote`     |                                                                               |
| `<script>`, `<style>`              | **Stripped**                                  | Always                                                                        |
| HTML comments                      | **Stripped**                                  |                                                                               |
| HTML entities (`&amp;`, `&lt;`, …) | Decoded to Unicode                            |                                                                               |
| Internationalized image URLs       | Punycode host, percent-encoded path           |                                                                               |

### Example — Markdown

```python
from html22text import html22text

html = """
<h1>Title</h1>
<p>A paragraph with <strong>bold</strong> and <em>italic</em>.</p>
<ul>
  <li>Item one</li>
  <li>Item two with <a href="page.html">a link</a></li>
</ul>
<blockquote>A quoted passage.</blockquote>
<script>trackMe();</script>
"""

print(html22text(html, markdown=True, kill_tags=["script"]))
```

Output:

```markdown
# Title

A paragraph with **bold** and _italic_.

  - Item one
  - Item two with [a link](<page.md>)

> A quoted passage.
```

______________________________________________________________________

## Plain-text mode (`markdown=False`)

| HTML construct             | Plain-text output                                   | Notes                                                         |
| -------------------------- | --------------------------------------------------- | ------------------------------------------------------------- |
| `<h1>…<h6>`                | Header text with `#` prefix                         | html2text still uses ATX syntax                               |
| `<p>`                      | Text separated by blank lines                       |                                                               |
| `<strong>`, `<b>`          | Plain text only (markers removed)                   |                                                               |
| `<em>`, `<i>`              | Plain text only (markers removed)                   |                                                               |
| `<a href="…">`             | Link text only                                      | href discarded                                                |
| `<img>`                    | Discarded                                           | Including the alt text                                        |
| `<code>`                   | `` `…` ``                                           | html2text keeps the backticks                                 |
| `<pre>`                    | Indented block                                      |                                                               |
| `<s>`, `<strike>`, `<del>` | `~~…~~`                                             | Removed when `kill_strikethrough=True`                        |
| `<ul>` / `<ol>` / `<li>`   | Indented items                                      | `<ol>` keeps its numbers, `<ul>` has no `-`                   |
| `<blockquote>`             | `> …` by default                                    | Wrapped in `open_quote`/`close_quote` when `block_quote=True` |
| `<q>`                      | Wrapped with `open_quote` / `close_quote`           | Default `“…”`                                                 |
| `<table>`                  | Pipe-table (html2text renders tables in both modes) |                                                               |
| `<mark>`, `<kbd>`          | Plain text content only                             |                                                               |
| HTML entities              | Decoded to Unicode                                  |                                                               |

### Example — plain text

```python
from html22text import html22text

html = """
<h2>Section</h2>
<p>Some text with <em>emphasis</em>.</p>
<blockquote>An important note.</blockquote>
<q>A short quote.</q>
"""

print(
    html22text(html, markdown=False, block_quote=True, open_quote="«", close_quote="»")
)
```

Output:

```
## Section

Some text with emphasis.

«An important note.»

«A short quote.»
```

______________________________________________________________________

## Content filtering with `kill_tags`

The `kill_tags` parameter accepts a comma-separated string **or** a list of
CSS selectors. Matched elements and all their children are removed before
conversion.

```python
html = """
<nav class="site-nav"><a href="/">Home</a></nav>
<main>
  <p>Article text.</p>
  <aside class="ad">Buy now!</aside>
</main>
"""

result = html22text(
    html,
    markdown=True,
    kill_tags=["nav", ".ad"],  # list form
)
# kill_tags="nav,.ad"            # string form — equivalent
```

Result:

```markdown
Article text.
```

______________________________________________________________________

## Link handling (Markdown mode)

| Scenario                                                       | Behaviour                                                                        |
| -------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| Relative `.html` link, with or without `?query` or `#fragment` | Extension becomes `.md`, or `file_ext_override`: `page.html#top` → `page.md#top` |
| Relative image URL + `base_url`                                | Resolved to an absolute URL                                                      |
| Root-relative image URL (`/img.png`)                           | Not resolved, only percent-encoded                                               |
| Percent-encoded link (`%20`)                                   | Preserved as-is (no double-encoding)                                             |
| HTML entity in href (`&amp;`)                                  | Decoded to `&` by the HTML parser                                                |
| Absolute link                                                  | Unchanged                                                                        |
| Absolute image URL                                             | IDN host converted to Punycode, path percent-encoded                             |
| Fragment (`#section`)                                          | Unchanged                                                                        |
| `mailto:` link                                                 | Unchanged                                                                        |
