# Review rules: Connect the Dots

Drawn from the team operating manual (CLAUDE.md) of the Connect the Dots project.

## Always check
- **Under-18 users:** no code path lets a user under 18 use the product, store data or see the leaderboard until verifiable parental consent exists. Age confirmation must be a real gate, not a default.
- **Responsible AI:** choices in scenarios are judged, never personality, mental health or "employability". Reflections are private by default.
- **Leaderboards:** cohort-level and opt-in only. No per-student ranking shown publicly, no shaming.
- **Session cap:** sessions are capped at about 20 minutes. No infinite feeds, no endless streaks or replays.
- **Content is data:** scenarios, rubrics and coach questions live in versioned JSON or Markdown, not hard-coded in UI code.
- **Personal data (DPDP Act 2023):** collect the minimum. Deleting a user's data must really delete it, everywhere it is stored.
- **Escaping:** user text and shared data are escaped before they are rendered as HTML.
- **Cost guard:** LLM and infrastructure cost must stay within about ₹250 per student per year. Flag new per-request model calls or media generation per student.
- **Low ops:** no new servers or custom per-college code. Prefer managed services.

## Skip
- `docs/ideation/**` (raw notes)
- `**/*.lock`
- `media/**/*.mp4` and other generated media

## Nits
- Report at most 5 Low-severity issues.

## Gate
- Security, Bugs, Compliance minimum: 6
- Overall minimum: 7.0
