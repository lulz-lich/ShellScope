# Command Reference

All commands are local and operate on the JSON store provided with `--store`.

Use `--no-art` before the command for quiet output:

```bash
shellscope --no-art timeline --store engagement.json
```

## init

Create a local engagement store.

```bash
shellscope init --store engagement.json --name "Authorized Engagement"
```

## import-history

Import commands from an explicit shell history file. Supported MVP formats include plain lines, numbered history, bash extended timestamps, zsh extended timestamps, fish history, and ISO-prefixed lines.

```bash
shellscope import-history history.txt --store engagement.json --target app01 --phase discovery
```

## add-note

Add a manual note.

```bash
shellscope add-note "Scope confirmed." --store engagement.json --phase planning --severity info
```

## add-output

Add command output from an explicit file.

```bash
shellscope add-output "curl health check" output.txt --store engagement.json --phase validation --severity low
```

## add-screenshot

Record an explicit screenshot path and caption.

```bash
shellscope add-screenshot screenshots/state.png "Expected dashboard state." --store engagement.json --phase evidence
```

## timeline

Show the chronological timeline.

```bash
shellscope timeline --store engagement.json
```

Useful filters:

```bash
shellscope timeline --store engagement.json --target app01
shellscope timeline --store engagement.json --phase validation
shellscope timeline --store engagement.json --severity low
shellscope timeline --store engagement.json --kind command_output
shellscope timeline --store engagement.json --tag evidence
shellscope timeline --store engagement.json --search health
```

## summary

Show counts by target, phase, severity, and time window.

```bash
shellscope summary --store engagement.json
```

## doctor

Inspect the local store for documentation quality issues.

```bash
shellscope doctor --store engagement.json
```

## export-md

Export a Markdown report with summary and timeline.

```bash
shellscope export-md report.md --store engagement.json
shellscope export-md report-redacted.md --store engagement.json --redact
```

## export-json

Export normalized JSON.

```bash
shellscope export-json report.json --store engagement.json
shellscope export-json report-redacted.json --store engagement.json --redact
```

## export-html

Export a self-contained HTML report.

```bash
shellscope export-html report.html --store engagement.json
shellscope export-html report-redacted.html --store engagement.json --redact
```

## art

Show the ShellScope ASCII art screen.

```bash
shellscope art
```
