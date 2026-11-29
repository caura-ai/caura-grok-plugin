"""Check the plugin the way Grok Build loads it and the way Caura relies on it.

- .grok-plugin/plugin.json: valid, kebab-case name, version, brand-scoped
  keywords, and component paths that exist (no hooks, no LSP servers).
- .mcp.json: the one `caura` server at https://caura.ai/mcp over http, the
  `X-Caura-Source: grok-plugin` header, `oauth.clientId` naming the client
  document caura.ai serves for Grok Build, and no key or secret anywhere.
- skills/ and commands/: frontmatter present, and the same text as
  caura-claude-plugin's main branch apart from the agent-name example
  (`claude-dana` there, `grok-dana` here). Change them there first.
- assets/logo.png: a square PNG with no transparency (the Grok Bot form asks
  for a background plate).

usage: python3 scripts/check_plugin.py [--no-sync]
"""

from __future__ import annotations

import json
import re
import struct
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MCP_URL = "https://caura.ai/mcp"
CLIENT_ID = "https://caura.ai/api/v1/auth/oauth/clients/grok-build.json"
UPSTREAM = "https://raw.githubusercontent.com/caura-ai/caura-claude-plugin/main/"
SHARED = ["skills/caura-memory/SKILL.md", "commands/recall.md", "commands/remember.md"]
SECRET_HEADERS = {"authorization", "x-api-key", "cookie"}

problems: list[str] = []


def problem(msg: str) -> None:
    problems.append(msg)


def load(path: str) -> dict:
    try:
        return json.loads((ROOT / path).read_text())
    except (OSError, ValueError) as exc:
        problem(f"{path}: {exc}")
        return {}


def check_manifest() -> None:
    m = load(".grok-plugin/plugin.json")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", m.get("name", "")):
        problem("plugin.json: name must be kebab-case")
    if not re.fullmatch(r"\d+\.\d+\.\d+", m.get("version", "")):
        problem("plugin.json: version must be x.y.z")
    for field in ("description", "homepage", "repository", "license", "author"):
        if not m.get(field):
            problem(f"plugin.json: {field} is required")
    if not m.get("keywords") or not all("caura" in k for k in m["keywords"]):
        problem("plugin.json: keywords must be brand-scoped (each names caura)")
    for field, expect in (("skills", "./skills"), ("commands", "./commands"), ("mcpServers", "./.mcp.json")):
        if m.get(field) != expect:
            problem(f"plugin.json: {field} must be {expect}")
        elif not (ROOT / expect).exists():
            problem(f"plugin.json: {expect} does not exist")
    for field in ("hooks", "lspServers", "agents"):
        if field in m:
            problem(f"plugin.json: no {field}; the plugin runs nothing locally")
    if (ROOT / "hooks").exists() or (ROOT / ".lsp.json").exists():
        problem("hooks/ or .lsp.json present; the plugin runs nothing locally")


def check_connector() -> None:
    servers = load(".mcp.json").get("mcpServers", {})
    if set(servers) != {"caura"}:
        problem(f".mcp.json: exactly one server, caura (found {sorted(servers)})")
    caura = servers.get("caura") or {}
    if caura.get("type") != "http" or caura.get("url") != MCP_URL:
        problem(f".mcp.json: caura must be type http at {MCP_URL}")
    headers = caura.get("headers") or {}
    if headers.get("X-Caura-Source") != "grok-plugin":
        problem(".mcp.json: X-Caura-Source: grok-plugin header missing")
    if SECRET_HEADERS & {h.lower() for h in headers}:
        problem(".mcp.json: credentials in headers; Grok signs in with OAuth")
    oauth = caura.get("oauth") or {}
    if oauth != {"clientId": CLIENT_ID}:
        problem(f".mcp.json: oauth must be exactly {{clientId: {CLIENT_ID}}} (no secret)")
    for key in ("command", "args", "env"):
        if key in caura:
            problem(f".mcp.json: {key} not allowed; the connector is remote")


def check_frontmatter() -> None:
    for path in sorted(ROOT.glob("skills/*/SKILL.md")) + sorted(ROOT.glob("commands/*.md")):
        text = path.read_text()
        if not text.startswith("---\n") or "\n---\n" not in text[4:]:
            problem(f"{path.relative_to(ROOT)}: missing frontmatter")
            continue
        head = text[4 : text.index("\n---\n", 4)]
        if "description:" not in head:
            problem(f"{path.relative_to(ROOT)}: frontmatter needs a description")
        if path.name == "SKILL.md" and f"name: {path.parent.name}" not in head:
            problem(f"{path.relative_to(ROOT)}: name must match its folder")


def check_sync() -> None:
    for rel in SHARED:
        with urllib.request.urlopen(UPSTREAM + rel, timeout=20) as resp:  # noqa: S310 (fixed https URL)
            upstream = resp.read().decode().replace("`claude-dana`", "`grok-dana`")
        if (ROOT / rel).read_text() != upstream:
            problem(f"{rel}: differs from caura-claude-plugin main; change it there first, then copy")


def check_logo() -> None:
    data = (ROOT / "assets/logo.png").read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        problem("assets/logo.png: not a PNG")
        return
    width, height, _depth, color = struct.unpack(">IIBB", data[16:26])
    if width != height or width < 256:
        problem(f"assets/logo.png: must be square, at least 256 px (is {width}x{height})")
    if color in (4, 6) or b"tRNS" in data:
        problem("assets/logo.png: has transparency; it needs a background plate")


check_manifest()
check_connector()
check_frontmatter()
check_logo()
if "--no-sync" not in sys.argv:
    check_sync()
if problems:
    sys.exit("\n".join(problems))
print("plugin OK")
