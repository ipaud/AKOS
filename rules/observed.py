"""Observed evidence: attach outside observations to findings (`--evidence FILE`).

Contract: docs/contracts/external-evidence.md. An extension (for example a tool
that renders the page) writes what it observed per finding; the runner attaches
it as `observed` to the finding with the same rule id, path and line. The file
is data, never code, and it is untrusted: it is validated, its text is cut and
stripped of control characters, and a file that does not fit the contract fails
the run instead of being half-read. It annotates; it never changes a severity,
a blocking flag, the scan status or the exit code.
"""

from __future__ import annotations

import json
from pathlib import Path, PurePosixPath

EVIDENCE_CONTRACT = 1
STATUSES = ("matched", "reproduced", "not_reproduced", "untested")
MAX_BYTES = 10 * 1024 * 1024
MAX_ENTRIES = 10_000
MAX_TEXT = 500
MAX_SOURCE = 100


class EvidenceError(Exception):
    """The evidence file is missing, unreadable or outside the contract."""


def _text(value: object, limit: int = MAX_TEXT) -> str:
    # Printable characters only: the text reaches terminals and Markdown.
    if not isinstance(value, str):
        return ""
    return "".join(ch for ch in value[:limit] if ch.isprintable())


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _key_path(raw: str) -> str:
    return str(PurePosixPath(raw.replace("\\", "/")))


def _entry(index: int, item: object) -> tuple[tuple[str, str, int], dict]:
    where = f"findings[{index}]"
    if not isinstance(item, dict):
        raise EvidenceError(f"{where} must be an object")
    rule_id, path, line, status = (item.get(k) for k in ("rule_id", "path", "line", "status"))
    if not isinstance(rule_id, str) or not rule_id:
        raise EvidenceError(f"{where}.rule_id must be a non-empty string")
    if not isinstance(path, str) or not path:
        raise EvidenceError(f"{where}.path must be a non-empty string")
    if not _is_int(line) or line < 1:
        raise EvidenceError(f"{where}.line must be a positive integer")
    if status not in STATUSES:
        raise EvidenceError(f"{where}.status must be one of {', '.join(STATUSES)}")
    if "stale" in item and not isinstance(item["stale"], bool):
        raise EvidenceError(f"{where}.stale must be boolean")
    if "reason" in item and not isinstance(item["reason"], str):
        raise EvidenceError(f"{where}.reason must be a string")
    observed = {"status": status, "reason": _text(item.get("reason")), "stale": item.get("stale", False)}
    return (rule_id, _key_path(path), line), observed


def load(raw: str | Path) -> dict:
    """Read and validate an evidence file; raise EvidenceError on anything else."""
    path = Path(raw)
    try:
        if not path.is_file():
            raise EvidenceError(f"evidence file not found: {raw}")
        with path.open("rb") as fh:
            blob = fh.read(MAX_BYTES + 1)  # bounded even if the file grows after is_file()
        if len(blob) > MAX_BYTES:
            raise EvidenceError(f"evidence file over {MAX_BYTES // (1024 * 1024)} MB: {raw}")
        data = json.loads(blob.decode("utf-8"))
    except EvidenceError:
        raise
    except (OSError, UnicodeDecodeError, ValueError, RecursionError, MemoryError) as exc:
        raise EvidenceError(f"evidence file unreadable ({type(exc).__name__}): {raw}") from None
    if not isinstance(data, dict):
        raise EvidenceError("evidence file must hold a JSON object")
    contract = data.get("akos_evidence_contract")
    if not _is_int(contract) or contract != EVIDENCE_CONTRACT:
        raise EvidenceError(f"akos_evidence_contract {contract!r} not supported "
                            f"(this AKOS speaks {EVIDENCE_CONTRACT})")
    source = _text(data.get("source"), MAX_SOURCE)
    if not source:
        raise EvidenceError("source must be a non-empty string")
    entries = data.get("findings")
    if not isinstance(entries, list):
        raise EvidenceError("findings must be a list")
    if len(entries) > MAX_ENTRIES:
        raise EvidenceError(f"findings holds {len(entries)} entries; the limit is {MAX_ENTRIES}")
    index: dict[tuple[str, str, int], dict] = {}
    for i, item in enumerate(entries):
        key, observed = _entry(i, item)
        index.setdefault(key, observed)  # first entry for a finding wins
    return {"source": source, "provenance": _text(data.get("provenance")), "index": index}


def _finding_key(finding: dict, target_dir: Path) -> tuple[str, str, int]:
    ev = finding["evidence"][0]
    path = Path(ev["path"])
    try:
        rel = path.resolve().relative_to(target_dir.resolve()).as_posix()
    except ValueError:
        rel = path.as_posix()
    return finding["rule_id"], _key_path(rel), ev["line_start"]


def attach(findings: list[dict], evidence: dict, target_dir: Path) -> tuple[list[dict], dict]:
    """New findings with `observed` where an entry matches, plus a summary."""
    out, used, stale, attached = [], set(), 0, 0
    for finding in findings:
        key = _finding_key(finding, target_dir)
        hit = evidence["index"].get(key)
        if hit is None:
            out.append(finding)
            continue
        used.add(key)
        attached += 1
        stale += hit["stale"]
        out.append({**finding, "observed": {"source": evidence["source"], **hit}})
    summary = {
        "source": evidence["source"],
        "provenance": evidence["provenance"],
        "entries": len(evidence["index"]),
        "attached": attached,
        "unmatched": len(evidence["index"]) - len(used),
        "stale": stale,
    }
    return out, summary
