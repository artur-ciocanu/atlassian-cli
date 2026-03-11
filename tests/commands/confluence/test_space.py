"""Tests for Confluence space commands."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from atlassian_cli.main import app

runner = CliRunner()


class TestSpaceList:
    """Tests for space list command."""

    def test_list_spaces(self, mock_confluence_env: None) -> None:
        """Test listing spaces."""
        mock_client = MagicMock()
        mock_client.get_all_spaces.return_value = {
            "results": [
                {"key": "DEMO", "name": "Demo Space", "type": "global"},
                {"key": "TEST", "name": "Test Space", "type": "personal"},
            ]
        }

        with patch("atlassian_cli.commands.confluence.space.get_confluence_client") as mock_get:
            mock_get.return_value = mock_client
            result = runner.invoke(app, ["confluence", "space", "list"])
            assert result.exit_code == 0
            assert "DEMO" in result.stdout or "Demo Space" in result.stdout

    def test_list_spaces_json(self, mock_confluence_env: None) -> None:
        """Test listing spaces with JSON output."""
        mock_client = MagicMock()
        mock_client.get_all_spaces.return_value = {
            "results": [{"key": "DEMO", "name": "Demo", "type": "global"}]
        }

        with patch("atlassian_cli.commands.confluence.space.get_confluence_client") as mock_get:
            mock_get.return_value = mock_client
            result = runner.invoke(app, ["confluence", "space", "list", "-o", "json"])
            assert result.exit_code == 0
            assert '"key": "DEMO"' in result.output
