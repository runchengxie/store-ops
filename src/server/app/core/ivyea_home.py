"""Resolve Agent data paths without caching settings before dotenv loads."""
import os
from pathlib import Path


def ivyea_home() -> Path:
    """Use the same data root as IvyeaAgent, independent of binary discovery."""
    return Path(os.environ.get("IVYEA_HOME") or Path.home() / ".ivyea")
