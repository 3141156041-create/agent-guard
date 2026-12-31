import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agent_guard.i18n import (  # noqa: E402
    ACTIONS, CAPABILITIES, LANGS, RULE_TITLES, action_text, capability_text,
    normalize_lang, rule_title, t,
)
from agent_guard.rules import RULES  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
README_FILES = {
    "zh-CN": "README.zh-CN.md", "en": "README.md", "ja": "README.ja.md",
    "ko": "README.ko.md", "es": "README.es.md", "fr": "README.fr.md",
    "de": "README.de.md", "pt": "README.pt.md", "ru": "README.ru.md",
    "ar": "README.ar.md",
}


class TestI18n(unittest.TestCase):
    def test_ten_languages(self):
        self.assertEqual(len(LANGS), 10)
        self.assertEqual(
            set(LANGS),
            {"zh-CN", "en", "ja", "ko", "es", "fr", "de", "pt", "ru", "ar"})

    def test_every_table_complete(self):
        for table in (ACTIONS, CAPABILITIES, RULE_TITLES):
            for key, values in table.items():
                self.assertEqual(len(values), 10, key)
                self.assertTrue(all(v.strip() for v in values), key)

    def test_every_rule_has_title_in_every_language(self):
        for rule in RULES:
            for lang in LANGS:
                self.assertTrue(rule_title(rule.id, lang).strip())

    def test_aliases(self):
        self.assertEqual(normalize_lang("zh"), "zh-CN")
        self.assertEqual(normalize_lang("zh_CN.UTF-8"), "zh-CN")
        self.assertEqual(normalize_lang("ja_JP.UTF-8"), "ja")
        self.assertEqual(normalize_lang("pt-BR"), "pt")
        self.assertEqual(normalize_lang("xx-YY"), "en")
        self.assertEqual(normalize_lang(None), "en")

    def test_localised_strings_differ(self):
        self.assertNotEqual(t("verdict_block", "zh-CN"),
                            t("verdict_block", "en"))
        self.assertIn("终端", capability_text("shell", "zh-CN"))
        self.assertIn("Bash(*)", action_text("disable_shell", "en", "Bash(*)"))

    def test_ten_readmes_exist_and_link_each_other(self):
        for lang, filename in README_FILES.items():
            path = ROOT / filename
            self.assertTrue(path.is_file(), filename)
            text = path.read_text(encoding="utf-8")
            self.assertIn("agent-guard", text)
            self.assertIn("--lang", text)
            for other in README_FILES.values():
                self.assertIn(other, text, f"{filename} should link {other}")


if __name__ == "__main__":
    unittest.main()
