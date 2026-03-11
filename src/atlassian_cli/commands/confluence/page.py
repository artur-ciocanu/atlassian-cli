"""Confluence page commands."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from atlassian_cli.clients import get_confluence_client
from atlassian_cli.formatters import output
from atlassian_cli.types import OutputFormat

app = typer.Typer(name="page", help="Confluence page commands")
console = Console()


@app.command("get")
def get_page(
    space: Annotated[str, typer.Argument(help="Space key")],
    title: Annotated[str, typer.Argument(help="Page title")],
    output_format: Annotated[
        OutputFormat,
        typer.Option("--output", "-o", help="Output format"),
    ] = OutputFormat.TEXT,
    body: Annotated[
        bool,
        typer.Option("--body", "-b", help="Include page body content"),
    ] = False,
) -> None:
    """Get a page by space key and title."""
    client = get_confluence_client()
    expand = "version,space"
    if body:
        expand += ",body.storage"

    page = client.get_page_by_title(space, title, expand=expand)

    if not page:
        console.print(f"[red]Page not found: {space}/{title}[/red]")
        raise typer.Exit(1)

    data = {
        "id": page.get("id", ""),
        "title": page.get("title", ""),
        "space": page.get("space", {}).get("key", ""),
        "version": page.get("version", {}).get("number", 0),
        "url": page.get("_links", {}).get("webui", ""),
    }

    if body:
        data["body"] = page.get("body", {}).get("storage", {}).get("value", "")

    output(data, output_format)


@app.command("get-by-id")
def get_page_by_id(
    page_id: Annotated[str, typer.Argument(help="Page ID")],
    output_format: Annotated[
        OutputFormat,
        typer.Option("--output", "-o", help="Output format"),
    ] = OutputFormat.TEXT,
    body: Annotated[
        bool,
        typer.Option("--body", "-b", help="Include page body content"),
    ] = False,
) -> None:
    """Get a page by ID."""
    client = get_confluence_client()
    expand = "version,space"
    if body:
        expand += ",body.storage"

    page = client.get_page_by_id(page_id, expand=expand)

    if not page:
        console.print(f"[red]Page not found: {page_id}[/red]")
        raise typer.Exit(1)

    data = {
        "id": page.get("id", ""),
        "title": page.get("title", ""),
        "space": page.get("space", {}).get("key", ""),
        "version": page.get("version", {}).get("number", 0),
        "url": page.get("_links", {}).get("webui", ""),
    }

    if body:
        data["body"] = page.get("body", {}).get("storage", {}).get("value", "")

    output(data, output_format)


@app.command("create")
def create_page(
    space: Annotated[str, typer.Argument(help="Space key")],
    title: Annotated[str, typer.Argument(help="Page title")],
    file: Annotated[
        Path | None,
        typer.Option("--file", "-f", help="File containing page content (HTML)"),
    ] = None,
    parent_id: Annotated[
        str | None,
        typer.Option("--parent", "-p", help="Parent page ID"),
    ] = None,
    output_format: Annotated[
        OutputFormat,
        typer.Option("--output", "-o", help="Output format"),
    ] = OutputFormat.TEXT,
) -> None:
    """Create a new page. Content can be provided via --file or stdin."""
    # Read content
    if file:
        content = file.read_text()
    elif not sys.stdin.isatty():
        content = sys.stdin.read()
    else:
        console.print("[red]Error: Provide content via --file or stdin[/red]")
        raise typer.Exit(1)

    client = get_confluence_client()
    page = client.create_page(
        space=space,
        title=title,
        body=content,
        parent_id=parent_id,
    )

    data = {
        "id": page.get("id", ""),
        "title": page.get("title", ""),
        "space": space,
        "url": page.get("_links", {}).get("webui", ""),
    }

    console.print(f"[green]Page created: {data['id']}[/green]")
    output(data, output_format)


@app.command("update")
def update_page(
    page_id: Annotated[str, typer.Argument(help="Page ID")],
    file: Annotated[
        Path | None,
        typer.Option("--file", "-f", help="File containing page content (HTML)"),
    ] = None,
    title: Annotated[
        str | None,
        typer.Option("--title", "-t", help="New page title"),
    ] = None,
    output_format: Annotated[
        OutputFormat,
        typer.Option("--output", "-o", help="Output format"),
    ] = OutputFormat.TEXT,
) -> None:
    """Update an existing page. Content can be provided via --file or stdin."""
    client = get_confluence_client()

    # Get current page for version and title
    current = client.get_page_by_id(page_id, expand="version")
    if not current:
        console.print(f"[red]Page not found: {page_id}[/red]")
        raise typer.Exit(1)

    current_title = current.get("title", "")
    new_title = title if title else current_title

    # Read content
    if file:
        content = file.read_text()
    elif not sys.stdin.isatty():
        content = sys.stdin.read()
    else:
        console.print("[red]Error: Provide content via --file or stdin[/red]")
        raise typer.Exit(1)

    page = client.update_page(
        page_id=page_id,
        title=new_title,
        body=content,
    )

    data = {
        "id": page.get("id", ""),
        "title": page.get("title", ""),
        "version": page.get("version", {}).get("number", 0),
        "url": page.get("_links", {}).get("webui", ""),
    }

    console.print(f"[green]Page updated: {data['id']}[/green]")
    output(data, output_format)


@app.command("delete")
def delete_page(
    page_id: Annotated[str, typer.Argument(help="Page ID")],
    recursive: Annotated[
        bool,
        typer.Option("--recursive", "-r", help="Delete child pages"),
    ] = False,
    force: Annotated[
        bool,
        typer.Option("--force", "-f", help="Skip confirmation"),
    ] = False,
) -> None:
    """Delete a page."""
    client = get_confluence_client()

    # Get page info for confirmation
    page = client.get_page_by_id(page_id)
    if not page:
        console.print(f"[red]Page not found: {page_id}[/red]")
        raise typer.Exit(1)

    title = page.get("title", page_id)

    if not force:
        confirm = typer.confirm(f"Delete page '{title}' (ID: {page_id})?")
        if not confirm:
            console.print("[yellow]Aborted[/yellow]")
            raise typer.Exit(0)

    client.remove_page(page_id, recursive=recursive)
    console.print(f"[green]Page deleted: {title}[/green]")
