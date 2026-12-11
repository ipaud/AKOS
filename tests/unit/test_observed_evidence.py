"""Observed evidence (--evidence FILE): attach, never re-score, fail closed.

See docs/contracts/external-evidence.md. Uses the external-rule-root fixture
(rule XR_MARKER, which flags the line holding XR-MARK).
"""

import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helpers"))
import paths  # noqa: F401,E402

import observed  # noqa: E402
import runner  # noqa: E402

FIXTURE_ROOT = Path(paths.AKOS_HOME) / "tests" / "fixtures" / "external-rule-root"


class ObservedEvidenceCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.project = self.tmp / "project"
        self.project.mkdir()
        (self.project / "a.txt").write_text("ok\nXR-MARK\n", encoding="utf-8")

    def evidence(self, entries, name="evidence.json", **top):
        doc = {"akos_evidence_contract": 1, "source": "render-lab", "provenance": "local files",
               "findings": entries, **top}
        path = self.tmp / name
        path.write_text(json.dumps(doc), encoding="utf-8")
        return path

    def run_cli(self, *extra):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = runner.main([str(self.project), "--rules-root", str(FIXTURE_ROOT),
                                "--rule", "XR_MARKER", *extra])
        return code, out.getvalue(), err.getvalue()

    def test_matching_entry_is_attached_and_nothing_is_rescored(self):
        ev = self.evidence([
            {"rule_id": "XR_MARKER", "path": "./a.txt", "line": 2, "status": "matched",
             "reason": "check failed 1 of 1", "stale": True, "extra": "ignored"},
            {"rule_id": "XR_MARKER", "path": "a.txt", "line": 9, "status": "reproduced"},
        ])
        base_code, base_out, _ = self.run_cli("--format", "json")
        code, out, err = self.run_cli("--format", "json", "--evidence", str(ev))
        self.assertEqual(code, base_code, err)
        plain, data = json.loads(base_out), json.loads(out)
        self.assertEqual(data["status"], plain["status"])
        finding = data["findings"][0]
        self.assertEqual(finding["observed"], {"source": "render-lab", "status": "matched",
                                               "reason": "check failed 1 of 1", "stale": True})
        without = {k: v for k, v in finding.items() if k != "observed"}
        self.assertEqual(without, plain["findings"][0])  # severity, level, blocking untouched
        self.assertEqual(data["summary"]["observed"], {"source": "render-lab", "provenance": "local files",
                                                       "entries": 2, "attached": 1, "unmatched": 1, "stale": 1})
        self.assertNotIn("observed", plain["summary"])

    def test_text_output_names_the_source_and_says_nothing_was_rescored(self):
        ev = self.evidence([{"rule_id": "XR_MARKER", "path": "a.txt", "line": 2, "status": "not_reproduced",
                             "reason": "passed on /"}])
        _, out, _ = self.run_cli("--evidence", str(ev))
        self.assertIn("Observed by render-lab: not_reproduced — passed on /", out)
        self.assertIn("severities unchanged", out)

    def test_attach_does_not_mutate_the_findings(self):
        result = runner.scan(self.project, rule_filter={"XR_MARKER"},
                             roots=(runner.load_rule_root(FIXTURE_ROOT),))
        before = json.dumps(result.findings, sort_keys=True)
        ev = observed.load(self.evidence([{"rule_id": "XR_MARKER", "path": "a.txt", "line": 2,
                                           "status": "untested"}]))
        new, _ = observed.attach(result.findings, ev, self.project.resolve())
        self.assertEqual(json.dumps(result.findings, sort_keys=True), before)
        self.assertEqual(new[0]["observed"]["status"], "untested")

    def test_untrusted_text_is_cut_and_stripped_of_control_characters(self):
        ev = observed.load(self.evidence(
            [{"rule_id": "XR_MARKER", "path": "a.txt", "line": 2, "status": "matched",
              "reason": "\x1b[2Jcleared" + "x" * 2000}], source="lab\x1b]0;pwn\x07"))
        hit = ev["index"][("XR_MARKER", "a.txt", 2)]
        self.assertTrue(hit["reason"].startswith("[2Jcleared"))
        self.assertEqual(len(hit["reason"]), observed.MAX_TEXT - 1)
        self.assertEqual(ev["source"], "lab]0;pwn")

    def test_files_outside_the_contract_fail_closed(self):
        good = {"rule_id": "XR_MARKER", "path": "a.txt", "line": 2, "status": "matched"}
        cases = [
            ("not found", self.tmp / "missing.json"),
            ("contract 2 not supported", self.evidence([good], "c2.json", akos_evidence_contract=2)),
            ("contract True not supported", self.evidence([good], "cb.json", akos_evidence_contract=True)),
            ("source must be", self.evidence([good], "src.json", source="")),
            ("findings must be a list", self.evidence({"a": 1}, "list.json")),
            ("status must be one of", self.evidence([{**good, "status": "confirmed"}], "st.json")),
            ("line must be a positive integer", self.evidence([{**good, "line": True}], "ln.json")),
            ("stale must be boolean", self.evidence([{**good, "stale": "yes"}], "sl.json")),
            ("must be an object", self.evidence([1], "obj.json")),
        ]
        for message, path in cases:
            with self.subTest(message), self.assertRaisesRegex(observed.EvidenceError, message):
                observed.load(path)
        bad = self.tmp / "bad.json"
        bad.write_text("{not json", encoding="utf-8")
        with self.assertRaisesRegex(observed.EvidenceError, "unreadable"):
            observed.load(bad)

    def test_size_and_entry_caps(self):
        ev = self.evidence([{"rule_id": "XR_MARKER", "path": "a.txt", "line": 2, "status": "matched"}] * 3)
        with mock.patch.object(observed, "MAX_ENTRIES", 2), \
                self.assertRaisesRegex(observed.EvidenceError, "limit is 2"):
            observed.load(ev)
        with mock.patch.object(observed, "MAX_BYTES", 10), \
                self.assertRaisesRegex(observed.EvidenceError, "over"):
            observed.load(ev)

    def test_cli_bad_evidence_exits_1_before_scanning(self):
        ev = self.evidence([], akos_evidence_contract=9)
        code, out, err = self.run_cli("--format", "json", "--evidence", str(ev))
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("akos_evidence_contract 9 not supported", err)

    def test_contract_probe_advertises_the_evidence_contract(self):
        out = io.StringIO()
        with redirect_stdout(out):
            runner.main(["--contract"])
        self.assertEqual(json.loads(out.getvalue())["evidence_contract"], observed.EVIDENCE_CONTRACT)


if __name__ == "__main__":
    unittest.main()
