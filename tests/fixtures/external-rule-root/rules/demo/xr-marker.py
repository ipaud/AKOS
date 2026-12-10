"""Fixture detector for the external rule-root contract tests."""
from pathlib import Path


def run(files: list[Path]) -> list[dict]:
    findings = []
    for path in files:
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if "XR-MARK" in line:
                findings.append({"evidence": [{
                    "path": str(path), "line_start": n, "line_end": n, "snippet": line.strip(),
                }]})
    return findings
