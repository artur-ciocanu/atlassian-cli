"""Tests for output formatters."""

from __future__ import annotations

import json

from atlassian_cli.formatters import format_json, format_text, format_yaml


class TestFormatJson:
    """Tests for JSON formatting."""

    def test_format_dict(self) -> None:
        """Test formatting a dictionary."""
        data = {"key": "value", "number": 42}
        result = format_json(data)
        assert json.loads(result) == data

    def test_format_list(self) -> None:
        """Test formatting a list."""
        data = [{"id": 1}, {"id": 2}]
        result = format_json(data)
        assert json.loads(result) == data


class TestFormatYaml:
    """Tests for YAML formatting."""

    def test_format_dict(self) -> None:
        """Test formatting a dictionary."""
        data = {"key": "value"}
        result = format_yaml(data)
        assert "key: value" in result


class TestFormatText:
    """Tests for text formatting."""

    def test_format_dict(self) -> None:
        """Test formatting a dictionary."""
        data = {"name": "Test", "id": 123}
        result = format_text(data)
        assert "name: Test" in result
        assert "id: 123" in result

    def test_format_list(self) -> None:
        """Test formatting a list."""
        data = [{"name": "A"}, {"name": "B"}]
        result = format_text(data)
        assert "name: A" in result
        assert "name: B" in result
