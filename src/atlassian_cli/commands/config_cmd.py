"""Configuration commands."""

from __future__ import annotations

from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from atlassian_cli.clients import create_confluence_client, create_jira_client
from atlassian_cli.config import Config
from atlassian_cli.types import OutputFormat

app = typer.Typer(name="config", help="Configuration commands")
console = Console()


def _summarize_connection_error(error: Exception) -> str:
    """Return a user-safe connectivity error summary."""
    message = str(error).lower()

    if any(term in message for term in ("401", "403", "unauthor", "forbidden", "token", "auth")):
        return "authentication failed"
    if any(term in message for term in ("timeout", "timed out")):
        return "request timed out"
    if any(
        term in message
        for term in ("connection", "dns", "name or service", "ssl", "certificate")
    ):
        return "connection failed"

    return "request failed"


@app.command("check")
def check_config(
    output: Annotated[
        OutputFormat,
        typer.Option("--output", "-o", help="Output format"),
    ] = OutputFormat.TABLE,
) -> None:
    """Check configuration and test connectivity."""
    config = Config.from_env()
    results: list[dict[str, str]] = []

    # Check Jira
    jira_status = _check_jira(config)
    results.append(jira_status)

    # Check Confluence
    confluence_status = _check_confluence(config)
    results.append(confluence_status)

    # Output results
    if output == OutputFormat.TABLE:
        _print_status_table(results)
    elif output == OutputFormat.JSON:
        import json

        print(json.dumps(results, indent=2))
    elif output == OutputFormat.YAML:
        import yaml

        print(yaml.dump(results))
    else:
        for r in results:
            print(f"{r['service']}: {r['status']} - {r.get('user', r.get('error', ''))}")

    # Exit with error if any service failed
    if any(r["status"] == "error" for r in results):
        raise typer.Exit(1)


def _check_jira(config: Config) -> dict[str, str]:
    """Check Jira connectivity."""
    if config.jira is None:
        return {
            "service": "Jira",
            "status": "not configured",
            "url": "",
            "error": "JIRA_URL and JIRA_TOKEN not set",
        }

    try:
        client = create_jira_client(config.jira)
        user = client.myself()
        return {
            "service": "Jira",
            "status": "connected",
            "url": config.jira.url,
            "user": user.get("displayName", user.get("name", "unknown")),
        }
    except Exception as e:
        return {
            "service": "Jira",
            "status": "error",
            "url": config.jira.url,
            "error": _summarize_connection_error(e),
        }


def _check_confluence(config: Config) -> dict[str, str]:
    """Check Confluence connectivity."""
    if config.confluence is None:
        return {
            "service": "Confluence",
            "status": "not configured",
            "url": "",
            "error": "CONFLUENCE_URL and CONFLUENCE_TOKEN not set",
        }

    try:
        client = create_confluence_client(config.confluence)
        # Use get_current_user if available, otherwise try alternative methods
        user = client.get_current_user()  # type: ignore[attr-defined]
        return {
            "service": "Confluence",
            "status": "connected",
            "url": config.confluence.url,
            "user": user.get("displayName", user.get("username", "unknown")),
        }
    except Exception as e:
        return {
            "service": "Confluence",
            "status": "error",
            "url": config.confluence.url,
            "error": _summarize_connection_error(e),
        }


def _print_status_table(results: list[dict[str, str]]) -> None:
    """Print status as a table."""
    table = Table(title="Configuration Status")
    table.add_column("Service", style="bold")
    table.add_column("Status")
    table.add_column("URL")
    table.add_column("User/Error")

    for r in results:
        status = r["status"]
        if status == "connected":
            status_str = "[green]connected[/green]"
        elif status == "not configured":
            status_str = "[yellow]not configured[/yellow]"
        else:
            status_str = "[red]error[/red]"

        table.add_row(
            r["service"],
            status_str,
            r.get("url", ""),
            r.get("user", r.get("error", "")),
        )

    console.print(table)
