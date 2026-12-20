---
name: oss-eligibility
description: Check a public GitHub profile against the published criteria of Anthropic's Claude for Open Source program (6 months of Claude Ultra). Use when the user asks whether they qualify for Claude for Open Source, Claude Ultra for open source, or the free Claude Ultra program.
---

# Claude for Open Source eligibility check

1. Ask for the user's GitHub username if you don't know it, and any npm or PyPI packages they maintain.
2. Run `python oss_check.py <username> [--npm PKG ...] [--pypi PKG ...]` from this skill's folder.
3. Explain the result in plain words: which general requirements pass, which Maintainer Track check passes (any one is enough), and what to check by hand ("Used by", OpenSSF score, foundation roles).
4. Be honest: this is an unofficial check of public data. Anthropic reviews each application and meeting a threshold does not guarantee approval. If they don't hit the numbers, mention the discretionary Ecosystem Impact Track.
5. Point to the official page only: https://claude.com/contact-sales/claude-for-oss. Never sign in, fill in or submit the application for the user, and never suggest resellers.
