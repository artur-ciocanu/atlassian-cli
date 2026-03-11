"""Jira commands."""

import typer

from atlassian_cli.commands.jira import issue, project, search

app = typer.Typer(name="jira", help="Jira commands")

app.add_typer(project.app, name="project")
app.add_typer(issue.app, name="issue")
app.add_typer(search.app, name="search")
