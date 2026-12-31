"""HydraMind persistent memory server."""

from importlib.metadata import PackageNotFoundError, version

from hydramind.db import HydraDB, HydraDBConfig, HydraDBError

try:
    __version__ = version("hydramind")
except PackageNotFoundError:
    __version__ = "unknown"  # Running directly from an uninstalled source checkout.

__all__ = ["HydraDB", "HydraDBConfig", "HydraDBError"]
