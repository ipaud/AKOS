# 0001. Load external rule roots through the core runner

- Status: Accepted
- Date: 2026-12-10

## Context

Optional extensions (the first is a design-engineering kit) want to ship executable detectors without moving them into AKOS. Rule discovery was hard-wired to `$AKOS_HOME/rules`, so an extension had two bad options: copy its detectors into AKOS, which mixes optional, opinionated heuristics into a public core and couples their release cycles, or run its own scanner, which forks suppression, severity, exit codes and review intake into a second, incompatible engine.

## Decision

`rules/runner.py` and `benchmarks/runners/run.py` accept `--rules-root PATH` (repeatable). A root carries `rule-root.yaml` (`schema_version`, `name`, `id_prefix`, `akos_rule_contract`) and `rules/<domain>/*.yaml|.py` in the existing v1 contract. External rules run through the same runner. Contract details: [`docs/contracts/external-rule-root.md`](../contracts/external-rule-root.md). `akos rules contract` exposes the supported contract for feature detection.

Guards: explicit flag only (never env, config or disk search, because detectors are code); mandatory id prefix; any duplicate id fails closed; external rules may only target project source; detectors may not resolve outside their root.

## Consequences

- One engine: suppression (`akos:allow`), profile severity, the Level B cap, budgets, exit codes, JSON shape, review merge and `akos history` apply to extension findings unchanged.
- AKOS stays free of extension-specific code and knowledge; no pack is added, so the source intake gate is not involved.
- A root's code runs with the user's privileges. The trust decision is the user's, made per invocation.
- `akos_rule_contract` must be bumped if the detector or registry contract changes incompatibly; extensions then fall back to their own standalone mode instead of misreading results.
- Without the flag, behaviour is unchanged; the existing 33 benchmark cases and the self-scan gate still cover it.
