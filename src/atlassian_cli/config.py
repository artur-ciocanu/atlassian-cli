"""Configuration management via environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Self


class ConfigError(Exception):
    """Configuration error."""


@dataclass(frozen=True)
class JiraConfig:
    """Jira configuration."""

    url: str
    token: str

    @classmethod
    def from_env(cls) -> Self:
        """Load Jira config from environment variables."""
        url = os.environ.get("JIRA_URL")
        token = os.environ.get("JIRA_TOKEN")

        if not url:
            raise ConfigError("JIRA_URL environment variable is not set")
        if not token:
            raise ConfigError("JIRA_TOKEN environment variable is not set")

        return cls(url=url.rstrip("/"), token=token)


@dataclass(frozen=True)
class ConfluenceConfig:
    """Confluence configuration."""

    url: str
    token: str

    @classmethod
    def from_env(cls) -> Self:
        """Load Confluence config from environment variables."""
        url = os.environ.get("CONFLUENCE_URL")
        token = os.environ.get("CONFLUENCE_TOKEN")

        if not url:
            raise ConfigError("CONFLUENCE_URL environment variable is not set")
        if not token:
            raise ConfigError("CONFLUENCE_TOKEN environment variable is not set")

        return cls(url=url.rstrip("/"), token=token)


@dataclass(frozen=True)
class Config:
    """Application configuration."""

    jira: JiraConfig | None
    confluence: ConfluenceConfig | None

    @classmethod
    def from_env(cls, require_jira: bool = False, require_confluence: bool = False) -> Self:
        """Load configuration from environment variables."""
        jira: JiraConfig | None = None
        confluence: ConfluenceConfig | None = None

        try:
            jira = JiraConfig.from_env()
        except ConfigError:
            if require_jira:
                raise

        try:
            confluence = ConfluenceConfig.from_env()
        except ConfigError:
            if require_confluence:
                raise

        return cls(jira=jira, confluence=confluence)
