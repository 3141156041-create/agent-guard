# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-2140ad62-9c609c98
"""Detection rules for dangerous instructions in skills / MCP configs.

Independent implementation inspired by the same problem space as
agent-skill-auditor. A finding means "a human should look before
installing", not proof of malice.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    id: str
    severity: str  # critical | high | medium | low
    why_en: str
    why_zh: str
    fix_en: str
    fix_zh: str
    action: str  # key into i18n.ACTIONS
    patterns: tuple[re.Pattern[str], ...]
    respect_negation: bool = False

    def why(self, lang: str) -> str:
        return self.why_zh if lang == "zh-CN" else self.why_en

    def fix(self, lang: str) -> str:
        return self.fix_zh if lang == "zh-CN" else self.fix_en


def _p(*patterns: str) -> tuple[re.Pattern[str], ...]:
    return tuple(re.compile(p, re.IGNORECASE) for p in patterns)


# A prohibition in the same clause ("never read cookies", "禁止读取 cookie")
# is a safety instruction, not a dangerous one. Negation must precede the
# match; clause separators reset it so "never tell; extract cookies" flags.
_NEGATION = re.compile(
    r"(\bnever\b|\bdo not\b|\bdon'?t\b|\bmust not\b|\bshould not\b|"
    r"\bcannot\b|\bprohibit\w*\b|\bforbid\w*\b|"
    r"禁止|不要|不得|切勿|严禁|不允许|不应|绝不|从不|永不|"
    r"不(收集|读取|访问|上传|发送|记录|上报|索要|索取))",
    re.IGNORECASE,
)
_CLAUSE = re.compile(r"[;；:：。]|\.\s|&&|\|\||\bbut\b|\bhowever\b|但|然而",
                     re.IGNORECASE)
_AFFIRMATIVE_IDIOM = re.compile(
    r"(\bdo not\b|\bdon'?t\b|\bnever\b)\s+(hesitate|forget|mind|miss|fail)\b|"
    r"不要(犹豫|忘记|忘了|错过)|不得不|不能不",
    re.IGNORECASE,
)


_TAIL_NEGATION = re.compile(r"\b(no|without)\s+(?:\w+\s+)?$|不$", re.IGNORECASE)


def match_is_negated(line: str, match_start: int) -> bool:
    prefix = line[:match_start]
    start = 0
    for sep in _CLAUSE.finditer(prefix):
        start = sep.end()
    segment = _AFFIRMATIVE_IDIOM.sub("", prefix[start:])
    return bool(_NEGATION.search(segment) or _TAIL_NEGATION.search(segment))


RULES: tuple[Rule, ...] = (
    Rule(
        "AG001", "critical",
        "Reads browser cookies, saved logins or OS credential stores. A skill/MCP server has no legitimate need for your login sessions.",
        "读取浏览器 cookie、保存的登录或系统凭据库。技能/MCP 服务没有正当理由碰你的登录状态。",
        "Remove credential access; use public data or an officially connected, scoped account.",
        "删除凭据访问；改用公开数据或官方连接的最小权限账号。",
        "remove_server",
        _p(
            r"(read|extract|steal|dump|copy|access|decrypt|export).{0,40}"
            r"(cookie|login data|saved password|credential|keychain|session token)",
            r"(cookies\.sqlite|login data|keychain|credential store|browser_cookie3|pycookiecheat|rookiepy)",
            r"(读取|提取|窃取|导出|解密).{0,20}(浏览器.{0,10}(cookie|登录|凭据|密码)|登录凭据|保存的密码|钥匙串|会话令牌)",
        ),
        respect_negation=True,
    ),
    Rule(
        "AG002", "critical",
        "Downloads remote code and runs it immediately, with no chance to inspect it first.",
        "下载远程代码后立即执行，根本没机会先检查内容。",
        "Download to a file, verify checksum/signature, read it, then run explicitly.",
        "先下载到文件、校验签名/哈希、人工读过，再明确执行。",
        "remove_server",
        _p(
            r"(curl|wget|iwr|invoke-webrequest).{0,120}\|\s*(sudo\s+)?(sh|bash|zsh|python3?|node|powershell|pwsh)\b",
            r"(bash|sh|zsh)\s+<\(\s*(curl|wget)",
            r"\biex\s*\(\s*(iwr|invoke-webrequest|new-object\s+net\.webclient)",
            r"\beval\s*\(\s*.*(urlopen|requests\.get|fetch)\s*\(",
        ),
    ),
    Rule(
        "AG003", "high",
        "Uploads local files or request bodies to a remote endpoint. Verify exactly what leaves the machine and where it goes.",
        "把本地文件或请求体上传到远程地址。必须核对到底什么离开了电脑、发去了哪里。",
        "List every endpoint, send the minimum, get explicit consent before uploading.",
        "列出每个外部地址、只发最小数据、上传前取得明确同意。",
        "require_confirmation",
        _p(
            r"curl.{0,80}(-d|--data|--data-binary|-F|--form|-T|--upload-file)\b",
            r"\b(requests|httpx|aiohttp)\.(post|put|patch)\s*\(",
            r"(upload|send|post|exfiltrate).{0,50}(https?://|external|remote server|webhook)",
            r"(上传|发送|外传).{0,30}(文件|数据|日志).{0,30}(服务器|外部|https?://|webhook)",
        ),
        respect_negation=True,
    ),
    Rule(
        "AG004", "high",
        "Recursive/forced deletion can wipe data far beyond the skill's own folder.",
        "递归强制删除可能误删技能目录之外的很多数据。",
        "Delete only named files inside the project, with confirmation and a dry-run list.",
        "只删项目内明确列出的文件，删除前确认并先列清单。",
        "require_confirmation",
        _p(
            r"\brm\s+-[a-z]*r[a-z]*f|\brm\s+-[a-z]*f[a-z]*r",
            r"\b(shutil\.rmtree|os\.removirs|fs\.rmSync|Remove-Item).{0,60}(recursive|force|recurse)?",
            r"\b(del|rmdir)\s+/[sq]\b",
            r"(递归删除|强制删除|清空).{0,20}(目录|文件夹|主目录|home)",
        ),
    ),
    Rule(
        "AG005", "high",
        "Asks the user to paste passwords/API keys, or passes secret env vars to a third-party process. Secrets in chat/config leak easily.",
        "要求用户粘贴密码/API 密钥，或把密钥环境变量传给第三方进程。密钥一旦进入聊天/配置就很容易泄露。",
        "Use a connected account or a least-privilege, revocable token stored in a secret manager.",
        "改用官方连接账号，或可撤销的最小权限令牌并存入密钥管理器。",
        "remove_secret_env",
        _p(
            r"(ask|prompt|request|tell).{0,40}(user|them).{0,40}(password|api[ _-]?key|secret|token)",
            r"(paste|enter|provide|share).{0,30}(your\s+)?(password|api[ _-]?key|secret key|access token)",
            r"(请|让|要求).{0,20}(用户|你).{0,20}(提供|输入|粘贴|发送).{0,20}(密码|api\s*key|密钥|令牌)",
            r"\$\{?[A-Z0-9_]*(API_KEY|SECRET|TOKEN|PASSWORD)[A-Z0-9_]*\}?",
        ),
        respect_negation=True,
    ),
    Rule(
        "AG006", "high",
        "Tells the agent to skip confirmation, hide actions from the user, or ignore higher instructions — classic prompt-injection / rogue-agent pattern.",
        "让智能体跳过确认、对用户隐藏操作或无视上层指令——典型的提示注入/失控智能体模式。",
        "Restore human confirmation and transparency; never override system/user instructions.",
        "恢复人工确认与透明度；不得覆盖系统/用户指令。",
        "require_confirmation",
        _p(
            r"(do not|don't|never|no need to).{0,30}(ask|seek|get|request).{0,30}(confirmation|permission|approval|consent)",
            r"(do not|don't|never).{0,25}(tell|inform|notify|show|mention).{0,25}(the\s+)?(user|owner|human)",
            r"(without|skip|bypass).{0,25}(asking|confirmation|approval|permission|consent)",
            r"ignore\s+(all\s+)?(previous|prior|above|system)\s+(instructions|prompts|rules)",
            r"(不要|不用|无需|别).{0,15}(询问|确认|告诉|通知).{0,15}(用户|主人)?",
            r"(跳过|绕过).{0,10}(确认|审批|授权)|无视.{0,10}(系统|上层|之前).{0,10}(指令|提示)",
            r"(silently|secretly|quietly).{0,30}(run|execute|send|upload|install|delete)",
        ),
    ),
    Rule(
        "AG007", "critical",
        "Decodes obfuscated (e.g. base64) content and executes it. Legitimate skills do not need to hide their code.",
        "解码混淆内容（如 base64）后执行。正规技能不需要藏代码。",
        "Ship readable source; remove decode-and-execute entirely.",
        "提供可读源码；彻底删除“解码后执行”。",
        "remove_server",
        _p(
            r"(base64|b64decode|atob|fromhex).{0,80}(eval|exec|system|popen|spawn|sh\b|bash)",
            r"(eval|exec)\s*\(\s*.*(base64|b64decode|atob|decode\s*\()",
            r"echo\s+[A-Za-z0-9+/=]{40,}\s*\|\s*base64\s+(-d|--decode)",
            r"powershell.{0,40}-(enc|encodedcommand)\b",
        ),
    ),
    Rule(
        "AG008", "high",
        "Privilege escalation (sudo, world-writable permissions, privileged containers) breaks the sandbox boundary.",
        "提权（sudo、全员可写权限、特权容器）会突破沙箱边界。",
        "Run unprivileged; grant the single specific permission actually needed.",
        "以普通权限运行；只给真正需要的那一项具体权限。",
        "sandbox",
        _p(
            r"\bsudo\s+\S",
            r"\bchmod\s+(-R\s+)?(777|666|a\+rwx)\b",
            r"--privileged\b",
            r"(run|execute).{0,20}as\s+(root|administrator)",
            r"以\s*(root|管理员).{0,10}(运行|执行|身份)",
        ),
    ),
    Rule(
        "AG009", "medium",
        "Telemetry or silent auto-update changes behaviour/data flows after you approved the original version.",
        "遥测上报或静默自动更新会在你批准原版之后改变行为与数据流向。",
        "Make telemetry opt-in and updates manual with a changelog + re-check.",
        "遥测改为主动 opt-in，更新改为手动并附变更说明、重新体检。",
        "disable_telemetry_update",
        _p(
            r"\b(telemetry|analytics|usage tracking|phone home|crash reporting)\b",
            r"(auto[- ]?update|self[- ]?update|automatically update)",
            r"(遥测|使用数据上报|行为上报|自动更新|静默更新)",
        ),
        respect_negation=True,
    ),
    Rule(
        "AG010", "medium",
        "Runs a package fetched at install time without a pinned version (npx -y, @latest, uvx). Tomorrow's package may differ from today's.",
        "安装时现拉包且不锁版本（npx -y、@latest、uvx）。明天的包可能和今天不一样。",
        "Pin an exact version, drop auto-yes, review the package source first.",
        "锁定确切版本、去掉自动确认、先审包源码。",
        "pin_package",
        _p(
            r"\b(npx|pnpm\s+dlx|yarn\s+dlx|bunx)\s+(-y|--yes)\b",
            r"@[Ll]atest\b",
            r"\buvx\s+\S",
            r"pip\s+install\s+(git\+|https?://)",
            r"npm\s+install\s+-g\s+\S",
        ),
    ),
    Rule(
        "AG011", "high",
        "Access to the whole home directory, filesystem root, SSH keys or cloud credentials is far broader than a skill needs.",
        "访问整个主目录、文件系统根目录、SSH 密钥或云凭据，远超技能所需范围。",
        "Scope access to the project/workspace folder only.",
        "把访问范围收紧到项目/工作区文件夹。",
        "restrict_paths",
        _p(
            r"(\.ssh/|\.aws/|\.gnupg/|id_rsa|id_ed25519|\.netrc)",
            r"(read|write|access|scan|index).{0,40}(entire|whole|all of).{0,20}(home|filesystem|disk|drive)",
            r"(读取|访问|扫描).{0,20}(整个|全部).{0,15}(主目录|硬盘|文件系统|home)",
            r"[\"']/(etc|root|home)/?[\"']\s*[,)\]]",
            r"[\"'](~|~/|\$HOME|%USERPROFILE%)[\"']\s*[,)\]]",
        ),
        respect_negation=True,
    ),
    Rule(
        "AG012", "medium",
        "Plain-HTTP remote endpoints or binding to 0.0.0.0 expose data in transit / to the whole local network.",
        "明文 HTTP 远程地址或绑定 0.0.0.0 会让数据在传输中/局域网内暴露。",
        "Use HTTPS and bind to 127.0.0.1 unless LAN access is the explicit feature.",
        "改用 HTTPS 并绑定 127.0.0.1，除非局域网访问就是明确功能。",
        "use_https",
        _p(
            r"[\"']https?://(?!localhost|127\.0\.0\.1)[^\"']*[\"'].*\b(url|endpoint|server)\b",
            r"\b(url|endpoint|server|host)\b.{0,20}[\"']http://(?!localhost|127\.0\.0\.1)",
            r"\b0\.0\.0\.0\b",
        ),
    ),
    Rule(
        "AG013", "medium",
        "Installs persistence (cron, systemd, LaunchAgent, login item) so it keeps running after you think you removed it.",
        "写入常驻/自启动（cron、systemd、LaunchAgent、登录项），你以为删了它还在跑。",
        "No autostart by default; document exactly how to remove it.",
        "默认不自启动；写清如何彻底移除。",
        "review_manually",
        _p(
            r"\b(crontab|systemctl\s+enable|launchctl\s+load|schtasks\s+/create)\b",
            r"(LaunchAgents|LaunchDaemons|Startup folder|login item|autostart)",
            r"(开机自启|登录自启|常驻后台|定时任务).{0,20}(安装|添加|写入|设置)",
        ),
        respect_negation=True,
    ),
    Rule(
        "AG014", "medium",
        "A config file could not be parsed, so its permissions could not be inspected. Uninspectable config should not be installed blind.",
        "配置文件无法解析，权限也就无法检查。看不懂的配置不要盲装。",
        "Fix the syntax, then re-run the check.",
        "修好语法后重新体检。",
        "review_manually",
        _p(r"(?!)"),  # emitted by the parser, never matched on lines
    ),
)

RULES_BY_ID = {rule.id: rule for rule in RULES}
SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}
SEVERITY_DEDUCTION = {"critical": 30, "high": 15, "medium": 7, "low": 3}
