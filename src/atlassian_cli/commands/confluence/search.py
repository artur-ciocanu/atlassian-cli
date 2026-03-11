"""Confluence search command."""

from __future__ import annotations

from typing import Annotated

import typer
from rich.console import Console

from atlassian_cli.clients import get_confluence_client
from atlassian_cli.formatters import output
from atlassian_cli.types import OutputFormat

app = typer.Typer(name="search", help="Confluence search")
console = Console()


@app.command("cql")
def search_cql(
    query: Annotated[str, typer.Argument(help="CQL query string")],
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
    all_results: Annotated[
        bool,
        typer.Option("--all", help="Fetch all results (may be slow)"),
    ] = False,
) -> None:
    """Search Confluence using CQL (Confluence Query Language)."""
    client = get_confluence_client()

    if all_results:
        console.print("[yellow]Warning: Fetching all results may take a while...[/yellow]")
        results = _fetch_all_cql_results(client, query)
    else:
        response = client.cql(query, start=offset, limit=limit)
        results = response.get("results", [])

        # Show pagination info
        total = response.get("totalSize", len(results))
        if total > offset + len(results):
            console.print(
                f"[dim]Showing {offset + 1}-{offset + len(results)} of {total} results. "
                f"Use --offset {offset + limit} for next page.[/dim]"
            )

    # Extract relevant data
    data = [
        {
            "id": r.get("content", {}).get("id", r.get("id", "")),
            "type": r.get("content", {}).get("type", r.get("type", "")),
            "title": r.get("content", {}).get("title", r.get("title", "")),
            "space": r.get("content", {}).get("space", {}).get("key", ""),
        }
        for r in results
    ]

    output(data, output_format, columns=["id", "type", "title", "space"], title="Search Results")


def _fetch_all_cql_results(client: object, query: str) -> list[dict]:
    """Fetch all CQL results with pagination."""
    all_results: list[dict] = []
    start = 0
    limit = 100

    while True:
        response = client.cql(query, start=start, limit=limit)  # type: ignore
        results = response.get("results", [])
        all_results.extend(results)

        if len(results) < limit:
            break
        start += limit

    return all_results
