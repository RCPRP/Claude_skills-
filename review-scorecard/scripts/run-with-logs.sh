#!/usr/bin/env bash
# Run /review-scorecard headless and keep every log, so you can see what happened inside the run.
#
# Usage (from the repo you want to review):
#   path/to/run-with-logs.sh <PR number | branch | --staged> [--rules file] [--gate file] [level]
#   MODEL=opus path/to/run-with-logs.sh 12 --gate .review/gate-rules.md
#
# Writes review-runs/<timestamp>/:
#   run.jsonl     every step as it happened (stream-json): tool calls, the /code-review agent, cost and tokens
#   debug.log     Claude Code's internal log: startup, permissions, skill loading, MCP, API calls
#   scorecard.md  the report
#   trace.txt     a readable summary of run.jsonl (from trace.py)
#   stderr.txt    warnings and errors
# Exit code: 0 only when the report ends with "VERDICT: PASS".
#
# The logs contain your code and diffs. Add review-runs/ to .gitignore and don't share them publicly.
set -euo pipefail

if [ $# -lt 1 ]; then
  sed -n '2,8p' "$0"
  exit 2
fi

HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="review-runs/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$OUT"
echo "Logs: $OUT"

claude -p "/review-scorecard $*" \
  ${MODEL:+--model "$MODEL"} \
  --allowedTools Skill Read Grep Glob Write \
    "Bash(git diff:*)" "Bash(git log:*)" "Bash(git merge-base:*)" "Bash(git status:*)" \
    "Bash(git symbolic-ref:*)" "Bash(git rev-parse:*)" "Bash(git show:*)" \
    "Bash(gh pr diff:*)" "Bash(gh pr view:*)" "Bash(node --check:*)" "Bash(bash -n:*)" \
  --output-format stream-json --verbose \
  --debug-file "$OUT/debug.log" \
  < /dev/null > "$OUT/run.jsonl" 2> "$OUT/stderr.txt" || true

python3 "$HERE/trace.py" "$OUT/run.jsonl" --report "$OUT/scorecard.md" | tee "$OUT/trace.txt" || true

[ -s "$OUT/scorecard.md" ] && [ "$(tail -n 1 "$OUT/scorecard.md")" = "VERDICT: PASS" ]
