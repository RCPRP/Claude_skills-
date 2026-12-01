Reviewed PR #1 "Add soft-skills mission prototypes: Mission 01 + three-mission metacognition build with Mind-Gym" (head `67c6f4f`, read via `gh api` because the branch isn't checked out): 12 files, 2,241 diff lines.

## Scorecard
| Category | Score /10 | Issues |
|---|---|---|
| Syntax errors | 10 | None |
| Code smells | 10 | None |
| Compliance violations | 2 | 1 high, 1 medium, 3 low |
| Bugs | 7 | 1 high |
| Logical errors | 8 | 2 low |
| Performance bottlenecks | 10 | None |
| Intent inconsistencies | 8 | 1 medium |
| Security vulnerabilities | 10 | None |
| **Overall** | **7.6** | |

Overall = (10·1 + 10·1 + 2·2 + 7·2 + 8·1 + 10·1 + 8·1 + 10·2) / 11 = 84 / 11 = 7.6.

## Issues
**[COMP-1] High · `app/prototypes/missions/index.html:1201`** · source: code-review (verified by reading `offlineScreen`, `onboard` and `consentStep`)
- **Why:** "Play without saving" sets `S.consent = {adult:true,…}` directly. `onboard()` then skips `consentStep()`, so the "I'm 18 or older" checkbox is never shown. A new visitor whose profile fails to load can play with no age confirmation. CLAUDE.md says no users under 18 until verifiable parental consent exists, and the custom rules treat consent that doesn't work as High.
- **Fix:** Don't set `S.consent` in that handler. Route through `consentStep()` so the 18+ checkbox is required first.

**[COMP-2] Medium · `app/prototypes/missions/index.html:1173`** · source: code-review (verified)
- **Why:** CLAUDE.md says sessions are "capped at about 20 minutes". The code only renders a banner on the home screen after 20 minutes and never stops play. The README calls it a "soft nudge", so this is a documented deviation, but it still breaks a non-negotiable.
- **Fix:** Add a natural stop point at about 20 minutes, or record the deviation as a decision in `docs/state/decisions.md`.

**[COMP-3] Low · `app/prototypes/missions/index.html:1045`** · source: code-review (verified)
- **Why:** The leaderboard ranks named students individually. CLAUDE.md requires cohort-level leaderboards. It is opt-in and logged as open question 14, so reach is limited.
- **Fix:** Lead with team totals and keep individual rows behind an explicit opt-in, or close open question 14 with a decision.

**[COMP-4] Low · `app/prototypes/missions/index.html:1148`** · source: code-review (verified)
- **Why:** `memoryHTML()` counts how often a named thinking trap recurs across sessions ("has shown up N times for you"). That is a cross-session profile of thinking style, not a single observable choice in a scenario.
- **Fix:** Tie the feedback to the current scenario's choice, or make the cross-session count opt-in.

**[COMP-5] Low · `app/prototypes/missions/index.html:1071`** · source: scorecard pass
- **Why:** The custom rule requires every shared-data value to be escaped before it joins HTML. `r.pre.total` and `r.post.total` are inserted raw. This is not exploitable today, because `num()` rejects non-numeric values, but it breaks the rule.
- **Fix:** Wrap both in `esc()`, or format them with `Number(...)` before insertion.

**[BUG-1] High · `app/prototypes/missions/index.html:1213`** · source: code-review (verified)
- **Why:** `boot()` awaits `user.id()` and `user.isOwner()` outside any try/catch. If the claude.ai user runtime throws, `boot()` rejects and `home()` never runs, so the app stays on "Loading your progress…". The custom rules treat a hang that blocks play as High.
- **Fix:** Wrap those calls in try/catch, fall back to local mode, and always call `home()`.

**[INTENT-1] Medium · `app/prototypes/missions/README.md:3` and `:43`** · source: code-review (verified)
- **Why:** The README says "No network calls, nothing is sent anywhere" and "No public scores or leaderboards". Cloud mode writes profiles and a shared `board` through the claude.ai db, and the board is visible to everyone. Founders and colleges reading the README would be misled about privacy.
- **Fix:** Correct both lines to describe cloud mode, the opt-in board and the owner-only results.

**[LOGIC-1] Low · `app/prototypes/missions/index.html:684`** · source: code-review (verified)
- **Why:** `R.loc` is set when a story ends and never reset on replay, so the Run 2 decision scene inherits the previous location label (`story()` falls back to `R.loc`).
- **Fix:** Reset `R.loc` in `replay()`, or use `m.world` as the base when the decision scene starts.

**[LOGIC-2] Low · `app/prototypes/missions/index.html:803` and `:827`** · source: code-review (verified; 827 added by the scorecard pass)
- **Why:** Replays award 15 XP with no cap, and every repeat of a mission awards 10 XP. Mind-Gym reps are capped at 3 a day, but these are not, so the opt-in board can be farmed.
- **Fix:** Cap replay and repeat XP per day or per mission, the way `gymRep` does.

## Outside the diff (not scored)
None.

## Checks run / not run
- `/code-review 1`: ran. It returned 10 findings. Two were `important` and mapped to High (COMP-1, BUG-1). `pre_existing`: none. Its mission-01 finding was dropped (see below).
- Syntax: `node --check` passed on both inline scripts (`missions/index.html`, `mission-01-silent-teammate/index.html`). The `missions` JSON block parses. No `.ts`, `.py`, `.sh`, `.yml` or `.json` files changed.
- Syntax note (not scored): `missions/index.html` has no `<!DOCTYPE html>` and no `<html lang>`. `mission-01` has both.
- Secrets: passed. Seven added lines contain "password" in scenario prose, not credentials. No keys, tokens or `.env` content.
- Rule files: `--rules` (`custom-rules.md`) and `--gate` (`gate-rules.md`) applied. The repo has no `REVIEW.md`, `AGENTS.md`, `CONTRIBUTING.md` or `SECURITY.md`. Root `CLAUDE.md` applied.
- Custom rules applied: the 5-Low cap. Six Low findings were found and the last in report order was dropped, the unlock-button finding at `missions/index.html:1186`. The mission-01 hard-coded-content finding was dropped under "Do not report". The local-mode unlock button only affects local, unsynced data.
- Not verified: the db access rules the README declares (board read-all, results owner-only). They live on the claude.ai artifact, not in the repo. No browser play-through was run.

**Fixes that would raise the Overall most:** COMP-1 (add the 18+ check to the offline path), BUG-1 (guard `boot()`), and COMP-2 (hard stop at 20 minutes). `/code-review 1 --fix` can apply the code-review-sourced fixes (COMP-1, BUG-1, COMP-2, LOGIC-1, LOGIC-2), but I have not run it.

## Verdict
Gate: `gate-rules.md` (the `--gate` file). It requires every scored category to be 8 or higher, plus the always-on rules 1–3.

Triggered rules:
- Rule 1 (High issue): COMP-1 (High), BUG-1 (High).
- Gate file: Compliance 2 and Bugs 7 are below 8.
- Rule 2 (syntax): not triggered.
- Rule 3 (secret): not triggered.

To reach PASS: fix COMP-1 and BUG-1. Also fix COMP-2 and one of COMP-3, COMP-4 or COMP-5 to bring Compliance to 8. Bugs then reaches 10.

VERDICT: GATING_REQUIRED