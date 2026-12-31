# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-2140ad62-9c609c98
"""Scan a skill directory / MCP config and produce a gate verdict.

Never executes scanned code. Static, line-based, zero-dependency.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from . import permissions as perm_mod
from .permissions import Permission
from .rules import RULES, RULES_BY_ID, SEVERITY_DEDUCTION, SEVERITY_ORDER, match_is_negated

TEXT_SUFFIXES = {
    ".md", ".markdown", ".txt", ".json", ".jsonc", ".toml", ".yaml", ".yml",
    ".sh", ".bash", ".zsh", ".py", ".js", ".ts", ".mjs", ".cjs", ".ps1",
    ".bat", ".cmd", ".rb", ".pl", ".env", ".example", ".cfg", ".ini",
}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist",
             "build", ".tox"}
MAX_FILE_BYTES = 1_000_000
MAX_FILES = 500
MAX_FINDINGS_PER_RULE_FILE = 5

# Capability inferred when a rule fires (so the permission list also covers
# what the content *does*, not only what it declares).
_RULE_CAPABILITY = {
    "AG001": "browser", "AG002": "shell", "AG003": "network",
    "AG004": "fs_delete", "AG005": "secrets", "AG007": "shell",
    "AG008": "shell", "AG010": "package_exec", "AG011": "broad_path",
    "AG012": "network",
}
# Permission risk surcharge (declared capability, even with no finding).
_PERMISSION_DEDUCTION = {
    "shell_unrestricted": 12, "docker_privileged": 15, "broad_path": 8,
    "secrets": 6, "package_exec": 4, "remote_server": 4, "shell": 5,
    "browser": 6,
}


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str
    path: str
    line: int
    snippet: str


@dataclass
class Report:
    target: str
    files_scanned: int
    findings: list[Finding] = field(default_factory=list)
    permissions: list[Permission] = field(default_factory=list)
    score: int = 100
    verdict: str = "allow"  # allow | restrict | block

    @property
    def counts(self) -> dict[str, int]:
        out = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for finding in self.findings:
            out[finding.severity] = out.get(finding.severity, 0) + 1
        return out

    @property
    def grade(self) -> str:
        if self.score >= 90:
            return "A"
        if self.score >= 75:
            return "B"
        if self.score >= 60:
            return "C"
        if self.score >= 40:
            return "D"
        return "F"

    def disable_checklist(self) -> list[tuple[str, str]]:
        """Ordered (action_key, detail) pairs, most severe first."""
        items: list[tuple[str, str]] = []
        seen: set[tuple[str, str]] = set()

        def add(action: str, detail: str) -> None:
            key = (action, detail)
            if key not in seen:
                seen.add(key)
                items.append(key)

        for finding in sorted(self.findings,
                              key=lambda f: SEVERITY_ORDER[f.severity]):
            rule = RULES_BY_ID[finding.rule_id]
            add(rule.action, f"{finding.rule_id} {finding.path}:{finding.line}")
        for perm in self.permissions:
            if perm.capability == "shell_unrestricted":
                add("disable_shell", perm.detail)
            elif perm.capability == "broad_path":
                add("restrict_paths", perm.detail)
            elif perm.capability == "secrets":
                add("remove_secret_env", perm.detail)
            elif perm.capability == "package_exec":
                add("pin_package", perm.detail)
            elif perm.capability == "docker_privileged":
                add("sandbox", perm.detail)
            elif perm.capability == "remote_server" \
                    and perm.detail.startswith(("http://", "server:")) \
                    and "http://" in perm.detail:
                add("use_https", perm.detail)
        # A blocked verdict always ends with the sandbox fallback.
        if self.verdict == "block":
            add("sandbox", self.target)
        return items

    def to_dict(self, lang: str = "en") -> dict:
        from .i18n import action_text, capability_text, rule_title

        return {
            "tool": "agent-guard",
            "target": self.target,
            "files_scanned": self.files_scanned,
            "score": self.score,
            "grade": self.grade,
            "verdict": self.verdict,
            "counts": self.counts,
            "permissions": [
                {
                    "capability": p.capability,
                    "plain_language": capability_text(p.capability, lang),
                    "detail": p.detail,
                    "source": p.source,
                    "origin": p.origin,
                }
                for p in self.permissions
            ],
            "findings": [
                {
                    "rule_id": f.rule_id,
                    "title": rule_title(f.rule_id, lang),
                    "severity": f.severity,
                    "path": f.path,
                    "line": f.line,
                    "snippet": f.snippet,
                    "why": RULES_BY_ID[f.rule_id].why(lang),
                    "fix": RULES_BY_ID[f.rule_id].fix(lang),
                }
                for f in self.findings
            ],
            "disable_checklist": [
                {"action": action,
                 "instruction": action_text(action, lang, detail)}
                for action, detail in self.disable_checklist()
            ],
        }


def _iter_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    files: list[Path] = []
    for path in sorted(target.rglob("*")):
        if len(files) >= MAX_FILES:
            break
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file() and (
            path.suffix.lower() in TEXT_SUFFIXES
            or path.name in {"SKILL.md", "Dockerfile", "Makefile"}
            or path.name.startswith(".env")
        ):
            files.append(path)
    return files


def _read(path: Path) -> str | None:
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            return None
        raw = path.read_bytes()
    except OSError:
        return None
    if b"\x00" in raw[:4096]:
        return None  # binary
    return raw.decode("utf-8", errors="replace")


def scan(target: str | Path) -> Report:
    target_path = Path(target)
    if not target_path.exists():
        raise FileNotFoundError(str(target))
    base = target_path if target_path.is_dir() else target_path.parent
    report = Report(target=str(target), files_scanned=0)
    all_perms: list[Permission] = []

    for path in _iter_files(target_path):
        text = _read(path)
        if text is None:
            continue
        report.files_scanned += 1
        try:
            rel = str(path.relative_to(base)) if target_path.is_dir() \
                else path.name
        except ValueError:
            rel = path.name

        suffix = path.suffix.lower()
        if path.name == "SKILL.md" or suffix in {".md", ".markdown"}:
            all_perms.extend(perm_mod.permissions_from_skill_md(text, rel))
        if suffix in {".json", ".jsonc"}:
            perms, error = perm_mod.permissions_from_json(text, rel)
            all_perms.extend(perms)
            if error and ("mcp" in path.name.lower()
                          or "config" in path.name.lower()
                          or "settings" in path.name.lower()):
                report.findings.append(Finding(
                    "AG014", "medium", rel, 1,
                    f"JSON parse error: {error[:120]}"))
        elif suffix in {".toml", ".yaml", ".yml"}:
            all_perms.extend(perm_mod.permissions_from_text_config(text, rel))

        per_rule: dict[str, int] = {}
        for lineno, line in enumerate(text.splitlines(), start=1):
            if len(line) > 2000:
                line = line[:2000]
            for rule in RULES:
                if rule.id == "AG014":
                    continue
                if per_rule.get(rule.id, 0) >= MAX_FINDINGS_PER_RULE_FILE:
                    continue
                for pattern in rule.patterns:
                    match = pattern.search(line)
                    if not match:
                        continue
                    if rule.respect_negation and match_is_negated(
                            line, match.start()):
                        continue
                    report.findings.append(Finding(
                        rule.id, rule.severity, rel, lineno,
                        redact(line.strip())[:200]))
                    per_rule[rule.id] = per_rule.get(rule.id, 0) + 1
                    break  # one finding per rule per line

    # Inferred permissions from findings.
    for finding in report.findings:
        capability = _RULE_CAPABILITY.get(finding.rule_id)
        if capability:
            all_perms.append(Permission(
                capability, f"{finding.rule_id} {finding.path}:{finding.line}",
                "inferred", finding.path))
    report.permissions = perm_mod.dedupe(all_perms)
    report.findings.sort(
        key=lambda f: (SEVERITY_ORDER[f.severity], f.path, f.line, f.rule_id))
    _score(report)
    return report


def _score(report: Report) -> None:
    """Score 0-100. Findings deduct once per rule (not per occurrence, so
    one repeated pattern cannot zero the score); declared risky
    capabilities deduct once per capability."""
    deduction = 0
    for rule_id in {f.rule_id for f in report.findings}:
        deduction += SEVERITY_DEDUCTION[RULES_BY_ID[rule_id].severity]
    declared_caps = {p.capability for p in report.permissions
                     if p.source == "declared"}
    for capability in declared_caps:
        deduction += _PERMISSION_DEDUCTION.get(capability, 0)
    report.score = max(0, 100 - deduction)

    counts = report.counts
    if counts["critical"] > 0 or report.score < 50:
        report.verdict = "block"
    elif counts["high"] > 0 or counts["medium"] > 0 or report.score < 85:
        report.verdict = "restrict"
    else:
        report.verdict = "allow"


_SECRET_VALUE = re.compile(
    r"(?i)((?:api[_-]?key|secret|token|password|authorization|credential)"
    r"[\"']?\s*[:=]\s*[\"']?)([^\s\"',}]+)")
_TOKEN_LIKE = re.compile(r"\b(ghp|gho|sk|xox[baprs])[-_][A-Za-z0-9_\-]{8,}\b")


def redact(text: str) -> str:
    """Mask secret values so a report never echoes the keys it warns about."""
    text = _SECRET_VALUE.sub(r"\1<redacted>", text)
    return _TOKEN_LIKE.sub("<redacted>", text)
