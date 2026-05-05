# ShellScope

ShellScope is a local documentation assistant for authorized pentest and Red Team operators. It turns explicit shell history files, manual notes, timestamps, command output snippets, and tags into clean evidence timelines that can be exported as Markdown or JSON.

It is not an offensive tool. ShellScope does not monitor your machine, collect history automatically, or send data anywhere. Everything is local and user-controlled.

## Features

- CLI workflow built with Typer and Rich.
- Hacker-natural terminal aesthetic with ASCII art and short local animations.
- Import shell history from an explicitly provided file.
- Add manual notes and command output snippets.
- Record explicit screenshot paths and captions.
- Tag entries by target, phase, severity, and arbitrary labels.
- Build chronological timelines.
- Filter timelines by target, phase, severity, kind, tag, or text search.
- Show compact engagement summaries.
- Inspect the local store with a documentation-focused `doctor` command.
- Export Markdown and JSON reports.
- Export self-contained HTML reports.
- Redact common secret patterns during report export.
- Includes a sample engagement timeline.
- Includes tests for parsing and timeline generation.

## Install

```bash
python -m pip install -e ".[dev]"
```

## Quick Start

Create a project store:

```bash
shellscope init --store engagement.json
```

Import a history file:

```bash
shellscope import-history examples/sample_history.txt --store engagement.json --target app01 --phase discovery
```

Add a note:

```bash
shellscope add-note "Confirmed scope with client before validation." --store engagement.json --target app01 --phase planning --severity info
```

Add command output from a file:

```bash
shellscope add-output "curl health check" examples/sample_output.txt --store engagement.json --target app01 --phase validation --severity low
```

Record a screenshot reference:

```bash
shellscope add-screenshot screenshots/login-state.png "Authenticated user dashboard visible." --store engagement.json --target app01 --phase evidence
```

View the timeline:

```bash
shellscope timeline --store engagement.json
```

Filter the timeline:

```bash
shellscope timeline --store engagement.json --target app01 --phase validation --severity low
shellscope timeline --store engagement.json --search "health"
```

Show a summary:

```bash
shellscope summary --store engagement.json
```

Run a local quality check:

```bash
shellscope doctor --store engagement.json
```

Show the ASCII art screen:

```bash
shellscope art
```

Export reports:

```bash
shellscope export-md report.md --store engagement.json
shellscope export-json report.json --store engagement.json
shellscope export-html report.html --store engagement.json
shellscope export-md report-redacted.md --store engagement.json --redact
```

Prefer a quieter terminal? Add `--no-art` before the command:

```bash
shellscope --no-art timeline --store engagement.json
```

## Safety Model

ShellScope only reads files that you explicitly provide on the command line. It stores data in a local JSON file that you control. It has no background service, no telemetry, no hidden monitoring, and no network behavior.

## Example

The `examples/` directory includes:

- `sample_history.txt`: mixed timestamped shell history examples.
- `sample_output.txt`: a safe command output snippet.
- `sample_engagement.json`: a ready-to-export timeline.
- `sample_report.md`: a rendered Markdown example.

More usage detail is available in `docs/command_reference.md`.

## Release Artifacts

The project includes CI, changelog, license, security policy, contribution guide, and typed package marker for release-ready distribution.

## Development

Run tests:

```bash
pytest
```
