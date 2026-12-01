# How to run review-scorecard, step by step

## Before you start (once)
1. Install Claude Code and sign in: run `claude` in a terminal and complete the login.
2. For GitHub PR numbers, install and sign in to the GitHub CLI:
   - macOS: `brew install gh`
   - then `gh auth login` (choose GitHub.com, HTTPS, log in with a browser)
   - check with `gh auth status`
3. Install the skill for every repo:
   ```bash
   mkdir -p ~/.claude/skills/review-scorecard
   cp SKILL.md README.md REVIEW.md.example ~/.claude/skills/review-scorecard/
   ```
   Or for one repo only, copy the folder to `<repo>/.claude/skills/review-scorecard/`.

## Run a review on a PR (interactive)
1. Open a terminal in the repo folder: `cd ~/your-repo`
2. Start Claude Code: `claude`
3. Type `/review-scorecard 12` (replace 12 with the PR number) and press Enter.
4. Wait for the scorecard. The last line is `VERDICT: PASS` or `VERDICT: GATING_REQUIRED`.

Other targets: `/review-scorecard` (current branch), `/review-scorecard feature/x` (a branch), `/review-scorecard --staged` (before committing), `/review-scorecard high 12` (deeper review).

## Run a review on a PR (headless, saved to a file)
From the repo folder, in a plain terminal:
```bash
claude -p "/review-scorecard 12" --model haiku --max-turns 60 \
  --allowedTools "Skill" "Read" "Grep" "Glob" "Write" \
    "Bash(git diff:*)" "Bash(git log:*)" "Bash(git symbolic-ref:*)" "Bash(git rev-parse:*)" \
    "Bash(gh pr diff:*)" "Bash(gh pr view:*)" \
    "Bash(node --check:*)" "Bash(python3:*)" "Bash(bash -n:*)" \
  > scorecard.md
```
- Takes about 5 minutes with `haiku`. The terminal stays quiet until it finishes.
- Read the result: `cat scorecard.md`
- Check the verdict: `tail -n 1 scorecard.md`

## Add repo rules (optional, once per repo)
1. Copy the template: `cp .claude/skills/review-scorecard/REVIEW.md.example REVIEW.md`
2. Edit `REVIEW.md` for your repo. Start from the real example in this folder if your repo follows similar rules.
3. Commit it so the team uses the same rules: `git add REVIEW.md && git commit -m "Add review rules"`

## Change the gate
Edit the `## Gate` section of `REVIEW.md`:
- `Security, Bugs, Compliance minimum` (default 6)
- `Overall minimum` (default 7.0)
Rules that always apply, whatever the file says: any High issue, a syntax failure, or a secret in added lines.

## Use the verdict in CI
```bash
claude -p "/review-scorecard $PR_NUMBER" --model haiku --max-turns 60 \
  --allowedTools "Skill" "Read" "Grep" "Glob" "Write" \
    "Bash(git diff:*)" "Bash(git log:*)" "Bash(git symbolic-ref:*)" "Bash(git rev-parse:*)" \
    "Bash(gh pr diff:*)" "Bash(gh pr view:*)" \
    "Bash(node --check:*)" "Bash(python3:*)" "Bash(bash -n:*)" > scorecard.md
tail -n 1 scorecard.md | grep -qx "VERDICT: PASS" || { echo "Review gate: GATING_REQUIRED"; exit 1; }
```
A run that fails or is cut off has no verdict line, so the job fails too.

## See the logs of any run
1. Run the review with the logging script, from the repo you want to review:
   ```bash
   ~/.claude/skills/review-scorecard/scripts/run-with-logs.sh 12 --rules .review/custom-rules.md --gate .review/gate-rules.md
   ```
   Put `MODEL=haiku` or `MODEL=opus` in front to pick the model.
2. Open the folder it prints, `review-runs/<timestamp>/`:
   - `trace.txt`: every step in order. Steps marked `↳` ran inside the `/code-review` agent. Time, turns, cost, permission denials and the verdict are at the end.
   - `run.jsonl`: the full step-by-step log, one JSON line per event.
   - `debug.log`: Claude Code's internal log: startup, permissions, skill loading, MCP and API calls.
   - `scorecard.md`: the report.
3. To read a saved run again: `python3 ~/.claude/skills/review-scorecard/scripts/trace.py review-runs/<timestamp>/run.jsonl`
4. Runs started without the script are still saved by Claude Code:
   - The newest run: `ls -t ~/.claude/projects/<repo-path-with-dashes>/*.jsonl | head -1`. The folder name is the repo's full path with `/` replaced by `-`.
   - The `/code-review` agent's own log: `<session-id>/subagents/agent-*.jsonl`, with a `.meta.json` giving its type and model.
5. Things worth checking in `debug.log`:
   - `grep -i "permission" debug.log`: which `--allowedTools` entries were applied or ignored. In permission mode "auto", entries that would skip the safety checker (such as `Agent` or `Bash(node --check:*)`) are ignored, and those calls go through the checker instead.
   - `grep -i "skills" debug.log`: which skill folders were loaded.

The logs contain your code and diffs. Add `review-runs/` to `.gitignore` and don't share them publicly.

## Troubleshooting
- **Silent for minutes:** normal with `claude -p`. Use `haiku` for speed.
- **"Nothing to review":** the branch matches the default branch and nothing is uncommitted. Give a PR number instead.
- **A check says "not run":** add the tool to `--allowedTools`.
- **Fails at the PR step:** `gh` is not installed or signed in. Run `gh auth login`.
- **Command not found in Claude Code:** check the file is at `~/.claude/skills/review-scorecard/SKILL.md`, then start a new session.
