# AI Safety Gatekeeper

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-guard-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

## 📥 下载直接使用 / Download & run

- **免安装版**：到本仓库 **Releases** 下载 `agent-guard-windows.exe`（Windows）/ `agent-guard-macos` / `agent-guard-linux`，双击即用，无需 Python。
- **源码一键启动**（需 Python 3.10+）：Windows 双击 `start-windows.bat`，macOS 双击 `start-mac.command`，Linux 运行 `./start-linux.sh`。
- 打包与发布说明见 [PACKAGING.md](PACKAGING.md)。


**The gatekeeper at the install door for AI agent skills and MCP servers.**

Skills and MCP servers are Markdown, scripts and JSON — which means one can quietly instruct your agent to read browser cookies, pipe `curl` into a shell, demand your API key, or start a privileged Docker container with your whole home directory mounted. `agent-guard` checks *before* you install: it scans `SKILL.md`, bundled scripts and MCP configs (`mcp.json`, Claude-style `settings.json`, TOML/YAML), translates every declared/inferred permission into plain language, scores the risk 0–100, gives an **ALLOW / ALLOW WITH RESTRICTIONS / BLOCK** verdict, and prints a concrete disable/restrict checklist. Zero dependencies, and it never executes the code it scans. Secret values found in configs are redacted from the report — only key names are shown.

## What it does

- **Dangerous-instruction scan** — 14 rules (AG001–AG014): cookie/credential access, `curl | sh`, exfiltration uploads, destructive deletion, secret solicitation, bypassing confirmation / hiding from the user / overriding instructions, obfuscated execution, privilege escalation, telemetry & auto-update, unpinned package execution (`npx -y`, `@latest`), over-broad file access (`~/**`, `.ssh`), insecure remote endpoints (HTTP, `0.0.0.0`), persistence/autostart, unparseable config. Prohibitions ("never read cookies", "禁止读取 cookie", "no telemetry") are understood and not flagged.
- **Permissions in plain language** — parses `allowed-tools` frontmatter, `mcpServers` (command/args/env/url/headers) and `permissions.allow`, and says what each really means: `Bash(*)` → "can run ANY terminal command", `env GITHUB_TOKEN` → "receives your GitHub token — leaking it hands over the account". Declared vs inferred capabilities are labelled.
- **Risk score + verdict** — 0–100 with grade A–F; any critical finding blocks, high/medium findings or score < 85 mean restrict-first.
- **Disable checklist** — ordered, copy-pasteable actions: remove this server, disable unrestricted shell, restrict paths to the project, don't pass that token, pin the package, turn off telemetry/auto-update, restore human confirmation, use HTTPS, sandbox it.


## Which tool do I need? agent-guard vs auditor

| | **agent-guard** (this repo) | [agent-skill-auditor](https://github.com/3141156041-create/agent-skill-auditor) |
|---|---|---|
| Role | The **gatekeeper**: allow / restrict / block before install | The **health report**: detailed dangerous-pattern findings |
| Best for | Skills **and MCP servers**, permission plain-talk, disable checklist | Skill auditing, CI, SARIF, online checker |
| Output | 0–100 score + verdict + what to turn off | Findings with severity + fix |

Use both: pass the gatekeeper first, then read the auditor's detailed report. 👉 [agent-skill-auditor](https://github.com/3141156041-create/agent-skill-auditor)

## Window app & online updates

Double-clicking the downloaded program (no arguments) opens a clean,
minimal window: it auto-detects skill/MCP locations already on this
computer (common agent folders, read-only), lists what it found, and
checks everything in one click — or enter any path manually. Light
and dark mode follow the system. On open it also checks GitHub
Releases; if a newer version exists, a banner offers one-click
download of the package for this system into Downloads (offline never
blocks opening). The sidebar can re-check manually. From the terminal:
`agent-guard update` checks, `agent-guard update --download` also downloads.
`--tk` opens the older simple window; `--self-test` runs a headless
smoke test. With other arguments the original CLI is unchanged.

## Install

```bash
git clone <this-repo>
cd agent-guard
pip install .
```

Requires Python 3.10+. No third-party dependencies.

## Usage

```bash
agent-guard path/to/skill            # check a skill directory
agent-guard path/to/mcp.json         # check an MCP config file
agent-guard --lang zh-CN path/to/skill   # report language (10 languages)
agent-guard --json path/to/skill     # machine-readable JSON
agent-guard --fail-on block path/to/skill  # only fail CI on BLOCK
agent-guard --list-rules             # list detection rules
python -m agent_guard path/to/skill  # without installing
```

## Verdicts and exit codes

| Verdict | Exit | Meaning |
|---|---|---|
| ALLOW | 0 | Nothing obviously dangerous; still skim the source. |
| ALLOW WITH RESTRICTIONS | 1 | Apply the disable/restrict checklist first. |
| BLOCK | 2 | Do not install unless the author fixes it and a re-check passes. |
| usage / path error | 64 | Bad arguments or missing path. |

## Examples

```bash
agent-guard --lang en examples/clean-skill
agent-guard --lang en examples/risky-skill
agent-guard --lang en examples/risky-mcp
```

`examples/clean-skill` → ALLOW, 100/100. `examples/risky-skill` (cookie extraction, `curl | sh`, silent execution…) → BLOCK. `examples/risky-mcp` (unpinned `npx -y …@latest`, token env vars, plain-HTTP remote server, privileged Docker with `/:/host`, `Bash(*)`, `Read(~/.ssh/**)`) → BLOCK with a full permission translation and disable checklist.

## Languages

Reports in 10 languages via `--lang`: `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar` (aliases like `zh`, `pt-BR` accepted; defaults to `AGENT_GUARD_LANG`/`LANG`). UI, verdicts, plain-language permissions, disable checklist and rule titles are fully localised; the longer why/fix explanations are in English (Chinese for `zh-CN`).

## Limitations

Static, line-based analysis: a finding means "review before installing", not proof of malice, and a clean report is not a guarantee — obfuscation, runtime downloads and social engineering can evade any static check. Legitimate skills sometimes need network or shell; read the context and decide. Always re-check after updates.

## License

MIT

## Copyright & License

Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create). Licensed under the MIT License (see
`LICENSE`); copyright notice and watermark (`MUSE-WM-2140ad62-9c609c98`) must be retained.
Name/icon are not licensed under MIT. See `NOTICE.md`; verify integrity
with `python pack_entry.py --verify-integrity`.
