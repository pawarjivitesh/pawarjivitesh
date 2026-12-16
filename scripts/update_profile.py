#!/usr/bin/env python3
from __future__ import annotations
import html, json, os, sys, urllib.error, urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USERNAME = os.environ.get("GITHUB_USERNAME", "pawarjivitesh")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README = ROOT / "README.md"
REPO_SVG = ROOT / "generated-repositories-glass.svg"
LANG_SVG = ROOT / "generated-languages-glass.svg"
API = f"https://api.github.com/users/{USERNAME}/repos?type=public&sort=updated&per_page=100&page="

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

def svg_shell(title, subtitle, content, height):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img">
<title>{html.escape(title)}</title>
<defs>
 <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#f7f9fc"/><stop offset="1" stop-color="#e9eef7"/></linearGradient>
 <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#fff" stop-opacity=".94"/><stop offset=".48" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#dce8f8" stop-opacity=".62"/></linearGradient>
 <filter id="shadow" x="-15%" y="-25%" width="130%" height="160%"><feGaussianBlur in="SourceAlpha" stdDeviation="8"/><feOffset dy="7"/><feComponentTransfer><feFuncA type="linear" slope=".15"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<rect width="1200" height="{height}" rx="28" fill="url(#bg)"/>
<circle cx="75" cy="30" r="130" fill="#c7e0ff" opacity=".25"/>
<circle cx="1110" cy="{height-20}" r="145" fill="#d9cefa" opacity=".24"/>
<g font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif">
<text x="32" y="39" font-size="13" letter-spacing="2.5" fill="#8292a8" font-weight="650">{html.escape(title.upper())}</text>
<text x="32" y="62" font-size="12" fill="#98a6b8">{html.escape(subtitle)}</text>
{content}
</g></svg>'''

def make_repo_svg(repos):
    if not repos:
        return svg_shell("Public repositories", "Automatically synced from GitHub",
                         '<text x="40" y="125" font-size="18" fill="#52647d">No public repositories found.</text>', 170)
    cols, card_w, card_h, gap_x, gap_y = 2, 548, 92, 24, 16
    rows = (len(repos) + cols - 1) // cols
    height = 90 + rows * (card_h + gap_y) + 18
    pieces = []
    for i, repo in enumerate(repos):
        col, row = i % cols, i // cols
        x, y = 32 + col * (card_w + gap_x), 88 + row * (card_h + gap_y)
        name = html.escape(repo.get("name") or "Untitled repository")
        desc = html.escape(repo.get("description") or "No description added yet.")
        if len(desc) > 66:
            desc = desc[:63] + "..."
        lang = html.escape(repo.get("language") or "Not specified")
        stars = int(repo.get("stargazers_count") or 0)
        pieces.append(f'''
<g filter="url(#shadow)">
 <rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="22" fill="url(#glass)" stroke="#fff" stroke-width="1.7"/>
 <path d="M{x+18} {y+2}H{x+card_w-22}" stroke="#fff" stroke-width="2" opacity=".95"/>
 <circle cx="{x+25}" cy="{y+27}" r="6" fill="#9bb8df"/>
 <text x="{x+43}" y="{y+32}" font-size="17" fill="#30445f" font-weight="650">{name}</text>
 <text x="{x+22}" y="{y+58}" font-size="12.5" fill="#718199">{desc}</text>
 <text x="{x+22}" y="{y+78}" font-size="11" fill="#8a98aa">{lang} · ★ {stars}</text>
</g>''')
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return svg_shell("All public repositories", f"{len(repos)} public repositories · synced {stamp}", "\n".join(pieces), height)

def make_language_svg(repos):
    counts = Counter(r.get("language") for r in repos if r.get("language"))
    items = counts.most_common(8) or [("No language data", 0)]
    cols, card_w, card_h, gap = 4, 270, 82, 18
    rows = (len(items) + cols - 1) // cols
    height = 90 + rows * (card_h + 15) + 18
    pieces = []
    for i, (language, count) in enumerate(items):
        x, y = 32 + (i % cols) * (card_w + gap), 88 + (i // cols) * (card_h + 15)
        pieces.append(f'''
<g filter="url(#shadow)">
 <rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="20" fill="url(#glass)" stroke="#fff" stroke-width="1.6"/>
 <circle cx="{x+24}" cy="{y+27}" r="6" fill="#9bb8df"/>
 <text x="{x+42}" y="{y+32}" font-size="15" fill="#344761" font-weight="650">{html.escape(str(language))}</text>
 <text x="{x+22}" y="{y+61}" font-size="12" fill="#7b8ba1">{count} {'repository' if count == 1 else 'repositories'}</text>
</g>''')
    return svg_shell("Languages across public repositories", "Detected from each repository's primary language",
                     "\n".join(pieces), height)

def replace_between(text, start_marker, end_marker, replacement):
    start, end = text.find(start_marker), text.find(end_marker)
    if start < 0 or end < 0 or end < start:
        raise RuntimeError(f"README marker missing or out of order: {start_marker}")
    return text[:start + len(start_marker)] + "\n" + replacement + "\n" + text[end:]

def main():
    repos = fetch_repositories()
    repos.sort(key=lambda r: r.get("updated_at") or "", reverse=True)
    REPO_SVG.write_text(make_repo_svg(repos), encoding="utf-8")
    LANG_SVG.write_text(make_language_svg(repos), encoding="utf-8")
    readme = README.read_text(encoding="utf-8")
    readme = replace_between(
        readme, "<!-- REPOSITORIES_START -->", "<!-- REPOSITORIES_END -->",
        '<div align="center">\n  <img src="generated-repositories-glass.svg" width="100%" alt="Automatically generated public repository glass tiles" />\n</div>'
    )
    links = []
    for repo in repos:
        name = repo.get("name") or "Repository"
        url = repo.get("html_url") or f"https://github.com/{USERNAME}"
        description = (repo.get("description") or "").strip()
        suffix = f" — {description}" if description else ""
        language = repo.get("language")
        if language:
            suffix += f" · `{language}`"
        links.append(f"- [{name}]({url}){suffix}")
    readme = replace_between(readme, "<!-- REPOSITORY_LINKS_START -->",
                             "<!-- REPOSITORY_LINKS_END -->",
                             "\n".join(links) if links else "_No public repositories found._")
    README.write_text(readme, encoding="utf-8")
    print(f"Updated profile from {len(repos)} public repositories.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Profile update failed: {exc}", file=sys.stderr)
        sys.exit(1)
