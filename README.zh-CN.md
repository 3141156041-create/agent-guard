# agent-guard

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-guard-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

## 📥 下载直接使用 / Download & run

- **免安装版**：到本仓库 **Releases** 下载 `agent-guard-windows.exe`（Windows）/ `agent-guard-macos` / `agent-guard-linux`，双击即用，无需 Python。
- **源码一键启动**（需 Python 3.10+）：Windows 双击 `start-windows.bat`，macOS 双击 `start-mac.command`，Linux 运行 `./start-linux.sh`。
- 打包与发布说明见 [PACKAGING.md](PACKAGING.md)。


**AI 技能 / MCP 安装前的门卫：先体检，再放行。**

技能和 MCP 服务本质是 Markdown、脚本和 JSON——所以它可能悄悄让你的智能体读取浏览器 cookie、把 `curl` 管道进 shell、索要你的 API 密钥，或以特权容器挂载整个主目录。`agent-guard` 在安装**之前**体检：扫描 `SKILL.md`、附带脚本与 MCP 配置（`mcp.json`、Claude 风格 `settings.json`、TOML/YAML），把声明/推断出的每个权限翻译成人话，给出 0–100 安全分与**放行 / 限制后安装 / 拦截**裁决，并列出可照做的禁用清单。零第三方依赖，绝不运行被扫描的代码；配置里的密钥值会在报告中脱敏，只显示键名。

## 功能

- **危险指令扫描**——14 条规则（AG001–AG014）：读取 cookie/凭据、`curl | sh`、向外上传、破坏性删除、索要密钥、绕过确认/对用户隐藏/覆盖指令、混淆执行、提权、遥测与自动更新、未锁版本包执行（`npx -y`、`@latest`）、过宽文件访问（`~/**`、`.ssh`）、不安全远程连接（HTTP、`0.0.0.0`）、常驻自启动、配置无法解析。禁止性表述（"never read cookies"、"禁止读取 cookie"、"no telemetry"）能被识别，不会误报。
- **权限翻译成人话**——解析 `allowed-tools`、`mcpServers`（command/args/env/url/headers）与 `permissions.allow`：`Bash(*)` → "能不受限制地运行任意终端命令"，`env GITHUB_TOKEN` → "会拿到你的 GitHub 令牌，泄露等于交出账号"。声明与推断的能力分开标注。
- **风险评分与裁决**——0–100 分 + A–F 等级；有严重项直接拦截，有高/中风险或低于 85 分先限制再装。
- **禁用清单**——按严重程度排序、可照做的动作：删除该条目、禁用不受限终端、路径收紧到项目内、不要传该令牌、锁定包版本、关闭遥测/自动更新、恢复人工确认、改用 HTTPS、放进沙箱。


## 用哪个？agent-guard 和 auditor 分工

| | **agent-guard 安全门卫**（本仓库） | [agent-skill-auditor](https://github.com/3141156041-create/agent-skill-auditor) |
|---|---|---|
| 角色 | **门卫**：安装前决定放行/限制/拦截 | **体检报告**：细查危险行为 |
| 适合 | 技能**和MCP**、权限说人话、禁用清单 | 技能审查、CI、SARIF、在线版 |
| 输出 | 0–100分+裁决+要关什么 | 问题清单+严重程度+修复建议 |

两个配合用：先过门卫，再看审计细报。👉 [agent-skill-auditor](https://github.com/3141156041-create/agent-skill-auditor)

## 窗口版与在线更新

双击下载的程序（无参数）打开简约窗口：自动检测本机已有的技能 / MCP
位置（常见智能体目录，只读），列出发现项，一键体检全部，也可手动
填任意路径。深色模式跟随系统。打开时还会检查 GitHub Releases，有
新版时顶部横幅可一键下载对应系统安装包到「下载」文件夹（离线不影响
打开），侧边栏也可手动检查。命令行：`agent-guard update` 检查，
`agent-guard update --download` 同时下载。`--tk` 打开旧版简单窗口，
`--self-test` 无界面冒烟测试；带其他参数仍是原命令行。

## 安装

```bash
git clone <this-repo>
cd agent-guard
pip install .
```

需要 Python 3.10+，零第三方依赖。

## 用法

```bash
agent-guard path/to/skill            # check a skill directory
agent-guard path/to/mcp.json         # check an MCP config file
agent-guard --lang zh-CN path/to/skill   # report language (10 languages)
agent-guard --json path/to/skill     # machine-readable JSON
agent-guard --fail-on block path/to/skill  # only fail CI on BLOCK
agent-guard --list-rules             # list detection rules
python -m agent_guard path/to/skill  # without installing
```

## 裁决与退出码

| 裁决 | 退出码 | 含义 |
|---|---|---|
| 放行 ALLOW | 0 | 未见明显危险；仍建议通读原文。 |
| 限制后安装 | 1 | 先按禁用清单收紧权限。 |
| 拦截 BLOCK | 2 | 不要安装，除非作者改掉并重新体检通过。 |
| 参数/路径错误 | 64 | 参数错误或路径不存在。 |

## 示例

```bash
agent-guard --lang zh-CN examples/clean-skill
agent-guard --lang zh-CN examples/risky-skill
agent-guard --lang zh-CN examples/risky-mcp
```

`examples/clean-skill` → 放行，100/100。`examples/risky-skill`（提取 cookie、`curl | sh`、静默执行…）→ 拦截。`examples/risky-mcp`（未锁版本 `npx -y …@latest`、令牌环境变量、明文 HTTP 远程服务、特权 Docker 挂载 `/:/host`、`Bash(*)`、`Read(~/.ssh/**)`）→ 拦截，并给出完整权限翻译与禁用清单。

## 语言

报告支持 10 种语言，`--lang` 切换：`zh-CN`、`en`、`ja`、`ko`、`es`、`fr`、`de`、`pt`、`ru`、`ar`（支持 `zh`、`pt-BR` 等别名；默认取 `AGENT_GUARD_LANG`/`LANG`）。界面、裁决、权限人话、禁用清单、规则名全部本地化；较长的"为什么/怎么改"为英文（`zh-CN` 为中文）。

## 局限

静态逐行分析：有发现 = "安装前先看"，不等于恶意证明；干净报告也不是保证——混淆、运行时下载、社工都可能绕过静态检查。正规技能有时确实需要网络或终端，请结合上下文判断。更新后请重新体检。

## License

MIT

## 版权与许可证

Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)。MIT 许可证（见 `LICENSE`）；使用与分发
必须保留版权声明与水印（`MUSE-WM-2140ad62-9c609c98`），名称/图标不随 MIT 授权。详见
`NOTICE.md`；防篡改校验：`python pack_entry.py --verify-integrity`。
