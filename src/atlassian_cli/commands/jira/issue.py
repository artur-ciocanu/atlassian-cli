"""Jira issue commands."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Annotated, Any

import typer
from rich.console import Console

from atlassian_cli.clients import get_jira_client
from atlassian_cli.formatters import output
from atlassian_cli.types import OutputFormat

app = typer.Typer(name="issue", help="Jira issue commands")
console = Console()


@app.command("get")
def get_issue(
    issue_key: Annotated[str, typer.Argument(help="Issue key (e.g., PROJ-123)")],
    output_format: Annotated[
        OutputFormat,
        typer.Option("--output", "-o", help="Output format"),
    ] = OutputFormat.TEXT,
    fields: Annotated[
        str | None,
        typer.Option("--fields", help="Comma-separated list of fields to include"),
    ] = None,
) -> None:
    """Get an issue by key."""
    client = get_jira_client()
    issue = client.issue(issue_key, fields=fields if fields else "*all")

    if not issue:
        console.print(f"[red]Issue not found: {issue_key}[/red]")
        raise typer.Exit(1)

    issue_fields = issue.get("fields", {})
    data = {
        "key": issue.get("key", ""),
        "summary": issue_fields.get("summary", ""),
        "status": issue_fields.get("status", {}).get("name", ""),
        "type": issue_fields.get("issuetype", {}).get("name", ""),
        "assignee": issue_fields.get("assignee", {}).get("displayName", "Unassigned")
        if issue_fields.get("assignee")
        else "Unassigned",
        "reporter": issue_fields.get("reporter", {}).get("displayName", ""),
        "priority": issue_fields.get("priority", {}).get("name", ""),
        "created": issue_fields.get("created", ""),
        "updated": issue_fields.get("updated", ""),
        "description": issue_fields.get("description", ""),
    }

    output(data, output_format)


@app.command("create")
def create_issue(
    project: Annotated[str, typer.Option("--project", "-p", help="Project key")],
    issue_type: Annotated[str, typer.Option("--type", "-t", help="Issue type (e.g., Task, Bug)")],
    summary: Annotated[str, typer.Option("--summary", "-s", help="Issue summary")],
    description: Annotated[
        str | None,
        typer.Option("--description", "-d", help="Issue description"),
    ] = None,
    assignee: Annotated[
        str | None,
        typer.Option("--assignee", "-a", help="Assignee username or account ID"),
    ] = None,
    priority: Annotated[
        str | None,
        typer.Option("--priority", help="Priority name"),
    ] = None,
    labels: Annotated[
        str | None,
        typer.Option("--labels", help="Comma-separated labels"),
    ] = None,
    output_format: Annotated[
        OutputFormat,
        typer.Option("--output", "-o", help="Output format"),
    ] = OutputFormat.TEXT,
) -> None:
    """Create a new issue."""
    client = get_jira_client()

    fields: dict[str, Any] = {
        "project": {"key": project},
        "issuetype": {"name": issue_type},
        "summary": summary,
    }

    if description:
        fields["description"] = description
    if assignee:
        fields["assignee"] = {"name": assignee}
    if priority:
        fields["priority"] = {"name": priority}
    if labels:
        fields["labels"] = [label.strip() for label in labels.split(",")]

    issue = client.create_issue(fields=fields)

    data = {
        "key": issue.get("key", ""),
        "id": issue.get("id", ""),
        "url": issue.get("self", ""),
    }

    console.print(f"[green]Issue created: {data['key']}[/green]")
    output(data, output_format)


@app.command("update")
def update_issue(
    issue_key: Annotated[str, typer.Argument(help="Issue key")],
    summary: Annotated[
        str | None,
        typer.Option("--summary", "-s", help="New summary"),
    ] = None,
    description: Annotated[
        str | None,
        typer.Option("--description", "-d", help="New description"),
    ] = None,
    assignee: Annotated[
        str | None,
        typer.Option("--assignee", "-a", help="New assignee"),
    ] = None,
    priority: Annotated[
        str | None,
        typer.Option("--priority", help="New priority"),
    ] = None,
    labels: Annotated[
        str | None,
        typer.Option("--labels", help="New labels (comma-separated, replaces existing)"),
    ] = None,
    json_file: Annotated[
        Path | None,
        typer.Option("--json-file", "-f", help="JSON file with fields to update"),
    ] = None,
) -> None:
    """Update an existing issue."""
    client = get_jira_client()

    fields: dict[str, Any] = {}

    # Read from JSON file if provided
    if json_file:
        fields = json.loads(json_file.read_text())
    elif not sys.stdin.isatty():
        fields = json.loads(sys.stdin.read())

    # Override with CLI options
    if summary:
        fields["summary"] = summary
    if description:
        fields["description"] = description
    if assignee:
        fields["assignee"] = {"name": assignee}
    if priority:
        fields["priority"] = {"name": priority}
    if labels:
        fields["labels"] = [label.strip() for label in labels.split(",")]

    if not fields:
        console.print("[red]Error: No fields to update[/red]")
        raise typer.Exit(1)

    client.update_issue_field(issue_key, fields)
    console.print(f"[green]Issue updated: {issue_key}[/green]")


@app.command("transition")
def transition_issue(
    issue_key: Annotated[str, typer.Argument(help="Issue key")],
    status: Annotated[str, typer.Option("--status", "-s", help="Target status name")],
) -> None:
    """Transition an issue to a new status."""
    client = get_jira_client()

    # Get available transitions
    transitions = client.get_issue_transitions(issue_key)
    transition_map = {t["name"].lower(): t["id"] for t in transitions}

    target_status_lower = status.lower()
    if target_status_lower not in transition_map:
        available = ", ".join(t["name"] for t in transitions)
        console.print(f"[red]Invalid status: {status}[/red]")
        console.print(f"[dim]Available transitions: {available}[/dim]")
        raise typer.Exit(1)

    transition_id = transition_map[target_status_lower]
    client.issue_transition(issue_key, transition_id)
    console.print(f"[green]Issue {issue_key} transitioned to: {status}[/green]")


@app.command("transitions")
def list_transitions(
    issue_key: Annotated[str, typer.Argument(help="Issue key")],
    output_format: Annotated[
        OutputFormat,
        typer.Option("--output", "-o", help="Output format"),
    ] = OutputFormat.TABLE,
) -> None:
    """List available transitions for an issue."""
    client = get_jira_client()
    transitions = client.get_issue_transitions(issue_key)

    data = [
        {
            "id": t.get("id", ""),
            "name": t.get("name", ""),
            "to": t.get("to", {}).get("name", ""),
        }
        for t in transitions
    ]

    output(data, output_format, columns=["id", "name", "to"], title="Available Transitions")
