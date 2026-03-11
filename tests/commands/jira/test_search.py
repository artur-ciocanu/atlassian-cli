"""Tests for Jira search command."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from atlassian_cli.main import app

runner = CliRunner()


class TestSearchJql:
    """Tests for JQL search command."""

    def test_search_jql(self, mock_jira_env: None) -> None:
        """Test JQL search."""
        mock_client = MagicMock()
        mock_client.jql.return_value = {
            "issues": [
                {
                    "key": "DEMO-123",
                    "fields": {
                        "summary": "Test",
                        "status": {"name": "Open"},
                        "assignee": {"displayName": "John"},
                        "priority": {"name": "Medium"},
                    },
                }
            ],
            "total": 1,
        }

        with patch("atlassian_cli.commands.jira.search.get_jira_client") as mock_get:
            mock_get.return_value = mock_client
            result = runner.invoke(app, ["jira", "search", "jql", "project = DEMO"])
            assert result.exit_code == 0
