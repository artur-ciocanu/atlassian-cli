"""Tests for configuration module."""

from __future__ import annotations

import pytest

from atlassian_cli.config import Config, ConfigError, ConfluenceConfig, JiraConfig


class TestJiraConfig:
    """Tests for JiraConfig."""

    def test_from_env_success(self, mock_jira_env: None) -> None:
        """Test loading Jira config from environment."""
        config = JiraConfig.from_env()
        assert config.url == "https://jira.example.com"
        assert config.token == "test-jira-token"

    def test_from_env_strips_trailing_slash(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test that trailing slash is stripped from URL."""
        monkeypatch.setenv("JIRA_URL", "https://jira.example.com/")
        monkeypatch.setenv("JIRA_TOKEN", "token")
        config = JiraConfig.from_env()
        assert config.url == "https://jira.example.com"

    def test_from_env_missing_url(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test error when JIRA_URL is missing."""
        monkeypatch.delenv("JIRA_URL", raising=False)
        monkeypatch.setenv("JIRA_TOKEN", "token")
        with pytest.raises(ConfigError, match="JIRA_URL"):
            JiraConfig.from_env()

    def test_from_env_missing_token(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test error when JIRA_TOKEN is missing."""
        monkeypatch.setenv("JIRA_URL", "https://jira.example.com")
        monkeypatch.delenv("JIRA_TOKEN", raising=False)
        with pytest.raises(ConfigError, match="JIRA_TOKEN"):
            JiraConfig.from_env()


class TestConfluenceConfig:
    """Tests for ConfluenceConfig."""

    def test_from_env_success(self, mock_confluence_env: None) -> None:
        """Test loading Confluence config from environment."""
        config = ConfluenceConfig.from_env()
        assert config.url == "https://confluence.example.com"
        assert config.token == "test-confluence-token"

    def test_from_env_missing_url(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test error when CONFLUENCE_URL is missing."""
        monkeypatch.delenv("CONFLUENCE_URL", raising=False)
        monkeypatch.setenv("CONFLUENCE_TOKEN", "token")
        with pytest.raises(ConfigError, match="CONFLUENCE_URL"):
            ConfluenceConfig.from_env()


class TestConfig:
    """Tests for Config."""

    def test_from_env_all_configured(self, mock_all_env: None) -> None:
        """Test loading all config from environment."""
        config = Config.from_env()
        assert config.jira is not None
        assert config.confluence is not None

    def test_from_env_partial_config(self, mock_jira_env: None) -> None:
        """Test loading partial config."""
        config = Config.from_env()
        assert config.jira is not None
        assert config.confluence is None

    def test_from_env_require_missing_raises(self, mock_jira_env: None) -> None:
        """Test that requiring missing config raises error."""
        with pytest.raises(ConfigError):
            Config.from_env(require_confluence=True)
