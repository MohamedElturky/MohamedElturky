#!/usr/bin/env python3
"""Generate an animated GitHub-repository metro map GIF."""
import json
import os
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

USERNAME = os.getenv("GITHUB_USERNAME", "MohamedElturky")
OUT = Path("assets/metro-map.gif")
W, H = 1200, 620
BG = (10, 15, 22)
PANEL = (15, 23, 34)
TEXT = (231, 237, 245)
MUTED = (139, 151, 166)
PALETTE = [
    (52, 152, 219), (236, 159, 47), (151, 105, 230),
    (238, 211, 76), (37, 181, 151), (226, 92, 105),
]

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()

def github_repos():
    url = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-metro-generator"})
    with urllib.request.urlopen(req, timeout=30) as response:
        data = json.load(response)
    return [r for r in data if not r.get("fork") and not r.get("private")]

def short_name(name, limit=20):
    return name if len(name) <= limit else name[:limit - 1] + "…"

def build_frames(repos):
    groups = defaultdict(list)
    for repo in repos:
        language = repo.get("language") or "Other"
        groups[language].append(repo)
    ordered = sorted(groups.items(), key=lambda item: (-len(item[1]), item[0]))[:6]
    if not ordered:
        ordered = [("Projects", [])]

    # Keep the most recently updated repositories per language.
    ordered = [(lang, sorted(items, key=lambda r: r.get("pushed_at") or "", reverse=True)[:4]) for lang, items in ordered]
    frames = []
    font_title, font_small, font_label = font(29, True), font(15), font(17, True)
    colors = PALETTE[:len(ordered)]
    center = (W // 2, H // 2 + 8)
    left_x, right_x = 120, 1080
    top, bottom = 145, 505
    ys = [top + i * (bottom - top) / max(1, len(ordered)-1) for i in range(len(ordered))]
    if len(ys) == 1:
        ys = [H // 2]

    for frame_no in range(24):
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((24, 24, W-24, H-24), radius=24, fill=PANEL, outline=(36, 49, 65), width=2)
        d.text((64, 54), "COMMIT METRO", font=font(13, True), fill=(75, 205, 137))
        d.text((64, 78), "Every line is a language, every stop a project", font=font_title, fill=TEXT)
        d.text((64, 122), f"@{USERNAME}  ·  {len(repos)} public repositories scanned", font=font_small, fill=MUTED)

        for i, (lang, items) in enumerate(ordered):
            y = int(ys[i])
            color = colors[i]
            # Orthogonal rail from left to interchange to right.
            d.line([(left_x, y), (center[0]-110, y)], fill=color, width=10)
            d.line([(center[0]-110, y), center], fill=color, width=10)
            d.line([center, (center[0]+110, y)], fill=color, width=10)
            d.line([(center[0]+110, y), (right_x, y)], fill=color, width=10)
            # Language badge.
            d.rounded_rectangle((left_x-12, y-19, left_x+112, y+19), radius=18, fill=color)
            d.text((left_x+1, y-10), short_name(lang, 12), font=font(14, True), fill=(10, 15, 22))
            # Repository stations distributed on both sides.
            count = max(1, len(items))
            for j, repo in enumerate(items):
                x = int(260 + j * (330 / max(1, count-1))) if j < 2 else int(700 + (j-2) * (300 / max(1, count-3)))
                x = max(255, min(1035, x))
                d.ellipse((x-10, y-10, x+10, y+10), fill=BG, outline=color, width=5)
                name = short_name(repo.get("name", "project"), 17)
                box = d.textbbox((0, 0), name, font=font_small)
                label_x = max(210, min(W-220, x - (box[2]-box[0])//2))
                label_y = y - 34 if (j+i) % 2 == 0 else y + 17
                d.text((label_x, label_y), name, font=font_small, fill=TEXT)
            # Moving train light.
            progress = (frame_no / 23 + i * 0.17) % 1.0
            tx = int(left_x + 960 * progress)
            d.rounded_rectangle((tx-12, y-8, tx+12, y+8), radius=7, fill=(244, 248, 252), outline=color, width=3)

        # Central interchange ring and avatar-like hub.
        d.ellipse((center[0]-52, center[1]-52, center[0]+52, center[1]+52), outline=(51, 171, 112), width=4)
        d.ellipse((center[0]-39, center[1]-39, center[0]+39, center[1]+39), fill=(28, 42, 54), outline=TEXT, width=3)
        initials = "ME"
        bb = d.textbbox((0, 0), initials, font=font(25, True))
        d.text((center[0]-(bb[2]-bb[0])/2, center[1]-(bb[3]-bb[1])/2-3), initials, font=font(25, True), fill=TEXT)
        d.text((64, H-65), "PROJECTS UPDATE AUTOMATICALLY VIA GITHUB ACTIONS", font=font(12, True), fill=MUTED)
        d.text((W-240, H-65), "GITHUB.COM/" + USERNAME.upper(), font=font(12, True), fill=MUTED)
        frames.append(im)
    return frames

def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    repos = github_repos()
    frames = build_frames(repos)
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=110, loop=0, optimize=True)
    print(f"Generated {OUT} from {len(repos)} public repositories.")

if __name__ == "__main__":
    main()
