# Review rules: example web app

An example of repo-specific rules for a web app with user accounts. Copy it and replace the rules with your own.

## Always check
- **Age and consent:** no sign-up path can skip a required age or consent step.
- **Personal data:** collect the minimum. Deleting an account must delete its data everywhere it is stored.
- **Access rules:** users can read and change only their own data; admin-only data stays admin-only.
- **Escaping:** user text and shared data are escaped before they are rendered as HTML.
- **Content is data:** product copy and configurable content live in data files, not hard-coded in UI code.
- **Cost guard:** flag new model or third-party API calls that run on every user action.
- **Low ops:** no new servers. Prefer managed services.

## Skip
- `docs/notes/**`
- `**/*.lock`
- Generated media

## Nits
- Report at most 5 Low-severity issues.

## Gate
- Security, Bugs, Compliance minimum: 6
- Overall minimum: 7.0
