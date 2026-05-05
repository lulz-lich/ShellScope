from typer.testing import CliRunner

from shellscope import __version__
from shellscope.cli.app import app

runner = CliRunner()


def test_cli_version() -> None:
    result = runner.invoke(app, ["--version"])

    assert result.exit_code == 0
    assert f"ShellScope {__version__}" in result.stdout


def test_cli_help_lists_html_export() -> None:
    result = runner.invoke(app, ["--no-art", "--help"])

    assert result.exit_code == 0
    assert "export-html" in result.stdout

