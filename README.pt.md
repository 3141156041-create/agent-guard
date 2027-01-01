# Porteiro de segurança IA

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-guard-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**O porteiro antes de instalar skills e servidores MCP de agentes de IA.**

Skills e servidores MCP são Markdown, scripts e JSON: podem mandar em silêncio ler cookies, `curl | sh`, pedir sua chave de API ou montar toda a sua home num Docker privilegiado. O `agent-guard` verifica antes de instalar: examina `SKILL.md`, scripts e configs MCP (`mcp.json`, `settings.json`, TOML/YAML), traduz cada permissão em linguagem simples, pontua o risco 0–100, decide **PERMITIR / COM RESTRIÇÕES / BLOQUEAR** e lista o que desativar. Sem dependências, nunca executa o examinado e mascara valores secretos.

## Funções

- **Varredura de instruções perigosas** — 14 regras (AG001–AG014): cookies/credenciais, `curl | sh`, envios externos, exclusão destrutiva, pedir segredos, ignorar confirmação/esconder/anular instruções, execução ofuscada, escalação de privilégios, telemetria e atualização automática, pacotes sem versão fixa (`npx -y`, `@latest`), acesso a arquivos amplo demais, endpoints remotos inseguros, persistência, config ilegível. Proibições não são sinalizadas.
- **Permissões em linguagem simples** — `allowed-tools`, `mcpServers`, `permissions.allow`. `Bash(*)` → "pode executar QUALQUER comando".
- **Pontuação e veredito** — 0–100, A–F; achado crítico bloqueia.
- **Desativar/restringir** — remover a entrada, limitar shell e caminhos, não passar o token, fixar a versão, desligar telemetria, restaurar confirmação, HTTPS, sandbox.

## Instalação

```bash
git clone <this-repo>
cd agent-guard
pip install .
```

Requer Python 3.10+. Sem dependências de terceiros.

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

## Vereditos e códigos de saída

| Veredito | Saída | Significado |
|---|---|---|
| PERMITIR | 0 | Nada evidentemente perigoso; verifique a fonte. |
| COM RESTRIÇÕES | 1 | Aplique primeiro as restrições. |
| BLOQUEAR | 2 | Não instalar sem correção e nova verificação. |
| erro de uso/caminho | 64 | Argumentos ou caminho incorretos. |

## Exemplos

```bash
agent-guard --lang pt examples/clean-skill
agent-guard --lang pt examples/risky-skill
agent-guard --lang pt examples/risky-mcp
```

`examples/clean-skill` → PERMITIR, 100/100. `examples/risky-skill` e `examples/risky-mcp` → BLOQUEAR, com tradução de permissões e lista para desativar.

## Idiomas

Relatórios em 10 idiomas com `--lang`: `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`. Interface, vereditos, permissões, lista e títulos de regras totalmente localizados; explicações longas em inglês (chinês em `zh-CN`).

## Limitações

Análise estática por linhas: um achado significa "revise antes de instalar", não prova de malícia; relatório limpo não é garantia. Reverifique após atualizar.

## License

MIT
