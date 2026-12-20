# Claude for Open Source: free eligibility checker

Anthropic's **Claude for Open Source** program gives approved open-source maintainers and contributors **6 months of Claude Ultra** at no cost. This small script reads your **public** GitHub profile and checks it against the criteria Anthropic publishes, in about 10 seconds.

> **Unofficial helper.** It is not made by or affiliated with Anthropic. It only reads public data and never signs in anywhere. Anthropic reviews every application and decides on its own: meeting a threshold does **not** guarantee approval.

Official page: https://claude.com/contact-sales/claude-for-oss
Official terms: https://www.anthropic.com/claude-for-oss-terms

## Run it

Python 3.8+ only, no packages to install.

```
git clone https://github.com/CodeAndroid1590/claude-oss-eligibility
cd claude-oss-eligibility
python oss_check.py YOUR_GITHUB_USERNAME
```

If you publish packages, add them to count downloads:

```
python oss_check.py YOUR_GITHUB_USERNAME --npm my-package --pypi my-python-package
```

Optional: set a `GITHUB_TOKEN` environment variable (any read-only token) if you hit GitHub's rate limit for anonymous requests.

## What it checks

**General requirements (all needed, per the terms):**
- GitHub account at least 2 years old
- public open-source activity in the last 90 days
- a project under an OSI-approved license
- you confirm yourself: 18+, a natural person, living where Claude.ai is offered, not Anthropic staff

**Maintainer Track (any one is enough):**
- 100+ pull requests merged into public repos you don't own, in the last 12 months
- a repo you maintain with 20+ external contributors in the last 12 months (approximated here from the all-time contributor count of your top repos)
- 200K+ monthly downloads across public registries (npm and PyPI, with `--npm` / `--pypi`)
- printed as manual checks: 500+ dependent repos or 100+ dependent packages ("Used by" on your repo page), an OpenSSF criticality score of 0.4+, and being a listed maintainer of a foundation or language project

**Ecosystem Impact Track:** discretionary, with no numbers. If you don't hit the Maintainer numbers but maintain something others depend on, the terms let you apply and explain why it matters.

## Honest notes

- Most hobby accounts won't qualify on the Maintainer numbers. That's expected.
- The contributor check is an approximation. Look at the real numbers before you apply.
- The program is capped (10,000 approved recipients unless Anthropic raises it) and can close at any time. Read the official terms for activation, overage billing and what happens after six months.
- Never buy "Claude Ultra" codes or accounts from resellers. The only official route is the page above.

## Use it as a Claude Code skill

Clone it into your skills folder and ask Claude Code "check if I qualify for Claude for Open Source":

```
git clone https://github.com/CodeAndroid1590/claude-oss-eligibility ~/.claude/skills/oss-eligibility
```

Made for the AI Wired YouTube channel: https://www.youtube.com/@aiwiredofficial159

MIT License.
