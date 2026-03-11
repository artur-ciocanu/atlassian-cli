"""Jira search command."""

from __future__ import annotations

from typing import Annotated

import typer
from rich.console import Console

from atlassian_cli.clients import get_jira_client
from atlassian_cli.formatters import output
from atlassian_cli.types import OutputFormat

app = typer.Typer(name="search", help="Jira search")
console = Console()


@app.command("jql")
def search_jql(
    query: Annotated[str, typer.Argument(help="JQL query string")],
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
    fields: Annotated[
        str,
        typer.Option("--fields", help="Comma-separated fields to return"),
    ] = "key,summary,status,assignee,priority",
) -> None:
    """Search Jira issues using JQL (Jira Query Language)."""
    client = get_jira_client()

    field_list = [f.strip() for f in fields.split(",")]

    if all_results:
        console.print("[yellow]Warning: Fetching all results may take a while...[/yellow]")
        issues = _fetch_all_jql_results(client, query, field_list)
    else:
        response = client.jql(query, start=offset, limit=limit, fields=field_list)
        issues = response.get("issues", []) if response else []  # type: ignore[union-attr]

        # Show pagination info
        total = response.get("total", len(issues)) if response else len(issues)  # type: ignore[union-attr]
        if total > offset + len(issues):
            console.print(
                f"[dim]Showing {offset + 1}-{offset + len(issues)} of {total} results. "
                f"Use --offset {offset + limit} for next page.[/dim]"
            )

    # Extract relevant data
    data = [_extract_issue_data(issue) for issue in issues]

    output(
        data,
        output_format,
        columns=["key", "summary", "status", "assignee", "priority"],
        title="Search Results",
    )


def _extract_issue_data(issue: dict) -> dict:
    """Extract display data from an issue."""
    fields = issue.get("fields", {})
    return {
        "key": issue.get("key", ""),
        "summary": fields.get("summary", ""),
        "status": fields.get("status", {}).get("name", "") if fields.get("status") else "",
        "assignee": fields.get("assignee", {}).get("displayName", "Unassigned")
        if fields.get("assignee")
        else "Unassigned",
        "priority": fields.get("priority", {}).get("name", "") if fields.get("priority") else "",
    }


def _fetch_all_jql_results(client: object, query: str, fields: list[str]) -> list[dict]:
    """Fetch all JQL results with pagination."""
    all_issues: list[dict] = []
    start = 0
    limit = 100

    while True:
        response = client.jql(query, start=start, limit=limit, fields=fields)  # type: ignore
        issues = response.get("issues", [])
        all_issues.extend(issues)

        total = response.get("total", 0)
        if start + len(issues) >= total:
            break
        start += limit

    return all_issues
