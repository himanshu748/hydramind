"""Command-line checks that never start a server or open a database."""

import sys
from collections.abc import Callable
from importlib.metadata import version

import pytest

from hydramind import server, web


def test_mcp_reports_installed_version() -> None:
    assert server.mcp.version == version("hydramind")


@pytest.mark.parametrize(
    ("command", "entrypoint"),
    [
        ("hydramind", server.main),
        ("hydramind-http", server.http_main),
        ("hydramind-ui", web.main),
    ],
)
@pytest.mark.parametrize("flag", ["--version", "--help"])
def test_information_flags_exit_before_startup(
    command: str,
    entrypoint: Callable[[], None],
    flag: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def unexpected_startup(*args: object, **kwargs: object) -> None:
        pytest.fail("information flags must exit before startup")

    monkeypatch.setattr(server.mcp, "run", unexpected_startup)
    monkeypatch.setattr(web, "HydraDB", unexpected_startup)
    monkeypatch.setenv("HYDRAMIND_MCP_PORT", "invalid")
    monkeypatch.setenv("HYDRAMIND_UI_PORT", "invalid")
    monkeypatch.setattr(sys, "argv", [command, flag])

    with pytest.raises(SystemExit) as exc:
        entrypoint()

    assert exc.value.code == 0
    output = capsys.readouterr()
    assert output.err == ""
    if flag == "--version":
        assert output.out == f"{command} {version('hydramind')}\n"
    else:
        assert command in output.out
        assert "--version" in output.out


@pytest.mark.parametrize("args", [[], ["--ver"]])
def test_stdio_launch_keeps_stdout_for_mcp(
    args: list[str], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    transports: list[str] = []
    monkeypatch.setattr(server.mcp, "run", lambda *, transport: transports.append(transport))
    monkeypatch.setattr(sys, "argv", ["hydramind", *args])
    server.main()
    assert transports == ["stdio"]
    assert capsys.readouterr().out == ""
