# agent-guard

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-guard-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**AI 에이전트 스킬과 MCP 서버의 설치 전 문지기.**

스킬과 MCP 서버는 Markdown·스크립트·JSON이라 브라우저 쿠키 읽기, `curl | sh`, API 키 요구, 홈 전체를 마운트하는 특권 Docker를 몰래 지시할 수 있습니다. `agent-guard`는 설치 전에 `SKILL.md`, 번들 스크립트, MCP 설정(`mcp.json`, `settings.json`, TOML/YAML)을 검사하고 권한을 쉬운 말로 번역하며 0–100 안전 점수와 **허용/제한 후 허용/차단** 판정, 비활성화 체크리스트를 제공합니다. 의존성 없음, 검사 대상을 실행하지 않으며 비밀 값은 가려집니다.

## 기능

- **위험 지시 검사** — 14개 규칙(AG001–AG014): 쿠키/자격 증명, `curl | sh`, 외부 업로드, 파괴적 삭제, 비밀 요구, 확인 우회/숨김/지시 덮어쓰기, 난독화 실행, 권한 상승, 텔레메트리·자동 업데이트, 버전 미고정 실행(`npx -y`, `@latest`), 과도한 파일 접근, 안전하지 않은 원격 연결, 상주/자동 시작, 해석 불가 설정. 금지 표현은 오탐하지 않습니다.
- **권한 쉬운 번역** — `allowed-tools`, `mcpServers`, `permissions.allow` 해석. `Bash(*)` → "제한 없이 모든 명령 실행 가능".
- **점수와 판정** — 0–100, A–F. 심각 항목이 있으면 차단.
- **비활성화 체크리스트** — 삭제, 셸 제한, 경로 제한, 토큰 전달 금지, 버전 고정, 텔레메트리 끄기, 확인 복원, HTTPS, 샌드박스.

## 설치

```bash
git clone <this-repo>
cd agent-guard
pip install .
```

Python 3.10+ 필요. 타사 의존성 없음.

## 사용법

```bash
agent-guard path/to/skill            # check a skill directory
agent-guard path/to/mcp.json         # check an MCP config file
agent-guard --lang zh-CN path/to/skill   # report language (10 languages)
agent-guard --json path/to/skill     # machine-readable JSON
agent-guard --fail-on block path/to/skill  # only fail CI on BLOCK
agent-guard --list-rules             # list detection rules
python -m agent_guard path/to/skill  # without installing
```

## 판정과 종료 코드

| 판정 | 종료 | 의미 |
|---|---|---|
| 허용 ALLOW | 0 | 명백한 위험 없음. 원본 확인 권장. |
| 제한 후 허용 | 1 | 제한 체크리스트를 먼저 적용. |
| 차단 BLOCK | 2 | 수정·재검사 없이 설치 금지. |
| 인자/경로 오류 | 64 | 잘못된 인자 또는 경로 없음. |

## 예시

```bash
agent-guard --lang ko examples/clean-skill
agent-guard --lang ko examples/risky-skill
agent-guard --lang ko examples/risky-mcp
```

`examples/clean-skill` → 허용 100/100. `examples/risky-skill`, `examples/risky-mcp` → 차단(권한 번역·비활성화 목록 포함).

## 언어

`--lang`으로 10개 언어: `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`. UI·판정·권한 설명·비활성화 목록·규칙 이름 완전 현지화. 긴 이유/조치는 영어(`zh-CN`은 중국어).

## 한계

정적 줄 단위 분석입니다. 탐지는 "설치 전 확인"이지 악의의 증거가 아니며, 깨끗해도 보장은 아닙니다. 업데이트 후 재검사하세요.

## License

MIT
