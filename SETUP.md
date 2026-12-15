# Publishing AYM404

The public AYM404/AYM404 repository was not found during preparation. Create that exact public repository with no generated README or license, then run these commands from this extracted folder.

```sh
git init -b main
git add .
git commit -m "Add minimalist GitHub profile"
git remote add origin https://github.com/AYM404/AYM404.git
git push -u origin main
```

If the repository already exists, clone it and copy these files into the checkout. Review `git diff` before committing. Do not force-push.

## Personalize

Replace the role, About text, availability, stack and contact placeholders in README.md. Edit the matching banner and stack strings in scripts/generate.py, then let the workflow regenerate both themes. Use only your own confirmed technologies. Add real contact links to the README after confirming them. No placeholder links are clickable.

Project descriptions were copied from each project's public README. Demo URLs came from those READMEs. No skills were inferred from repository code.

## One-time settings

In Settings → Actions → General, enable Actions and allow actions/checkout and actions/setup-python. Keep the default token read-only. The graphics job explicitly requests contents: write. Branch protection or organization policy must permit this bot to commit to the default branch. No personal access token is required.

In Actions run Refresh profile graphics, then Check profile links. Confirm both succeed. Scheduled workflows run from the default branch and may be disabled after prolonged repository inactivity.

On your profile choose Customize your pins and select CodeTrace and SkillSignal. A public repository named AYM404 owned by AYM404 automatically displays its root README on the profile. GitHub Pages is unnecessary.

## Design and accessibility

All ten SVGs are local. Each image has light/dark variants. Intro plays once, and snake movement obeys prefers-reduced-motion. The snake is custom generated from GitHub's contribution calendar. It follows active days chronologically, rather than simulating a game. No outside image services or third-party snake action are used. GitHub's image cache may delay refreshes. Textual metrics are synchronized into README for assistive technology.

The generator uses Python's standard library and the GitHub REST and GraphQL APIs. Stars are the sum across owned public repositories, including forks. Contributions use GitHub's calendar total for the last year and follow the account's contribution visibility settings. Missing initial metrics remain dashes. API errors stop the workflow and preserve the previous files.

## Local verification

```sh
python scripts/generate.py --sample scripts/sample.json --output /tmp/aym404-sample
python scripts/check_links.py
```

The sample is artificial test data and is never used by the scheduled workflow or committed to the displayed metrics. First live generation and GitHub's final README rendering must be checked after publication.

## Profile refinement

Project selection was checked against the public repository list. CodeTrace and SkillSignal have documented functionality and published demos. Empty repositories and this profile are excluded. Project technology chips reflect SkillSignal/package.json, not claimed expertise. Current streak uses consecutive active UTC dates ending today or yesterday, within the returned calendar. Contributions outside that calendar are not included. All project card titles and descriptions also appear as ordinary README text.
