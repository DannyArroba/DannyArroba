"""Builds the activity and language cards from public GitHub data.

Usage: GITHUB_TOKEN=... python scripts/build_stats.py
"""
import datetime as dt
import json
import os
import urllib.request

from svgkit import THEMES, Doc, width

LOGIN = "DannyArroba"
# Copy of local-comercial-3-hermanos: counting both would double its languages.
SKIP_REPOS = {"LocalComercial3Hermanos"}
# CheckIA bundles the source of Poppler (a third-party PDF tool), not own code.
VENDORED = {"CheckIA": {"C", "C++", "Roff", "Makefile", "CMake", "Shell", "Perl", "M4"}}
COLORS = {"JavaScript": "#F1C93B", "PHP": "#8B93E0", "HTML": "#F0683C", "Python": "#4B9CD8", "CSS": "#A06BD6",
          "Kotlin": "#D466F0", "TypeScript": "#3178C6", "Java": "#D08A3C"}
QUERY = """query($login:String!){user(login:$login){
  contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
  repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{name
    languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""
T = {"en": dict(title="Contribution activity", total="contributions in the last year", days="active days",
                less="Less", more="More", langs="Languages in my public code", other="Other", months="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec"),
     "es": dict(title="Actividad de contribuciones", total="contribuciones en el último año", days="días activos",
                less="Menos", more="Más", langs="Lenguajes en mi código público", other="Otros", months="Ene Feb Mar Abr May Jun Jul Ago Sep Oct Nov Dic")}


def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        {"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(f"GitHub API error: {data['errors']}")
    return data["data"]["user"]


def languages(repos):
    totals = {}
    for repo in repos:
        if repo["name"] in SKIP_REPOS:
            continue
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            if name not in VENDORED.get(repo["name"], ()):
                totals[name] = totals.get(name, 0) + e["size"]
    full = sum(totals.values()) or 1
    ranked = sorted(((n, s / full) for n, s in totals.items()), key=lambda i: -i[1])
    top = ranked[:6]
    rest = 1 - sum(s for _, s in top)
    return top + ([(None, rest)] if rest > .0005 else [])


def activity(user, lang, theme, mobile):
    t, cal = T[lang], user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-27:] if mobile else cal["weeks"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    active = sum(d["contributionCount"] > 0 for d in days)
    peak = max(d["contributionCount"] for d in days) or 1
    w, h = (420, 296) if mobile else (846, 262)
    d = Doc(w, h, f'{cal["totalContributions"]} {t["total"]}. {active} {t["days"]}.', THEMES[theme])
    c = d.c
    d.panel()
    m = 24 if mobile else 32
    d.text(m, 44, t["title"], "head", 19)
    facts = [(cal["totalContributions"], t["total"]), (active, t["days"])]
    x, y = m, 76
    for i, (n, label) in enumerate(facts):
        if mobile and i == 1:
            x, y = m, y + 26
        x += d.text(x, y, str(n), "head", 17, c["blue"]) + 6
        x += d.text(x, y, label, "body", 14, c["muted"]) + 24
    step = (w - 2 * m + 3) / len(weeks)
    cell, top = step - 3, 142 if mobile else 118
    last, names, last_x = None, t["months"].split(), -99
    for i, week in enumerate(weeks):
        x = m + i * step
        month = int(week["contributionDays"][0]["date"][5:7])
        if month != last and i < len(weeks) - 2:
            if last is not None and x - last_x > 34:
                d.text(x, top - 8, names[month - 1], "body", 11.5, c["muted"])
                last_x = x
            last = month
        for day in week["contributionDays"]:
            row = (dt.date.fromisoformat(day["date"]).weekday() + 1) % 7
            n = day["contributionCount"]
            level = 0 if not n else min(4, 1 + int(3.999 * (n / peak) ** .5))
            d.add(f'<rect x="{x:.1f}" y="{top+row*step:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="3" fill="{c["heat"][level]}"/>')
    ly = h - 19
    x = w - m - width(t["more"], "body", 11.5)
    d.text(x, ly, t["more"], "body", 11.5, c["muted"])
    for col in reversed(c["heat"]):
        x -= 15
        d.add(f'<rect x="{x:.1f}" y="{ly-9.5:.1f}" width="11" height="11" rx="3" fill="{col}"/>')
    d.text(x - 6, ly, t["less"], "body", 11.5, c["muted"], "end")
    d.save(f"stats/activity-{lang}-{theme}{'-mobile' if mobile else ''}")


def language_card(langs, lang, theme, mobile):
    t = T[lang]
    w, h = (420, 206) if mobile else (846, 132)
    d = Doc(w, h, t["langs"] + ": " + ", ".join(f'{n or t["other"]} {s:.1%}' for n, s in langs), THEMES[theme])
    c = d.c
    d.panel()
    m = 24 if mobile else 32
    d.text(m, 42, t["langs"], "head", 19)
    d.defs.append(f'<clipPath id="bar"><rect x="{m}" y="60" width="{w-2*m}" height="12" rx="6"/></clipPath>')
    x = m
    d.add('<g clip-path="url(#bar)">')
    for n, s in langs:
        wd = s * (w - 2 * m)
        d.add(f'<rect x="{x:.1f}" y="60" width="{max(wd-2, 1):.1f}" height="12" fill="{COLORS.get(n, c["muted"])}"/>')
        x += wd
    d.add("</g>")
    cols = 2 if mobile else len(langs)
    natural = [21 + width(f'{n or t["other"]}', "bold", 13) + width(f"{s:.1%}", "body", 13) for n, s in langs]
    gap = (w - 2 * m - sum(natural)) / max(1, len(langs) - 1)
    x = m
    for i, (n, s) in enumerate(langs):
        if mobile:
            x, y = m + (i % cols) * 190, 103 + (i // cols) * 26
        else:
            y = 104
        d.add(f'<circle cx="{x+5:.1f}" cy="{y-4.5}" r="5" fill="{COLORS.get(n, c["muted"])}"/>')
        adv = d.text(x + 16, y, n or t["other"], "bold", 13)
        d.text(x + 21 + adv, y, f"{s:.1%}", "body", 13, c["muted"])
        x += natural[i] + gap
    d.save(f"stats/languages-{lang}-{theme}{'-mobile' if mobile else ''}")


if __name__ == "__main__":
    user = fetch()
    langs = languages(user["repositories"]["nodes"])
    for lang in T:
        for theme in THEMES:
            for mobile in (False, True):
                activity(user, lang, theme, mobile)
                language_card(langs, lang, theme, mobile)
    print(user["contributionsCollection"]["contributionCalendar"]["totalContributions"], langs)
