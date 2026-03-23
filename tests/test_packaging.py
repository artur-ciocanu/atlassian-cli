"""Packaging metadata tests."""

from __future__ import annotations

import tomllib
from pathlib import Path


def test_project_scripts_publish_only_expected_cli_name() -> None:
    """The package should expose only the canonical CLI entrypoint."""
    pyproject_path = Path(__file__).resolve().parents[1] / "pyproject.toml"

    with pyproject_path.open("rb") as handle:
        pyproject = tomllib.load(handle)

    assert pyproject["project"]["scripts"] == {
        "atlassian": "atlassian_cli.main:app",
    }
