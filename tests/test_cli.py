import io
import json
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agent_guard.cli import main  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class TestCli(unittest.TestCase):
    def test_clean_exit_0(self):
        code, out, _ = run(["--lang", "en",
                            str(ROOT / "examples" / "clean-skill")])
        self.assertEqual(code, 0)
        self.assertIn("ALLOW", out)

    def test_risky_exit_2(self):
        code, out, _ = run(["--lang", "zh-CN",
                            str(ROOT / "examples" / "risky-skill")])
        self.assertEqual(code, 2)
        self.assertIn("拦截", out)
        self.assertIn("禁用", out)

    def test_fail_on_never(self):
        code, _, _ = run(["--fail-on", "never",
                          str(ROOT / "examples" / "risky-skill")])
        self.assertEqual(code, 0)

    def test_fail_on_block_lets_restrict_pass(self):
        code, _, _ = run(["--fail-on", "block", "--lang", "en",
                          str(ROOT / "examples" / "clean-skill")])
        self.assertEqual(code, 0)

    def test_json_output(self):
        code, out, _ = run(["--json", "--lang", "ja",
                            str(ROOT / "examples" / "risky-mcp")])
        self.assertEqual(code, 2)
        data = json.loads(out)
        self.assertEqual(data["verdict"], "block")
        self.assertIn("score", data)
        self.assertTrue(data["permissions"])
        self.assertTrue(data["disable_checklist"])
        # Plain-language permission text is localised.
        self.assertTrue(any("権限" in p["plain_language"] or
                            "実行" in p["plain_language"] or
                            "アクセス" in p["plain_language"]
                            for p in data["permissions"]))

    def test_list_rules_all_languages(self):
        for lang in ("zh-CN", "en", "ja", "ko", "es", "fr", "de", "pt",
                     "ru", "ar"):
            code, out, _ = run(["--lang", lang, "--list-rules"])
            self.assertEqual(code, 0, lang)
            self.assertIn("AG001", out)
            self.assertIn("AG014", out)

    def test_missing_path_exit_64(self):
        code, _, err = run([str(ROOT / "nope")])
        self.assertEqual(code, 64)
        self.assertIn("no such path", err)

    def test_no_path_exit_64(self):
        code, _, _ = run([])
        self.assertEqual(code, 64)

    def test_lang_alias(self):
        code, out, _ = run(["--lang", "zh",
                            str(ROOT / "examples" / "clean-skill")])
        self.assertEqual(code, 0)
        self.assertIn("放行", out)


if __name__ == "__main__":
    unittest.main()
