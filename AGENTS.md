# AGENTS.md

This repository is a small Python 3.13 CLI for self-hosted Jira and Confluence.

## Purpose

Use this file as the operating guide for coding agents working in this repository.

Primary goals:

- keep the CLI behavior accurate and scriptable
- preserve the current Typer command structure
- avoid introducing configuration mechanisms that contradict the environment-only model unless explicitly requested
- keep documentation aligned with implemented behavior

## Stack

- Python `3.13`
- Typer for CLI composition
- Rich for terminal output
- `atlassian-python-api` for Jira/Confluence clients
- pytest, ruff, and ty for validation
- `uv` as the preferred environment and task runner
- `gitleaks` for local secret scanning through `mise`

## Repository Map

- `src/atlassian_cli/main.py`: root CLI entrypoint
- `src/atlassian_cli/config.py`: environment-driven configuration model
- `src/atlassian_cli/clients.py`: Jira/Confluence client factory helpers
- `src/atlassian_cli/formatters.py`: table/text/json/yaml rendering
- `src/atlassian_cli/commands/config_cmd.py`: config and connectivity checks
- `src/atlassian_cli/commands/jira/`: Jira subcommands
- `src/atlassian_cli/commands/confluence/`: Confluence subcommands
- `tests/`: pytest coverage for config, formatters, clients, and commands

## Working Rules

- Read the command module you are changing before editing docs or tests.
- Keep command examples consistent with actual Typer subcommand paths.
- Prefer `uv` commands for setup and validation.
- Preserve support for `table`, `text`, `json`, and `yaml` output unless the task explicitly changes the contract.
- Treat Jira and Confluence as independently optional services.
- Do not commit generated artifacts such as `__pycache__`, `.coverage`, `.pytest_cache`, `.ruff_cache`, or `dist/`.
- Do not hardcode credentials or add sample secrets anywhere in the repo.
- Keep the `gitleaks` hook working when changing repo tooling or hook configuration.

## Safe Commands

Setup:

```bash
mise install
uv sync --dev
```

Validation:

```bash
uv run python -m pytest -q
uv run ruff check .
uv run ty check src
uv build
mise exec gitleaks -- gitleaks git --staged --redact --no-banner
```

CLI inspection:

```bash
uv run python -m atlassian_cli.main --help
uv run python -m atlassian_cli.main jira --help
uv run python -m atlassian_cli.main confluence --help
```

## Editing Expectations

- Update tests when changing command behavior, output contracts, or config semantics.
- Update `README.md` when user-facing commands, setup, or constraints change.
- Keep changes small and consistent with the existing module layout.
- Prefer explicit error messages over silent fallbacks.
- Avoid speculative abstractions; this repo is intentionally straightforward.

## Known Constraints

- The project targets self-hosted Atlassian products, not every possible Atlassian deployment model.
- Confluence page create/update currently expects HTML body content.
- Some write-heavy command paths have lighter test coverage than read-only paths.
- There is currently no GitHub Actions workflow or public release automation in the repo.

## Before Finishing Work

Before you declare a task complete:

1. Run the relevant validation commands.
2. Check whether docs need to change.
3. Confirm no generated files were added back into the tree.
4. Call out any remaining publish or release risks explicitly.
