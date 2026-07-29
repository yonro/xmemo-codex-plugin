# Privacy

XMemo is a user-owned memory service. This plugin connects Codex to the hosted XMemo MCP endpoint and does not store memory content locally in this repository.

## Data Flow

1. Codex sends MCP requests to `https://xmemo.dev/mcp`.
2. XMemo authenticates the request through the user's local `XMEMO_KEY`.
3. XMemo may return scoped memory content relevant to the user's request.
4. XMemo may save new memory only when the user or workflow asks Codex to do so.

## Data Categories and Purpose

The service may process project context, engineering decisions, preferences,
working state, TODOs, and handoff notes that the user or active workflow
chooses to send. This data is used to provide recall, search, continuity,
export, audit, and user-directed memory lifecycle operations.

XMemo is the service recipient for MCP requests. This public plugin repository
does not receive or retain request content.

## Credential Handling

- `XMEMO_KEY` must be stored in the local user environment or an approved local secret store.
- This repository must never contain bearer tokens, OAuth codes, cookies, or reviewer credentials.
- `XMEMO_AGENT_INSTANCE_ID` is non-secret attribution metadata.

## User Control

XMemo supports user-controlled memory lifecycle operations such as recall, search, update, forget, redact, explain, export, and audit through the XMemo service.

Service retention, account controls, and deletion behavior are governed by the
canonical XMemo privacy policy and the user's selected XMemo service
configuration.

Canonical policy pages:

- Privacy Policy: https://xmemo.dev/legal/privacy
- Terms of Service: https://xmemo.dev/legal/tos
- Support: https://xmemo.dev/support
