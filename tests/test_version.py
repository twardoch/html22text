# this_file: tests/test_version.py
"""Tests of the version that hatch-vcs derives from the git tag."""

import re
from importlib.metadata import version

import html22text


def test_version_matches_the_installed_distribution() -> None:
    assert html22text.__version__ == version("html22text")


def test_version_starts_with_three_numbers() -> None:
    assert re.match(r"\d+\.\d+\.\d+", html22text.__version__)
