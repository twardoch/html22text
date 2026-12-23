<!-- this_file: CHANGELOG.md -->

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.3] - 2026-12-23

First release on PyPI.

### Fixed

- CLI: `--kill_tags "script,nav"` crashed with `'tuple' object has no attribute 'split'`.
- CLI: `--kill_tags` lost everything after a `#`, as in `"p #ad"`, and misread selectors
  such as `[hidden]`.
- CLI: text options are taken literally, so `123` stays text and quotes inside a value
  are kept.
- `kill_strikethrough` had no effect. It now removes `<s>`, `<strike>` and `<del>`.
- `kill_tags` is applied to the original HTML, so it can match `<kbd>`, `<mark>` and
  original link targets, and `p` no longer removes blockquotes when `block_quote` is set.
- `kill_tags` accepts selectors that contain commas, such as `:is(nav, footer)`.
- Relative links with a query or fragment (`page.html#top`) are rewritten too, and
  links that only end in `.html` inside the query (`view?f=a.html`) no longer are.
- Credentials and IPv6 brackets are kept in image URLs, and a malformed URL no longer
  stops the conversion.
- The documentation described `base_url`, `default_image_alt`, `<pre>` and the default
  link extension incorrectly.

### Changed

- The version is written to a gitignored `__version__.py` by hatch-vcs.
- `beautifulsoup4>=4.13`, `fire>=0.7` and `html2text>=2024.2.25` are required; `soupsieve` is now a declared
  dependency.
- `url_utils`: `prep_doc()` modifies the soup in place and returns nothing;
  `_iri_to_uri_urllib()` is now `iri_to_uri()`; `replace_asset_hrefs()` is gone.
- Development tools moved from the `dev` extra to a dependency group (`uv sync`).
- `publish.sh` also creates the GitHub release and can resume a failed upload.

### Added

- `py.typed` marker: the package ships its type annotations.
- CI on GitHub Actions, for Python 3.10 to 3.14.
- Tests now cover 100% of lines and branches.

### Removed

- Obsolete planning notes, scripts, requirements files, workflow templates and the
  `llms.txt` snapshot. `INSTALL.md` is folded into the README.

## [1.0.2] - 2026-12-14

### Changed

- Reformatted the code, configuration and documentation.

## [1.0.1] - 2026-10-13

### Changed

- Packaged for PyPI, so that `vexy-mkdocs-text-export` can depend on `html22text` instead of
  bundling it. (PyPI refused the upload; 1.0.3 is the first version there.)
- `__version__` now reads the installed package version instead of the fixed `"0.0.0"`.
- `build.sh` runs the tests and builds into a clean `dist/`; `publish.sh` uses `uvx gitnextver` and `uv publish`.
- The sdist no longer ships `.github/` and `.vscode/`; it includes `LICENSE` and `CHANGELOG.md`.

## [1.0.0] - 2026-06-29

### Added

- `docs/` directory with Jekyll-compatible documentation:
  - `docs/index.md` — API overview and quick-start
  - `docs/preserving-stripping.md` — full table of what Markdown and plain-text
    modes preserve vs. strip, with worked examples and link-handling reference
- `kill_tags` now accepts a `list[str]` in addition to a comma-separated string,
  matching what the test suite and direct Python callers naturally pass.

### Changed

- `html22text()` return value: empty or whitespace-only output now returns `""`
  instead of `"\n"`, making empty-HTML edge cases easier to check.
- `_iri_to_uri_urllib()`: added `%` to the percent-encode safe chars so that
  already-encoded sequences (e.g. `%20`) are not double-encoded to `%2520`.
- README rewritten to ~120 lines; "Technical Details / How the Code Works" block
  moved to `docs/preserving-stripping.md`.

### Fixed

- `kill_tags` list-type argument raised `AttributeError: 'list' has no attribute 'split'` — now handled correctly for both `str` and `list[str]` inputs.
- CLI tests hardcoded `cwd="/root/repo"` (a Linux Docker path) and `"python"`
  (not available on macOS); rewritten to use `sys.executable` and the real repo
  root.
- `test_special_characters_in_links` asserted `.html` extension after conversion
  that rewrites it to `.md`; assertion corrected to `.md`.
- Two image-only plain-text tests expected `"\n"` but the function now correctly
  returns `""` for whitespace-only output; tests updated to expect `""`.
- `test_full_workflow` blockquote assertion required the opening quote character
  to immediately precede the text, but html2text inserts a space; assertion
  loosened to check the text content only.
- `test_cli_help` checked `stdout` for "html22text" but Fire writes help to
  `stderr` and names the module `__main__.py`; assertion updated to check both
  streams for "html".

### Added

- Initial `PLAN.md`, `TODO.md`, and `CHANGELOG.md` for streamlining project.
- Robust fallback mechanism for `SelectorSyntaxError` import, attempting `bs4`, then `soupsieve.util`, then a dummy class.

### Changed

- Refactored URL handling functions (`is_doc`, `rel_txt_href`, `abs_asset_href`) to use `urllib.parse` instead of `weasyprint.urls`.
- Reorganized `HTML2Text` option settings within `html22text` function for clarity and consistency.
- Simplified HTML tag manipulation logic for plain text conversion:
  - Now relies on `html2text`'s native handling for tables, lists (`<ul>`, `<ol>`, `<li>`), headers (`<h1>`-`<h6>`), `<figure>`, `<label>`, and `<code>` tags, instead of specific pre-conversions to `<p>`, `<div>`, or `<q>`.
  - `html2text.HTML2Text.ignore_tables` is now consistently set to `False`, enabling native table processing by `html2text` for both Markdown and plain text outputs.
  - The `block_quote` parameter still controls `<blockquote>` transformation to `<q>` for plain text; otherwise, `html2text`'s default indentation for `<blockquote>` is used.
  - Stripping of `<mark>` and `<kbd>` tags (keeping their content) remains.
- Modified `html2text` to enable code marking (`[code]...[/code]`) for Markdown output by setting `HTML2Text.mark_code = True` when `markdown=True`.
- Corrected various linting and type annotation issues identified by Ruff and Mypy across the codebase.
- Changed `ValueError` to `TypeError` for unexpected list `href` attributes in `<link>` tags, as suggested by Ruff (TRY004).
- Updated tests to reflect changes in default plain text output for tables, blockquotes, and lists.

### Removed

- Removed `weasyprint` dependency from the project (`pyproject.toml`, mypy checks in `.pre-commit-config.yaml`).
- Removed the `plain_tables` parameter and its associated custom table formatting logic from the `html22text` function and its docstring; `html2text`'s native table rendering is now used.
- Removed an unlikely-to-occur check and warning for `<a>` tag `href` attributes being a list within the `prep_doc` function.

### Fixed

- Corrected CLI handling of the `kill_tags` parameter. It now accepts a single comma-separated string of CSS selectors (e.g., `--kill_tags "script,.ad"`) instead of attempting to parse multiple arguments. This resolves issues with `python-fire` misinterpreting individual characters of a selector as separate list items.
