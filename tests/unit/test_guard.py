"""Tests for the AKOS guard hook (mods/akos-guard): the exit code is the
contract with Claude Code, so each of the three outcomes is pinned."""

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helpers"))
import paths  # noqa: F401,E402

GUARD_PATH = paths.AKOS_HOME / "mods/akos-guard/hooks/guard.py"
# Assembled at runtime so this file carries no detectable credential literal.
AWS_KEY = "AKIA" + "ABCDEFGHIJKLMNOP"


def load_guard():
    spec = importlib.util.spec_from_file_location("akos_guard", GUARD_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestGuard(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.project = Path(self._tmp.name).resolve()
        self.addCleanup(self._tmp.cleanup)
        self.guard = load_guard()
        patcher = mock.patch.dict("os.environ", {"AKOS_BIN": str(paths.AKOS_HOME / "bin/akos")})
        patcher.start()
        self.addCleanup(patcher.stop)

    def write(self, rel, content):
        path = self.project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return path

    def run_guard(self, path):
        payload = json.dumps({"cwd": str(self.project), "tool_input": {"file_path": str(path)}})
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code = self.guard.main(payload)
        return code, stderr.getvalue()

    def test_live_key_in_edited_file_is_reported_to_claude(self):
        code, message = self.run_guard(self.write("src/config.ts", f'const k = "{AWS_KEY}";\n'))
        self.assertEqual(code, 2)
        self.assertIn("SECRET_IN_SOURCE", message)
        self.assertNotIn(AWS_KEY, message, "the report must not repeat the credential")

    def test_clean_file_is_silent(self):
        self.assertEqual(self.run_guard(self.write("src/ok.ts", "export const a = 1;\n")), (0, ""))

    def test_table_secured_in_a_sibling_migration_is_not_reported(self):
        first = self.write("supabase/migrations/0001.sql", "create table notes (id int primary key);\n")
        self.write("supabase/migrations/0002.sql", "alter table notes enable row level security;\n")
        self.assertEqual(self.run_guard(first)[0], 0)

    def test_table_without_rls_is_reported(self):
        code, message = self.run_guard(
            self.write("supabase/migrations/0001.sql", "create table logs (id int primary key);\n"))
        self.assertEqual(code, 2)
        self.assertIn("SUPABASE_RLS_DISABLED", message)

    def test_a_guard_that_cannot_run_is_not_a_clean_result(self):
        path = self.write("src/config.ts", f'const k = "{AWS_KEY}";\n')
        with mock.patch.dict("os.environ", {"AKOS_BIN": str(self.project / "missing-akos")}):
            code, message = self.run_guard(path)
        self.assertEqual(code, 1)
        self.assertIn("not a clean result", message)

    def test_payload_without_a_file_is_ignored(self):
        self.assertEqual(self.guard.main(json.dumps({"tool_input": {}})), 0)


if __name__ == "__main__":
    unittest.main()
