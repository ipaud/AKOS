# AKOS guard for Claude Code

Checks each file Claude edits against the AKOS security floor and tells Claude when it fails.
It runs three detectors, the ones no in-source comment can waive:

- `SECRET_IN_SOURCE`: a live credential in the file.
- `SERVICE_ROLE_IN_CLIENT`: a Supabase `service_role` key reachable from client code.
- `SUPABASE_RLS_DISABLED`: a table created with no row level security.

Only blocking findings are reported. Claude gets the rule, the line and the fix, and is expected
to fix it or tell you why it stands. The guard never approves, denies or changes an edit.

It is optional and separate from the `akos` plugin: the skills advise, this enforces.

```text
/plugin marketplace add ipaud/AKOS
/plugin install akos-guard@akos
```

From a checkout, link it instead, then start a new conversation:

```bash
ln -s ~/DEV/AKOS/mods/akos-guard ~/.claude/skills/akos-guard
```

## What it needs

- The `akos` command on `PATH` (or `AKOS_BIN` pointing at it). Without it the guard says so on
  every edit: a check that did not run is not a clean result.
- Python 3. Set `AKOS_PYTHON_BIN` to pick the interpreter, as for the `akos` CLI.

## Limits

- It scans the edited file alone, in a temporary copy, so each edit costs a fraction of a second.
  A migration is scanned together with the other `.sql` files in its folder, because a table
  created in one file can be secured in another.
- A file git ignores is skipped: a key in `.env` is where it belongs.
- It sees edits made with Claude's file tools, not files changed by a shell command.
- The other detectors, and everything that needs judgement, still belong to `akos-review`.
