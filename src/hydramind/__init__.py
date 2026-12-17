"""HydraMind persistent memory server."""

from importlib.metadata import PackageNotFoundError, version

from hydramind.db import HydraDB, HydraDBConfig, HydraDBError

try:
    __version__ = version("hydramind")
except PackageNotFoundError:  # running from a source tree that was never installed
    __version__ = "0+unknown"

__all__ = ["HydraDB", "HydraDBConfig", "HydraDBError", "__version__"]
