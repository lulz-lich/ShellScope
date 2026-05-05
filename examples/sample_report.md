# Sample Authorized Engagement

Created: 2024-05-01T12:00:00+00:00

## Summary

- Entries: 3
- Window: 2024-05-01T12:00:00+00:00 -> 2024-05-01T12:03:10+00:00
- Targets: example.internal=3
- Phases: planning=1, validation=2
- Severity: info=2, low=1

## Timeline

### 2024-05-01T12:00:00+00:00

- type=note; severity=info; target=example.internal; phase=planning; tags=authorization, scope

Evidence:

```text
Kickoff complete. Scope, authorization window, and reporting expectations confirmed.
```

### 2024-05-01T12:03:00+00:00

- type=command; severity=info; target=example.internal; phase=validation; tags=health-check

Command:

```bash
curl -I https://example.internal/health
```

### 2024-05-01T12:03:10+00:00

- type=command_output; severity=low; target=example.internal; phase=validation; tags=evidence

Command:

```bash
curl health check
```

Evidence:

```text
HTTP/1.1 200 OK
content-type: text/plain
x-request-id: demo-request

healthy
```
