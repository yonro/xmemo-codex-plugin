# Security

## Boundary

This repository is a public Codex plugin package. It does not include the
private XMemo service implementation, production deployment scripts, database
credentials, or internal logs.

## Authentication

Codex authenticates to XMemo through a bearer token stored in `XMEMO_KEY`.

The plugin manifest and MCP config reference the environment variable name
only:

```json
{
  "bearer_token_env_var": "XMEMO_KEY"
}
```

## Attribution

The following headers are used for attribution:

- `X-Memory-OS-Agent-ID: codex`
- `X-Memory-OS-Agent-Instance-ID: <local-instance-id>`

These headers are not authenticators and should not be treated as secrets.

## Review Evidence Rules

Screenshots, recordings, logs, and issue comments must not include:

- Bearer tokens
- OAuth authorization codes
- Cookies
- Internal account IDs
- Raw production logs
- Private user memory unrelated to the review

Use synthetic review data for demos.

## Reporting

Report security issues privately to:

```text
security@xmemo.dev
```

Do not open a public issue for a suspected vulnerability.
