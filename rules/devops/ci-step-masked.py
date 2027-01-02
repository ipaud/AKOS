"""Detector for CI_STEP_MASKED.

A check that cannot fail is not a check. Three shapes, all line-level:

- `cmd || true`, `|| :`, `|| exit 0`, `|| echo ...` in a CI workflow or a
  package.json script: the failure is replaced by a success.
- `continue-on-error: true` on a workflow step.
- `git commit|push|merge --no-verify` in a workflow, package.json, shell
  script or Makefile: the hooks are skipped (MEDIUM, a bypass and not a mask).

Masking is a defect when it hides a gate, not when it marks a step as
informational. A step whose name or comments say it is advisory is left alone,
and so is a fallback after a command whose non-zero exit is not a failure
(`grep` finding nothing, `rm` of a file that is already gone).

The `||` shapes are only checked in CI files and package.json: in a general
shell script `|| true` is too often a legitimate idiom to report at HIGH.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from io_utils import read_text_file  # noqa: E402

FALLBACK_RE = re.compile(r"""\|\|\s*(?:true\b|:(?=\s|$|["'])|exit\s+0\b|echo\b)""")
CONTINUE_RE = re.compile(r"^\s*(?:-\s+)?continue-on-error:\s*true\b")
NO_VERIFY_RE = re.compile(r"\bgit\b[^\n|;&]*\b(?:commit|push|merge)\b[^\n|;&]*\s--no-verify\b")
ADVISORY_RE = re.compile(
    r"\b(advisory|optional|informational|non-blocking|best[- ]effort|allowed? to fail|may fail)\b",
    re.IGNORECASE,
)
STEP_START_RE = re.compile(r"^\s*-\s+\w[\w-]*:")
COMMAND_SPLIT_RE = re.compile(r"&&|;|\|")

# Commands whose non-zero exit usually means "nothing to do", not "broken".
# ponytail: a fixed list; widen it only when a real repository shows a miss.
BENIGN_COMMANDS = {
    "grep", "egrep", "fgrep", "rg", "rm", "rmdir", "kill", "pkill", "killall",
    "mkdir", "which", "command", "type", "test", "[", "[[", "ls", "diff",
}
BENIGN_DOCKER = {"rm", "stop", "kill", "rmi"}
MAX_STEP_LINES = 40


def _is_ci_file(path: Path) -> bool:
    return path.suffix in {".yml", ".yaml"} or path.name == "package.json"


def _last_command(before: str) -> list[str]:
    """Words of the command whose exit status the `||` replaces."""
    segment = COMMAND_SPLIT_RE.split(before)[-1]
    # Drop a YAML `run:` / `- ` prefix or a package.json `"name": "` prefix.
    segment = re.sub(r"""^.*?(?:\brun:|":\s*")""", "", segment)
    return segment.strip(" \t-\"'").split()


def _is_benign(before: str) -> bool:
    # A fallback inside $( ... ) supplies a default value, it does not hide a step.
    if before.count("$(") > before.count(")"):
        return True
    words = _last_command(before)
    if not words:
        return False
    if words[0] in BENIGN_COMMANDS:
        return True
    return words[0] == "docker" and len(words) > 1 and words[1] in BENIGN_DOCKER


def _step_is_advisory(lines: list[str], index: int) -> bool:
    """True when the step holding line `index` declares itself advisory."""
    start = index
    while start > 0 and index - start < MAX_STEP_LINES and not STEP_START_RE.match(lines[start]):
        start -= 1
    return any(ADVISORY_RE.search(line) for line in lines[start : index + 1])


def run(files: list[Path]) -> list[dict]:
    findings = []
    for path in files:
        lines = read_text_file(path).split("\n")
        ci_file = _is_ci_file(path)
        for index, line in enumerate(lines):
            if line.lstrip().startswith("#"):
                continue
            match = None
            extra: dict = {}
            if ci_file:
                match = CONTINUE_RE.search(line)
                if not match:
                    fallback = FALLBACK_RE.search(line)
                    if fallback and not _is_benign(line[: fallback.start()]):
                        match = fallback
                if match and _step_is_advisory(lines, index):
                    match = None
            if not match:
                match = NO_VERIFY_RE.search(line)
                if match:
                    extra = {
                        "severity_override": "MEDIUM",
                        "detail": "This git command skips the repository's hooks with --no-verify, "
                                  "so the checks they run never see the change. Remove the flag, or "
                                  "run the same checks explicitly before it.",
                    }
            if not match:
                continue
            findings.append({
                "evidence": [{"path": str(path), "line_start": index + 1, "line_end": index + 1,
                              "snippet": match.group(0).strip()}],
                **extra,
            })
    return findings
