"""External rule roots (--rules-root): contract, isolation, fail-closed paths.

See docs/contracts/external-rule-root.md. The fixture root lives in
tests/fixtures/external-rule-root and carries one demo rule, XR_MARKER.
"""

import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helpers"))
import paths  # noqa: F401,E402

import runner  # noqa: E402

AKOS_HOME = Path(paths.AKOS_HOME)
FIXTURE_ROOT = AKOS_HOME / "tests" / "fixtures" / "external-rule-root"


class ExternalRuleRootCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.project = self.tmp / "project"
        self.project.mkdir()
        (self.project / "a.txt").write_text("ok\nXR-MARK\n", encoding="utf-8")

    def copy_root(self) -> Path:
        root = self.tmp / "root"
        shutil.copytree(FIXTURE_ROOT, root, ignore=shutil.ignore_patterns("bench", "__pycache__"))
        return root

    def scan(self, *roots, **kw):
        loaded = tuple(runner.load_rule_root(r) for r in roots)
        return runner.scan(self.project, roots=loaded, **kw)

    def discovery_errors(self, result):
        return [e.message for e in result.errors if e.phase == "discovery"]

    def test_external_rule_loads_and_runs_through_the_shared_runner(self):
        result = self.scan(FIXTURE_ROOT, rule_filter={"XR_MARKER"})
        self.assertEqual(result.errors, [])
        self.assertEqual([f["rule_id"] for f in result.findings], ["XR_MARKER"])
        self.assertEqual(result.findings[0]["evidence"][0]["line_start"], 2)
        self.assertEqual(result.findings[0]["severity"], "LOW")

    def test_runner_suppression_applies_to_external_rules(self):
        (self.project / "a.txt").write_text("# akos:allow XR_MARKER\nXR-MARK\n", encoding="utf-8")
        result = self.scan(FIXTURE_ROOT, rule_filter={"XR_MARKER"})
        self.assertEqual(result.errors, [])
        self.assertEqual(result.findings, [])

    def test_without_a_root_only_core_rules_are_discovered(self):
        core_ids = {r.id for r in runner.discover_rules()}
        self.assertNotIn("XR_MARKER", core_ids)
        with_root = {r.id for r in runner.discover_rules(roots=(runner.load_rule_root(FIXTURE_ROOT),))}
        self.assertEqual(with_root - core_ids, {"XR_MARKER"})

    def test_duplicate_id_fails_closed_instead_of_shadowing(self):
        root = self.copy_root()
        reg = root / "rules" / "demo" / "xr-marker.yaml"
        # A root whose prefix happens to match a core rule must still not shadow it.
        manifest = root / "rule-root.yaml"
        manifest.write_text(manifest.read_text().replace("id_prefix: XR_", "id_prefix: SECRET_"))
        reg.write_text(reg.read_text().replace("id: XR_MARKER", "id: SECRET_IN_SOURCE"))
        result = self.scan(root)
        self.assertEqual(result.status, "error")
        self.assertTrue(any("duplicate rule id SECRET_IN_SOURCE" in m for m in self.discovery_errors(result)))

    def test_invalid_registry_still_reserves_its_id(self):
        root = self.copy_root()
        second = self.tmp / "second"
        shutil.copytree(root, second)
        (second / "rule-root.yaml").write_text((second / "rule-root.yaml").read_text().replace("demo-root", "demo-two"))
        bad = root / "rules" / "demo" / "xr-marker.yaml"
        bad.write_text(bad.read_text().replace("level: A", "level: Z"))
        result = self.scan(root, second)
        messages = self.discovery_errors(result)
        self.assertTrue(any("unparseable/invalid" in m for m in messages))
        self.assertTrue(any("duplicate rule id XR_MARKER" in m for m in messages))
        self.assertNotIn("XR_MARKER", [f["rule_id"] for f in result.findings])

    def test_rule_id_without_the_root_prefix_is_rejected(self):
        root = self.copy_root()
        reg = root / "rules" / "demo" / "xr-marker.yaml"
        reg.write_text(reg.read_text().replace("id: XR_MARKER", "id: OTHER_MARKER"))
        result = self.scan(root)
        self.assertEqual(result.status, "error")
        self.assertTrue(any("lacks the root's prefix" in m for m in self.discovery_errors(result)))

    def test_external_rule_cannot_target_akos_packs(self):
        root = self.copy_root()
        reg = root / "rules" / "demo" / "xr-marker.yaml"
        reg.write_text(reg.read_text().replace("target: project-source", "target: akos-packs"))
        result = self.scan(root)
        self.assertTrue(any("only target project-source" in m for m in self.discovery_errors(result)))

    def test_detector_symlinked_outside_the_root_is_rejected(self):
        root = self.copy_root()
        detector = root / "rules" / "demo" / "xr-marker.py"
        outside = self.tmp / "outside.py"
        shutil.move(detector, outside)
        detector.symlink_to(outside)
        result = self.scan(root)
        self.assertTrue(any("outside its rules root" in m for m in self.discovery_errors(result)))

    def test_contract_mismatch_is_a_usage_error(self):
        root = self.copy_root()
        (root / "rule-root.yaml").write_text(
            (root / "rule-root.yaml").read_text().replace("akos_rule_contract: 1", "akos_rule_contract: 2")
        )
        with self.assertRaisesRegex(runner.RuleRootError, "not supported"):
            runner.load_rule_root(root)

    def test_missing_manifest_and_missing_dir_are_usage_errors(self):
        root = self.copy_root()
        (root / "rule-root.yaml").unlink()
        with self.assertRaisesRegex(runner.RuleRootError, "missing rule-root.yaml"):
            runner.load_rule_root(root)
        with self.assertRaisesRegex(runner.RuleRootError, "not a directory"):
            runner.load_rule_root(self.tmp / "nope")

    def test_akos_home_is_not_accepted_as_an_external_root(self):
        with self.assertRaisesRegex(runner.RuleRootError, "always loaded"):
            runner.load_rule_root(AKOS_HOME)

    def test_cli_bad_root_exits_1_and_contract_prints_json(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = runner.main([str(self.project), "--rules-root", str(self.tmp / "nope")])
        self.assertEqual(code, 1)
        self.assertIn("not a directory", err.getvalue())

        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(runner.main(["--contract"]), 0)
        contract = json.loads(out.getvalue())
        self.assertEqual(contract["rule_contract"], runner.RULE_ROOT_CONTRACT)
        self.assertTrue(contract["rule_roots"])
        self.assertEqual(contract["akos_version"], (AKOS_HOME / "VERSION").read_text().strip())

    def test_benchmark_harness_runs_an_external_corpus(self):
        proc = subprocess.run(
            [sys.executable, str(AKOS_HOME / "benchmarks" / "runners" / "run.py"), "run",
             "--root", str(FIXTURE_ROOT / "bench"), "--rules-root", str(FIXTURE_ROOT),
             "--format", "json"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        results = json.loads(proc.stdout)
        self.assertEqual([(r["case_id"], r["passed"]) for r in results], [("xr-flagged", True)])


if __name__ == "__main__":
    unittest.main()
