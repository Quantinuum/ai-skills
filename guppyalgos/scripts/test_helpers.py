"""Offline regression tests for evidence collection and source inventory.

Run with Python >=3.12; no quantum runtime or network is needed.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import signal
import unittest

from inventory_api import inventory


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.skill = self.root / "skill"
        (self.skill / "scripts").mkdir(parents=True)
        (self.skill / "examples").mkdir()
        self.runner = self.skill / "scripts/run_examples.py"
        shutil.copyfile(Path(__file__).with_name("run_examples.py"), self.runner)
        self.env = os.environ.copy()
        self.env.pop("PYTHONOPTIMIZE", None)

    def example(self, name, code):
        (self.skill / "examples" / name).write_text(code)

    def run_suite(self, *args, env=None):
        return subprocess.run([sys.executable, str(self.runner), *args],
                              cwd=self.root, env=env or self.env,
                              capture_output=True, text=True, timeout=15)

    def test_success_default_evidence_is_unique_and_outside_skill(self):
        self.example("ok.py", "assert 2 + 2 == 4\nprint('checked')\n")
        paths = []
        for _ in range(2):
            result = self.run_suite()
            self.assertEqual(result.returncode, 0, result.stderr)
            path = Path(result.stdout.split("Evidence: ", 1)[1].strip())
            self.addCleanup(shutil.rmtree, path.parent)
            self.assertFalse(path.is_relative_to(self.skill))
            data = json.loads(path.read_text())
            self.assertEqual(data["examples"][0]["status"], "passed")
            self.assertIn("checked", data["examples"][0]["stdout"])
            paths.append(path)
        self.assertNotEqual(*paths)

    def test_failure_timeout_and_success_are_all_retained(self):
        self.example("a_fail.py", "assert False, 'intentional failure'\n")
        self.example("b_timeout.py", "import time\nprint('started', flush=True)\ntime.sleep(10)\n")
        self.example("c_ok.py", "print('completed')\n")
        result = self.run_suite("--timeout", "0.5", "--output", "evidence/run.json")
        self.assertEqual(result.returncode, 1, result.stderr)
        rows = json.loads((self.root / "evidence/run.json").read_text())["examples"]
        self.assertEqual([r["status"] for r in rows], ["failed", "timeout", "passed"])
        self.assertIn("intentional failure", rows[0]["stderr"])
        self.assertIn("started", rows[1]["stdout"])
        self.assertIn("completed", rows[2]["stdout"])

    @unittest.skipUnless(os.name == "posix", "POSIX process-group integration test")
    def test_timeout_kills_descendant_even_after_parent_exits(self):
        pidfile = self.root / "descendant.pid"
        child = "import os,time; from pathlib import Path; Path(" + repr(str(pidfile)) + ").write_text(str(os.getpid())); print('child ready', flush=True); time.sleep(30)"
        self.example("child.py", "import subprocess,sys\nsubprocess.Popen([sys.executable, '-c', " + repr(child) + "])\n")
        result = self.run_suite("--timeout", "1", "--output", "run.json")
        self.assertEqual(result.returncode, 1, result.stderr)
        row = json.loads((self.root / "run.json").read_text())["examples"][0]
        self.assertEqual(row["status"], "timeout")
        self.assertIn("child ready", row["stdout"])
        pid = int(pidfile.read_text())
        def cleanup():
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        self.addCleanup(cleanup)
        for _ in range(40):
            state = subprocess.run(["ps", "-p", str(pid), "-o", "stat="], capture_output=True, text=True).stdout.strip()
            if not state or state.startswith("Z"):
                break
            time.sleep(0.05)
        else:
            self.fail("Timed-out descendant is still running")


    def test_selection_deduplicates_and_no_match_is_an_error(self):
        self.example("ok.py", "pass\n")
        result = self.run_suite("--pattern", "ok.py", "--pattern", "*.py", "--output", "run.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(json.loads((self.root / "run.json").read_text())["examples"]), 1)
        self.assertEqual(self.run_suite("--pattern", "missing*.py").returncode, 2)

    def test_invalid_timeouts_and_disabled_assertions_are_rejected(self):
        self.example("ok.py", "pass\n")
        for timeout in ("0", "-1", "nan", "inf"):
            with self.subTest(timeout=timeout):
                self.assertEqual(self.run_suite("--timeout", timeout).returncode, 2)
        env = dict(self.env, PYTHONOPTIMIZE="1")
        result = self.run_suite(env=env)
        self.assertEqual(result.returncode, 2)
        self.assertIn("require assertions", result.stderr)


class InventoryTests(unittest.TestCase):
    def test_inventory_is_static_and_tracks_source_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            package = root / "guppyalgos"
            package.mkdir()
            source = package / "__init__.py"
            source.write_text('raise RuntimeError("must never import")\n'
                              '__all__ = ["public", "_exported"]\n'
                              'def public[T](x: T) -> T: return x\n'
                              'def _private(): pass\n'
                              'class Record:\n    value: int\n    def method(self): pass\n')
            first = inventory(root)
            self.assertEqual(first["definition_count"], 2)
            self.assertEqual(first["export_count"], 2)
            self.assertEqual(first["definitions"][0]["signature"], "public[T](x: T) -> T")
            self.assertEqual(first["definitions"][1]["fields"], ["value: int"])
            source.write_text(source.read_text() + "# changed\n")
            self.assertNotEqual(first["source_sha256"], inventory(root)["source_sha256"])
            self.assertEqual(first["definitions"], inventory(root)["definitions"])

    def test_revision_belongs_to_exact_checkout_not_parent(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(["git", "-C", str(root), "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-qm", "fixture"], check=True)
            head = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
            (root / "guppyalgos").mkdir()
            self.assertEqual(inventory(root)["revision"], head)
            installed = root / ".venv/lib/site-packages"
            (installed / "guppyalgos").mkdir(parents=True)
            self.assertIsNone(inventory(installed)["revision"])

    def test_member_kinds_preserve_calling_conventions(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "guppyalgos").mkdir()
            (root / "guppyalgos/__init__.py").write_text("""class Example:
    @property
    def phi(self): pass
    @phi.setter
    def phi(self, value): pass
    @classmethod
    def build(cls): pass
    @staticmethod
    def helper(): pass
    def ordinary(self): pass
""")
            methods = inventory(root)["definitions"][0]["methods"]
            self.assertEqual([m["kind"] for m in methods], ["property", "property-setter", "classmethod", "staticmethod", "method"])
            self.assertEqual(methods[0]["decorators"], ["property"])
            self.assertEqual(methods[1]["decorators"], ["phi.setter"])
            self.assertEqual(methods[2]["signature"], "build(cls)")


    def test_missing_package_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                inventory(Path(directory))


if __name__ == "__main__":
    unittest.main()
