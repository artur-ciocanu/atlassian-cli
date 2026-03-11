"""Shared type definitions."""

from enum import Enum
from typing import Any


class OutputFormat(str, Enum):
    """Supported output formats."""

    JSON = "json"
    YAML = "yaml"
    TABLE = "table"
    TEXT = "text"


# Type aliases for API responses
JsonDict = dict[str, Any]
JsonList = list[JsonDict]
