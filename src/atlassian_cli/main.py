"""Main CLI entry point."""

from __future__ import annotations

from typing import Annotated

import typer
from rich.console import Console

from atlassian_cli import __version__
from atlassian_cli.commands import config_cmd
from atlassian_cli.commands.confluence import app as confluence_app
from atlassian_cli.commands.jira import app as jira_app
from atlassian_cli.types import OutputFormat

app = typer.Typer(
    name="atlassian-cli",
    help="CLI for self-hosted Atlassian Jira and Confluence",
    no_args_is_help=True,
)

console = Console()

# Register subcommands
app.add_typer(config_cmd.app, name="config")
app.add_typer(confluence_app, name="confluence")
app.add_typer(jira_app, name="jira")

# Global options
OutputOption = Annotated[
    OutputFormat,
    typer.Option(
        "--output",
        "-o",
        help="Output format",
        case_sensitive=False,
    ),
]


def version_callback(value: bool) -> None:
    """Print version and exit."""
    if value:
        console.print(f"atlassian-cli version {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            "-V",
            callback=version_callback,
            is_eager=True,
            help="Show version and exit",
        ),
    ] = False,
) -> None:
    """CLI for self-hosted Atlassian Jira and Confluence."""


if __name__ == "__main__":
    app()
