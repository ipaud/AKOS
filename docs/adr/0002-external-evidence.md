# 0002. Attach external observations to findings, never re-score them

- Status: Accepted
- Date: 2026-12-11

## Context

Level B rules are heuristics over text, so text alone cannot prove what renders or runs. An extension that renders the page, such as the design kit from ADR 0001, can observe whether a flagged problem shows up. Until now its observations reached a review only through that extension's own prompts. The review pipeline could not see them as data: it could not cite them or show which tool produced them.

## Decision

`akos rules run --evidence FILE` reads a JSON file in the external evidence contract ([`docs/contracts/external-evidence.md`](../contracts/external-evidence.md)). It attaches each entry to the finding with the same rule id, path and line as `observed`, and adds a `summary.observed` count. The vocabulary is fixed: `matched`, `reproduced`, `not_reproduced`, `untested`. `akos rules contract` reports `evidence_contract` for feature detection.

The guards:

- The file is read only from the explicit flag.
- The whole file is validated, and a file that fails is refused rather than partly read.
- Text is cut and stripped of control characters.
- The attachment never touches severity, level, blocking, status or exit code.

## Consequences

- An observation becomes evidence a review can cite and a reader can trace to its `source`. Severity still comes from the rule and the profile alone, so a forged or stale file cannot hide or escalate a finding.
- `not_reproduced` is not a dismissal. Only a lens or a person, reading the evidence, can decide that a finding does not apply.
- AKOS stays free of extension-specific code: any tool can write the file, and extensions keep their own formats in extra keys.
- Without the flag, the output is unchanged.
