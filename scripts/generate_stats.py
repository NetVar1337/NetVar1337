#!/usr/bin/env python3
"""Regenerate the profile stats cards (assets/stats.svg, assets/langs.svg).

Data comes straight from the GitHub API so the cards can never drift from
reality. Run locally or from .github/workflows/stats.yml.

Usage:
    GITHUB_TOKEN=... python3 scripts/generate_stats.py
"""

from __future__ import annotations

import json
import re
import os
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OWNER = "NetVar1337"
ORGS = ("BitterSecurity", "hashward-io")
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

API = "https://api.github.com"

# --- palette (matches assets/banner.svg editorial ink/vermilion style) -------
BG = "#121210"
LABEL_BG = "#161614"
STROKE = "#2A2925"
TRACK = "#22211D"
FG = "#F2EFE8"
SECONDARY = "#B4AEA2"
MUTED = "#969084"
ACCENT = "#E24A2A"
ACCENT_SOFT = "#FF886D"

LANG_COLORS = {
    "Python": "#3776AB", "Rust": "#DEA584", "JavaScript": "#F7DF1E",
    "TypeScript": "#3178C6", "Go": "#00ADD8", "C": "#555555", "C++": "#00599C",
    "Java": "#B07219", "Shell": "#89E051", "Zig": "#F7A41D", "Solidity": "#AA6746",
    "Ruby": "#701516", "HTML": "#E34C26", "CSS": "#563D7C", "Assembly": "#6E4C13",
    "Lua": "#000080", "PowerShell": "#012456", "Vue": "#41B883", "Elixir": "#6E4A7E",
    "Haskell": "#5E5086", "Kotlin": "#A97BFF", "Swift": "#F05138", "Dart": "#00B4AB",
    "Objective-C": "#438eff", "Nix": "#7e7eff", "CMake": "#DA3434", "Makefile": "#427819",
    "Dockerfile": "#384d54", "Batchfile": "#C1F12E", "EJS": "#a91e50",
}


# --- tiny HTTP helper --------------------------------------------------------
def token() -> str:
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        return tok.strip()
    try:
        out = subprocess.run(
            ["gh", "auth", "token"], capture_output=True, text=True, check=True
        ).stdout.strip()
        if out:
            return out
    except Exception:
        pass
    sys.exit("No GitHub token found (set GITHUB_TOKEN or run `gh auth login`).")


TOK = token()


def api(path: str, accept: str = "application/vnd.github+json") -> object:
    req = urllib.request.Request(
        f"{API}{path}",
        headers={
            "Authorization": f"Bearer {TOK}",
            "Accept": accept,
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "profile-stats-generator",
        },
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as exc:
            if exc.code in (403, 429) and attempt < 2:
                import time
                time.sleep(3 * (attempt + 1))
                continue
            raise
    raise RuntimeError(f"unreachable: {path}")


def graphql(query: str) -> dict:
    req = urllib.request.Request(
        f"{API}/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={
            "Authorization": f"Bearer {TOK}",
            "Content-Type": "application/json",
            "User-Agent": "profile-stats-generator",
        },
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        payload = json.loads(resp.read().decode())
    if payload.get("errors"):
        raise RuntimeError(payload["errors"])
    return payload["data"]


# --- collection --------------------------------------------------------------
def collect_repos() -> list[dict]:
    repos: list[dict] = []
    for owner in (OWNER, *ORGS):
        base = (f"/users/{owner}/repos?per_page=100&page={{page}}&type=owner"
                if owner == OWNER
                else f"/orgs/{owner}/repos?per_page=100&page={{page}}")
        for page in range(1, 6):
            batch = api(base.format(page=page))
            if not batch:
                break
            repos.extend(batch)
            if len(batch) < 100:
                break
    return [r for r in repos if not r.get("fork") and not r.get("archived")]


def collect_stats(repos: list[dict]) -> dict:
    # profile + follower counts
    prof = graphql(f'''query {{ user(login:"{OWNER}") {{
        createdAt
        followers {{ totalCount }}
        following {{ totalCount }}
        repositories(first:1) {{ totalCount }}
    }} }}''')["user"]

    # contributions, summed per calendar year (GraphQL caps a query at 1 year)
    commits = prs = issues = 0
    now = datetime.now(timezone.utc).year
    for year in range(2015, now + 1):
        data = graphql(f'''query {{ user(login:"{OWNER}") {{
            contributionsCollection(from:"{year}-01-01T00:00:00Z",
                                    to:"{year}-12-31T00:00:00Z") {{
                totalCommitContributions
                totalPullRequestContributions
                totalIssueContributions
            }} }} }}''')["user"]["contributionsCollection"]
        commits += data["totalCommitContributions"]
        prs += data["totalPullRequestContributions"]
        issues += data["totalIssueContributions"]

    owned = [r for r in repos if r["owner"]["login"].lower() == OWNER.lower()]
    org = [r for r in repos if r["owner"]["login"].lower() != OWNER.lower()]

    # `repositories.totalCount` from GraphQL counts private repos too, so the
    # public figure is derived from the REST listing instead.
    public_owned = 0
    for page in range(1, 6):
        batch = api(f"/users/{OWNER}/repos?per_page=100&page={page}&type=owner")
        if not batch:
            break
        public_owned += sum(1 for r in batch if not r.get("private"))
        if len(batch) < 100:
            break

    return {
        "stars": sum(r["stargazers_count"] for r in repos),
        "own_stars": sum(r["stargazers_count"] for r in owned),
        "followers": prof["followers"]["totalCount"],
        "following": prof["following"]["totalCount"],
        "public_repos": public_owned,
        "total_repos": prof["repositories"]["totalCount"],
        "owned_repos": len(owned),
        "org_repos": len(org),
        "commits": commits,
        "prs": prs,
        "issues": issues,
        "projects": len(repos),
        "created_at": prof["createdAt"],
    }


def collect_langs(repos: list[dict]) -> list[tuple[str, int]]:
    totals: dict[str, int] = {}
    for repo in repos:
        try:
            langs = api(f"/repos/{repo['full_name']}/languages")
        except Exception:
            continue
        for name, size in langs.items():
            totals[name] = totals.get(name, 0) + int(size)
    return sorted(totals.items(), key=lambda kv: -kv[1])


# --- rendering ---------------------------------------------------------------
def esc(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def human(n: int) -> str:
    if n >= 1000:
        val = n / 1000
        return f"{val:.1f}k".replace(".0k", "k")
    return str(n)


def render_badge(label: str, value: str, glyph: str, accent: str, aria: str) -> str:
    """Render a 20px flat-square badge matching shields.io flat-square height.

    The badges are generated rather than pulled from shields.io so the numbers
    come from the same API call as the cards below them, and so they cannot be
    served stale by a third-party image cache.
    """
    h = 20
    label_w = 24 + round(len(label) * 7.2) + 10
    value_w = max(36, round(7.4 * len(value)) + 16)
    w = label_w + value_w
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(aria)}">',
        f'  <title>{esc(aria)}</title>',
        f'  <rect width="{label_w}" height="{h}" fill="{LABEL_BG}"/>',
        f'  <rect x="{label_w}" width="{value_w}" height="{h}" fill="{accent}"/>',
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{STROKE}" stroke-width="1"/>',
        f'  <g fill="{FG}" font-family="Verdana,Geneva,\'DejaVu Sans\',sans-serif">',
        f'    {glyph}',
        f'    <text x="24" y="13.5" font-size="10" font-weight="600" letter-spacing=".6">'
        f'{esc(label)}</text>',
        f'    <text x="{label_w + value_w / 2}" y="13.8" text-anchor="middle" font-size="10.5" '
        f'font-weight="700">{esc(value)}</text>',
        '  </g>',
        "</svg>",
    ]
    return "\n".join(out) + "\n"


# five-point star, centred on (13, 10)
STAR_GLYPH = ('<path fill="#FF886D" d="M13,5.2 L14.3,8.3 L17.6,8.6 L15.1,10.8 L15.8,14 '
              'L13,12.2 L10.2,14 L10.9,10.8 L8.4,8.6 L11.7,8.3 Z"/>')

# a single person, centred on (13, 10)
PEOPLE_GLYPH = ('<circle fill="#FF886D" cx="13" cy="7.6" r="2.7"/>'
                '<path fill="#FF886D" d="M8.3,15.2 a4.7,4.2 0 0 1 9.4,0 z"/>')


def render_stars_badge(s: dict) -> str:
    """Badge with the stars earned on repositories this account authors.

    Forks are excluded on purpose: a fork's stars belong to the upstream
    project, so counting them would overstate the authored work.
    """
    aria = (f"{s['own_stars']} stars earned across {s['owned_repos']} repositories "
            f"authored by {OWNER}; forks excluded")
    return render_badge("AUTHORED STARS", str(s["own_stars"]), STAR_GLYPH, STROKE, aria)


def render_followers_badge(s: dict) -> str:
    aria = f"{s['followers']} people following {OWNER} on GitHub"
    return render_badge("FOLLOWERS", str(s["followers"]), PEOPLE_GLYPH, STROKE, aria)


def render_stats(s: dict) -> str:
    # Two columns of stacked value/label pairs; a footer carries the secondary
    # counters so nothing collides horizontally.
    left = [
        (human(s["stars"]), "Stars earned"),
        (human(s["commits"]), "Commits"),
        (human(s["prs"]), "Merged PRs"),
    ]
    right = [
        (human(s["followers"]), "Followers"),
        (str(s["public_repos"]), "Public repos"),
        (str(s["projects"]), "OSS projects"),
    ]
    w, h = 420, 228
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="GitHub stats for {OWNER}">',
        f'  <defs><clipPath id="stats-clip"><rect width="{w}" height="{h}" rx="10"/></clipPath></defs>',
        '  <g clip-path="url(#stats-clip)">',
        f'    <rect width="{w}" height="{h}" fill="{BG}"/>',
        f'    <rect x="0" y="0" width="{w}" height="3" fill="{ACCENT}"/>',
        '  </g>',
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="{STROKE}" stroke-width="1"/>',
        f'  <rect x="22" y="23" width="8" height="8" fill="{ACCENT}"/>',
        f'  <text x="38" y="31" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="11.5" '
        f'font-weight="700" letter-spacing="1.2" fill="{FG}">GITHUB ACTIVITY</text>',
        f'  <text x="{w - 22}" y="31" text-anchor="end" font-family="ui-monospace, Menlo, Consolas, monospace" '
        f'font-size="11" fill="{MUTED}">@{OWNER}</text>',
    ]
    for col, cells in ((0, left), (1, right)):
        x = 22 + col * 198
        for row, (value, label) in enumerate(cells):
            y = 75 + row * 41
            out.append(
                f'  <text x="{x}" y="{y}" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="20" '
                f'font-weight="700" fill="{FG}">{esc(value)}</text>'
            )
            out.append(
                f'  <text x="{x}" y="{y + 16}" font-family="Segoe UI, Noto Sans, sans-serif" font-size="11" '
                f'fill="{MUTED}">{esc(label)}</text>'
            )
    footer = (
        f"{s['own_stars']} stars on {s['owned_repos']} authored repos · {s['issues']} issues · "
        f"{s['org_repos']} org repos"
    )
    out.append(f'  <line x1="22" y1="196" x2="{w - 22}" y2="196" stroke="{STROKE}" stroke-width="1"/>')
    out.append(
        f'  <text x="22" y="214" font-family="Segoe UI, Noto Sans, sans-serif" font-size="10" '
        f'fill="{MUTED}">{esc(footer)}</text>'
    )
    out.append("</svg>")
    return "\n".join(out) + "\n"


def render_langs(langs: list[tuple[str, int]], stats: dict) -> str:
    top = langs[:6]
    total = sum(size for _, size in top) or 1
    w, h = 380, 228
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="Top languages">',
        f'  <defs><clipPath id="langs-clip"><rect width="{w}" height="{h}" rx="10"/></clipPath></defs>',
        '  <g clip-path="url(#langs-clip)">',
        f'    <rect width="{w}" height="{h}" fill="{BG}"/>',
        f'    <rect x="0" y="0" width="{w}" height="3" fill="{ACCENT}"/>',
        '  </g>',
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="{STROKE}" stroke-width="1"/>',
        f'  <rect x="22" y="23" width="8" height="8" fill="{ACCENT}"/>',
        f'  <text x="38" y="31" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="11.5" '
        f'font-weight="700" letter-spacing="1.2" fill="{FG}">TOP LANGUAGES</text>',
        f'  <text x="{w - 22}" y="31" text-anchor="end" font-family="ui-monospace, Menlo, Consolas, monospace" '
        f'font-size="11" fill="{MUTED}">{stats["projects"]} repos</text>',
    ]
    bar_x, bar_w = 116, 194
    for idx, (name, size) in enumerate(top):
        y = 58 + idx * 22
        pct = size / total
        color = LANG_COLORS.get(name, MUTED)
        out.append(
            f'  <text x="22" y="{y + 8}" font-family="Segoe UI, Noto Sans, sans-serif" font-size="12" '
            f'fill="{FG}">{esc(name)}</text>'
        )
        out.append(
            f'  <rect x="{bar_x}" y="{y}" width="{bar_w}" height="8" rx="4" fill="{TRACK}"/>'
        )
        out.append(
            f'  <rect x="{bar_x}" y="{y}" width="{max(4, round(bar_w * pct))}" height="8" '
            f'rx="4" fill="{color}"/>'
        )
        out.append(
            f'  <text x="{w - 22}" y="{y + 8}" text-anchor="end" font-family="ui-monospace, Menlo, '
            f'Consolas, monospace" font-size="11" fill="{SECONDARY}">{pct * 100:.0f}%</text>'
        )
    out.append(f'  <line x1="22" y1="196" x2="{w - 22}" y2="196" stroke="{STROKE}" stroke-width="1"/>')
    out.append(
        f'  <text x="22" y="214" font-family="Segoe UI, Noto Sans, sans-serif" font-size="10" '
        f'fill="{MUTED}">Top 6 of {len(langs)} languages · forks excluded</text>'
    )
    out.append("</svg>")
    return "\n".join(out) + "\n"


# --- neofetch-style header card (assets/dark_mode.svg) -----------------------
def set_field(svg: str, label: str, value: str) -> str:
    """Replace one `Label: .... value` field, re-padding the dot leader so the column stays aligned."""
    pat = re.compile(
        r'(<tspan fill="#ffa657">' + re.escape(label) + r': </tspan><tspan fill="#484f58">)'
        r'(\.+)( ?</tspan><tspan fill="#c9d1d9">)([^<]*)(</tspan>)'
    )
    m = pat.search(svg)
    if not m:
        raise ValueError(f"header field {label!r} not found")
    dots = max(3, len(m.group(2)) + len(m.group(4)) - len(value))
    return svg[:m.start()] + m.group(1) + "." * dots + m.group(3) + esc(value) + m.group(5) + svg[m.end():]


def uptime(created_at: str, now: datetime) -> str:
    start = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    months = (now.year - start.year) * 12 + now.month - start.month - (now.day < start.day)
    anchor_y, anchor_m = divmod(start.month - 1 + months, 12)
    anchor = start.replace(year=start.year + anchor_y, month=anchor_m + 1)
    days = (now - anchor).days
    return f"{months // 12} years, {months % 12} months, {days} days"


def render_header(svg: str, s: dict) -> str:
    svg = set_field(svg, "GitHub", uptime(s["created_at"], datetime.now(timezone.utc)))
    svg = set_field(svg, "Repos", str(s["public_repos"]))
    svg = set_field(svg, "Stars", f"{s['stars']:,}")
    svg = set_field(svg, "Commits", f"{s['commits']:,}")
    return set_field(svg, "Followers", str(s["followers"]))


# --- "Recently shipped" list in README.md ------------------------------------
SHIPPED_START, SHIPPED_END = "<!-- shipped:start -->", "<!-- shipped:end -->"
# Repos kept off the public feed (game-cheat adjacent); noise-only PR types are skipped too.
SHIPPED_DENY = {"LadyDarknes/League-Offsets", "sigwl/AiDAPrivate"}
SHIPPED_SKIP = re.compile(r"^(chore|style|docs|build)(\(|:|!)", re.I)


def collect_shipped(limit: int = 6) -> list[dict]:
    data = graphql(f'''query {{ search(query:"is:pr is:merged author:{OWNER} -user:{OWNER} sort:updated-desc",
        type:ISSUE, first:50) {{ nodes {{ ...on PullRequest {{ title url number mergedAt
        repository {{ nameWithOwner isPrivate }} }} }} }} }}''')
    prs = [n for n in data["search"]["nodes"]
           if n and not n["repository"]["isPrivate"]
           and n["repository"]["nameWithOwner"] not in SHIPPED_DENY
           and not SHIPPED_SKIP.match(n["title"])]
    return sorted(prs, key=lambda n: n["mergedAt"], reverse=True)[:limit]


def render_shipped(readme: str, prs: list[dict]) -> str:
    if SHIPPED_START not in readme:  # section removed from the README
        return readme
    start, end = readme.index(SHIPPED_START), readme.index(SHIPPED_END)
    lines = [f"- **[{p['repository']['nameWithOwner']}#{p['number']}]({p['url']})** — "
             f"{p['title'].replace('|', '/').strip()} <sub>· {p['mergedAt'][:10]}</sub>" for p in prs]
    return readme[:start + len(SHIPPED_START)] + "\n" + "\n".join(lines) + "\n" + readme[end:]


# --- activity ridge (assets/activity.svg, assets/activity-mobile.svg) ---------
def collect_activity() -> dict:
    cal = graphql(f'''query {{ user(login:"{OWNER}") {{ contributionsCollection {{
        contributionCalendar {{ totalContributions weeks {{ firstDay
        contributionDays {{ contributionCount }} }} }} }} }} }}''')["user"]["contributionsCollection"]["contributionCalendar"]
    since = cal["weeks"][0]["firstDay"]
    merged = graphql(f'''query {{ search(query:"author:{OWNER} is:pr is:merged is:public merged:>={since}",
        type:ISSUE) {{ issueCount }} }}''')["search"]["issueCount"]
    weeks = [(w["firstDay"], sum(d["contributionCount"] for d in w["contributionDays"])) for w in cal["weeks"]]
    return {"total": cal["totalContributions"], "merged": merged, "weeks": weeks}


def render_activity(a: dict, w: int, h: int, big: int, small: int, month_step: int) -> str:
    """Draw weekly contributions as a mountain ridge mirrored in water.

    Heights use a square-root scale so quiet weeks stay visible beside busy ones.
    """
    weeks = a["weeks"]
    counts = [n for _, n in weeks]
    peak = max(counts) or 1
    shore, top = h * .74, big + small + 90
    step = w / (len(weeks) - 1)
    pts = [(i * step, shore - 5 - (shore - top) * (n / peak) ** .5) for i, n in enumerate(counts)]
    ridge = " ".join(f"L{x:.1f} {y:.1f}" for x, y in pts)
    land = f"M0 {shore:.1f} {ridge} L{w} {shore:.1f}Z"
    line = "M" + ridge[1:]
    # shade the lee side of each summit, down to the next valley
    shade, i = "", 0
    while i < len(pts) - 1:
        j = i
        while j < len(pts) - 1 and pts[j + 1][1] > pts[j][1]:
            j += 1
        if j > i:
            (x0, y0), (x1, _) = pts[i], pts[j]
            slope = "".join(f"L{x:.1f} {y:.1f}" for x, y in pts[i + 1:j + 1])
            shade += f"M{x0:.1f} {y0:.1f}{slope}V{shore:.1f}H{x0 + (x1 - x0) * .45:.1f}L{x0 - step * .12:.1f} {(y0 + shore) / 2:.1f}Z"
        i = max(j, i + 1)
    mono = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
    aria = (f"{a['total']:,} contributions in the last year, {a['merged']:,} public pull requests merged in that time, "
            f"{peak:,} contributions in the busiest week")
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{aria}">',
        '<defs><clipPath id="card"><rect width="%d" height="%d" rx="16"/></clipPath>' % (w, h),
        f'<linearGradient id="rock" gradientUnits="userSpaceOnUse" x1="0" y1="{top}" x2="0" y2="{shore:.0f}">'
        '<stop stop-color="#D9D2BD"/><stop offset=".3" stop-color="#5F7F7B"/><stop offset="1" stop-color="#14363A"/></linearGradient></defs>',
        f'<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="#07131A"/>',
        f'<path d="{land}" fill="url(#rock)"/><path d="{shade}" fill="#07131A" fill-opacity=".38"/>',
        f'<path d="{line}" fill="none" stroke="#F3EAD7" stroke-width="2" stroke-linejoin="round"/>',
        f'<rect y="{shore:.1f}" width="{w}" height="{h - shore:.1f}" fill="#081C24"/>',
        f'<path d="{land}" fill="url(#rock)" opacity=".22" transform="translate(0 {shore * 1.35:.1f}) scale(1 -.35)"/>',
        f'<path d="M0 {shore:.1f}H{w}" stroke="#E5AE68" stroke-opacity=".55" stroke-width="2"/></g>',
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="none" stroke="#1E3B40" stroke-width="2"/>',
    ]
    for i, (value, label) in enumerate(((a["total"], "contributions"), (a["merged"], "PRs merged"), (peak, "best week"))):
        x = 40 + i * (w - 80) / 3
        out.append(f'<text x="{x:.0f}" y="{30 + big}" font-family="Georgia, serif" font-size="{big}" fill="#F3EAD7">{value:,}</text>'
                   f'<text x="{x:.0f}" y="{44 + big + small}" font-family="{mono}" font-size="{small}" fill="#9DB3AC">{label}</text>')
    seen, shown = weeks[0][0][:7], 0
    for i, (day, _) in enumerate(weeks):
        if day[:7] != seen:
            seen = day[:7]
            if shown % month_step == 0 and i * step < w - 30:
                name = datetime.strptime(day, "%Y-%m-%d").strftime("%b")
                out.append(f'<text x="{i * step:.0f}" y="{h - 22}" text-anchor="middle" font-family="{mono}" '
                           f'font-size="{small}" fill="#9DB3AC">{name}</text>')
            shown += 1
    out.append("</svg>")
    return "\n".join(out) + "\n"


def write_activity() -> None:
    a = collect_activity()
    (ASSETS / "activity.svg").write_text(render_activity(a, 1440, 460, 64, 22, 1), encoding="utf-8", newline="\n")
    (ASSETS / "activity-mobile.svg").write_text(render_activity(a, 760, 460, 54, 25, 2), encoding="utf-8", newline="\n")


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    repos = collect_repos()
    stats = collect_stats(repos)
    langs = collect_langs(repos)

    (ASSETS / "stats.svg").write_text(render_stats(stats), encoding="utf-8")
    (ASSETS / "langs.svg").write_text(render_langs(langs, stats), encoding="utf-8")
    (ASSETS / "stars.svg").write_text(render_stars_badge(stats), encoding="utf-8")
    (ASSETS / "followers.svg").write_text(render_followers_badge(stats), encoding="utf-8")
    write_activity()
    header = ASSETS / "dark_mode.svg"
    header.write_text(render_header(header.read_text(encoding="utf-8"), stats), encoding="utf-8")
    readme = ROOT / "README.md"
    readme.write_text(render_shipped(readme.read_text(encoding="utf-8"), collect_shipped()), encoding="utf-8")

    print(json.dumps(stats, indent=2))
    print("languages:", [(n, s) for n, s in langs[:8]])
    print(f"wrote {ASSETS/'stats.svg'}, {ASSETS/'langs.svg'}, {ASSETS/'stars.svg'} "
          f"and {ASSETS/'followers.svg'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
