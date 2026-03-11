"""Tests for Confluence search command."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from atlassian_cli.main import app

runner = CliRunner()


class TestSearchCql:
    """Tests for CQL search command."""

    def test_search_cql(self, mock_confluence_env: None) -> None:
        """Test CQL search."""
        mock_client = MagicMock()
        mock_client.cql.return_value = {
            "results": [
                {
                    "content": {
                        "id": "123",
                        "type": "page",
                        "title": "Test",
                        "space": {"key": "DEMO"},
                    }
                }
            ],
            "totalSize": 1,
        }

        with patch("atlassian_cli.commands.confluence.search.get_confluence_client") as mock_get:
            mock_get.return_value = mock_client
            result = runner.invoke(app, ["confluence", "search", "cql", "type=page AND space=DEMO"])
            assert result.exit_code == 0
