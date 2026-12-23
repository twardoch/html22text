<!-- this_file: CONTRIBUTING.md -->

# Contributing to html22text

You need [uv](https://docs.astral.sh/uv/) and git.

```bash
git clone https://github.com/twardoch/html22text.git
cd html22text
uv sync              # create .venv with the package and the dev tools
./build.sh test      # format check, lint, type check, tests with coverage
./build.sh           # the same, then build the package into dist/
```

To run the checks on every commit: `uvx pre-commit install`.

## Pull requests

- Add a test for each behaviour you add or fix. CI requires 100% coverage.
- `tests/data/sample.md` and `sample.txt` hold the expected output for
  `sample.html`. If your change alters them on purpose, say so.
- Note user-visible changes under `[Unreleased]` in [CHANGELOG.md](CHANGELOG.md).

## Bugs

[Open an issue](https://github.com/twardoch/html22text/issues) with the HTML input,
the options, the output you got and the output you expected.

## Releases (maintainers)

The version comes from the latest `vX.Y.Z` git tag through hatch-vcs, which writes
the gitignored `src/html22text/__version__.py` at build time. Never edit it by hand.

1. Rename `[Unreleased]` in `CHANGELOG.md` to the new version, commit and push.
1. Run `./publish.sh`. It tags the commit with `gitnextver`, creates the GitHub
   release and uploads to PyPI. If an upload fails, run it again: it resumes the
   release of the current tag.
