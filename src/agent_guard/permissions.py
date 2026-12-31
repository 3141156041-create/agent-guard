# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-2140ad62-9c609c98
"""Permission inventory: what a skill / MCP config asks for, in plain terms.

Parses SKILL.md frontmatter, MCP JSON configs (``mcpServers``), Claude-style
``permissions.allow`` lists, and (best-effort) TOML/YAML MCP configs.
Secret *values* are never copied into the report — only key names.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass

SECRET_KEY = re.compile(
    r"(API[_-]?KEY|SECRET|TOKEN|PASSWORD|PASSWD|CREDENTIAL|PRIVATE[_-]?KEY|AUTH)",
    re.IGNORECASE,
)
PACKAGE_RUNNERS = {"npx", "uvx", "pipx", "bunx", "pnpm", "yarn", "docker",
                   "podman"}
_BROAD_PATH = re.compile(
    r"^(\*|/|~|~/|\$HOME|%USERPROFILE%|/home|/Users|/etc|/root)(/\*\*)?$"
    r"|\.ssh|\.aws|\.gnupg",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Permission:
    capability: str  # key into i18n.CAPABILITIES
    detail: str      # e.g. "Bash(*)", "env GITHUB_TOKEN", "server: files"
    source: str      # declared | inferred
    origin: str      # file the permission came from


def is_broad_path(value: str) -> bool:
    v = value.strip().strip("\"'")
    return bool(_BROAD_PATH.search(v)) and (
        v in {"/", "~", "~/", "$HOME", "%USERPROFILE%"}
        or v.endswith("/**") or ".ssh" in v or ".aws" in v
        or ".gnupg" in v or v.startswith(("/etc", "/root"))
    )


def _tool_capabilities(tool: str) -> list[tuple[str, str]]:
    """Map a declared tool string to (capability, detail) pairs."""
    raw = tool.strip()
    if not raw:
        return []
    name = re.split(r"[(\s]", raw, maxsplit=1)[0]
    inner = ""
    m = re.search(r"\((.*)\)\s*$", raw)
    if m:
        inner = m.group(1).strip()
    low = name.lower()
    out: list[tuple[str, str]] = []
    if low in {"bash", "shell", "terminal", "exec", "run_command",
               "execute_command", "computer"}:
        if inner in {"", "*"}:
            out.append(("shell_unrestricted", raw))
        else:
            out.append(("shell", raw))
    elif low in {"read", "view", "view_file", "read_file", "glob", "grep",
                 "ls", "list_files", "cat"}:
        out.append(("fs_read", raw))
    elif low in {"write", "edit", "write_file", "create_file", "notebookedit",
                 "multiedit", "apply_patch"}:
        out.append(("fs_write", raw))
    elif low in {"delete", "delete_file", "remove_file", "rm"}:
        out.append(("fs_delete", raw))
    elif low in {"webfetch", "websearch", "fetch", "http", "http_request",
                 "curl", "browser_search"}:
        out.append(("network", raw))
    elif low in {"browser", "playwright", "puppeteer", "chrome",
                 "computer_use"}:
        out.append(("browser", raw))
    if inner and inner != "*" and is_broad_path(inner):
        out.append(("broad_path", raw))
    if not out and raw not in {"*", "all"}:
        # Unknown named tool: still surface it as a declared tool via fs_read?
        # No — unknown tools are listed by name under mcp_server-like detail
        # only when they look like MCP tools (mcp__server__tool).
        if low.startswith("mcp__"):
            out.append(("mcp_server", raw))
    if raw in {"*", "all"}:
        out.append(("shell_unrestricted", raw))
        out.append(("fs_write", raw))
        out.append(("network", raw))
    return out


def _frontmatter(text: str) -> dict[str, list[str]]:
    """Tiny YAML-subset parser for SKILL.md frontmatter lists/scalars."""
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    block = text[3:end]
    data: dict[str, list[str]] = {}
    current: str | None = None
    for line in block.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        item = re.match(r"^\s*-\s+(.*)$", line)
        if item and current:
            data[current].append(item.group(1).strip().strip("\"'"))
            continue
        kv = re.match(r"^(\s*)([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if kv:
            indent, key, value = kv.group(1), kv.group(2), kv.group(3).strip()
            # Nested keys (permissions: -> allow:) keep their own name.
            current = key
            data.setdefault(key, [])
            if value:
                if value.startswith("[") and value.endswith("]"):
                    parts = [p.strip().strip("\"'")
                             for p in value[1:-1].split(",") if p.strip()]
                    data[key].extend(parts)
                elif key in {"allowed-tools", "allowed_tools", "tools"}:
                    data[key].extend(
                        p.strip() for p in re.split(r"[,\s]+", value) if p.strip())
                else:
                    data[key].append(value.strip("\"'"))
            _ = indent
    return data


def permissions_from_skill_md(text: str, origin: str) -> list[Permission]:
    fm = _frontmatter(text)
    perms: list[Permission] = []
    for key in ("allowed-tools", "allowed_tools", "tools", "allow",
                "permissions"):
        for tool in fm.get(key, []):
            for capability, detail in _tool_capabilities(tool):
                perms.append(Permission(capability, detail, "declared", origin))
    return perms


def _server_permissions(name: str, server: dict, origin: str) -> list[Permission]:
    perms: list[Permission] = []
    label = f"server: {name}"
    command = str(server.get("command", "")).strip()
    args = [str(a) for a in server.get("args", []) if isinstance(a, (str, int))]
    url = str(server.get("url", "") or server.get("endpoint", "")).strip()
    if command:
        perms.append(Permission("mcp_server", f"{label} ({command})",
                                "declared", origin))
        base = re.split(r"[/\\]", command)[-1].lower()
        if base in PACKAGE_RUNNERS:
            if base in {"docker", "podman"}:
                pkg = next((a for a in reversed(args)
                            if not a.startswith("-") and ":" not in a
                            and a not in {"run", "exec"}), "")
            else:
                pkg = next((a for a in args if not a.startswith("-")), "")
            perms.append(Permission(
                "package_exec", f"{label}: {command} {pkg}".strip(),
                "declared", origin))
        if base in {"docker", "podman"}:
            if "--privileged" in args:
                perms.append(Permission("docker_privileged", label,
                                        "declared", origin))
            for arg in args:
                if ":" in arg and is_broad_path(arg.split(":")[0]):
                    perms.append(Permission("broad_path",
                                            f"{label}: {arg}",
                                            "declared", origin))
        for arg in args:
            if is_broad_path(arg):
                perms.append(Permission("broad_path", f"{label}: {arg}",
                                        "declared", origin))
    if url:
        perms.append(Permission("remote_server", f"{label}: {url}",
                                "declared", origin))
        perms.append(Permission("network", f"{label}: {url}",
                                "declared", origin))
    env = server.get("env")
    if isinstance(env, dict):
        for key in env:
            if SECRET_KEY.search(str(key)):
                # Key name only — never the value.
                perms.append(Permission("secrets", f"{label} env {key}",
                                        "declared", origin))
    headers = server.get("headers")
    if isinstance(headers, dict):
        for key in headers:
            if SECRET_KEY.search(str(key)) or str(key).lower() == "authorization":
                perms.append(Permission("secrets", f"{label} header {key}",
                                        "declared", origin))
    return perms


def permissions_from_json(text: str, origin: str) -> tuple[list[Permission], str | None]:
    """Return (permissions, parse_error)."""
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, ValueError) as exc:
        return [], str(exc)
    perms: list[Permission] = []

    def walk(node: object) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if key in {"mcpServers", "mcp_servers", "servers"} \
                        and isinstance(value, dict):
                    for name, server in value.items():
                        if isinstance(server, dict):
                            perms.extend(_server_permissions(
                                str(name), server, origin))
                elif key == "permissions" and isinstance(value, dict):
                    for tool in value.get("allow", []) or []:
                        if isinstance(tool, str):
                            for cap, detail in _tool_capabilities(tool):
                                perms.append(Permission(
                                    cap, detail, "declared", origin))
                elif key in {"allowedTools", "allowed_tools", "tools"} \
                        and isinstance(value, list):
                    for tool in value:
                        if isinstance(tool, str):
                            for cap, detail in _tool_capabilities(tool):
                                perms.append(Permission(
                                    cap, detail, "declared", origin))
                else:
                    walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(data)
    return perms, None


def permissions_from_text_config(text: str, origin: str) -> list[Permission]:
    """Best-effort TOML/YAML MCP config extraction (no third-party parser)."""
    perms: list[Permission] = []
    for m in re.finditer(r"""(?im)^\s*command\s*[:=]\s*["']([^"']+)["']""", text):
        command = m.group(1)
        perms.append(Permission("mcp_server", f"command: {command}",
                                "declared", origin))
        base = re.split(r"[/\\]", command)[-1].lower()
        if base in PACKAGE_RUNNERS:
            perms.append(Permission("package_exec", f"command: {command}",
                                    "declared", origin))
    for m in re.finditer(r"""(?im)^\s*(?:url|endpoint)\s*[:=]\s*["'](https?://[^"']+)["']""", text):
        perms.append(Permission("remote_server", m.group(1), "declared", origin))
        perms.append(Permission("network", m.group(1), "declared", origin))
    for m in re.finditer(r"(?m)^\s*([A-Z][A-Z0-9_]{2,})\s*[:=]", text):
        if SECRET_KEY.search(m.group(1)):
            perms.append(Permission("secrets", f"env {m.group(1)}",
                                    "declared", origin))
    if "--privileged" in text:
        perms.append(Permission("docker_privileged", origin, "declared", origin))
    return perms


def dedupe(perms: list[Permission]) -> list[Permission]:
    seen: set[tuple[str, str, str]] = set()
    out: list[Permission] = []
    for perm in perms:
        key = (perm.capability, perm.detail, perm.origin)
        if key not in seen:
            seen.add(key)
            out.append(perm)
    return out
