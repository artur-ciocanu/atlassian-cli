"""Shared test fixtures."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest


@pytest.fixture(autouse=True)
def clear_atlassian_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Clear ambient Atlassian credentials so tests stay hermetic."""
    for key in ("JIRA_URL", "JIRA_TOKEN", "CONFLUENCE_URL", "CONFLUENCE_TOKEN"):
        monkeypatch.delenv(key, raising=False)


@pytest.fixture
def mock_jira_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Set up Jira environment variables."""
    monkeypatch.setenv("JIRA_URL", "https://jira.example.com")
    monkeypatch.setenv("JIRA_TOKEN", "test-jira-token")


@pytest.fixture
def mock_confluence_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Set up Confluence environment variables."""
    monkeypatch.setenv("CONFLUENCE_URL", "https://confluence.example.com")
    monkeypatch.setenv("CONFLUENCE_TOKEN", "test-confluence-token")


@pytest.fixture
def mock_all_env(mock_jira_env: None, mock_confluence_env: None) -> None:
    """Set up all environment variables."""


@pytest.fixture
def mock_jira_client() -> MagicMock:
    """Create a mock Jira client."""
    return MagicMock()


@pytest.fixture
def mock_confluence_client() -> MagicMock:
    """Create a mock Confluence client."""
    return MagicMock()
