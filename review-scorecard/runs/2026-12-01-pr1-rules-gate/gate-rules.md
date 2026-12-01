# Gate rules

<!--
Copy this file into your repo (for example .review/gate-rules.md), edit it, and pass it in:
  /review-scorecard 12 --gate .review/gate-rules.md
It replaces the skill's default thresholds (Security, Bugs or Compliance below 6, or Overall below 7.0).
These three rules always apply as well and can't be turned off:
  any High issue, a changed file that fails its syntax check, or a secret in the added lines.
The report ends with exactly one line: VERDICT: PASS or VERDICT: GATING_REQUIRED
-->

## Gate
PASS only if every scored category is 8/10 or higher (ignore N/A categories).
Any category below 8 means GATING_REQUIRED.
