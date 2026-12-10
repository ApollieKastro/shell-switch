import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "bin" / "shell-switch"


def load():
    spec = importlib.util.spec_from_loader(
        "shell_switch", importlib.machinery.SourceFileLoader("shell_switch", str(SCRIPT))
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


shell_switch = load()


class ProcessMatchesTest(unittest.TestCase):
    def test_empty_argv(self):
        self.assertFalse(shell_switch.process_matches({"exe": ["qs"]}, []))

    def test_exe_basename(self):
        rule = {"exe": ["noctalia"]}
        self.assertTrue(shell_switch.process_matches(rule, ["/usr/sbin/noctalia"]))
        self.assertFalse(shell_switch.process_matches(rule, ["/usr/sbin/noctalia-helper"]))

    def test_config_flag(self):
        rule = {"exe": ["qs"], "config": "caelestia"}
        self.assertTrue(shell_switch.process_matches(rule, ["qs", "-c", "caelestia", "-n", "-d"]))
        self.assertTrue(shell_switch.process_matches(rule, ["/usr/bin/qs", "--config", "caelestia"]))
        self.assertFalse(shell_switch.process_matches(rule, ["qs", "-c", "ii", "-n", "-d"]))
        self.assertFalse(shell_switch.process_matches(rule, ["bash", "-c", "caelestia"]))

    def test_path_contains(self):
        rule = {"exe": ["qs"], "path_contains": "/quickshell/inir"}
        self.assertTrue(
            shell_switch.process_matches(
                rule, ["/usr/bin/qs", "-n", "-p", "/home/user/.config/quickshell/inir"]
            )
        )
        self.assertFalse(
            shell_switch.process_matches(
                rule, ["/usr/bin/qs", "-n", "-p", "/home/user/.config/quickshell/ii"]
            )
        )

    def test_config_or_path(self):
        rule = {"exe": ["qs"], "config": "caelestia", "path_contains": "/quickshell/caelestia"}
        self.assertTrue(shell_switch.process_matches(rule, ["qs", "-c", "caelestia"]))
        self.assertTrue(
            shell_switch.process_matches(
                rule, ["qs", "-n", "-p", "/home/user/.config/quickshell/caelestia"]
            )
        )
        self.assertFalse(shell_switch.process_matches(rule, ["qs", "-c", "ii"]))

    def test_requires(self):
        rule = {"exe": ["dms"], "requires": "run"}
        self.assertTrue(shell_switch.process_matches(rule, ["dms", "run", "--session"]))
        self.assertFalse(shell_switch.process_matches(rule, ["dms", "--version"]))

    def test_wrong_exe(self):
        rule = {"exe": ["qs"], "config": "ii"}
        self.assertFalse(shell_switch.process_matches(rule, ["/usr/bin/quickshell", "-c", "ii"]))


if __name__ == "__main__":
    unittest.main()
