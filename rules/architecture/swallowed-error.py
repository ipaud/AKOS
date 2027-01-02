"""Detector for SWALLOWED_ERROR.

Text shapes where an error is caught and then discarded:

- JS/TS: `catch (e) {}` or `catch {}` with an empty body.
- JS/TS: `.catch(() => {})` and `.catch(() => [])`: a promise rejection
  dropped, or turned into data that looks like an empty result.
- Python: a bare `except:` or `except Exception` / `BaseException` whose
  whole body is `pass` or `...`.

Level B: whether discarding is wrong depends on intent the text cannot show.
A handler that carries a comment, inside it or at the end of its line, is
read as a stated decision and left alone.
In Python a named narrow exception with `pass` is one too (`except
FileNotFoundError: pass` after an unlink): reporting every such handler gave
23 findings on AKOS's own code, all best-effort cleanup.

Narrowed after running on real repositories. `.catch(() => null)` and
`.catch(() => false)` were dropped: the caller almost always tests the value
(`isVisible().catch(() => false)`). A fallback after `.json()` or `.text()` is
skipped: the response status was already read, and only the body parse is
optional. Bundler output (`*dist*/`, `*.min.js`) is skipped as generated code.

ponytail: regex on raw text, so a swallow written inside a string or a
commented-out block is reported too. Move to a tokenizer if that shows up in
a real repository.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from io_utils import read_text_file  # noqa: E402

JS_EMPTY_CATCH_RE = re.compile(r"\bcatch\s*(?:\([^)]*\))?\s*\{\s*\}")
JS_PROMISE_SWALLOW_RE = re.compile(
    r"(?<!\.json\(\))(?<!\.text\(\))\.catch\(\s*(?:\(\s*\w*\s*\)|\w+)\s*=>\s*(?:\{\s*\}|\[\s*\])\s*\)"
)
JS_TRAILING_COMMENT_RE = re.compile(r"[^\n]*//")
PY_EXCEPT_PASS_RE = re.compile(
    r"^[ \t]*except\b(?P<types>[^\n:#]*):[ \t]*(?:\n[ \t]*)?(?:pass|\.\.\.)[ \t]*$",
    re.MULTILINE,
)
PY_BROAD_RE = re.compile(r"\b(Exception|BaseException)\b")


def _is_generated(path: Path) -> bool:
    return path.name.endswith(".min.js") or any(part.endswith("dist") for part in path.parts[:-1])


def _js_matches(text: str) -> list[re.Match]:
    found = [*JS_EMPTY_CATCH_RE.finditer(text), *JS_PROMISE_SWALLOW_RE.finditer(text)]
    return [m for m in found if not JS_TRAILING_COMMENT_RE.match(text, m.end())]


def _python_matches(text: str) -> list[re.Match]:
    return [
        m for m in PY_EXCEPT_PASS_RE.finditer(text)
        if not m.group("types").strip() or PY_BROAD_RE.search(m.group("types"))
    ]


def run(files: list[Path]) -> list[dict]:
    findings = []
    for path in files:
        if _is_generated(path):
            continue
        text = read_text_file(path)
        matches = _python_matches(text) if path.suffix == ".py" else _js_matches(text)
        for m in sorted(matches, key=lambda found: found.start()):
            line_start = text.count("\n", 0, m.start()) + 1
            line_end = text.count("\n", 0, m.end()) + 1
            findings.append({
                "evidence": [{"path": str(path), "line_start": line_start, "line_end": line_end,
                              "snippet": " ".join(m.group(0).split())}],
            })
    return findings
