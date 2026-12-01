# Custom review rules (Connect the Dots)

## What High means here
High is only for: a user under 18 able to use the product; consent or "delete my data" that doesn't work;
a student's private data (first thoughts, notes, check scores) readable or writable by someone else;
anything that corrupts the Day-0 / Day-7 check data; a crash or hang that blocks play.
UI copy, naming, style and refactoring suggestions are Low at most.

## Cap the nits
Report at most 5 Low findings in total. Say how many more were dropped.

## Do not report
- Prose style or wording in docs/strategy/*.md and docs/state/*.md
- Hard-coded scenario content in app/prototypes/mission-01-silent-teammate/ (a superseded prototype)
- Missing build tooling, test suites or linters (this is a prototype stage repo)

## Always check
- Every value from shared data, an LLM or another user is escaped (or set with textContent) before it joins HTML
- The db access rules described in app/prototypes/missions/README.md match what the code reads and writes
- Check scores and reflections are never shown to other students
- The CLAUDE.md rules on the ~20-minute session cap and opt-in, cohort-level leaderboards
- Dates in docs are absolute (YYYY-MM-DD) and money is in INR
