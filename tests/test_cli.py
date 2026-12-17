"""Command-line flags that must work without a running HydraDB."""

from __future__ import annotations

import os
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

import hydramind
from hydramind.cli import parse_args
from hydramind.server import mcp

ROOT = Path(__file__).resolve().parents[1]


def test_version_comes_from_package_metadata() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    assert hydramind.__version__ == project["version"]
    assert mcp.version == hydramind.__version__


def test_version_flag_prints_and_exits(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        parse_args("hydramind", "test", ["--version"])
    assert exit_info.value.code == 0
    assert capsys.readouterr().out == f"hydramind {hydramind.__version__}\n"


def test_no_arguments_is_a_normal_launch() -> None:
    parse_args("hydramind", "test", [])


def test_unknown_arguments_fail_clearly(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        parse_args("hydramind", "test", ["--bogus"])
    assert exit_info.value.code == 2
    assert "unrecognized arguments: --bogus" in capsys.readouterr().err


@pytest.mark.parametrize(
    "entry_point",
    [
        "from hydramind.server import main; main()",
        "from hydramind.server import http_main; http_main()",
        "from hydramind.web import main; main()",
    ],
)
def test_entry_points_answer_version_without_hydradb(entry_point: str) -> None:
    env = {**os.environ, "HYDRAMIND_URI": "neo4j://127.0.0.1:1"}
    env.pop("HYDRAMIND_TOKEN", None)
    env.pop("HYDRAMIND_PASSWORD", None)
    result = subprocess.run(
        [sys.executable, "-c", f"import sys; sys.argv[1:] = ['--version']; {entry_point}"],
        capture_output=True,
        text=True,
        timeout=30,
        env=env,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip().endswith(hydramind.__version__)
