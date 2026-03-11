"""Confluence commands."""

import typer

from atlassian_cli.commands.confluence import page, search, space

app = typer.Typer(name="confluence", help="Confluence commands")

app.add_typer(space.app, name="space")
app.add_typer(page.app, name="page")
app.add_typer(search.app, name="search")
