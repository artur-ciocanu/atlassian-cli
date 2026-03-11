"""Output formatting utilities."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

import yaml
from rich.console import Console
from rich.table import Table

from atlassian_cli.types import OutputFormat

console = Console()


def format_json(data: Any) -> str:
    """Format data as JSON."""
    return json.dumps(data, indent=2, default=str)


def format_yaml(data: Any) -> str:
    """Format data as YAML."""
    return yaml.dump(data, default_flow_style=False, allow_unicode=True, sort_keys=False)


def format_text(data: Any) -> str:
    """Format data as plain text."""
    if isinstance(data, dict):
        lines: list[str] = []
        for key, value in data.items():
            if isinstance(value, dict | list):
                value = json.dumps(value, default=str)
            lines.append(f"{key}: {value}")
        return "\n".join(lines)
    if isinstance(data, list):
        return "\n".join(format_text(item) for item in data)
    return str(data)


def format_table(
    data: list[dict[str, Any]],
    columns: list[str] | None = None,
    title: str | None = None,
) -> None:
    """Format data as a rich table and print to console."""
    if not data:
        console.print("[dim]No results[/dim]")
        return

    if columns is None:
        columns = list(data[0].keys())

    table = Table(title=title, show_header=True, header_style="bold")
    for col in columns:
        table.add_column(col)

    for row in data:
        table.add_row(*[str(row.get(col, "")) for col in columns])

    console.print(table)


def output(
    data: Any,
    format: OutputFormat,
    columns: list[str] | None = None,
    title: str | None = None,
    file: TextIO | None = None,
) -> None:
    """Output data in the specified format."""
    # Get stdout at call time, not import time, for test compatibility
    out = file if file is not None else sys.stdout
    if format == OutputFormat.JSON:
        print(format_json(data), file=out)
    elif format == OutputFormat.YAML:
        print(format_yaml(data), file=out)
    elif format == OutputFormat.TEXT:
        print(format_text(data), file=out)
    elif format == OutputFormat.TABLE:
        if isinstance(data, list):
            format_table(data, columns=columns, title=title)
        else:
            # Single item - format as text
            print(format_text(data), file=out)
