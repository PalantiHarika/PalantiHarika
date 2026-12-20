"""Draws my last year on GitHub as a night sky, in art/stars.svg.

Every day I contribute becomes a star, placed by its date.
Busier days shine bigger, and a line joins them into a constellation.
GitHub Actions runs this every morning, so the sky keeps filling up.
"""
import json
import os
import random
import urllib.request
from datetime import date, timedelta

USER = "PalantiHarika"
QUERY = """query($user: String!) { user(login: $user) {
  repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
  contributionsCollection { contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }"""


def ask_github():
    """Return my contributions per day and my number of public repositories."""
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"user": USER}}).encode(),
        headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": USER})
    with urllib.request.urlopen(request, timeout=30) as reply:
        answer = json.load(reply)
    if answer.get("errors"):
        raise SystemExit(f"GitHub could not answer: {answer['errors']}")
    user = answer["data"]["user"]
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = {d["date"]: d["contributionCount"] for week in weeks for d in week["contributionDays"]}
    return days, user["repositories"]["totalCount"]


def star(x, y, r, colour, extra=""):
    q = r * .16
    return (f'<path d="M{x:.1f} {y - r:.1f}Q{x + q:.1f} {y - q:.1f} {x + r:.1f} {y:.1f}Q{x + q:.1f} {y + q:.1f} {x:.1f} {y + r:.1f}'
            f'Q{x - q:.1f} {y + q:.1f} {x - r:.1f} {y:.1f}Q{x - q:.1f} {y - q:.1f} {x:.1f} {y - r:.1f}z" fill="{colour}"{extra}/>')


def draw(days, repos, today):
    start = today - timedelta(days=364)
    active = sorted((date.fromisoformat(d), n) for d, n in days.items() if n and d >= start.isoformat())
    dust, total, best = random.Random(5), sum(n for _, n in active), max((n for _, n in active), default=0)
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 330" role="img" aria-label="My last year on GitHub as a night sky: {total} contributions on {len(active)} days">
<style>.t{{animation:t 4s ease-in-out infinite alternate}}.u{{animation-delay:-2s}}@keyframes t{{to{{opacity:.45}}}}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}.b{{font:700 44px Georgia,"Palatino Linotype",serif;fill:#f3c15b}}.l{{font:400 19px "Segoe UI",Helvetica,Arial,sans-serif;fill:#cfdbe6}}</style>
<defs><linearGradient id="n" x2="0" y2="1"><stop stop-color="#131c40"/><stop offset="1" stop-color="#4d3a78"/></linearGradient></defs><rect width="1200" height="330" rx="12" fill="url(#n)"/>''']
    for _ in range(90):
        out.append(f'<circle cx="{dust.uniform(10, 1190):.0f}" cy="{dust.uniform(10, 195):.0f}" r="{dust.choice([.8, 1, 1.5])}" fill="#fff" opacity="{dust.uniform(.2, .6):.1f}"/>')
    places = []
    for day, count in active:
        height = random.Random(day.toordinal()).uniform(45, 160)
        places.append((45 + (day - start).days / 364 * 1105, height, 11 + min(count, 16) * 1.1))
    if len(places) > 1:
        out.append('<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y, _ in places) + '" fill="none" stroke="#f3eefb" stroke-width="1.5" stroke-dasharray="3 7" opacity=".7"/>')
    for i, (x, y, r) in enumerate(places):
        out.append(star(x, y, r, "#ffe08a", f' class="t{" u" if i % 2 else ""}"'))
    for month in range(1, 13):
        first = date(today.year, month, 1)
        first = first if first <= today else date(today.year - 1, month, 1)
        x = 45 + (first - start).days / 364 * 1105
        if 45 <= x <= 1130:
            out.append(f'<text x="{x:.0f}" y="214" class="l" style="font-size:15px;opacity:.75">{first:%b}</text>')
    out.append('<path d="M30 228H1170" stroke="#f3c15b" opacity=".5"/>')
    for i, (number, label) in enumerate([(total, "contributions"), (len(active), "starlit days"), (best, "on my brightest day"), (repos, "public repositories")]):
        out.append(f'<text x="{45 + i * 290}" y="276" class="b">{number}</text><text x="{45 + i * 290}" y="304" class="l">{label}</text>')
    return "".join(out) + "</svg>"


if __name__ == "__main__":
    contributions, repositories = ask_github()
    with open("art/stars.svg", "w", encoding="utf-8") as file:
        file.write(draw(contributions, repositories, date.today()))
    print("The sky is up to date")
