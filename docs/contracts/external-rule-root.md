# Contract: external rule root

An **external rule root** is a directory outside AKOS that ships executable rules in the same v1 rule contract as `rules/` (see [`docs/rules/authoring-rules.md`](../rules/authoring-rules.md)). AKOS loads it only when asked, and runs its rules through the same runner: one suppression syntax, one severity and profile mapping, one exit-code policy, one JSON shape, one Review Summary.

Decision record: [ADR 0001](../adr/0001-external-rule-roots.md).

## Trust

A rule root's detectors are Python that runs with the scanner's privileges. AKOS therefore loads a root **only from an explicit `--rules-root PATH` flag**. It never reads one from an environment variable, from `.akos/config.md` (which is untrusted project data), or by searching the disk. Pass only roots you would also install as a plugin.

## Layout

```
<root>/
├── rule-root.yaml
└── rules/<domain>/<RULE_ID>.yaml + <rule-id>.py
```

`rule-root.yaml` carries exactly these keys:

| Key | Value |
|---|---|
| `schema_version` | `1` |
| `name` | kebab-case name, used in error paths (`<name>:rules/...`) |
| `id_prefix` | `^[A-Z][A-Z0-9]*_$`, e.g. `DK_`. Every rule id in the root must start with it |
| `akos_rule_contract` | the contract version the root was written for. This AKOS speaks `1` |

Each registry is validated by `rules/rule_schema.py` exactly like a core rule, and `detector` is resolved relative to the root.

## What fails, and how

| Condition | Result |
|---|---|
| Root missing, not a directory, no `rule-root.yaml`, wrong keys, unsupported `akos_rule_contract`, or the AKOS repo itself | usage error, exit 1 |
| Rule id without the root's `id_prefix` | discovery `ExecutionError`, scan incomplete, exit 1 |
| Rule id already loaded (core or an earlier root) | discovery `ExecutionError`: nothing may shadow a loaded rule |
| `applies_to.target` other than `project-source` | discovery `ExecutionError`: external rules never scan AKOS itself |
| Detector that resolves (e.g. by symlink) outside its root | discovery `ExecutionError` |
| Detector raises, is missing, or has no `run()` | `ExecutionError`, as for core rules |

Without `--rules-root`, discovery is unchanged: only `$AKOS_HOME/rules` is loaded.

## Commands

```bash
akos rules contract                                  # {"akos_version", "rule_contract", "rule_roots"}
akos rules run <dir> --rules-root <root> [--domain D] [--format json]
akos benchmark run --root <root>/benchmarks --rules-root <root>
```

`akos rules contract` is the compatibility probe for extensions: an extension checks `rule_contract` (feature detection), not the AKOS version string. An AKOS without the subcommand predates rule roots.

The benchmark `--root` directory has the same layout as `benchmarks/` (`manifest.yaml`, `cases/<id>/{fixture/, expected.yaml}`).
