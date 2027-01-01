"""Run with: python -m unittest discover -s tools/validate

Fake private values are built from pieces so that this file passes its own check.
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import privacy

MAIL = "someone" + "@mail.test"
SAFE = "1+owner@users.noreply.github.com"
USERS = "Us" + "ers"
TOKEN = "gh" + "p_" + "a" * 36


class TextTests(unittest.TestCase):
    def test_private_text_is_found(self):
        cases = {
            "email address": ["write to " + MAIL],
            "personal folder path": [f"C:\\{USERS}\\bob\\x", f"C:\\\\{USERS}\\\\bob", f"c:/{USERS.lower()}/bob",
                                     f"/c/{USERS}/bob", f"/{USERS}/bob/x", "/ho" + "me/bob/x"],
            "private key": ["-----BEGIN RSA " + "PRIVATE KEY-----"],
            "access token": [TOKEN, "AKIA" + "A" * 16],
            "password or key value": ["api_key = " + "'abcdef123'", "metroCertificatePassword: " + "hunter2hunter2"],
            "Unity account ID": ["  organizationId: " + "bob"],
            "private term": ["Meet BOB SMITH"],
        }
        for kind, lines in cases.items():
            for line in lines:
                with self.subTest(line=line):
                    self.assertIn(f"f:1: {kind}", privacy.scan_text("f", line, ["bob smith"]))

    def test_normal_text_passes(self):
        for line in ("Co-Authored-By: Claude <noreply@anthropic.com>", SAFE, "git@github.com:a/b.git",
                     "  metroCertificatePassword: ", "  cloudProjectId: ", "Art/Library/Home/Desk.fbx",
                     "metadata/home/desk", "token = read_token(path)"):
            with self.subTest(line=line):
                self.assertEqual(privacy.scan_text("f", line, []), [])

    def test_risky_files_are_found(self):
        for path in (".env", "a/.env.local", "a/server.pem", "credentials.json", "id_rsa"):
            self.assertTrue(privacy.scan_file(path, b"", []), path)
        self.assertTrue(privacy.scan_file("a.bin", b"\0", []))


class HookTests(unittest.TestCase):
    """Run the real hooks in a temporary repository."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "repo"
        config = Path(temp.name) / "gitconfig"
        config.write_text("", encoding="utf-8")
        clean = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        patch = mock.patch.dict(os.environ, {**clean, "GIT_CONFIG_GLOBAL": str(config)}, clear=True)
        patch.start()
        self.addCleanup(patch.stop)
        for folder in ("tools/validate", "tools/githooks"):
            (self.root / folder).mkdir(parents=True)
            for file in (privacy.ROOT / folder).iterdir():
                if file.is_file() and not file.name.startswith("test_"):
                    target = self.root / folder / file.name
                    target.write_bytes(file.read_bytes())
                    target.chmod(0o755)
        subprocess.run(["git", "init", "-q", "--bare", str(Path(temp.name) / "remote")], check=True)
        self.git("init", "-q", "-b", "main")
        self.git("remote", "add", "origin", str(Path(temp.name) / "remote"))
        self.git("config", "user.name", "Owner")
        self.git("config", "user.email", SAFE)
        self.git("config", "core.hooksPath", "tools/githooks")

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], capture_output=True, text=True)

    def commit(self, *args, text="hello", message="test"):
        (self.root / "note.txt").write_text(text, encoding="utf-8")
        self.git("add", "-A")
        return self.git("commit", "-m", message, *args)

    def assert_blocked(self, result, reason):
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(reason, result.stderr)

    def test_clean_work_can_be_committed_and_pushed(self):
        result = self.commit()
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.git("push", "origin", "main")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_private_commit_is_blocked(self):
        self.assert_blocked(self.commit(text=MAIL), "note.txt:1: email address")
        self.assert_blocked(self.commit(message="ask " + MAIL), "commit message")
        self.git("config", "user.email", MAIL)
        self.assert_blocked(self.commit(), "commit identity")

    def test_push_checks_old_versions_and_identity(self):
        self.commit("--no-verify", text=TOKEN)
        self.commit(text="removed again")
        result = self.git("push", "origin", "main")
        self.assert_blocked(result, "note.txt:1: access token")
        self.assertNotIn(TOKEN, result.stderr)

    def test_push_checks_author(self):
        self.commit("--no-verify", f"--author=X <{MAIL}>")
        self.assert_blocked(self.git("push", "origin", "main"), "email address")


if __name__ == "__main__":
    unittest.main()
