"""Tests for WebPulse CLI."""

import pytest
from typer.testing import CliRunner

from webpulse.cli import app

runner = CliRunner()


def test_version():
    """Test version flag."""
    result = runner.invoke(app, ["--version"])
    # Typer exits with 0 for --version when using callback
    assert "WebPulse" in result.output


def test_categories_command():
    """Test categories listing."""
    result = runner.invoke(app, ["categories"])
    assert result.exit_code == 0
    assert "Connectivity" in result.output
    assert "SSL" in result.output
    assert "Security" in result.output


def test_no_args():
    """Test that no args shows help."""
    result = runner.invoke(app, [])
    # no_args_is_help=True causes exit code 0
    assert "WebPulse" in result.output or result.exit_code == 0


def test_invalid_category():
    """Test invalid category flag."""
    result = runner.invoke(app, ["scan", "https://example.com", "--category", "invalid"])
    assert result.exit_code == 1
    assert "Unknown category" in result.output
