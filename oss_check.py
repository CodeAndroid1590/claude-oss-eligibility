#!/usr/bin/env python3
"""oss_check.py - check a PUBLIC GitHub profile against the published criteria of
Anthropic's "Claude for Open Source" program (6 months of Claude Ultra).

Unofficial helper. It only reads public data. Anthropic reviews every application by hand
and decides on its own; passing a check here does not mean you will be approved.

usage:
  python oss_check.py <github-username> [--npm PKG ...] [--pypi PKG ...]

Optional: set GITHUB_TOKEN (any read-only token) for higher API rate limits.
No dependencies beyond the Python 3 standard library.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
APPLY = "https://claude.com/contact-sales/claude-for-oss"
TERMS = "https://www.anthropic.com/claude-for-oss-terms"
# OSI-approved licenses as GitHub reports them (spdx_id). Common ones; extend if needed.
OSI = {
    "MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "GPL-2.0", "GPL-3.0", "LGPL-2.1", "LGPL-3.0",
    "MPL-2.0", "AGPL-3.0", "ISC", "EPL-1.0", "EPL-2.0", "0BSD", "Unlicense", "Zlib", "BSL-1.0",
    "Artistic-2.0", "CDDL-1.0", "ECL-2.0", "EUPL-1.2", "MS-PL", "MS-RL", "OSL-3.0", "PostgreSQL",
    "UPL-1.0", "NCSA", "MulanPSL-2.0", "BlueOak-1.0.0",
}

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
if os.name == "nt":
    os.system("")  # turn on ANSI colours in the Windows console
USE_COLOR = (sys.stdout.isatty() or bool(os.environ.get("FORCE_COLOR"))) and os.environ.get("NO_COLOR") is None


def c(text, code):
    return f"\033[{code}m{text}\033[0m" if USE_COLOR else text


OK, NO, INFO = c("PASS", "1;32"), c("NO  ", "1;31"), c("INFO", "1;33")


def get(url, raw=False):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "oss-eligibility-check"}
    tok = os.environ.get("GITHUB_TOKEN")
    if tok and url.startswith(API):
        headers["Authorization"] = "Bearer " + tok
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode("utf-8")
            return (json.loads(body) if body else None), dict(r.headers)
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            sys.exit("GitHub rate limit hit. Wait a minute, or set GITHUB_TOKEN, and run again.")
        if e.code == 404:
            return None, {}
        raise


def last_page(headers, fallback):
    m = re.search(r'[?&]page=(\d+)>; rel="last"', headers.get("Link", ""))
    return int(m.group(1)) if m else fallback


def line(status, label, detail=""):
    print(f"  [{status}] {label}" + (c(f"  ({detail})", "2") if detail else ""))


def main():
    ap = argparse.ArgumentParser(description="Unofficial Claude for Open Source eligibility check (public data only).")
    ap.add_argument("user", help="GitHub username")
    ap.add_argument("--npm", nargs="*", default=[], help="npm package names you maintain")
    ap.add_argument("--pypi", nargs="*", default=[], help="PyPI package names you maintain")
    a = ap.parse_args()
    user = a.user.strip().lstrip("@")
    now = dt.datetime.now(dt.timezone.utc)

    u, _ = get(f"{API}/users/{urllib.parse.quote(user)}")
    if not u:
        sys.exit(f"GitHub user '{user}' not found.")
    print(c(f"\nClaude for Open Source - eligibility check for @{u['login']}", "1;38;5;208"))
    print(c("Unofficial. Public data only. Anthropic decides every application.\n", "2"))

    # ---------- general requirements (all needed)
    print(c("General requirements (you need ALL of these)", "1"))
    created = dt.datetime.fromisoformat(u["created_at"].replace("Z", "+00:00"))
    age = (now - created).days / 365.25
    g_age = age >= 2
    line(OK if g_age else NO, "GitHub account at least 2 years old", f"{age:.1f} years, since {created.date()}")

    since90 = (now - dt.timedelta(days=90)).date().isoformat()
    ev, _ = get(f"{API}/users/{u['login']}/events/public?per_page=100")
    kinds = {"PushEvent", "PullRequestEvent", "PullRequestReviewEvent", "ReleaseEvent", "CreateEvent", "IssuesEvent"}
    recent = [e for e in (ev or []) if e.get("type") in kinds and e["created_at"][:10] >= since90]
    if not recent:  # the events feed only keeps 90 days / 300 events; double-check with search
        s, _ = get(f"{API}/search/issues?q=" + urllib.parse.quote(f"author:{u['login']} created:>{since90}") + "&per_page=1")
        n_recent = (s or {}).get("total_count", 0)
    else:
        n_recent = len(recent)
    g_act = n_recent > 0
    line(OK if g_act else NO, "Public open-source activity in the last 90 days", f"{n_recent} public events found")

    repos, _ = get(f"{API}/users/{u['login']}/repos?type=owner&per_page=100&sort=pushed")
    repos = [r for r in (repos or []) if not r.get("fork")]
    lic = [r for r in repos if (r.get("license") or {}).get("spdx_id") in OSI]
    g_lic = bool(lic)
    ex = ", ".join(f"{r['name']} ({r['license']['spdx_id']})" for r in lic[:3])
    line(OK if g_lic else NO, "Maintains a project under an OSI-approved license",
         ex or "no owned repo with an OSI license (contributions to others' OSI projects also count)")
    line(INFO, "18+, a natural person, lives where Claude.ai is offered, not Anthropic staff", "you confirm this yourself")
    general = g_age and g_act and g_lic

    # ---------- maintainer track (any one)
    print(c("\nMaintainer Track (you need ANY ONE of these)", "1"))
    since365 = (now - dt.timedelta(days=365)).date().isoformat()
    q = f"is:pr is:merged author:{u['login']} -user:{u['login']} merged:>{since365}"
    s, _ = get(f"{API}/search/issues?q=" + urllib.parse.quote(q) + "&per_page=1")
    prs = (s or {}).get("total_count", 0)
    m_prs = prs >= 100
    line(OK if m_prs else NO, "100+ PRs merged into repos you don't own (last 12 months)", f"{prs} found")

    top = sorted(repos, key=lambda r: r.get("stargazers_count", 0), reverse=True)[:3]
    best, best_repo = 0, None
    for r in top:
        _, h = get(f"{r['url']}/contributors?per_page=1&anon=0")
        n = last_page(h, 1) if h else 0
        n = max(n - 1, 0)  # minus the owner
        if n > best:
            best, best_repo = n, r["name"]
    m_con = best >= 20
    line(OK if m_con else NO, "A repo you maintain with 20+ external contributors (last 12 months)",
         f"approx: {best} all-time contributors" + (f" on {best_repo}" if best_repo else ""))

    dl, parts = 0, []
    for p in a.npm:
        d, _ = get(f"https://api.npmjs.org/downloads/point/last-month/{urllib.parse.quote(p, safe='@/')}")
        n = (d or {}).get("downloads", 0)
        dl += n
        parts.append(f"npm {p}: {n:,}")
    for p in a.pypi:
        d, _ = get(f"https://pypistats.org/api/packages/{urllib.parse.quote(p.lower())}/recent")
        n = ((d or {}).get("data") or {}).get("last_month", 0)
        dl += n
        parts.append(f"PyPI {p}: {n:,}")
    m_dl = dl >= 200_000
    if parts:
        line(OK if m_dl else NO, "200K+ monthly downloads across public registries", "; ".join(parts) + f"; total {dl:,}")
    else:
        line(INFO, "200K+ monthly downloads", "add --npm / --pypi package names to check")

    stars = sum(r.get("stargazers_count", 0) for r in repos)
    print(c("  Check these yourself:", "2"))
    line(INFO, "500+ dependent repos or 100+ dependent packages", "open your repo page and look at 'Used by'")
    line(INFO, "A repo with an OpenSSF criticality score of 0.4+", "github.com/ossf/criticality_score")
    line(INFO, "Listed maintainer of a foundation or language project", "e.g. CPython, Node.js TSC, Apache PMC, CNCF")
    maint = m_prs or m_con or m_dl

    # ---------- verdict
    print(c("\nVerdict", "1"))
    print(f"  Public repos: {u.get('public_repos', 0)}, followers: {u.get('followers', 0)}, stars on own repos: {stars:,}")
    if general and maint:
        print(c("  ELIGIBLE \u2713 on the checks above: you may qualify. Apply, and explain your work honestly.", "1;32"))
    elif general:
        print(c("  NOT on the Maintainer Track numbers checked here.", "1;33"))
        print("  Check 'Used by' and the OpenSSF score. If your project is something others quietly depend on,")
        print("  the Ecosystem Impact Track is discretionary: apply and explain why it matters.")
    else:
        print(c("  NOT ELIGIBLE yet: a general requirement above is missing.", "1;31"))
    print(c("  Meeting a threshold does not guarantee approval. Anthropic decides.", "2"))
    print(f"\n  Apply: {APPLY}\n  Terms: {TERMS}\n")


if __name__ == "__main__":
    main()
