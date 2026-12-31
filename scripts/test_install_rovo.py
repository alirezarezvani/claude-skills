"""Exercise the Rovo CLI installer with a disposable home."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "scripts" / "install.sh"
SKILL = "api-design-reviewer"


class RovoInstallTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / "test home"
        self.home.mkdir()
        self.dest = self.home / ".rovo" / "skills" / SKILL

    def install(self, *args):
        return subprocess.run(
            ["bash", str(INSTALL), "--tool", "rovo", *args],
            cwd=self.home, env={**os.environ, "HOME": str(self.home)},
            capture_output=True, text=True, check=False,
        )

    def test_installs_one_skill_with_support_files(self):
        result = self.install("--skill", SKILL)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(list(self.dest.parent.iterdir()), [self.dest])
        self.assertFalse(self.dest.is_symlink())
        for path in ("SKILL.md", "scripts/api_linter.py", "references/api_antipatterns.md"):
            source = ROOT / ".codex" / "skills" / SKILL / path
            self.assertEqual((self.dest / path).read_bytes(), source.read_bytes())
        self.assertFalse((self.home / ".rovodev").exists())

    def test_target_overrides_home(self):
        target = self.home / "other home"
        result = self.install("--target", str(target), "--skill", SKILL)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((target / ".rovo" / "skills" / SKILL / "SKILL.md").is_file())
        self.assertFalse(self.dest.parent.exists())

    def test_does_not_follow_a_destination_link(self):
        self.dest.parent.mkdir(parents=True)
        other = self.home / "other"
        other.mkdir()
        self.dest.symlink_to(other, target_is_directory=True)
        self.assertNotEqual(self.install("--skill", SKILL).returncode, 0)
        self.assertTrue(self.dest.is_symlink())
        self.assertEqual(list(other.iterdir()), [])

    def test_preserves_existing_content(self):
        self.dest.mkdir(parents=True)
        existing = self.dest / "SKILL.md"
        existing.write_text("personal")
        for args in ([], ["--force"]):
            self.assertNotEqual(self.install("--skill", SKILL, *args).returncode, 0)
            self.assertEqual(existing.read_text(), "personal")

    def test_rejects_unknown_or_unsafe_names_before_writing(self):
        for args in ([], ["--skill", "no-such-skill"], ["--skill", "../skills/" + SKILL]):
            self.assertNotEqual(self.install(*args).returncode, 0)
        self.assertFalse(self.dest.parent.exists())


if __name__ == "__main__":
    unittest.main()
