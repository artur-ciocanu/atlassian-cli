"""Tests for client factory."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from atlassian_cli.clients import get_confluence_client, get_jira_client
from atlassian_cli.config import ConfigError


class TestGetJiraClient:
    """Tests for get_jira_client."""

    def test_creates_client_with_config(self, mock_jira_env: None) -> None:
        """Test client creation with valid config."""
        with patch("atlassian_cli.clients.Jira") as mock_jira:
            get_jira_client()
            mock_jira.assert_called_once_with(
                url="https://jira.example.com",
                token="test-jira-token",
            )

    def test_raises_without_config(self) -> None:
        """Test error when config is missing."""
        with pytest.raises(ConfigError):
            get_jira_client()


class TestGetConfluenceClient:
    """Tests for get_confluence_client."""

    def test_creates_client_with_config(self, mock_confluence_env: None) -> None:
        """Test client creation with valid config."""
        with patch("atlassian_cli.clients.Confluence") as mock_confluence:
            get_confluence_client()
            mock_confluence.assert_called_once_with(
                url="https://confluence.example.com",
                token="test-confluence-token",
            )
