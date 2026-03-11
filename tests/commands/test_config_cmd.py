"""Tests for config command."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from atlassian_cli.main import app

runner = CliRunner()


class TestConfigCheck:
    """Tests for config check command."""

    def test_no_config(self) -> None:
        """Test when no config is set."""
        result = runner.invoke(app, ["config", "check"])
        # "not configured" is informational, not an error
        assert result.exit_code == 0
        assert "not configured" in result.stdout

    def test_jira_connected(self, mock_jira_env: None) -> None:
        """Test when Jira is configured and connects."""
        mock_client = MagicMock()
        mock_client.myself.return_value = {"displayName": "Test User"}

        with patch("atlassian_cli.commands.config_cmd.create_jira_client") as mock_create:
            mock_create.return_value = mock_client
            result = runner.invoke(app, ["config", "check"])
            assert "connected" in result.stdout or "Test User" in result.stdout

    def test_json_output(self, mock_jira_env: None) -> None:
        """Test JSON output format."""
        mock_client = MagicMock()
        mock_client.myself.return_value = {"displayName": "Test User"}

        with patch("atlassian_cli.commands.config_cmd.create_jira_client") as mock_create:
            mock_create.return_value = mock_client
            result = runner.invoke(app, ["config", "check", "-o", "json"])
            assert "Jira" in result.stdout
            assert "{" in result.stdout

    def test_errors_are_sanitized(self, mock_jira_env: None) -> None:
        """Test that raw backend errors are not echoed to users."""
        with patch("atlassian_cli.commands.config_cmd.create_jira_client") as mock_create:
            mock_create.side_effect = RuntimeError("401 unauthorized for token abc123")
            result = runner.invoke(app, ["config", "check", "-o", "text"])
            assert result.exit_code == 1
            assert "authentication failed" in result.stdout
            assert "abc123" not in result.stdout
