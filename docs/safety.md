# Safety and Scope

ShellScope is designed for documentation during authorized security work. It helps operators keep evidence clear, chronological, and report-ready.

## Local-Only Behavior

- ShellScope reads only files named explicitly in CLI arguments.
- Screenshot entries are explicit path references; ShellScope does not search for screenshots.
- ShellScope stores data only in the local JSON store path selected by the operator.
- ShellScope does not run as a background process.
- ShellScope does not upload, transmit, or exfiltrate data.
- ShellScope does not hook shells or monitor user activity.
- ASCII animations are display-only and do not inspect the host environment.

## Intended Use

Use ShellScope to document authorized engagements, preserve evidence context, and make timelines easier to review with stakeholders.

## Quality Checks

The `doctor` command inspects only the chosen local store. It checks documentation quality signals such as duplicate IDs, empty content, and untagged entries.

## Redaction

Report exports support `--redact` for common patterns such as bearer tokens, API keys, passwords, tokens, and secrets. Redaction only affects the exported report. It does not mutate the local evidence store.
