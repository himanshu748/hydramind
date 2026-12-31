"""Shared informational flags for the three HydraMind commands."""

from argparse import ArgumentParser

from hydramind import __version__


def handle_info_flags(prog: str, description: str) -> None:
    parser = ArgumentParser(prog=prog, description=description, allow_abbrev=False)
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    # Older entry points ignored extra arguments supplied by MCP hosts.
    parser.parse_known_args()
