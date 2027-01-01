# Gardien de sécurité IA

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-guard-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Le gardien à la porte d'installation des skills et serveurs MCP d'agents IA.**

Skills et serveurs MCP sont du Markdown, des scripts et du JSON : ils peuvent ordonner en silence de lire les cookies, `curl | sh`, demander votre clé API ou monter tout votre domicile dans un Docker privilégié. `agent-guard` contrôle avant installation : il analyse `SKILL.md`, les scripts et les configs MCP (`mcp.json`, `settings.json`, TOML/YAML), traduit chaque autorisation en langage clair, note le risque 0–100, rend un verdict **AUTORISER / AVEC RESTRICTIONS / BLOQUER** et liste quoi désactiver. Zéro dépendance, n'exécute jamais le code analysé, masque les secrets.

## Fonctions

- **Analyse des instructions dangereuses** — 14 règles (AG001–AG014) : cookies/identifiants, `curl | sh`, envois externes, suppression destructive, demande de secrets, contournement de confirmation/dissimulation/écrasement d'instructions, exécution obfusquée, élévation de privilèges, télémétrie et mise à jour auto, paquets non épinglés (`npx -y`, `@latest`), accès fichiers trop large, points distants non sécurisés, persistance, config illisible. Les interdictions ne sont pas signalées.
- **Autorisations en langage clair** — `allowed-tools`, `mcpServers`, `permissions.allow`. `Bash(*)` → « peut exécuter N'IMPORTE quelle commande ».
- **Score et verdict** — 0–100, A–F ; un constat critique bloque.
- **À désactiver** — supprimer l'entrée, limiter shell et chemins, ne pas donner le jeton, épingler la version, couper la télémétrie, rétablir la confirmation, HTTPS, sandbox.

## Installation

```bash
git clone <this-repo>
cd agent-guard
pip install .
```

Python 3.10+ requis. Aucune dépendance tierce.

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

## Verdicts et codes de sortie

| Verdict | Sortie | Sens |
|---|---|---|
| AUTORISER | 0 | Rien de manifestement dangereux ; vérifiez la source. |
| AVEC RESTRICTIONS | 1 | Appliquez d'abord les restrictions. |
| BLOQUER | 2 | Ne pas installer sans correction et nouveau contrôle. |
| erreur d'usage/chemin | 64 | Arguments ou chemin incorrects. |

## Exemples

```bash
agent-guard --lang fr examples/clean-skill
agent-guard --lang fr examples/risky-skill
agent-guard --lang fr examples/risky-mcp
```

`examples/clean-skill` → AUTORISER, 100/100. `examples/risky-skill` et `examples/risky-mcp` → BLOQUER, avec traduction des autorisations et liste à désactiver.

## Langues

Rapports en 10 langues via `--lang` : `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`. Interface, verdicts, autorisations, liste et titres de règles entièrement localisés ; explications longues en anglais (chinois pour `zh-CN`).

## Limites

Analyse statique ligne par ligne : un constat signifie « vérifiez avant d'installer », pas une preuve de malveillance ; un rapport propre n'est pas une garantie. Recontrôlez après chaque mise à jour.

## License

MIT
