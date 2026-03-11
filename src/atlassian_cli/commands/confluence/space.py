"""Confluence space commands."""

from __future__ import annotations

from typing import Annotated

import typer

from atlassian_cli.clients import get_confluence_client
from atlassian_cli.formatters import output
from atlassian_cli.types import OutputFormat

app = typer.Typer(name="space", help="Confluence space commands")


@app.command("list")
def list_spaces(
    output_format: Annotated[
        OutputFormat,
        typer.Option("--output", "-o", help="Output format"),
    ] = OutputFormat.TABLE,
    limit: Annotated[
        int,
        typer.Option("--limit", "-l", help="Maximum number of results"),
    ] = 25,
    offset: Annotated[
        int,
        typer.Option("--offset", help="Starting position"),
    ] = 0,
) -> None:
    """List all Confluence spaces."""
    client = get_confluence_client()
    spaces = client.get_all_spaces(start=offset, limit=limit)

    # Extract space data
    results = spaces.get("results", [])
    data = [
        {
            "key": s.get("key", ""),
            "name": s.get("name", ""),
            "type": s.get("type", ""),
        }
        for s in results
    ]

    output(data, output_format, columns=["key", "name", "type"], title="Spaces")


@app.command("get")
def get_space(
    space_key: Annotated[str, typer.Argument(help="Space key")],
    output_format: Annotated[
        OutputFormat,
        typer.Option("--output", "-o", help="Output format"),
    ] = OutputFormat.TEXT,
) -> None:
    """Get details of a specific space."""
    client = get_confluence_client()
    space = client.get_space(space_key, expand="description.plain,homepage")

    data = {
        "key": space.get("key", ""),
        "name": space.get("name", ""),
        "type": space.get("type", ""),
        "description": space.get("description", {}).get("plain", {}).get("value", ""),
        "homepage_id": space.get("homepage", {}).get("id", ""),
    }

    output(data, output_format)
