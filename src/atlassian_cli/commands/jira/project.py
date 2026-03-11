"""Jira project commands."""

from __future__ import annotations

from typing import Annotated

import typer

from atlassian_cli.clients import get_jira_client
from atlassian_cli.formatters import output
from atlassian_cli.types import OutputFormat

app = typer.Typer(name="project", help="Jira project commands")


@app.command("list")
def list_projects(
    output_format: Annotated[
        OutputFormat,
        typer.Option("--output", "-o", help="Output format"),
    ] = OutputFormat.TABLE,
) -> None:
    """List all Jira projects."""
    client = get_jira_client()
    projects = client.projects()

    data = [
        {
            "key": p.get("key", ""),
            "name": p.get("name", ""),
            "lead": p.get("lead", {}).get("displayName", ""),
        }
        for p in projects
    ]

    output(data, output_format, columns=["key", "name", "lead"], title="Projects")


@app.command("get")
def get_project(
    project_key: Annotated[str, typer.Argument(help="Project key")],
    output_format: Annotated[
        OutputFormat,
        typer.Option("--output", "-o", help="Output format"),
    ] = OutputFormat.TEXT,
) -> None:
    """Get details of a specific project."""
    client = get_jira_client()
    project = client.project(project_key)

    data = {
        "key": project.get("key", ""),
        "name": project.get("name", ""),
        "description": project.get("description", ""),
        "lead": project.get("lead", {}).get("displayName", ""),
        "url": project.get("self", ""),
    }

    output(data, output_format)
