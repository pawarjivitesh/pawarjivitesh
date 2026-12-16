# Generate animated Liquid Glass SVG cards for pawarjivitesh.
from __future__ import annotations
import html, json, os, sys, urllib.error, urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USERNAME = os.environ.get("GITHUB_USERNAME", "pawarjivitesh")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README = ROOT / "README.md"
API = f"https://api.github.com/users/{USERNAME}/repos?type=public&sort=updated&per_page=100&page="

def fetch_repositories():
    repos, page = [], 1
    while True:
        headers = {"Accept": "application/vnd.github+json",
                   "X-GitHub-Api-Version": "2022-11-28",
                   "User-Agent": "liquid-glass-profile-generator"}
        if TOKEN:
            headers["Authorization"] = f"Bearer {TOKEN}"
        req = urllib.request.Request(API + str(page), headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                batch = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"GitHub API HTTP {exc.code}: {exc.read().decode(errors='replace')}") from exc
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
 <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#f7f9fc"/><stop offset="1" stop-color="#e9eef7"/>
 </linearGradient>
 <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#ffffff" stop-opacity=".96">
   <animate attributeName="stop-color" values="#ffffff;#e8f3ff;#f2eaff;#ffffff" dur="16s" repeatCount="indefinite"/>
  </stop>
  <stop offset=".48" stop-color="#ffffff" stop-opacity=".55">
   <animate attributeName="stop-opacity" values=".48;.72;.52;.48" dur="11s" repeatCount="indefinite"/>
  </stop>
  <stop offset="1" stop-color="#dce8f8" stop-opacity=".66">
   <animate attributeName="stop-color" values="#dce8f8;#d7eaff;#e8ddff;#dce8f8" dur="19s" repeatCount="indefinite"/>
  </stop>
  <animateTransform attributeName="gradientTransform" type="translate"
    values="-0.12 0;0.12 0;-0.12 0" dur="18s" repeatCount="indefinite"/>
 </linearGradient>
 <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#ffffff" stop-opacity="0"/>
  <stop offset=".48" stop-color="#ffffff" stop-opacity=".55"/>
  <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
  <animate attributeName="x1" values="-1;0;1" dur="10s" repeatCount="indefinite"/>
  <animate attributeName="x2" values="0;1;2" dur="10s" repeatCount="indefinite"/>
 </linearGradient>
 <filter id="shadow" x="-15%" y="-25%" width="130%" height="160%">
  <feGaussianBlur in="SourceAlpha" stdDeviation="8"/><feOffset dy="7"/>
  <feComponentTransfer><feFuncA type="linear" slope=".15"/></feComponentTransfer>
  <feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
 </filter>
</defs>
<rect width="1200" height="{height}" rx="28" fill="url(#bg)"/>
<circle cx="75" cy="30" r="130" fill="#c7e0ff" opacity=".25">
 <animate attributeName="opacity" values=".16;.34;.16" dur="13s" repeatCount="indefinite"/>
</circle>
<circle cx="1110" cy="{height-20}" r="145" fill="#d9cefa" opacity=".24">
 <animate attributeName="opacity" values=".14;.32;.14" dur="17s" repeatCount="indefinite"/>
</circle>
<g font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif">
<text x="32" y="39" font-size="13" letter-spacing="2.5" fill="#8292a8" font-weight="650">{html.escape(title.upper())}</text>
<text x="32" y="62" font-size="12" fill="#98a6b8">{html.escape(subtitle)}</text>
{content}
</g></svg>'''

def repo_svg(repos):
    if not repos:
        return svg_shell("Public repositories", "Automatically synced from GitHub",
                         '<text x="40" y="125" font-size="18" fill="#52647d">No public repositories found.</text>', 170)
    card_w, card_h, gap_x, gap_y = 548, 92, 24, 16
    rows = (len(repos) + 1) // 2
    height = 90 + rows * (card_h + gap_y) + 18
    cards = []
    for i, repo in enumerate(repos):
        x, y = 32 + (i % 2) * (card_w + gap_x), 88 + (i // 2) * (card_h + gap_y)
        name = html.escape(repo.get("name") or "Untitled repository")
        desc = html.escape(repo.get("description") or "No description added yet.")
        if len(desc) > 66:
            desc = desc[:63] + "..."
        lang = html.escape(repo.get("language") or "Not specified")
        stars = int(repo.get("stargazers_count") or 0)
        cards.append(f'''
<g filter="url(#shadow)">
 <rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="22" fill="url(#glass)" stroke="#fff" stroke-width="1.7"/>
 <rect x="{x+2}" y="{y+2}" width="{card_w-4}" height="{card_h-4}" rx="20" fill="url(#shine)" opacity=".25"/>
 <path d="M{x+18} {y+2}H{x+card_w-22}" stroke="#fff" stroke-width="2" opacity=".95"/>
 <circle cx="{x+25}" cy="{y+27}" r="6" fill="#9bb8df"/>
 <text x="{x+43}" y="{y+32}" font-size="17" fill="#30445f" font-weight="650">{name}</text>
 <text x="{x+22}" y="{y+58}" font-size="12.5" fill="#718199">{desc}</text>
 <text x="{x+22}" y="{y+78}" font-size="11" fill="#8a98aa">{lang} - ★ {stars}</text>
</g>''')
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return svg_shell("All public repositories", f"{len(repos)} public repositories · synced {stamp}", "\n".join(cards), height)

def language_svg(repos):
    counts = Counter(r.get("language") for r in repos if r.get("language"))
    items = counts.most_common(8) or [("No language data", 0)]
    card_w, card_h, gap = 270, 82, 18
    rows = (len(items) + 3) // 4
    height = 90 + rows * (card_h + 15) + 18
    cards = []
    for i, (language, count) in enumerate(items):
        x, y = 32 + (i % 4) * (card_w + gap), 88 + (i // 4) * (card_h + 15)
        cards.append(f'''
<g filter="url(#shadow)">
 <rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="20" fill="url(#glass)" stroke="#fff" stroke-width="1.6"/>
 <rect x="{x+2}" y="{y+2}" width="{card_w-4}" height="{card_h-4}" rx="18" fill="url(#shine)" opacity=".22"/>
 <circle cx="{x+24}" cy="{y+27}" r="6" fill="#9bb8df"/>
 <text x="{x+42}" y="{y+32}" font-size="15" fill="#344761" font-weight="650">{html.escape(str(language))}</text>
 <text x="{x+22}" y="{y+61}" font-size="12" fill="#7b8ba1">{count} {'repository' if count == 1 else 'repositories'}</text>
</g>''')
    return svg_shell("Languages across public repositories", "Detected from each repository's primary language", "\n".join(cards), height)

def replace_between(text, start_marker, end_marker, replacement):
    start, end = text.find(start_marker), text.find(end_marker)
    if start < 0 or end < 0 or end < start:
        raise RuntimeError(f"README marker missing or out of order: {start_marker}")
    return text[:start + len(start_marker)] + "\n" + replacement + "\n" + text[end:]

def main():
    repos = fetch_repositories()
    repos.sort(key=lambda r: r.get("updated_at") or "", reverse=True)
    (ROOT / "generated-repositories-glass.svg").write_text(repo_svg(repos), encoding="utf-8")
    (ROOT / "generated-languages-glass.svg").write_text(language_svg(repos), encoding="utf-8")
    readme = README.read_text(encoding="utf-8")
    readme = replace_between(readme, "<!-- REPOSITORIES_START -->", "<!-- REPOSITORIES_END -->",
        '<div align="center">\n  <img src="generated-repositories-glass.svg" width="100%" alt="Automatically generated public repository glass tiles" />\n</div>')
    links = []
    for repo in repos:
        name = repo.get("name") or "Repository"
        url = repo.get("html_url") or f"https://github.com/{USERNAME}"
        suffix = f" — {(repo.get('description') or '').strip()}" if repo.get("description") else ""
        if repo.get("language"):
            suffix += f" · `{repo['language']}`"
        links.append(f"- [{name}]({url}){suffix}")
    readme = replace_between(readme, "<!-- REPOSITORY_LINKS_START -->", "<!-- REPOSITORY_LINKS_END -->",
                             "\n".join(links) if links else "_No public repositories found._")
    README.write_text(readme, encoding="utf-8")
    print(f"Updated animated profile from {len(repos)} public repositories.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Profile update failed: {exc}", file=sys.stderr)
        sys.exit(1)
