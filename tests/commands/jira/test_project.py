"""Tests for Jira project commands."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from atlassian_cli.main import app

runner = CliRunner()


class TestProjectList:
    """Tests for project list command."""

    def test_list_projects(self, mock_jira_env: None) -> None:
        """Test listing projects."""
        mock_client = MagicMock()
        mock_client.projects.return_value = [
            {"key": "DEMO", "name": "Demo Project", "lead": {"displayName": "John"}},
            {"key": "TEST", "name": "Test Project", "lead": {"displayName": "Jane"}},
        ]

        with patch("atlassian_cli.commands.jira.project.get_jira_client") as mock_get:
            mock_get.return_value = mock_client
            result = runner.invoke(app, ["jira", "project", "list"])
            assert result.exit_code == 0
            assert "DEMO" in result.output or "Demo Project" in result.output

    def test_list_projects_json(self, mock_jira_env: None) -> None:
        """Test listing projects with JSON output."""
        mock_client = MagicMock()
        mock_client.projects.return_value = [
            {"key": "DEMO", "name": "Demo", "lead": {"displayName": "John"}}
        ]

        with patch("atlassian_cli.commands.jira.project.get_jira_client") as mock_get:
            mock_get.return_value = mock_client
            result = runner.invoke(app, ["jira", "project", "list", "-o", "json"])
            assert result.exit_code == 0
            assert '"key": "DEMO"' in result.output
