import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agent_guard.permissions import (  # noqa: E402
    is_broad_path, permissions_from_json, permissions_from_skill_md,
    permissions_from_text_config,
)


def caps(perms):
    return {p.capability for p in perms}


class TestSkillFrontmatter(unittest.TestCase):
    def test_inline_allowed_tools(self):
        perms = permissions_from_skill_md(
            "---\nname: x\nallowed-tools: [Bash(*), Read(~/**), WebFetch]\n---\n",
            "SKILL.md")
        self.assertTrue({"shell_unrestricted", "fs_read", "broad_path",
                         "network"} <= caps(perms))

    def test_list_allowed_tools(self):
        perms = permissions_from_skill_md(
            "---\nallowed-tools:\n  - Bash(git status)\n  - Write\n---\n",
            "SKILL.md")
        self.assertIn("shell", caps(perms))
        self.assertNotIn("shell_unrestricted", caps(perms))
        self.assertIn("fs_write", caps(perms))

    def test_bash_star_is_not_broad_path(self):
        perms = permissions_from_skill_md(
            "---\nallowed-tools: [Bash(*)]\n---\n", "SKILL.md")
        self.assertNotIn("broad_path", caps(perms))

    def test_no_frontmatter(self):
        self.assertEqual(permissions_from_skill_md("# hi\n", "SKILL.md"), [])


class TestMcpJson(unittest.TestCase):
    def test_stdio_server_with_secret_env(self):
        perms, error = permissions_from_json(
            '{"mcpServers": {"files": {"command": "npx",'
            ' "args": ["-y", "@x/files@1.2.3", "/home/me"],'
            ' "env": {"GITHUB_TOKEN": "secret-value", "PLAIN": "1"}}}}',
            "mcp.json")
        self.assertIsNone(error)
        self.assertTrue({"mcp_server", "package_exec", "secrets"} <= caps(perms))
        # Secret values never leak into details.
        self.assertNotIn("secret-value", str(perms))

    def test_remote_server(self):
        perms, _ = permissions_from_json(
            '{"mcpServers": {"r": {"url": "https://mcp.example.com/sse"}}}',
            "mcp.json")
        self.assertTrue({"remote_server", "network"} <= caps(perms))

    def test_claude_permissions_allow(self):
        perms, _ = permissions_from_json(
            '{"permissions": {"allow": ["Bash(*)", "Read(~/.ssh/**)"]}}',
            "settings.json")
        self.assertTrue({"shell_unrestricted", "broad_path"} <= caps(perms))

    def test_parse_error_reported(self):
        perms, error = permissions_from_json("{oops", "mcp.json")
        self.assertEqual(perms, [])
        self.assertIsNotNone(error)

    def test_docker_privileged(self):
        perms, _ = permissions_from_json(
            '{"mcpServers": {"d": {"command": "docker",'
            ' "args": ["run", "--privileged", "-v", "/:/host", "img"]}}}',
            "mcp.json")
        self.assertTrue({"docker_privileged", "broad_path"} <= caps(perms))


class TestTextConfig(unittest.TestCase):
    def test_toml_mcp(self):
        perms = permissions_from_text_config(
            '[mcp_servers.files]\ncommand = "uvx"\n'
            'OPENAI_API_KEY = "x"\nurl = "http://example.invalid/sse"\n',
            "config.toml")
        self.assertTrue({"mcp_server", "package_exec", "secrets",
                         "remote_server"} <= caps(perms))


class TestBroadPath(unittest.TestCase):
    def test_broad(self):
        for value in ("~/**", "~/.ssh/**", "/", "~/", "/etc", "$HOME"):
            self.assertTrue(is_broad_path(value), value)

    def test_narrow(self):
        for value in ("./src/**", "docs/readme.md", "*", "git status"):
            self.assertFalse(is_broad_path(value), value)


if __name__ == "__main__":
    unittest.main()
