"""Builds the animated profile SVGs. Edit the data below, then run: python generate.py"""
from xml.sax.saxutils import escape

HANDLE = "mohamedelturky"
TAGLINE = "Software Engineering student | Backend, Cloud, Security"
# (language, color, [up to 3 repo names, about 24 characters each])
GROUPS = [
    ("Java",       "#e8903a", ["Cinemate", "Email-Website"]),
    ("Python",     "#4b9fe1", ["AI-model-for-quran-test-"]),
    ("C#",         "#9b7bea", ["TaskAPI", "Day7-OOPDemoLap"]),
    ("JavaScript", "#d4b200", ["Paint-Project"]),
]
THEMES = {
    "dark":  dict(bg="#0d1117", card="#161b22", text="#e6edf3", muted="#8b949e", line="#30363d"),
    "light": dict(bg="#ffffff", card="#f6f8fa", text="#1f2328", muted="#59636e", line="#d0d7de"),
}

def build(t):
    W, row = 900, 62
    total = sum(len(g[2]) for g in GROUPS)
    H = 130 + total * row + 20
    root_y = 130 + total * row / 2
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">',
         f'<rect width="{W}" height="{H}" rx="14" fill="{t["bg"]}"/>',
         f'<text x="32" y="48" font-size="26" font-weight="700" fill="{t["text"]}">@{escape(HANDLE)}</text>',
         f'<text x="32" y="76" font-size="14" fill="{t["muted"]}">{escape(TAGLINE)}</text>',
         f'<line x1="32" y1="98" x2="{W-32}" y2="98" stroke="{t["line"]}"/>']

    def box(x, y, w, label, color):
        o.append(f'<rect x="{x}" y="{y-19}" width="{w}" height="38" rx="8" fill="{t["card"]}" stroke="{color}" stroke-width="1.5"/>'
                 f'<text x="{x+w/2}" y="{y+5}" text-anchor="middle" font-size="14" font-weight="600" fill="{t["text"]}">{escape(label)}</text>')

    def link(x1, y1, x2, y2, color, delay):
        mid = (x1 + x2) / 2
        d = f"M{x1},{y1} C{mid},{y1} {mid},{y2} {x2},{y2}"
        o.append(f'<path d="{d}" fill="none" stroke="{t["line"]}" stroke-width="2"/>')
        o.append(f'<circle r="4" fill="{color}" opacity="0"><animateMotion path="{d}" dur="2.4s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
                 f'<set attributeName="opacity" to="1" begin="{delay:.2f}s"/></circle>')

    index, nodes = 0, []
    for g, (lang, color, repos) in enumerate(GROUPS):
        ys = [130 + (index + i) * row + row / 2 for i in range(len(repos))]
        gy = sum(ys) / len(ys)
        link(182, root_y, 330, gy, color, g * 0.35)
        for i, (name, y) in enumerate(zip(repos, ys)):
            link(470, gy, 600, y, color, 1.2 + (index + i) * 0.25)
            nodes.append((600, y, 268, name, color))
            nodes.append(("dot", 850, y, color, (index + i) * 0.4))
        nodes.append((330, gy, 140, lang, color))
        index += len(repos)

    for n in nodes:
        if n[0] == "dot":
            _, x, y, color, delay = n
            o.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"><animate attributeName="opacity" values="1;0.2;1" dur="2s" begin="{delay:.1f}s" repeatCount="indefinite"/></circle>')
        else:
            box(*n)
    o.append(f'<circle cx="107" cy="{root_y}" r="75" fill="none" stroke="#2ea043"><animate attributeName="r" values="62;82" dur="2.4s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="0.8;0" dur="2.4s" repeatCount="indefinite"/></circle>')
    box(32, root_y, 150, "my-cloud", "#2ea043")
    return "\n".join(o + ["</svg>"])

for mode, theme in THEMES.items():
    with open(f"profile-{mode}.svg", "w", encoding="utf-8") as f:
        f.write(build(theme))
