"""Tests for Confluence page commands."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from atlassian_cli.main import app

runner = CliRunner()


class TestPageGet:
    """Tests for page get command."""

    def test_get_page(self, mock_confluence_env: None) -> None:
        """Test getting a page."""
        mock_client = MagicMock()
        mock_client.get_page_by_title.return_value = {
            "id": "12345",
            "title": "Test Page",
            "space": {"key": "DEMO"},
            "version": {"number": 1},
            "_links": {"webui": "/pages/12345"},
        }

        with patch("atlassian_cli.commands.confluence.page.get_confluence_client") as mock_get:
            mock_get.return_value = mock_client
            result = runner.invoke(app, ["confluence", "page", "get", "DEMO", "Test Page"])
            assert result.exit_code == 0
            assert "12345" in result.output

    def test_get_page_not_found(self, mock_confluence_env: None) -> None:
        """Test getting a non-existent page."""
        mock_client = MagicMock()
        mock_client.get_page_by_title.return_value = None

        with patch("atlassian_cli.commands.confluence.page.get_confluence_client") as mock_get:
            mock_get.return_value = mock_client
            result = runner.invoke(app, ["confluence", "page", "get", "DEMO", "Nonexistent"])
            assert result.exit_code == 1
            assert "not found" in result.stdout.lower()


class TestPageCreate:
    """Tests for page create command."""

    def test_create_page_from_stdin(self, mock_confluence_env: None) -> None:
        """Test creating a page from stdin."""
        mock_client = MagicMock()
        mock_client.create_page.return_value = {
            "id": "12345",
            "title": "New Page",
            "_links": {"webui": "/pages/12345"},
        }

        with patch("atlassian_cli.commands.confluence.page.get_confluence_client") as mock_get:
            mock_get.return_value = mock_client
            result = runner.invoke(
                app,
                ["confluence", "page", "create", "DEMO", "New Page"],
                input="<p>Content</p>",
            )
            assert result.exit_code == 0
            assert "created" in result.stdout.lower()


class TestPageDelete:
    """Tests for page delete command."""

    def test_delete_page_with_force(self, mock_confluence_env: None) -> None:
        """Test deleting a page with --force."""
        mock_client = MagicMock()
        mock_client.get_page_by_id.return_value = {"id": "12345", "title": "Test Page"}

        with patch("atlassian_cli.commands.confluence.page.get_confluence_client") as mock_get:
            mock_get.return_value = mock_client
            result = runner.invoke(app, ["confluence", "page", "delete", "12345", "--force"])
            assert result.exit_code == 0
            mock_client.remove_page.assert_called_once()
