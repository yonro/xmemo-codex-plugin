# Assets

Public-safe visual assets used by the plugin manifest and repository README:

- `icon.png` - canonical XMemo three-card mark; used as the plugin logo and composer icon.
- `codex-memory-flow.svg` - high-level Codex, plugin, hosted MCP, and XMemo data flow.
- `codex-setup-flow.svg` - supported XMemo CLI setup sequence.

All assets must be present before they are referenced by
`.codex-plugin/plugin.json` or `README.md`. Run
`python scripts/validate-package.py` after changing this directory.
