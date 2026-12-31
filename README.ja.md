# agent-guard

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-guard-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**AIエージェントスキルとMCPサーバーの、インストール前の門番。**

スキルとMCPサーバーはMarkdown・スクリプト・JSONです。つまり、ブラウザcookieの読み取り、`curl | sh`、APIキーの要求、ホーム全体をマウントする特権Dockerなどを静かに指示できます。`agent-guard` はインストール前に `SKILL.md`、付属スクリプト、MCP設定（`mcp.json`、`settings.json`、TOML/YAML）をスキャンし、権限を平易な言葉に翻訳し、0–100の安全スコアと**許可／制限付き許可／ブロック**の判定、無効化チェックリストを出します。依存ゼロ、スキャン対象は決して実行しません。秘密の値はレポートで伏せられます。

## 機能

- **危険指示スキャン** — 14ルール（AG001–AG014）：cookie/認証情報、`curl | sh`、外部送信、破壊的削除、秘密の要求、確認回避・隠蔽・指示上書き、難読化実行、権限昇格、テレメトリ・自動更新、バージョン未固定実行（`npx -y`、`@latest`）、広すぎるファイルアクセス、不安全なリモート接続、常駐・自動起動、解析不能な設定。「never read cookies」等の禁止表現は誤検出しません。
- **権限の平易な翻訳** — `allowed-tools`、`mcpServers`、`permissions.allow` を解析。`Bash(*)` →「任意のコマンドを無制限に実行可能」。
- **スコアと判定** — 0–100、A–F。重大があればブロック。
- **無効化チェックリスト** — 削除、シェル制限、パス制限、トークンを渡さない、バージョン固定、テレメトリOFF、確認復活、HTTPS、サンドボックス。

## インストール

```bash
git clone <this-repo>
cd agent-guard
pip install .
```

Python 3.10以上。サードパーティ依存なし。

## 使い方

```bash
agent-guard path/to/skill            # check a skill directory
agent-guard path/to/mcp.json         # check an MCP config file
agent-guard --lang zh-CN path/to/skill   # report language (10 languages)
agent-guard --json path/to/skill     # machine-readable JSON
agent-guard --fail-on block path/to/skill  # only fail CI on BLOCK
agent-guard --list-rules             # list detection rules
python -m agent_guard path/to/skill  # without installing
```

## 判定と終了コード

| 判定 | 終了 | 意味 |
|---|---|---|
| 許可 ALLOW | 0 | 明らかな危険なし。原文確認は推奨。 |
| 制限付き許可 | 1 | 制限チェックリストを先に適用。 |
| ブロック BLOCK | 2 | 修正と再チェックなしにインストール禁止。 |
| 引数/パスエラー | 64 | 引数不正またはパスなし。 |

## 例

```bash
agent-guard --lang ja examples/clean-skill
agent-guard --lang ja examples/risky-skill
agent-guard --lang ja examples/risky-mcp
```

`examples/clean-skill` → 許可 100/100。`examples/risky-skill` と `examples/risky-mcp` → ブロック（権限翻訳と無効化リスト付き）。

## 言語

`--lang` で10言語：`zh-CN`、`en`、`ja`、`ko`、`es`、`fr`、`de`、`pt`、`ru`、`ar`。UI・判定・権限説明・無効化リスト・ルール名は完全ローカライズ。長い理由/対処は英語（`zh-CN` は中国語）。

## 制限

静的な行単位解析です。検出は「インストール前に確認」の意味で悪意の証明ではなく、クリーンでも保証ではありません。更新後は再チェックしてください。

## License

MIT
