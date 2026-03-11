# atlassian-cli

`atlassian-cli` is a Python command-line interface for self-hosted Atlassian Jira and Confluence instances.

It is built with Typer and Rich, uses `atlassian-python-api` under the hood, and is currently configured through environment variables only.

> [!WARNING]
> This is an independent, unofficial project. It is not an official Atlassian repository, not maintained by Atlassian, and not endorsed by Atlassian.

## Status

- Scope: self-hosted Jira and Confluence workflows
- Python: `>=3.13`
- Package manager: `uv` is the preferred workflow
- Output formats: `table`, `text`, `json`, `yaml`

## Features

- Inspect Jira projects and issues
- Search Jira with JQL
- Create, update, transition, and inspect Jira issues
- Inspect Confluence spaces and pages
- Search Confluence with CQL
- Create, update, and delete Confluence pages
- Check Jira and Confluence configuration/connectivity from the CLI

## Installation

Clone the repository, then install it into an environment with Python 3.13 or newer.

```bash
uv sync
```

If you prefer plain `pip`:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Run the CLI from the project with:

```bash
uv run atlassian-cli --help
```

If your environment cannot resolve the console script reliably, the module form is equivalent:

```bash
uv run python -m atlassian_cli.main --help
```

## Configuration

The application reads credentials only from environment variables:

```bash
export JIRA_URL="https://jira.company.com"
export JIRA_TOKEN="your-personal-access-token"
export CONFLUENCE_URL="https://confluence.company.com"
export CONFLUENCE_TOKEN="your-personal-access-token"
```

Notes:

- URLs are normalized to remove a trailing slash.
- Jira and Confluence are optional independently.
- Commands for a service fail when that service is not configured.
- `atlassian-cli config check` reports whether each service is configured and reachable.

## Command Map

Top-level commands:

```bash
atlassian-cli config
atlassian-cli jira
atlassian-cli confluence
```

Jira:

```bash
atlassian-cli jira project list
atlassian-cli jira project get DEMO

atlassian-cli jira issue get DEMO-123
atlassian-cli jira issue create --project DEMO --type Task --summary "Example"
atlassian-cli jira issue update DEMO-123 --summary "Updated summary"
atlassian-cli jira issue transitions DEMO-123
atlassian-cli jira issue transition DEMO-123 --status "In Progress"

atlassian-cli jira search jql 'project = DEMO ORDER BY created DESC'
atlassian-cli jira search jql 'project = DEMO' --limit 50 --offset 50
atlassian-cli jira search jql 'project = DEMO' --all
```

Confluence:

```bash
atlassian-cli confluence space list
atlassian-cli confluence space get DEMO

atlassian-cli confluence page get DEMO "Home"
atlassian-cli confluence page get-by-id 123456
atlassian-cli confluence page create DEMO "New Page" --file page.html
atlassian-cli confluence page update 123456 --file page.html --title "Renamed"
atlassian-cli confluence page delete 123456 --force

atlassian-cli confluence search cql 'type = page AND space = DEMO'
atlassian-cli confluence search cql 'space = DEMO' --all
```

Configuration check:

```bash
atlassian-cli config check
atlassian-cli config check --output json
```

## Input and Output Behavior

- Most list/search commands default to `table`.
- Most single-resource commands default to `text`.
- Use `--output` or `-o` to select `table`, `text`, `json`, or `yaml`.
- Some mutating commands accept structured input from `--file` or `stdin`.
- Confluence page create/update expects HTML content.

Examples:

```bash
atlassian-cli jira project list --output json
atlassian-cli jira issue get DEMO-123 --fields summary,status,assignee
cat update.json | atlassian-cli jira issue update DEMO-123
cat page.html | atlassian-cli confluence page create DEMO "Imported Page"
```

## Development

Install the development environment:

```bash
uv sync --dev
```

Run validation:

```bash
uv run python -m pytest -q
uv run ruff check .
uv run ty check src
uv build
```

Install local tooling managed by `mise`:

```bash
mise install
```

This repository also includes a `gitleaks` pre-commit hook for staged secret scanning. If the local Git config has not been initialized yet, enable the versioned hooks with:

```bash
git config core.hooksPath .githooks
```

Useful local commands:

```bash
uv run python -m atlassian_cli.main --help
uv run python -m atlassian_cli.main jira --help
uv run python -m atlassian_cli.main confluence --help
```

## Repository Layout

```text
src/atlassian_cli/           application package
src/atlassian_cli/commands/  Typer subcommands for Jira/Confluence/config
tests/                       pytest suite
thoughts/                    local planning/research notes, ignored from VCS
```

## Current Constraints

- The project is focused on self-hosted Atlassian deployments.
- Authentication is environment-variable based; there is no persisted config file yet.
- The test suite currently clears the configured coverage bar, but write-path coverage is still thinner than read-path coverage.
- No CI workflow or license file is included yet, so add those before a public release.
