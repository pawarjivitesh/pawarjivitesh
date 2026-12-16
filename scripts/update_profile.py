#!/usr/bin/env python3
"""Generate continuously animated Liquid Glass GIF cards for a GitHub profile."""
from __future__ import annotations

import html
import json
import math
import os
import sys
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
USERNAME = os.environ.get("GITHUB_USERNAME", "pawarjivitesh")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README = ROOT / "README.md"
REPO_GIF = ROOT / "generated-repositories-glass.gif"
LANG_GIF = ROOT / "generated-languages-glass.gif"
API = f"https://api.github.com/users/{USERNAME}/repos?type=public&sort=updated&per_page=100&page="
WIDTH = 1000
FRAMES = 24
FRAME_MS = 85  # 24 frames x 85 ms = 2.04 second seamless loop

def font(size, bold=False):
    candidates = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"]
    )
    for candidate in candidates:
        if os.path.exists(candidate):
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()

FONT_TITLE = font(17, True)
FONT_SUB = font(12)
FONT_NAME = font(17, True)
FONT_DESC = font(12)
FONT_META = font(11)
FONT_LANG = font(15, True)

def fetch_repositories():
    repos, page = [], 1
    while True:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "liquid-glass-profile-generator",
        }
        if TOKEN:
            headers["Authorization"] = f"Bearer {TOKEN}"
        request = urllib.request.Request(API + str(page), headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                batch = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"GitHub API HTTP {exc.code}: {detail}") from exc
        if not isinstance(batch, list):
            raise RuntimeError("Unexpected GitHub API response.")
        repos.extend(r for r in batch if not r.get("private", False))
        if len(batch) < 100:
            return repos
        page += 1

def rounded_gradient(size, phase, radius=22):
    """Create a moving blue/lavender pearlescent card with a continuous shimmer."""
    w, h = size
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    px = img.load()
    for x in range(w):
        # A smooth traveling highlight; phase returns exactly to its starting point.
        wave = (math.sin((x / w) * math.tau * 1.15 - phase * math.tau) + 1) / 2
        shimmer = max(0.0, 1.0 - abs(((x / w - phase) % 1.0) - 0.5) / 0.22)
        for y in range(h):
            vertical = y / max(1, h - 1)
            base = (
                239 + int(10 * wave) + int(3 * vertical),
                246 + int(5 * wave),
                255,
                236,
            )
            # Moving pearly highlight glides from left to right.
            glow = int(38 * shimmer)
            px[x, y] = (
                min(255, base[0] + glow),
                min(255, base[1] + glow),
                min(255, base[2] + glow),
                base[3],
            )
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    img.putalpha(Image.composite(img.getchannel("A"), Image.new("L", size, 0), mask))
    return img

def background(width, height, phase):
    img = Image.new("RGB", (width, height), (242, 246, 252))
    pix = img.load()
    for y in range(height):
        for x in range(width):
            # Gentle drifting ambient blue/lavender glow.
            dx = (x / width - (0.22 + 0.10 * math.sin(phase * math.tau))) ** 2
            dy = (y / height - 0.20) ** 2
            glow1 = max(0, 1 - math.sqrt(dx + dy) * 2.2)
            dx2 = (x / width - (0.82 - 0.08 * math.sin(phase * math.tau))) ** 2
            dy2 = (y / height - 0.88) ** 2
            glow2 = max(0, 1 - math.sqrt(dx2 + dy2) * 2.0)
            pix[x, y] = (
                min(255, int(247 - 12 * glow2)),
                min(255, int(249 - 8 * glow1)),
                255,
            )
    return img

def draw_card(canvas, box, phase, title, subtitle, description="", meta=""):
    x, y, w, h = box
    # Soft shadow.
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((x + 1, y + 7, x + w + 1, y + h + 7), radius=22,
                         fill=(83, 105, 139, 34))
    shadow = shadow.filter(ImageFilter.GaussianBlur(7))
    canvas.alpha_composite(shadow)
    glass = rounded_gradient((w, h), phase, 22)
    canvas.alpha_composite(glass, (x, y))
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((x, y, x + w, y + h), radius=22,
                        outline=(255, 255, 255, 235), width=2)
    # Top glass edge and a moving diagonal reflection.
    d.line((x + 20, y + 2, x + w - 22, y + 2), fill=(255, 255, 255, 245), width=2)
    sweep_x = x + int(((phase * 1.7) % 1.0) * (w + 120)) - 60
    d.polygon([(sweep_x, y + 4), (sweep_x + 38, y + 4),
               (sweep_x - 8, y + h - 4), (sweep_x - 46, y + h - 4)],
              fill=(255, 255, 255, 26))
    d.ellipse((x + 20, y + 20, x + 32, y + 32), fill=(133, 169, 216, 220))
    d.text((x + 43, y + 17), title[:38], font=FONT_NAME, fill=(48, 67, 94, 255))
    d.text((x + 20, y + 48), description[:76], font=FONT_DESC, fill=(105, 123, 148, 255))
    d.text((x + 20, y + h - 24), meta[:78], font=FONT_META, fill=(126, 142, 164, 255))

def make_panel(title, subtitle, cards, filename, card_height=94):
    cols = 2
    margin, gap_x, gap_y = 26, 20, 15
    card_w = (WIDTH - margin * 2 - gap_x) // 2
    rows = max(1, (len(cards) + cols - 1) // cols)
    height = 100 + rows * (card_height + gap_y) + 12
    frames = []
    for frame_index in range(FRAMES):
        phase = frame_index / FRAMES
        bg = background(WIDTH, height, phase).convert("RGBA")
        d = ImageDraw.Draw(bg)
        d.text((28, 19), title.upper(), font=FONT_TITLE, fill=(111, 130, 157, 255))
        d.text((28, 47), subtitle, font=FONT_SUB, fill=(145, 160, 180, 255))
        for i, (name, desc, meta) in enumerate(cards):
            col, row = i % cols, i // cols
            x = margin + col * (card_w + gap_x)
            y = 82 + row * (card_height + gap_y)
            draw_card(bg, (x, y, card_w, card_height), (phase + i * 0.11) % 1,
                      name, "", desc, meta)
        # GIF has no alpha. Convert to adaptive palette after rendering.
        frames.append(bg.convert("RGB").convert("P", palette=Image.Palette.ADAPTIVE, colors=256))
    frames[0].save(filename, save_all=True, append_images=frames[1:],
                   duration=FRAME_MS, loop=0, optimize=True, disposal=2)

def replace_between(text, start_marker, end_marker, replacement):
    start, end = text.find(start_marker), text.find(end_marker)
    if start < 0 or end < 0 or end < start:
        raise RuntimeError(f"README marker missing or out of order: {start_marker}")
    return text[:start + len(start_marker)] + "\n" + replacement + "\n" + text[end:]

def main():
    repos = fetch_repositories()
    repos.sort(key=lambda r: r.get("updated_at") or "", reverse=True)
    repo_cards = []
    for repo in repos:
        desc = (repo.get("description") or "No description added yet.").strip()
        lang = repo.get("language") or "Language not specified"
        stars = int(repo.get("stargazers_count") or 0)
        repo_cards.append((repo.get("name") or "Repository", desc, f"{lang}  ·  ★ {stars}"))
    if not repo_cards:
        repo_cards = [("No public repositories", "Public repositories will appear here.", "Synced from GitHub")]
    make_panel("All public repositories",
               f"{len(repos)} public repositories · updated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
               repo_cards, REPO_GIF)

    language_counts = Counter(r.get("language") for r in repos if r.get("language"))
    language_cards = [(lang, f"{count} repositories detected", "Primary repository language")
                      for lang, count in language_counts.most_common(8)]
    if not language_cards:
        language_cards = [("No language data", "No primary languages detected yet.", "Synced from GitHub")]
    make_panel("Languages across public repositories",
               "Live language summary · soft continuous gradient shimmer",
               language_cards, LANG_GIF, card_height=82)

    readme = README.read_text(encoding="utf-8")
    readme = replace_between(
        readme, "<!-- REPOSITORIES_START -->", "<!-- REPOSITORIES_END -->",
        '<div align="center">\n  <img src="generated-repositories-glass.gif" width="100%" alt="Continuously animated glass tiles for all public repositories" />\n</div>'
    )
    # If the language image is already present, replace its SVG with GIF.
    readme = readme.replace('src="generated-languages-glass.svg"',
                            'src="generated-languages-glass.gif"')
    links = []
    for repo in repos:
        name = repo.get("name") or "Repository"
        url = repo.get("html_url") or f"https://github.com/{USERNAME}"
        suffix = f" — {(repo.get('description') or '').strip()}" if repo.get("description") else ""
        if repo.get("language"):
            suffix += f" · `{repo['language']}`"
        links.append(f"- [{name}]({url}){suffix}")
    readme = replace_between(readme, "<!-- REPOSITORY_LINKS_START -->",
                             "<!-- REPOSITORY_LINKS_END -->",
                             "\n".join(links) if links else "_No public repositories found._")
    README.write_text(readme, encoding="utf-8")
    print(f"Generated continuously animated GIF tiles for {len(repos)} public repositories.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Profile update failed: {exc}", file=sys.stderr)
        sys.exit(1)
