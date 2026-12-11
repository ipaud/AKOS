# Contract: external evidence

**External evidence** is a JSON file in which a tool outside AKOS records what it *observed* about findings, for example by rendering the page a static rule flagged. `akos rules run --evidence FILE` attaches each observation to the finding it names, as `observed`. The file only adds annotations. It never changes a severity, a level, a blocking flag, the scan status or the exit code.

Decision record: [ADR 0002](../adr/0002-external-evidence.md).

## Trust

The file is data, not code, and it is untrusted: anyone who can write the project folder can write it. AKOS therefore:

- reads it only from the explicit `--evidence FILE` flag;
- validates every entry against this contract, and refuses the whole file rather than reading part of it;
- cuts its text and strips control characters before printing it.

Every annotation names its `source`, so a reader can see which tool made it and decide how much to trust it.

## File

```json
{
  "akos_evidence_contract": 1,
  "source": "ipaud-design-kit lab",
  "provenance": "unsigned local files under .ipaud/lab/",
  "findings": [
    {"rule_id": "DK_TINY_TEXT", "path": "src/app.css", "line": 12,
     "status": "matched", "reason": "tiny-text failed 2 of 3 times", "stale": false}
  ]
}
```

| Key | Value |
|---|---|
| `akos_evidence_contract` | integer, `1` |
| `source` | non-empty string, the tool that observed (cut to 100 characters) |
| `provenance` | optional string: where the observations come from and how far to trust them |
| `findings` | list, at most 10,000 entries |
| `findings[].rule_id` | the finding's rule id |
| `findings[].path` | the file, relative to the directory `akos rules run` scans |
| `findings[].line` | the finding's first evidence line (`line_start`), a positive integer |
| `findings[].status` | `matched`, `reproduced`, `not_reproduced` or `untested` |
| `findings[].reason` | optional string, cut to 500 characters |
| `findings[].stale` | optional boolean: the file changed after the observation |

Other keys are allowed and ignored, so an extension can keep its own richer format in the same file. When several entries name the same finding, the first one counts; one entry annotates every finding of the run with that rule, path and line. Paths are compared after turning backslashes into slashes and dropping `./`; `..` is not resolved, so such an entry simply matches nothing. The file may be at most 10 MB.

| Status | Means |
|---|---|
| `matched` | the observation failed, and the tool tied the failure to this finding |
| `reproduced` | the rule's failure was observed, but not tied to this finding |
| `not_reproduced` | the observation ran and passed where it looked; it does not clear the finding |
| `untested` | nothing observed this finding |

## Output

Each matching finding gains `"observed": {"source", "status", "reason", "stale"}`. When the flag is given, `summary.observed` reports `source`, `provenance`, `entries`, `attached` (the findings annotated), `unmatched` (entries that named no finding of this run) and `stale`. A high `unmatched` count usually means the code moved since the observation, or the scan ran on a different directory.

## What fails, and how

| Condition | Result |
|---|---|
| File missing, unreadable, not JSON, over 10 MB, or not an object | usage error, exit 1, before scanning |
| `akos_evidence_contract` missing or not `1` (a boolean `true` is not `1`) | usage error, exit 1 |
| Missing `source`, `findings` not a list, too many entries, or any entry with a wrong type or an unknown status | usage error, exit 1 |

`akos rules contract` reports `evidence_contract` as well. An extension checks it before passing `--evidence`; an AKOS without the key predates this contract.
