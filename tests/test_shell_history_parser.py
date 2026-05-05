from pathlib import Path

from shellscope.parsers.shell_history import parse_shell_history


def test_parse_bash_extended_history(tmp_path: Path) -> None:
    history = tmp_path / "history.txt"
    history.write_text("#1714564800\nwhoami\n#1714564860\nhostname\n", encoding="utf-8")

    entries = parse_shell_history(history, target="app01", phase="discovery")

    assert [entry.command for entry in entries] == ["whoami", "hostname"]
    assert entries[0].timestamp.isoformat() == "2024-05-01T12:00:00+00:00"
    assert entries[0].target == "app01"
    assert entries[0].phase == "discovery"


def test_parse_iso_and_numbered_history(tmp_path: Path) -> None:
    history = tmp_path / "history.txt"
    history.write_text(
        "2024-05-01T12:03:00Z curl -I https://example.internal/health\n"
        "  42 cat /etc/hosts\n",
        encoding="utf-8",
    )

    entries = parse_shell_history(history)

    assert entries[0].command == "curl -I https://example.internal/health"
    assert entries[0].timestamp.isoformat() == "2024-05-01T12:03:00+00:00"
    assert entries[1].command == "cat /etc/hosts"


def test_parse_zsh_extended_history(tmp_path: Path) -> None:
    history = tmp_path / "history.txt"
    history.write_text(": 1714564800:0;whoami\n: 1714564860:0;hostname\n", encoding="utf-8")

    entries = parse_shell_history(history)

    assert [entry.command for entry in entries] == ["whoami", "hostname"]
    assert entries[1].timestamp.isoformat() == "2024-05-01T12:01:00+00:00"


def test_parse_fish_history(tmp_path: Path) -> None:
    history = tmp_path / "fish_history"
    history.write_text("- cmd: whoami\n  when: 1714564800\n- cmd: hostname\n  when: 1714564860\n", encoding="utf-8")

    entries = parse_shell_history(history)

    assert [entry.command for entry in entries] == ["whoami", "hostname"]
    assert entries[0].timestamp.isoformat() == "2024-05-01T12:00:00+00:00"
