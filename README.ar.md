# حارس أمان الذكاء الاصطناعي

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-guard-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**الحارس عند باب تثبيت مهارات وخادمات MCP لوكلاء الذكاء الاصطناعي.**

المهارات وخادمات MCP هي Markdown ونصوص وJSON: يمكنها أن تأمر بصمت بقراءة ملفات تعريف الارتباط، أو `curl | sh`، أو طلب مفتاح API، أو تركيب مجلدك الرئيسي كله في Docker ذي امتيازات. يفحص `agent-guard` قبل التثبيت: يمسح `SKILL.md` والنصوص وإعدادات MCP (`mcp.json` و`settings.json` وTOML/YAML)، ويترجم كل إذن بلغة بسيطة، ويقيّم الخطر 0–100، ويصدر حكم **سماح / سماح مع قيود / حظر**، ويسرد ما يجب تعطيله. بلا تبعيات، ولا ينفّذ ما يفحصه أبدًا، ويخفي قيم الأسرار.

## الوظائف

- **مسح التعليمات الخطرة** — 14 قاعدة (AG001–AG014): ملفات تعريف الارتباط/بيانات الاعتماد، `curl | sh`، الرفع إلى الخارج، الحذف المدمّر، طلب الأسرار، تجاوز التأكيد/الإخفاء/تجاوز التعليمات، التنفيذ المُعمّى، تصعيد الامتيازات، القياس عن بُعد والتحديث التلقائي، حزم غير مثبّتة الإصدار (`npx -y` و`@latest`)، وصول واسع جدًا للملفات، نقاط بعيدة غير آمنة، الاستمرارية، إعدادات غير قابلة للتحليل. عبارات الحظر لا تُعلَّم.
- **الأذونات بلغة بسيطة** — `allowed-tools` و`mcpServers` و`permissions.allow`. `Bash(*)` ← «يمكنه تشغيل أي أمر».
- **الدرجة والحكم** — 0–100، A–F؛ أي نتيجة حرجة تحظر.
- **قائمة التعطيل** — حذف الإدخال، تقييد الصدفة والمسارات، عدم تمرير الرمز، تثبيت الإصدار، إيقاف القياس عن بُعد، إعادة التأكيد، HTTPS، صندوق الرمل.

## التثبيت

```bash
git clone <this-repo>
cd agent-guard
pip install .
```

يتطلب Python 3.10+. بلا تبعيات خارجية.

## الاستخدام

```bash
agent-guard path/to/skill            # check a skill directory
agent-guard path/to/mcp.json         # check an MCP config file
agent-guard --lang zh-CN path/to/skill   # report language (10 languages)
agent-guard --json path/to/skill     # machine-readable JSON
agent-guard --fail-on block path/to/skill  # only fail CI on BLOCK
agent-guard --list-rules             # list detection rules
python -m agent_guard path/to/skill  # without installing
```

## الأحكام ورموز الخروج

| الحكم | الخروج | المعنى |
|---|---|---|
| سماح | 0 | لا خطر واضح؛ تحقق من المصدر. |
| سماح مع قيود | 1 | طبّق القيود أولًا. |
| حظر | 2 | لا تثبّت دون إصلاح وإعادة فحص. |
| خطأ استخدام/مسار | 64 | وسائط أو مسار غير صحيح. |

## أمثلة

```bash
agent-guard --lang ar examples/clean-skill
agent-guard --lang ar examples/risky-skill
agent-guard --lang ar examples/risky-mcp
```

`examples/clean-skill` ← سماح، 100/100. `examples/risky-skill` و`examples/risky-mcp` ← حظر، مع ترجمة الأذونات وقائمة التعطيل.

## اللغات

تقارير بـ10 لغات عبر `--lang`: `zh-CN` و`en` و`ja` و`ko` و`es` و`fr` و`de` و`pt` و`ru` و`ar`. الواجهة والأحكام والأذونات والقائمة وعناوين القواعد مترجمة بالكامل؛ الشروح الطويلة بالإنجليزية (الصينية لـ`zh-CN`).

## القيود

تحليل ثابت سطرًا بسطر: النتيجة تعني «راجع قبل التثبيت» لا إثبات سوء نية؛ والتقرير النظيف ليس ضمانًا. أعد الفحص بعد كل تحديث.

## License

MIT
