#!/usr/bin/env python3
"""AKOS guard: run the security-floor detectors on the file Claude just edited.

Reads a PostToolUse hook payload on stdin. Exit codes follow the hook contract:
0 nothing to report, 2 a blocking finding (stderr goes back to Claude), 1 the
guard could not run (shown to the user; never read as a clean result).

Only the edited file is scanned, in a throwaway copy that keeps its path
relative to the project, so the registry globs still match. A whole-project
scan took 5 s on a real repository, too slow to run on every edit.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# The rules no in-source comment can waive (`suppressible: false`).
FLOOR_RULES = ("SECRET_IN_SOURCE", "SERVICE_ROLE_IN_CLIENT", "SUPABASE_RLS_DISABLED")
MAX_FILE_BYTES = 2 * 1024 * 1024
SCAN_TIMEOUT_SECONDS = 15


def find_akos() -> str | None:
    override = os.environ.get("AKOS_BIN")
    if override:
        return override
    on_path = shutil.which("akos")
    if on_path:
        return on_path
    # Linked from a checkout: mods/akos-guard/hooks/guard.py -> bin/akos.
    in_checkout = Path(__file__).resolve().parents[3] / "bin" / "akos"
    return str(in_checkout) if in_checkout.is_file() else None


def is_gitignored(path: Path, cwd: Path) -> bool:
    """A gitignored file is not committed, so a key in it is where it belongs."""
    try:
        proc = subprocess.run(["git", "check-ignore", "-q", str(path)], cwd=cwd,
                              capture_output=True, timeout=5, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return proc.returncode == 0


def copy_for_scan(edited: Path, cwd: Path, scan_root: Path) -> Path:
    """Copy the edited file into `scan_root` under its project-relative path."""
    try:
        relative = edited.relative_to(cwd)
    except ValueError:
        relative = Path(edited.name)
    # RLS is judged across migrations: a table created here may be secured in
    # a sibling file, so a migration is scanned together with its directory.
    sources = sorted(edited.parent.glob("*.sql")) if edited.suffix == ".sql" else [edited]
    for source in sources:
        if source.is_symlink() or not source.is_file():
            continue
        target = scan_root / relative.parent / source.name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    return scan_root / relative


def blocking_findings(akos: str, scan_root: Path, scanned_file: Path) -> list[dict]:
    command = [akos, "rules", "run", str(scan_root), "--format", "json"]
    for rule in FLOOR_RULES:
        command += ["--rule", rule]
    proc = subprocess.run(command, capture_output=True, text=True,
                          timeout=SCAN_TIMEOUT_SECONDS, check=False)
    if proc.returncode not in (0, 2):
        raise RuntimeError(f"akos rules run exited {proc.returncode}: {proc.stderr.strip()[:300]}")
    payload = json.loads(proc.stdout)
    wanted = scanned_file.resolve()
    return [
        finding for finding in payload.get("findings", [])
        if (finding.get("blocking") or finding.get("severity") == "CRITICAL")
        and any(Path(item["path"]).resolve() == wanted for item in finding.get("evidence", []))
    ]


def report(findings: list[dict], edited: Path) -> str:
    lines = [f"AKOS guard: {edited} trips the security floor."]
    for finding in findings:
        line = finding["evidence"][0].get("line_start", "?")
        lines.append(f"- {finding['rule_id']} (line {line}): {finding.get('recommendation', '')}")
    lines.append("Fix it now or tell the user why it stands; this floor is not waived by a comment.")
    return "\n".join(lines)


def main(stdin_text: str) -> int:
    try:
        payload = json.loads(stdin_text)
    except json.JSONDecodeError as exc:
        print(f"AKOS guard: unreadable hook payload ({exc}); the file was not checked.", file=sys.stderr)
        return 1
    tool_input = payload.get("tool_input") or {}
    file_path = tool_input.get("file_path")
    if not isinstance(file_path, str) or not file_path:
        return 0
    cwd = Path(payload.get("cwd") or os.getcwd()).resolve()
    edited = Path(file_path)
    edited = (edited if edited.is_absolute() else cwd / edited).resolve()
    if not edited.is_file() or edited.stat().st_size > MAX_FILE_BYTES or is_gitignored(edited, cwd):
        return 0
    akos = find_akos()
    if akos is None:
        print("AKOS guard: the `akos` command was not found, so the file was not checked. "
              "Install AKOS or set AKOS_BIN.", file=sys.stderr)
        return 1
    try:
        with tempfile.TemporaryDirectory(prefix="akos-guard-") as tmp:
            scan_root = Path(tmp).resolve()
            scanned = copy_for_scan(edited, cwd, scan_root)
            findings = blocking_findings(akos, scan_root, scanned)
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f"AKOS guard: the check did not complete ({exc}); this is not a clean result.",
              file=sys.stderr)
        return 1
    if not findings:
        return 0
    print(report(findings, edited), file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.stdin.read()))
