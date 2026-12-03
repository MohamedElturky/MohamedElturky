"""Generates the animated profile SVGs.  --sample renders offline preview data."""
import datetime as dt, json, os, random, sys, textwrap, urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USER = os.environ.get("PROFILE_USER", "mohamedelturky")
TAGLINE = "Software Engineering Student | Backend Developer | Full Stack Enthusiast"
FEATURED = []   # e.g. ["Cinemate", "TaskAPI"]; empty = your pinned repos, else most-starred
# Used only when a repo has no description on GitHub
DESCRIPTIONS = {
    "NHA-4-168": "Universe (.NET): I built the student and admin dashboards, front end and back end",
    "Cinemate": "Movie social platform: streaming, forums, reviews and synchronized watch parties",
    "TaskAPI": "A REST API for creating and managing tasks",
    "AI-model-for-quran-test-": "An AI model for testing Quran knowledge",
    "Paint-Project": "A drawing application built in JavaScript",
    "Email-Website": "A web-based email application",
    "neetcode-submissions": "My solutions to NeetCode problems",
    "Day7-OOPDemoLap": "Lab exercises on object-oriented programming in C#",
}
OUT = Path(__file__).resolve().parent.parent / "assets"
W = 900
THEMES = {"dark": ("#0d1117", "#161b22", "#e6edf3", "#8b949e", "#30363d"),
          "light": ("#ffffff", "#f6f8fa", "#1f2328", "#59636e", "#d0d7de")}
ACCENT = "#2ea043"

QUERY = """query($login:String!){user(login:$login){name followers{totalCount}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){
  totalCount nodes{name description stargazerCount forkCount primaryLanguage{name color}
   languages(first:10){edges{size node{name color}}}}}
 pinnedItems(first:6,types:REPOSITORY){nodes{... on Repository{name description stargazerCount forkCount primaryLanguage{name color}}}}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""

def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        sys.exit(f"GitHub API error: {body['errors']}")
    return parse(body["data"]["user"])

def parse(u):
    repos = [r for r in u["repositories"]["nodes"] if r["name"].lower() != USER.lower()]
    sizes = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            k = (e["node"]["name"], e["node"]["color"] or "#888888")
            sizes[k] = sizes.get(k, 0) + e["size"]
    total = sum(sizes.values()) or 1
    def to_card(r):
        return {"name": r["name"], "desc": r["description"] or DESCRIPTIONS.get(r["name"], "No description yet"),
              "stars": r["stargazerCount"], "forks": r["forkCount"],
              "lang": (r["primaryLanguage"] or {}).get("name") or "Other",
              "color": (r["primaryLanguage"] or {}).get("color") or "#888888"}
    cards = [to_card(r) for r in repos]
    pinned = [to_card(r) for r in u["pinnedItems"]["nodes"]]
    picked = [c for n in FEATURED for c in pinned + cards if c["name"].lower() == n.lower()] or pinned or sorted(cards, key=lambda c: -c["stars"])
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    longest = run = 0
    for n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    current = 0
    for n in reversed(days if days and days[-1] else days[:-1]):  # today may still be empty
        if not n: break
        current += 1
    return {"name": u["name"] or USER, "followers": u["followers"]["totalCount"],
            "repos": u["repositories"]["totalCount"], "stars": sum(c["stars"] for c in cards),
            "map": cards, "cards": picked[:6],
            "langs": [(n, c, s * 100 / total) for (n, c), s in sorted(sizes.items(), key=lambda x: -x[1])[:5]],
            "weeks": [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"][-26:]],
            "current": current, "longest": longest, "year": cal["totalContributions"]}

def sample():
    def c(name, lang, color, desc="Sample description", stars=0, forks=0):
        return dict(name=name, lang=lang, color=color, desc=desc, stars=stars, forks=forks)
    J, P, S, N = ("Java", "#b07219"), ("Python", "#3572A5"), ("JavaScript", "#d4b200"), ("C#", "#8957e5")
    m = [c("Cinemate", *J, "Movie social platform: streaming, forums, reviews and watch parties", 3, 3),
         c("AI-model-for-quran-test-", *P, DESCRIPTIONS["AI-model-for-quran-test-"]), c("TaskAPI", *N, DESCRIPTIONS["TaskAPI"]), c("Paint-Project", *S, DESCRIPTIONS["Paint-Project"]),
         c("Email-Website", *J), c("neetcode-submissions", *P), c("Day7-OOPDemoLap", *N)]
    r = random.Random(7)
    return dict(name="Mohamed Mostafa", followers=11, repos=21, stars=6, map=m, cards=m[:4],
        langs=[("Python", "#3572A5", 81), ("HTML", "#e34c26", 7), ("C", "#777777", 6), ("Perl", "#0298c3", 2), ("JavaScript", "#d4b200", 1)],
        weeks=[[r.choice([0, 0, 0, 1, 2, 5]) for _ in range(7)] for _ in range(26)],
        current=0, longest=18, year=311)

def text(x, y, s, fill, size=14, extra=""):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" {extra}>{escape(str(s))}</text>'

def clip(s, n):
    return s if len(s) <= n else s[:n - 1] + "…"

def svg(h, t, body, title=None):
    bg, card, fg, muted, line = t
    head = f'<rect width="{W}" height="{h}" rx="14" fill="{card}" stroke="{line}"/>'
    if title:
        head += f'<rect x="24" y="22" width="5" height="18" rx="2" fill="{ACCENT}"/>' + text(40, 37, title, fg, 16, 'font-weight="700"')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
            f'font-family="Segoe UI,Helvetica,Arial,sans-serif">{head}{body}</svg>')

def hero(d, t):
    bg, card, fg, muted, line = t
    groups = {}
    for r in d["map"]:
        groups.setdefault((r["lang"], r["color"]), []).append(r["name"])
    groups = sorted(groups.items(), key=lambda g: -len(g[1]))[:4]
    h, cx, cy = 420, 450, 220
    spots = [(40, 100), (860, 100), (40, 350), (860, 350)]
    o = [text(30, 40, f"@{USER}", fg, 24, 'font-weight="700"'), text(30, 62, TAGLINE, muted, 13)]
    for i, (((lang, color), names), (x, y)) in enumerate(zip(groups, spots)):
        side = 1 if x < cx else -1
        bend = x + side * 280
        path = f"M{x},{y} L{bend},{y} L{cx},{cy}"
        o.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="6" stroke-linejoin="round"/>')
        o.append(f'<rect x="-9" y="-5" width="18" height="10" rx="4" fill="{fg}"><animateMotion path="{path}" dur="{4 + i * .6}s" repeatCount="indefinite" rotate="auto"/></rect>')
        for j, name in enumerate(names[:2]):
            sx = x + side * (110 + j * 140)
            o.append(f'<circle cx="{sx}" cy="{y}" r="8" fill="{bg}" stroke="{color}" stroke-width="4"/>')
            o.append(text(sx, y - 16 if j == 0 else y + 28, clip(name, 20), fg, 12, 'text-anchor="middle"'))
        lx = x - 10 if side > 0 else x - 90
        o.append(f'<rect x="{lx}" y="{y - 13}" width="100" height="26" rx="13" fill="{color}"/>')
        o.append(text(lx + 50, y + 4, lang, "#ffffff", 12, 'text-anchor="middle" font-weight="700"'))
    o.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="none" stroke="{ACCENT}" stroke-width="2"><animate attributeName="r" values="32;60" dur="2s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="2s" repeatCount="indefinite"/></circle>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="32" fill="{bg}" stroke="{fg}" stroke-width="4"/>')
    o.append(text(cx, cy + 7, "".join(w[0] for w in d["name"].split()[:2]).upper(), fg, 20, 'text-anchor="middle" font-weight="700"'))
    return svg(h, t, "".join(o))

def about(d, t):
    fg, muted = t[2], t[3]
    return svg(170, t, text(40, 90, d["name"], fg, 30, 'font-weight="800"') + text(40, 120, TAGLINE, fg, 15)
               + text(40, 147, f'{d["followers"]} followers · {d["repos"]} repositories · ★ {d["stars"]} stars', muted, 13), "About")

def projects(d, t):
    bg, card, fg, muted, line = t
    o = []
    for i, c in enumerate(d["cards"]):
        x, y = 24 + (i % 2) * 432, 58 + (i // 2) * 142
        o.append(f'<g><animate attributeName="opacity" values="0;1" dur="{0.5 + i * .3}s" fill="freeze"/>'
                 f'<rect x="{x}" y="{y}" width="420" height="130" rx="10" fill="{bg}" stroke="{line}"/>')
        o.append(text(x + 18, y + 30, clip(c["name"], 36), fg, 16, 'font-weight="700"'))
        for j, ln in enumerate(textwrap.wrap(c["desc"], 52, max_lines=2, placeholder="…")):
            o.append(text(x + 18, y + 55 + j * 19, ln, muted, 13))
        o.append(f'<circle cx="{x + 24}" cy="{y + 108}" r="6" fill="{c["color"]}"/>')
        o.append(text(x + 36, y + 113, f'{c["lang"]}    ★ {c["stars"]}    ⑂ {c["forks"]}', muted, 12) + "</g>")
    return svg(58 + max(1, (len(d["cards"]) + 1) // 2) * 142 + 12, t, "".join(o), "Featured projects")

def languages(d, t):
    fg, muted, line = t[2], t[3], t[4]
    o = []
    for i, (name, color, pct) in enumerate(d["langs"]):
        y, w = 72 + i * 34, max(8, 560 * pct / 100)
        o.append(text(40, y + 10, name, fg, 14, 'font-weight="600"') + f'<rect x="210" y="{y}" width="560" height="12" rx="6" fill="{line}"/>')
        # full width is the base value, so the bar is still correct if animation is unsupported
        o.append(f'<rect x="210" y="{y}" width="{w:.1f}" height="12" rx="6" fill="{color}"><animate attributeName="width" from="0" to="{w:.1f}" dur="1.4s" fill="freeze"/></rect>')
        o.append(text(860, y + 11, f"{pct:.0f}%", muted, 13, 'text-anchor="end"'))
    return svg(72 + len(d["langs"]) * 34 + 10, t, "".join(o), "Languages")

def activity(d, t):
    fg, muted, line = t[2], t[3], t[4]
    peak = max([n for w in d["weeks"] for n in w] + [1])
    o = []
    for i, week in enumerate(d["weeks"]):
        for j, n in enumerate(week):
            x, y = 40 + i * 19, 62 + j * 19
            o.append(f'<rect x="{x}" y="{y}" width="15" height="15" rx="3" fill="{line}" opacity="0.5"/>')
            if n:
                o.append(f'<rect x="{x}" y="{y}" width="15" height="15" rx="3" fill="{ACCENT}" opacity="{0.35 + 0.65 * n / peak:.2f}">'
                         f'<animate attributeName="height" values="15;15;7;15;15" keyTimes="0;{i / 32:.3f};{(i + 2) / 32:.3f};{(i + 4) / 32:.3f};1" dur="4s" repeatCount="indefinite"/></rect>')
    for i, (label, value) in enumerate([("CURRENT STREAK", f'{d["current"]} days'), ("LONGEST STREAK", f'{d["longest"]} days'), ("CONTRIBUTIONS, PAST YEAR", d["year"])]):
        o.append(text(600, 70 + i * 50, label, muted, 11) + text(600, 94 + i * 50, value, fg, 21, 'font-weight="800"'))
    return svg(220, t, "".join(o), "Activity · last 26 weeks")

SECTIONS = dict(hero=hero, about=about, projects=projects, languages=languages, activity=activity)

def main():
    d = sample() if "--sample" in sys.argv else fetch()
    OUT.mkdir(exist_ok=True)
    for name, fn in SECTIONS.items():
        for mode, theme in THEMES.items():
            (OUT / f"{name}-{mode}.svg").write_text(fn(d, theme), encoding="utf-8")

if __name__ == "__main__":
    main()
