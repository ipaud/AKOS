# Benchmarks

Reproducible regression tests for the executable rules (`rules/`). Each case is a small synthetic project (`fixture/`) plus an `expected.yaml` stating which findings must and must not appear.

## Structure

```
benchmarks/manifest.yaml           # the case list
benchmarks/cases/<id>/fixture/     # a synthetic mini-project — the input
benchmarks/cases/<id>/expected.yaml
benchmarks/runners/run.py          # the harness
benchmarks/providers/              # Level C (LLM-assisted) provider interface
```

## Running

```bash
akos benchmark list
akos benchmark run
akos benchmark run --case supabase-rls-basic
akos benchmark run --domain security
akos benchmark run --format json
```

Exit codes: `0` all cases pass, `1` setup error, `2` at least one case failed. No `--update-baseline` exists because there is no stored baseline to drift — every run recomputes recall/precision fresh against the manifest's cases.

## What's covered

38 cases across the 11 project-source rules in `rules/`: for every Level A/B rule, at least one true-positive case and at least one true-negative (the realistic near-miss that shouldn't fire — a suppressed policy, an anon JWT, a guarded destructive statement, a project that never adopted a migration convention). Two Level C cases exercise the mock-provider plumbing end to end. Credential-shape cases keep placeholders in version control and materialize them only inside the harness's temporary copy. `PACK_EXPIRED` is an AKOS-packs rule and uses a unit test instead of a project-source benchmark.

`PACK_EXPIRED` (the one rule that scans AKOS's own `packs/` rather than a target project) is intentionally **not** a benchmark case here — it's exercised by a unit test in `tests/unit/` instead, since fixturing "AKOS's own repo root" cleanly would need the harness to monkeypatch the rule module's `AKOS_HOME`, adding real complexity for one rule already covered elsewhere. Not a silent gap: stated here, and in `docs/benchmarks/overview.md`.

## Recall/precision — read the caveat

The printed recall/precision is computed **only** over this benchmark's curated `must_detect`/`must_not_detect` corpus — it is a regression guard (did a change break a case that used to pass), not a statistically representative claim about detection rates on arbitrary real-world code. It gets more meaningful as the corpus grows, never more than that.

## Level C (LLM-assisted)

Optional and graded weakly on purpose — see `providers/README.md`. The default and CI-only provider is `mock`, deterministic and offline. A Level C case's `expected.yaml` has `level: C`, a `prompt`, and `must_mention: [phrase, ...]` checked against the provider's raw response text via simple substring match. This is explicitly not a rigorous grading method — it exists to prove the plumbing works end to end, not to claim semantic understanding.

## Two kinds of case

**Synthetic** (28) — written alongside the detectors, from the rule's own description. They are a regression guard: they catch a detector that stops doing what it did yesterday.

**Real-shape** (7, prefixed `real-`) — copied from actual repositories, and every one is a false positive that shipped. They exist because the synthetic corpus reported **precision 100%** while three real repositories each produced a distinct set of wrong findings the corpus could not contain. A corpus written by the same process that wrote the detectors cannot surface a failure mode its author did not already have in mind; these were added the only way that gap closes, by running the rules on code nobody wrote them against.

Six of the seven are `must_not_detect` cases. The seventh, `real-rls-dynamic-loop-gap`, is the anti-amnesty pair for `real-rls-dynamic-loop`: a table created outside the dynamic loop's array must still be reported, so the fix for the false positive cannot become a blanket pass.

## Adding a case

1. Pick the rule (or Level C behavior) you're covering.
2. `benchmarks/cases/<id>/fixture/` — the smallest synthetic project that exercises it. Invented content only, never real secrets or real project code.
3. `expected.yaml` — `case_id`, `domain`, `level`, `rules_under_test`, `must_detect`, `must_not_detect` (or `prompt` + `must_mention` for Level C).
4. Add the case to `benchmarks/manifest.yaml`.
5. Run `akos benchmark run --case <id>` and confirm it passes — then deliberately break the detector and confirm the case fails, so you know the case is actually testing something.

   **This suite has not been fully verified that way, despite an earlier version of this file claiming it had.** What was actually done when the suite shipped: one case (`supabase-rls-basic`) was sabotage-verified, and the claim was generalized to all 21 without being tested. A later audit sabotaged the whole engine and established that the 19 deterministic cases do go red — so they are live — but it also found that **the 2 Level C cases cannot fail**: their `must_mention` phrases appear in their own `prompt`, the mock echoes the prompt back, and the assertion checks the echo. Removing the fixture entirely still passes. Treat a case as unverified until you have personally watched it go red.

## Reports

`akos benchmark run --format json` writes structured output to stdout. `report.md`/`report.json` (if generated by `akos benchmark run > benchmarks/report.md`) are gitignored — regenerate, don't commit.
