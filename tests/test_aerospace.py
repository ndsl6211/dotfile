import os
from pathlib import Path
import subprocess
import tempfile
import unittest

try:
    import tomllib
except ModuleNotFoundError:
    tomllib = None


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "install_aerospace.sh"
CONFIG = ROOT / "aerospace" / "aerospace.toml"


class InstallTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="aerospace home ")
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        self.env = {**os.environ, "HOME": str(self.home), "XDG_CONFIG_HOME": ""}
        self.target = self.home / ".config" / "aerospace" / "aerospace.toml"

    def run_installer(self, *arguments, success=True):
        result = subprocess.run(
            ["/bin/bash", str(SCRIPT), *arguments],
            cwd=self.home,
            env=self.env,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result

    def assert_installed(self, target):
        self.assertEqual(target.readlink(), CONFIG)
        self.assertTrue(target.is_file())

    def test_install_and_repeat(self):
        self.run_installer()
        self.assert_installed(self.target)
        inode = self.target.lstat().st_ino
        self.run_installer()
        self.run_installer("--replace")
        self.assertEqual(self.target.lstat().st_ino, inode)

    def test_respects_xdg_config_home(self):
        config_home = self.home / "custom config"
        self.env["XDG_CONFIG_HOME"] = str(config_home)
        self.run_installer()
        self.assert_installed(config_home / "aerospace" / "aerospace.toml")
        self.assertFalse(self.target.parent.exists())

    def test_preserves_existing_config_until_replace(self):
        self.target.parent.mkdir(parents=True)
        self.target.write_text("existing config")
        self.run_installer()
        self.assertFalse(self.target.is_symlink())
        self.assertEqual(self.target.read_text(), "existing config")
        self.run_installer("-r")
        self.assert_installed(self.target)

    def test_replaces_dangling_symlink_only_on_request(self):
        self.target.parent.mkdir(parents=True)
        missing = self.home / "missing.toml"
        self.target.symlink_to(missing)
        self.run_installer()
        self.assertEqual(self.target.readlink(), missing)
        self.run_installer("--replace")
        self.assert_installed(self.target)

    def test_refuses_to_replace_directory(self):
        self.target.mkdir(parents=True)
        self.run_installer("--replace", success=False)
        self.assertTrue(self.target.is_dir())
        self.assertEqual(list(self.target.iterdir()), [])

    def test_refuses_to_create_ambiguous_config(self):
        home_config = self.home / ".aerospace.toml"
        home_config.write_text("existing config")
        self.run_installer("--replace", success=False)
        self.assertEqual(home_config.read_text(), "existing config")
        self.assertFalse(self.target.parent.exists())

    def test_help_and_invalid_option_leave_home_untouched(self):
        for flag in ("-h", "--help"):
            self.assertIn("Usage:", self.run_installer(flag).stdout)
        self.run_installer("--unknown", success=False)
        self.assertFalse(self.target.parent.exists())


@unittest.skipIf(tomllib is None, "TOML validation requires Python 3.11+")
class ConfigTest(unittest.TestCase):
    def test_window_and_screen_gaps(self):
        with CONFIG.open("rb") as config:
            gaps = tomllib.load(config)["gaps"]

        self.assertEqual(gaps["inner"], {"horizontal": 10, "vertical": 10})
        self.assertEqual(gaps["outer"], {"left": 10, "right": 10, "top": 10, "bottom": 10})

    def test_workspace_and_window_shortcuts(self):
        with CONFIG.open("rb") as config:
            bindings = tomllib.load(config)["mode"]["main"]["binding"]

        for number in range(1, 10):
            with self.subTest(workspace=number):
                self.assertEqual(bindings[f"ctrl-alt-{number}"], f"workspace {number}")
                self.assertEqual(
                    bindings[f"ctrl-alt-shift-{number}"],
                    f"move-node-to-workspace {number}",
                )
                self.assertNotIn(f"alt-{number}", bindings)
                self.assertNotIn(f"alt-shift-{number}", bindings)

        for key, direction in zip("hjkl", ("left", "down", "up", "right")):
            with self.subTest(direction=direction):
                self.assertEqual(bindings[f"ctrl-alt-{key}"], f"focus {direction}")
                self.assertEqual(bindings[f"ctrl-alt-shift-{key}"], f"move {direction}")
                self.assertNotIn(f"alt-{key}", bindings)
                self.assertNotIn(f"alt-shift-{key}", bindings)
