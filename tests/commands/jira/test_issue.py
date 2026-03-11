"""Tests for Jira issue commands."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from atlassian_cli.main import app

runner = CliRunner()


class TestIssueGet:
    """Tests for issue get command."""

    def test_get_issue(self, mock_jira_env: None) -> None:
        """Test getting an issue."""
        mock_client = MagicMock()
        mock_client.issue.return_value = {
            "key": "DEMO-123",
            "fields": {
                "summary": "Test Issue",
                "status": {"name": "Open"},
                "issuetype": {"name": "Task"},
                "assignee": {"displayName": "John"},
                "reporter": {"displayName": "Jane"},
                "priority": {"name": "Medium"},
                "created": "2026-01-01",
                "updated": "2026-01-06",
                "description": "Test description",
            },
        }

        with patch("atlassian_cli.commands.jira.issue.get_jira_client") as mock_get:
            mock_get.return_value = mock_client
            result = runner.invoke(app, ["jira", "issue", "get", "DEMO-123"])
            assert result.exit_code == 0
            assert "DEMO-123" in result.output


class TestIssueCreate:
    """Tests for issue create command."""

    def test_create_issue(self, mock_jira_env: None) -> None:
        """Test creating an issue."""
        mock_client = MagicMock()
        mock_client.create_issue.return_value = {
            "key": "DEMO-124",
            "id": "10001",
            "self": "https://jira.example.com/rest/api/2/issue/10001",
        }

        with patch("atlassian_cli.commands.jira.issue.get_jira_client") as mock_get:
            mock_get.return_value = mock_client
            result = runner.invoke(
                app,
                [
                    "jira",
                    "issue",
                    "create",
                    "--project",
                    "DEMO",
                    "--type",
                    "Task",
                    "--summary",
                    "New Issue",
                ],
            )
            assert result.exit_code == 0
            assert "created" in result.output.lower()


class TestIssueTransition:
    """Tests for issue transition command."""

    def test_transition_issue(self, mock_jira_env: None) -> None:
        """Test transitioning an issue."""
        mock_client = MagicMock()
        mock_client.get_issue_transitions.return_value = [
            {"id": "21", "name": "In Progress", "to": {"name": "In Progress"}},
            {"id": "31", "name": "Done", "to": {"name": "Done"}},
        ]

        with patch("atlassian_cli.commands.jira.issue.get_jira_client") as mock_get:
            mock_get.return_value = mock_client
            result = runner.invoke(
                app, ["jira", "issue", "transition", "DEMO-123", "--status", "In Progress"]
            )
            assert result.exit_code == 0
            mock_client.issue_transition.assert_called_once()

    def test_transition_invalid_status(self, mock_jira_env: None) -> None:
        """Test transitioning with invalid status."""
        mock_client = MagicMock()
        mock_client.get_issue_transitions.return_value = [
            {"id": "21", "name": "In Progress", "to": {"name": "In Progress"}},
        ]

        with patch("atlassian_cli.commands.jira.issue.get_jira_client") as mock_get:
            mock_get.return_value = mock_client
            result = runner.invoke(
                app, ["jira", "issue", "transition", "DEMO-123", "--status", "Invalid"]
            )
            assert result.exit_code == 1
            assert "invalid" in result.output.lower()
