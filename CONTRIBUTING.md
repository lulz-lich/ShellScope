# Contributing

ShellScope is intentionally local, explicit, and documentation-focused. Contributions should preserve that safety model.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
```

## Guidelines

- Do not add background collection, shell hooks, telemetry, or network export behavior.
- Prefer explicit file inputs and local outputs.
- Keep timeline data portable JSON.
- Add tests for parsers, timeline behavior, storage validation, and reports.
- Keep CLI output useful in both art and `--no-art` modes.

