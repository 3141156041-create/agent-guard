# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-2140ad62-9c609c98
"""Command-line interface: the gatekeeper at the install door."""
from __future__ import annotations

import argparse
import json
import os
import sys

from . import __version__
from .i18n import LANGS, action_text, capability_text, normalize_lang, rule_title, severity_text, t
from .rules import RULES, RULES_BY_ID
from .scanner import Report, scan

EXIT = {"allow": 0, "restrict": 1, "block": 2}


def _default_lang() -> str:
    for var in ("AGENT_GUARD_LANG", "LANG", "LC_ALL"):
        if os.environ.get(var):
            return normalize_lang(os.environ[var])
    return "en"


def render(report: Report, lang: str) -> str:
    lines: list[str] = []
    lines.append(t("title", lang))
    lines.append(t("scanned", lang, files=report.files_scanned,
                   target=report.target))
    verdict_key = {"allow": "verdict_allow", "restrict": "verdict_restrict",
                   "block": "verdict_block"}[report.verdict]
    lines.append(
        f"{t('verdict', lang)}: {t(verdict_key, lang)} — "
        f"{t(verdict_key + '_desc', lang)}")
    counts = report.counts
    lines.append(
        f"{t('score', lang)}: {report.score}/100 ({report.grade}) · "
        f"{severity_text('critical', lang)} {counts['critical']} · "
        f"{severity_text('high', lang)} {counts['high']} · "
        f"{severity_text('medium', lang)} {counts['medium']} · "
        f"{severity_text('low', lang)} {counts['low']}")
    lines.append("")
    lines.append(f"## {t('permissions', lang)}")
    if not report.permissions:
        lines.append(f"- {t('no_permissions', lang)}")
    for perm in report.permissions:
        lines.append(
            f"- [{t(perm.source, lang)}] "
            f"{capability_text(perm.capability, lang)}"
            f"  ({perm.detail} · {perm.origin})")
    lines.append("")
    lines.append(f"## {t('findings', lang)}")
    if not report.findings:
        lines.append(f"- {t('no_findings', lang)}")
    for finding in report.findings:
        rule = RULES_BY_ID[finding.rule_id]
        lines.append(
            f"[{severity_text(finding.severity, lang)}] {finding.rule_id} "
            f"{rule_title(finding.rule_id, lang)}")
        lines.append(f"  {finding.path}:{finding.line}")
        lines.append(f"  > {finding.snippet}")
        lines.append(f"  {t('why', lang)}: {rule.why(lang)}")
        lines.append(f"  {t('fix', lang)}: {rule.fix(lang)}")
    lines.append("")
    lines.append(f"## {t('disable', lang)}")
    checklist = report.disable_checklist()
    if not checklist:
        lines.append(f"- {t('no_disable', lang)}")
    for index, (action, detail) in enumerate(checklist, start=1):
        lines.append(f"{index}. {action_text(action, lang, detail)}")
    return "\n".join(lines)



def _run_update(lang, as_json=False, download=False):
    """`update` command: check GitHub Releases; optionally download."""
    from . import updates
    info = updates.check_software_update()
    if download and info["asset"]:
        try:
            info["downloaded_to"] = updates.download_update(info["asset"])
        except Exception as exc:
            info["error"] = str(exc)
    if as_json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    elif info["error"] and not info["latest"]:
        print(f"update check failed (offline?): {info['error']}")
    elif info["update"]:
        print(f"new version {info['latest']} available "
              f"(current {info['current']}): {info['url']}")
        if info.get("downloaded_to"):
            print(f"downloaded to {info['downloaded_to']}")
        elif download:
            print("no package for this system in the release; "
                  "open the release page above")
        else:
            print("run with --download to fetch the package for "
                  "this system into Downloads")
    else:
        print(f"already up to date ({info['current']})")
    return 0

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agent-guard",
        description="Pre-install gatekeeper for AI agent skills and MCP "
                    "servers: dangerous instructions, plain-language "
                    "permissions, risk score, disable checklist.")
    parser.add_argument("path", nargs="?",
                        help="skill directory, SKILL.md, or MCP config file")
    parser.add_argument("--lang", default=None,
                        help="report language: " + ", ".join(LANGS)
                        + " (aliases like zh/ja accepted)")
    parser.add_argument("--json", action="store_true",
                        help="machine-readable JSON report")
    parser.add_argument("--fail-on", choices=["block", "restrict", "never"],
                        default="restrict",
                        help="verdict at/above which to exit non-zero "
                             "(default: restrict, so exit code encodes "
                             "the verdict: 0 allow, 1 restrict, 2 block)")
    parser.add_argument("--list-rules", action="store_true",
                        help="list detection rules and exit")
    parser.add_argument("--update", action="store_true",
                        help="check GitHub Releases for a new version")
    parser.add_argument("--download", action="store_true",
                        help="with update: download the new package into Downloads")
    parser.add_argument("--version", action="version",
                        version=f"agent-guard {__version__}")
    args = parser.parse_args(argv)
    lang = normalize_lang(args.lang) if args.lang else _default_lang()

    if args.update or args.path == "update":
        return _run_update(lang, as_json=args.json,
                           download=args.download)
    if args.list_rules:
        print(t("rules_title", lang))
        for rule in RULES:
            print(f"{rule.id}  [{severity_text(rule.severity, lang)}]  "
                  f"{rule_title(rule.id, lang)}")
        return 0
    if not args.path:
        parser.print_usage(sys.stderr)
        print("agent-guard: a path is required", file=sys.stderr)
        return 64
    try:
        report = scan(args.path)
    except FileNotFoundError:
        print(f"agent-guard: no such path: {args.path}", file=sys.stderr)
        return 64

    if args.json:
        print(json.dumps(report.to_dict(lang), ensure_ascii=False, indent=2))
    else:
        print(render(report, lang))

    if args.fail_on == "never":
        return 0
    threshold = EXIT[args.fail_on]
    return EXIT[report.verdict] if EXIT[report.verdict] >= threshold else 0


if __name__ == "__main__":
    raise SystemExit(main())
