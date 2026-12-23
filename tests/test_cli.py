# this_file: tests/test_cli.py
"""Tests of the command-line interface."""

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from html22text.__main__ import _parse_kill_tags, cli

Run = Callable[..., str]


@pytest.fixture
def run(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> Run:
    """Return a function that runs the CLI in-process and returns its stdout."""

    def _run(*args: str) -> str:
        monkeypatch.setattr(sys, "argv", ["html22text", *args])
        cli()
        return capsys.readouterr().out

    return _run


def test_cli_when_run_as_module_then_converts() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "html22text", "<p>Hello <b>World</b></p>", "--markdown"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout == "Hello **World**\n\n"


def test_cli_help_lists_the_options(
    run: Run, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as exit_info:
        run("--help")
    assert exit_info.value.code == 0
    captured = capsys.readouterr()
    help_text = captured.out + captured.err
    assert "--kill_tags" in help_text
    assert "FIRE_METADATA" not in help_text


def test_cli_when_unknown_option_then_fails(run: Run) -> None:
    with pytest.raises(SystemExit) as exit_info:
        run("<p>x</p>", "--no_such_option")
    assert exit_info.value.code != 0


def test_cli_defaults_to_plain_text(run: Run) -> None:
    assert run("<p>Hello <b>World</b></p>") == "Hello World\n\n"


def test_cli_when_input_looks_like_a_number_then_treated_as_text(run: Run) -> None:
    assert run("123") == "123\n\n"


def test_cli_file_input(run: Run, tmp_path: Path) -> None:
    path = tmp_path / "page.html"
    path.write_text("<p>From <em>file</em></p>", encoding="utf-8")
    assert run(str(path), "--is_input_path", "--markdown") == "From _file_\n\n"


def test_cli_when_file_missing_then_fails(run: Run, tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        run(str(tmp_path / "missing.html"), "--is_input_path")


@pytest.mark.parametrize(
    "kill_tags",
    [
        "nav,i",
        '["nav","i"]',
        "nav, .ad",
        "nav,#ad",
        "nav,p #ad",
        "nav,[hidden]",
        "[hidden],nav",
    ],
)
def test_cli_kill_tags(run: Run, kill_tags: str) -> None:
    html = '<nav>Menu</nav><p>Text<i id="ad" class="ad" hidden>Ad</i></p>'
    assert run(html, "--kill_tags", kill_tags).strip() == "Text"


def test_cli_when_kill_tags_is_an_attribute_selector_then_applied(run: Run) -> None:
    assert run("<p>a</p><p hidden>b</p>", "--kill_tags", "[hidden]") == "a\n\n"


def test_cli_text_options(run: Run) -> None:
    html = '<p id="x"><q>1</q> <a href="p.html">2</a></p><p>3</p>'
    output = run(
        html,
        "--markdown",
        "--selector=#x",
        "--open_quote=«",
        "--close_quote=»",
        "--file_ext_override=txt",
    )
    assert output.strip() == "«1» [2](<p.txt>)"


def test_cli_can_chain_a_str_method(run: Run) -> None:
    assert run("<p>HELLO</p>", "-", "lower") == "hello\n\n"


@pytest.mark.parametrize("value", ["nav", "[hidden]", "[1]", "1"])
def test_parse_kill_tags_when_not_a_list_of_strings_then_unchanged(value: str) -> None:
    assert _parse_kill_tags(value) == value
