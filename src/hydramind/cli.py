"""Command-line argument handling shared by HydraMind's entry points."""

from __future__ import annotations

import argparse

from hydramind import __version__


def parse_args(prog: str, description: str, argv: list[str] | None = None) -> None:
    """Handle --help and --version before any HydraDB connection is attempted."""

    parser = argparse.ArgumentParser(prog=prog, description=description)
    parser.add_argument("--version", action="version", version=f"{prog} {__version__}")
    parser.parse_args(argv)
