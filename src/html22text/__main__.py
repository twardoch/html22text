# this_file: src/html22text/__main__.py
"""Command-line interface: exposes `html22text()` through python-fire."""

import ast
import contextlib
from collections.abc import Iterable
from typing import TextIO

import fire
from fire import decorators

from .html22text import html22text

# Fire evaluates arguments as Python literals, so "2024" would arrive as an int and
# everything after a "#" would be lost as a comment. These parameters are always text.
_TEXT_PARAMETERS = (
    "html_content",
    "selector",
    "base_url",
    "open_quote",
    "close_quote",
    "default_image_alt",
    "file_ext_override",
)


def _parse_kill_tags(value: str) -> str | list[str]:
    """Return a list if `value` is one, such as `["nav", ".ad"]`; else `value` itself.

    CSS selectors such as `[hidden]` also start with a bracket, but are not literals.
    """
    with contextlib.suppress(SyntaxError, ValueError):
        literal = ast.literal_eval(value)
        if isinstance(literal, list) and all(isinstance(i, str) for i in literal):
            return literal
    return value


def _display(lines: Iterable[str], out: TextIO) -> None:
    """Print Fire's output directly instead of opening a pager."""
    print(*lines, file=out)


def cli() -> None:
    """Run the `html22text` command."""
    fire.core.Display = _display
    # Fire stores the parse functions in an attribute of the function and would list
    # it in the help as a subcommand, unless its name starts with an underscore.
    decorators.FIRE_METADATA = "_FIRE_METADATA"
    parsers = dict.fromkeys(_TEXT_PARAMETERS, str) | {"kill_tags": _parse_kill_tags}
    fire.Fire(decorators.SetParseFns(**parsers)(html22text))


if __name__ == "__main__":
    cli()
