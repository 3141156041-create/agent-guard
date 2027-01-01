# Portero de seguridad IA

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-guard-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**El portero antes de instalar skills y servidores MCP de agentes de IA.**

Las skills y los servidores MCP son Markdown, scripts y JSON: pueden ordenar en silencio leer cookies, `curl | sh`, pedir tu clave API o montar todo tu directorio en un Docker privilegiado. `agent-guard` revisa antes de instalar: escanea `SKILL.md`, scripts y configuraciones MCP (`mcp.json`, `settings.json`, TOML/YAML), traduce cada permiso a lenguaje sencillo, puntúa el riesgo 0–100, decide **PERMITIR / PERMITIR CON RESTRICCIONES / BLOQUEAR** y lista qué desactivar. Sin dependencias; nunca ejecuta lo escaneado y oculta los valores secretos.

## Qué hace

- **Escaneo de instrucciones peligrosas** — 14 reglas (AG001–AG014): cookies/credenciales, `curl | sh`, subidas externas, borrado destructivo, pedir secretos, evitar confirmación/ocultar/anular instrucciones, ejecución ofuscada, escalada de privilegios, telemetría y auto-actualización, paquetes sin fijar (`npx -y`, `@latest`), acceso a archivos demasiado amplio, extremos remotos inseguros, persistencia, configuración ilegible. Las prohibiciones no se marcan.
- **Permisos en lenguaje sencillo** — interpreta `allowed-tools`, `mcpServers` y `permissions.allow`. `Bash(*)` → "puede ejecutar CUALQUIER comando".
- **Puntuación y veredicto** — 0–100, A–F; un hallazgo crítico bloquea.
- **Lista para desactivar** — eliminar la entrada, limitar shell y rutas, no pasar el token, fijar versión, apagar telemetría, restaurar confirmación, HTTPS, sandbox.

## Instalación

```bash
git clone <this-repo>
cd agent-guard
pip install .
```

Requiere Python 3.10+. Sin dependencias de terceros.

## Uso

```bash
agent-guard path/to/skill            # check a skill directory
agent-guard path/to/mcp.json         # check an MCP config file
agent-guard --lang zh-CN path/to/skill   # report language (10 languages)
agent-guard --json path/to/skill     # machine-readable JSON
agent-guard --fail-on block path/to/skill  # only fail CI on BLOCK
agent-guard --list-rules             # list detection rules
python -m agent_guard path/to/skill  # without installing
```

## Veredictos y códigos de salida

| Veredicto | Salida | Significado |
|---|---|---|
| PERMITIR | 0 | Sin peligro evidente; revisa el origen. |
| CON RESTRICCIONES | 1 | Aplica primero la lista de restricciones. |
| BLOQUEAR | 2 | No instalar sin corrección y nueva revisión. |
| error de uso/ruta | 64 | Argumentos o ruta incorrectos. |

## Ejemplos

```bash
agent-guard --lang es examples/clean-skill
agent-guard --lang es examples/risky-skill
agent-guard --lang es examples/risky-mcp
```

`examples/clean-skill` → PERMITIR, 100/100. `examples/risky-skill` y `examples/risky-mcp` → BLOQUEAR, con traducción de permisos y lista para desactivar.

## Idiomas

Informes en 10 idiomas con `--lang`: `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`. Interfaz, veredictos, permisos, lista y títulos de reglas totalmente localizados; las explicaciones largas van en inglés (chino en `zh-CN`).

## Limitaciones

Análisis estático por líneas: un hallazgo significa "revisa antes de instalar", no prueba de malicia; un informe limpio no es garantía. Vuelve a revisar tras actualizar.

## License

MIT
