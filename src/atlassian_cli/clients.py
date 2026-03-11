"""Atlassian API client factory."""

from __future__ import annotations

from typing import TYPE_CHECKING

from atlassian import Confluence, Jira

from atlassian_cli.config import Config, ConfigError

if TYPE_CHECKING:
    from atlassian_cli.config import ConfluenceConfig, JiraConfig


def create_jira_client(config: JiraConfig) -> Jira:
    """Create a Jira client from configuration."""
    return Jira(url=config.url, token=config.token)


def create_confluence_client(config: ConfluenceConfig) -> Confluence:
    """Create a Confluence client from configuration."""
    return Confluence(url=config.url, token=config.token)


def get_jira_client() -> Jira:
    """Get a Jira client using environment configuration."""
    config = Config.from_env(require_jira=True)
    if config.jira is None:
        raise ConfigError("Jira configuration is required")
    return create_jira_client(config.jira)


def get_confluence_client() -> Confluence:
    """Get a Confluence client using environment configuration."""
    config = Config.from_env(require_confluence=True)
    if config.confluence is None:
        raise ConfigError("Confluence configuration is required")
    return create_confluence_client(config.confluence)
