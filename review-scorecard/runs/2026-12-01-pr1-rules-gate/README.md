# Example run: PR #1 with a rules file and a gate file (2026-12-01)

A headless `/review-scorecard` run on a 12-file, 2,241-line pull request, with custom review rules and an 8/10 gate passed in as files.

## Files in this folder

| File | What it is |
|---|---|
| `custom-rules.md` | The `--rules` file used: what counts as High, a 5-nit cap, paths to skip, checks to always run |
| `gate-rules.md` | The `--gate` file used: PASS only if every category scores 8/10 or higher |
| `scorecard.md` | The report the run produced (local paths shortened) |
| `trace.md` | Every step of the run, made from its log with `../../scripts/trace.py` |

The raw logs (`run.jsonl`, `debug.log`) aren't included: they contain the reviewed code and local paths.

## The command

```bash
claude -p "/review-scorecard 1 --rules custom-rules.md --gate gate-rules.md" \
  --allowedTools Skill Read Grep Glob Write Agent \
    "Bash(git diff:*)" "Bash(git log:*)" "Bash(git merge-base:*)" "Bash(git status:*)" \
    "Bash(git symbolic-ref:*)" "Bash(git rev-parse:*)" "Bash(git show:*)" \
    "Bash(gh pr diff:*)" "Bash(gh pr view:*)" "Bash(node --check:*)" "Bash(bash -n:*)" "Bash(mkdir:*)" \
  --output-format stream-json --verbose \
  --debug-file debug.log \
  < /dev/null > run.jsonl
```

`scripts/run-with-logs.sh` does the same and keeps all the logs for you.

## Result

| | |
|---|---|
| Model | Haiku 5.5 (the default for headless runs on this machine) |
| Time / cost | 5 min 36 s · $0.22 · 22 turns · 0 permission denials |
| Overall | **7.6 / 10** |
| Verdict | **`VERDICT: GATING_REQUIRED`** |

| Category | Score /10 |
|---|---|
| Syntax errors | 10 |
| Code smells | 10 |
| Compliance violations | 2 |
| Bugs | 7 |
| Logical errors | 8 |
| Performance bottlenecks | 10 |
| Intent inconsistencies | 8 |
| Security vulnerabilities | 10 |

Why it was gated:
- **Always-on rule (any High issue):** COMP-1, an age gate that can be skipped; BUG-1, an endless loading screen.
- **Gate file (every category 8+):** Compliance 2 and Bugs 7 are below 8.

How the rules file shows up in the report: a 6th Low finding was dropped by the 5-nit cap, a finding about a skipped path was dropped, and only issues on the file's "High" list were rated High. The report names its gate source: `Gate: gate-rules.md (the --gate file)`.

Scores vary by model. An earlier Opus run on the same PR, with the same rules but no gate file, scored 6.5 and found more issues. Compare runs only when they use the same model.

## How the run spawned and ran

```
claude -p  (headless session · Haiku · 86 tools · permission mode "auto")
├─ 1–2   Read the --rules and --gate files            (flags are read first)
├─ 3–5   Bash: default branch, gh pr view, save the diff
├─ 6     Skill: code-review 1  ──► spawns a FORKED AGENT (general-purpose, depth 1)
│          ├─ Bash: fetch the PR diff
│          ├─ Grep: diff headers, risky patterns, rule keywords
│          ├─ Read: 10 slices of the saved diff
│          └─ returns 10 findings to the main session
├─ 21–32 Bash: own pass: verify each finding against the code
├─ 33–35 Bash: tool checks: syntax, JSON, doctype, secrets, rule files
└─ writes the report; last line "VERDICT: GATING_REQUIRED"
```

`/code-review` runs as a separate agent with its own context; only its findings come back. In `run.jsonl` its steps carry a `parent_tool_use_id`, which is how `trace.py` marks them with `↳`.

## What the debug log showed

```
Ignoring dangerous permission Agent(*) from cliArg (bypasses classifier)
Ignoring dangerous permission Bash(node --check:*) from cliArg (bypasses classifier)
Ignoring dangerous permission Bash(bash -n:*) from cliArg (bypasses classifier)
```

In permission mode "auto", Claude Code drops `--allowedTools` entries that would let a command skip its safety checker. Those calls go through the checker instead. Here they were all approved. For a CI gate, the allowlist isn't the only thing deciding what runs.
