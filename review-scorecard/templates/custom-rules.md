# Custom review rules

<!--
Copy this file into your repo (for example .review/custom-rules.md), edit it, and pass it in:
  /review-scorecard 12 --rules .review/custom-rules.md
It is treated exactly like a REVIEW.md. Where it conflicts with the repo's own REVIEW.md, this file wins.
Delete any section you don't need. Put gate thresholds in gate-rules.md, not here.
-->

## What High means here
High is only for: <list the findings that must block a merge, for example data loss,
personal data visible to the wrong user, broken sign-in or payments, a crash on the main path>.
Style, naming and refactoring suggestions are Low at most.

## Cap the nits
Report at most 5 Low findings in total. Say how many more were dropped.

## Do not report
- Generated files, lock files and vendored code
- Anything CI already enforces: lint, formatting, type errors
- <paths or kinds of finding your team doesn't want, for example docs/** prose style>

## Always check
- <a rule your team cares about, for example "every new API route has a test">
- <another rule, for example "log lines never include emails or user IDs">
