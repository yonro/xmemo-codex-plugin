# Install

## Recommended Setup

Use the XMemo CLI helper:

```powershell
npx @xmemo/client mcp add codex --write
xmemo smoke --client codex
```

This writes the Codex MCP configuration and keeps secrets outside project files.

## Manual Codex Configuration

Add the following to `~/.codex/config.toml`:

```toml
[mcp_servers.XMemo]
url = "https://xmemo.dev/mcp"
bearer_token_env_var = "XMEMO_KEY"
http_headers = { "X-Memory-OS-Agent-ID" = "codex" }
env_http_headers = { "X-Memory-OS-Agent-Instance-ID" = "XMEMO_AGENT_INSTANCE_ID" }
```

Set local environment variables:

```powershell
[Environment]::SetEnvironmentVariable('XMEMO_KEY', '<your-xmemo-token>', 'User')
[Environment]::SetEnvironmentVariable('XMEMO_AGENT_INSTANCE_ID', 'xmemo-codex-<uuid>', 'User')
```

Restart Codex after changing user environment variables.

## Smoke Test

Ask Codex:

```text
Use XMemo to recall context for this repository.
```

Expected result: Codex calls XMemo MCP tools, returns scoped context or a clear empty state, and does not expose credentials.

