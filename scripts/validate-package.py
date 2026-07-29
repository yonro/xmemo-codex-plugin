"""Validate the public XMemo Codex plugin package with no third-party deps."""

from __future__ import annotations

import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
PLUGIN_PATH = ROOT / ".codex-plugin" / "plugin.json"
MCP_PATH = ROOT / ".mcp.json"
MARKETPLACE_PATH = ROOT / ".agents" / "plugins" / "marketplace.json"
README_PATH = ROOT / "README.md"
SKILL_PATH = ROOT / "skills" / "xmemo-codex" / "SKILL.md"
REVIEW_PROMPTS_PATH = ROOT / "examples" / "review-prompts.md"


class ValidationError(RuntimeError):
    """Raised when a package contract is invalid."""


def load_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValidationError(f"{path.relative_to(ROOT)}: invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ValidationError(f"{path.relative_to(ROOT)}: root must be an object")
    return data


def resolve_manifest_path(value: str, field: str) -> Path:
    if not value.startswith("./"):
        raise ValidationError(f"{field}: path must start with './'")
    resolved = (ROOT / value).resolve()
    try:
        resolved.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise ValidationError(f"{field}: path escapes plugin root") from exc
    if not resolved.exists():
        raise ValidationError(f"{field}: missing {value}")
    return resolved


def validate_manifest() -> dict[str, Any]:
    manifest = load_json(PLUGIN_PATH)
    if manifest.get("name") != "xmemo-codex-plugin":
        raise ValidationError("plugin.json: unexpected plugin name")
    if not re.fullmatch(r"\d+\.\d+\.\d+", str(manifest.get("version", ""))):
        raise ValidationError("plugin.json: version must use SemVer")

    for field in ("skills", "mcpServers"):
        value = manifest.get(field)
        if not isinstance(value, str):
            raise ValidationError(f"plugin.json: {field} must be a path")
        resolve_manifest_path(value, field)

    interface = manifest.get("interface")
    if not isinstance(interface, dict):
        raise ValidationError("plugin.json: interface must be an object")
    for field in ("displayName", "shortDescription", "longDescription", "developerName"):
        if not str(interface.get(field, "")).strip():
            raise ValidationError(f"plugin.json: interface.{field} is required")
    if len(interface["displayName"]) > 30:
        raise ValidationError("plugin.json: interface.displayName exceeds directory limit")
    if len(interface["shortDescription"]) > 30:
        raise ValidationError("plugin.json: interface.shortDescription exceeds directory limit")
    if manifest.get("author", {}).get("name") != interface["developerName"]:
        raise ValidationError("plugin.json: author.name and interface.developerName must match")
    for field in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
        if not str(interface.get(field, "")).startswith("https://"):
            raise ValidationError(f"plugin.json: interface.{field} must be an HTTPS URL")
    for field in ("composerIcon", "logo"):
        value = interface.get(field)
        if not isinstance(value, str):
            raise ValidationError(f"plugin.json: interface.{field} must be a path")
        resolve_manifest_path(value, f"interface.{field}")
    if "screenshots" in interface:
        raise ValidationError("plugin.json: screenshots must be omitted because the plugin has no UI")
    return manifest


def validate_mcp() -> None:
    config = load_json(MCP_PATH)
    if "mcpServers" in config or "mcp_servers" in config:
        raise ValidationError(".mcp.json: use the supported direct server map")
    server = config.get("XMemo")
    if not isinstance(server, dict):
        raise ValidationError(".mcp.json: direct XMemo server entry is required")
    if server.get("url") != "https://xmemo.dev/mcp":
        raise ValidationError(".mcp.json: XMemo URL must be https://xmemo.dev/mcp")
    if server.get("bearer_token_env_var") != "XMEMO_KEY":
        raise ValidationError(".mcp.json: bearer token must come from XMEMO_KEY")
    headers = server.get("http_headers")
    if not isinstance(headers, dict) or headers.get("X-Memory-OS-Agent-ID") != "codex":
        raise ValidationError(".mcp.json: Codex attribution header is missing")
    env_headers = server.get("env_http_headers")
    if (
        not isinstance(env_headers, dict)
        or env_headers.get("X-Memory-OS-Agent-Instance-ID")
        != "XMEMO_AGENT_INSTANCE_ID"
    ):
        raise ValidationError(".mcp.json: instance attribution environment header is missing")


def validate_marketplace(manifest: dict[str, Any]) -> None:
    marketplace = load_json(MARKETPLACE_PATH)
    plugins = marketplace.get("plugins")
    if not isinstance(plugins, list) or len(plugins) != 1:
        raise ValidationError("marketplace.json: expected exactly one plugin")
    plugin = plugins[0]
    if not isinstance(plugin, dict) or plugin.get("name") != manifest["name"]:
        raise ValidationError("marketplace.json: plugin name must match plugin.json")
    source = plugin.get("source")
    if not isinstance(source, dict) or source.get("path") != "./":
        raise ValidationError("marketplace.json: source.path must resolve to repository root")


def validate_skill() -> None:
    text = SKILL_PATH.read_text(encoding="utf-8")
    frontmatter = re.match(r"^---\n(.*?)\n---\n", text, flags=re.DOTALL)
    if not frontmatter:
        raise ValidationError("SKILL.md: YAML frontmatter is missing")
    metadata = frontmatter.group(1)
    if "name: xmemo-codex" not in metadata or "description:" not in metadata:
        raise ValidationError("SKILL.md: name and description are required")


def validate_review_prompts() -> None:
    text = REVIEW_PROMPTS_PATH.read_text(encoding="utf-8")
    if text.count("```text") < 8:
        raise ValidationError("review-prompts.md: expected at least 5 positive and 3 negative prompts")
    if "## Negative Tests" not in text:
        raise ValidationError("review-prompts.md: negative test section is required")


def validate_assets_and_readme() -> None:
    readme = README_PATH.read_text(encoding="utf-8")
    required_assets = (
        ROOT / "assets" / "icon.png",
        ROOT / "assets" / "codex-memory-flow.svg",
        ROOT / "assets" / "codex-setup-flow.svg",
    )
    png = required_assets[0].read_bytes()
    if png[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValidationError("assets/icon.png: invalid PNG signature")
    width, height = struct.unpack(">II", png[16:24])
    if width != height:
        raise ValidationError("assets/icon.png: plugin logo must be square")
    for svg in required_assets[1:]:
        ET.parse(svg)
    for asset in required_assets:
        if f"assets/{asset.name}" not in readme:
            raise ValidationError(f"README.md: missing reference to assets/{asset.name}")
    if "raw.githubusercontent.com/yonro/xmemo-codex-plugin/main/assets/" in readme:
        raise ValidationError("README.md: primary images must use the CDN-backed asset path")
    required_docs = (
        "install.md",
        "privacy.md",
        ".github/SECURITY.md",
        "submission-note.md",
    )
    for doc in required_docs:
        if not (ROOT / doc).is_file() or doc not in readme:
            raise ValidationError(f"README.md: missing public document link for {doc}")


def validate_no_secrets() -> None:
    tracked_text = (
        PLUGIN_PATH,
        MCP_PATH,
        MARKETPLACE_PATH,
        README_PATH,
        SKILL_PATH,
        ROOT / "install.md",
        ROOT / "privacy.md",
        ROOT / ".github" / "SECURITY.md",
        ROOT / "submission-note.md",
        REVIEW_PROMPTS_PATH,
    )
    forbidden = re.compile(r"(?:sk-[A-Za-z0-9_-]{20,}|XMEMO_KEY\s*[=:]\s*[A-Za-z0-9_-]{20,})")
    for path in tracked_text:
        if forbidden.search(path.read_text(encoding="utf-8")):
            raise ValidationError(f"{path.relative_to(ROOT)}: possible committed credential")


def main() -> int:
    try:
        manifest = validate_manifest()
        validate_mcp()
        validate_marketplace(manifest)
        validate_skill()
        validate_review_prompts()
        validate_assets_and_readme()
        validate_no_secrets()
    except (OSError, ET.ParseError, ValidationError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print("OK: XMemo Codex plugin package is internally consistent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
