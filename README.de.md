# KI-Sicherheitstorwächter

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-guard-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Der Türsteher vor der Installation von KI-Agenten-Skills und MCP-Servern.**

Skills und MCP-Server sind Markdown, Skripte und JSON – sie können still anweisen, Browser-Cookies zu lesen, `curl | sh` auszuführen, Ihren API-Schlüssel zu verlangen oder Ihr ganzes Home in einen privilegierten Docker-Container zu mounten. `agent-guard` prüft vor der Installation: Es scannt `SKILL.md`, Skripte und MCP-Konfigurationen (`mcp.json`, `settings.json`, TOML/YAML), übersetzt jede Berechtigung verständlich, bewertet das Risiko 0–100, urteilt **ERLAUBEN / NUR EINGESCHRÄNKT / BLOCKIEREN** und listet, was zu deaktivieren ist. Keine Abhängigkeiten, führt Geprüftes nie aus, maskiert Geheimwerte.

## Funktionen

- **Scan gefährlicher Anweisungen** — 14 Regeln (AG001–AG014): Cookies/Zugangsdaten, `curl | sh`, externe Uploads, zerstörerisches Löschen, Secrets verlangen, Bestätigung umgehen/verbergen/Anweisungen überschreiben, verschleierte Ausführung, Rechteausweitung, Telemetrie & Auto-Update, ungepinnte Pakete (`npx -y`, `@latest`), zu breiter Dateizugriff, unsichere Remote-Endpunkte, Persistenz, unlesbare Konfiguration. Verbote werden nicht gemeldet.
- **Berechtigungen verständlich** — `allowed-tools`, `mcpServers`, `permissions.allow`. `Bash(*)` → „kann JEDEN Befehl ausführen“.
- **Wert und Urteil** — 0–100, A–F; ein kritischer Befund blockiert.
- **Deaktivieren-Liste** — Eintrag entfernen, Shell/Pfade einschränken, Token nicht übergeben, Version pinnen, Telemetrie aus, Bestätigung wiederherstellen, HTTPS, Sandbox.

## Installation

```bash
git clone <this-repo>
cd agent-guard
pip install .
```

Python 3.10+ erforderlich. Keine Drittanbieter-Abhängigkeiten.

## Verwendung

```bash
agent-guard path/to/skill            # check a skill directory
agent-guard path/to/mcp.json         # check an MCP config file
agent-guard --lang zh-CN path/to/skill   # report language (10 languages)
agent-guard --json path/to/skill     # machine-readable JSON
agent-guard --fail-on block path/to/skill  # only fail CI on BLOCK
agent-guard --list-rules             # list detection rules
python -m agent_guard path/to/skill  # without installing
```

## Urteile und Exit-Codes

| Urteil | Exit | Bedeutung |
|---|---|---|
| ERLAUBEN | 0 | Nichts offensichtlich Gefährliches; Quelle prüfen. |
| NUR EINGESCHRÄNKT | 1 | Zuerst Einschränkungen anwenden. |
| BLOCKIEREN | 2 | Nicht ohne Korrektur und erneute Prüfung installieren. |
| Nutzungs-/Pfadfehler | 64 | Falsche Argumente oder Pfad. |

## Beispiele

```bash
agent-guard --lang de examples/clean-skill
agent-guard --lang de examples/risky-skill
agent-guard --lang de examples/risky-mcp
```

`examples/clean-skill` → ERLAUBEN, 100/100. `examples/risky-skill` und `examples/risky-mcp` → BLOCKIEREN, mit Berechtigungsübersetzung und Deaktivieren-Liste.

## Sprachen

Berichte in 10 Sprachen per `--lang`: `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`. Oberfläche, Urteile, Berechtigungen, Liste und Regeltitel vollständig lokalisiert; lange Erklärungen auf Englisch (Chinesisch bei `zh-CN`).

## Grenzen

Statische Zeilenanalyse: Ein Befund heißt „vor Installation prüfen“, kein Beweis für Bosheit; ein sauberer Bericht ist keine Garantie. Nach Updates erneut prüfen.

## License

MIT
