#!/usr/bin/env python3
"""Draws one card per project: logo, name, stars, last release and its month.
Reads GitHub releases, or Maven Central when a project has none there."""
import datetime, json, os, pathlib, re, sys, urllib.error, urllib.request

ASSETS = pathlib.Path(__file__).resolve().parents[2] / "assets"
OUT = ASSETS / "cards"
# file name: (repository, Maven artifact, text when there is no release)
PROJECTS = {
    "synkplay": ("syncplay-mobile", None, "Not released yet"),
    "pingy": ("PINGY", None, "Not released yet"),
    "kiteplayer": ("KitePlayer", None, "Not released yet"),
    "kiteffmpeg": ("KiteFFmpeg", None, "Not released yet"),
    "kitepdf": ("KitePDF", None, "Not released yet"),
    "kiteaudio": ("KiteAudio", None, "Not released yet"),
    "imagekodec": ("ImageKodec", None, "Not released yet"),
    "archivekodec": ("ArchiveKodec", None, "Not released yet"),
    "kiteplot": ("KitePlot", "kiteplot", "Not released yet"),
    "kitecanvas": ("KiteCanvas", None, "Not released yet"),
    "kite3d": ("Kite3D", None, "Not released yet"),
    "kitefont": ("KiteFont", None, "Not released yet"),
    "kiteqr": ("KiteQR", "kiteqr", "Not released yet"),
    "kitetorrent": ("KiteTorrent", "kitetorrent", "Not released yet"),
    "kitejs": ("KiteJS", None, "Not released yet"),
    "kitecore": ("KiteCore", None, "Not released yet"),
    "libmpvkt": ("libmpv-kotlin-multiplatform", None, "Not released yet"),
    "kiteweb": ("KiteWeb", "kiteweb", "In design"),
    "kiteconfig": ("KiteConfig", None, "Not released yet"),
    "kmp-template": ("kmp-template", None, "Template"),
    "fet-mcp": ("FET-MCP", None, "Not released yet"),
}
MIN_STARS = 10
# file name: (title, card width, logo width or None, logo shift right, logo shift down)
CARDS = {
    "synkplay": ("Synkplay", 935, 170, 0, 0),
    "pingy": ("PINGY", 935, 170, 0, 0),
    "kiteplayer": ("KitePlayer", 600, 212, 0, 3),
    "kiteffmpeg": ("KiteFFmpeg", 600, 234, 0, 0),
    "kitepdf": ("KitePDF", 600, 347, 0, 0),
    "kiteaudio": ("KiteAudio", 600, 168, 0, 0),
    "imagekodec": ("ImageKodec", 600, 175, 0, 0),
    "archivekodec": ("ArchiveKodec", 600, 176, 0, 0),
    "kiteplot": ("KitePlot", 600, 162, 0, 0),
    "kitecanvas": ("KiteCanvas", 600, 362, 0, 0),
    "kite3d": ("Kite3D", 600, 161, 0, 0),
    "kitefont": ("KiteFont", 600, 354, 0, 0),
    "kiteqr": ("KiteQR", 600, 176, 0, 0),
    "kitetorrent": ("KiteTorrent", 600, 208, -7, -2),
    "kitejs": ("KiteJS", 600, 197, 0, 0),
    "kitecore": ("KiteCore", 600, 171, 0, 0),
    "libmpvkt": ("libmpvKt", 600, 306, 0, 0),
    "kiteweb": ("KiteWeb", 1935, 216, 0, 0),
    "kiteconfig": ("KiteConfig", 1935, 148, 0, 0),
    "kmp-template": ("kmp-template", 935, None, 0, 0),
    "fet-mcp": ("FET-MCP", 935, None, 0, 0),
}
# The card is dark on every GitHub theme, so the title keeps its contrast.
BG, LINE, PILL, TEXT, STAR, DIM = "#161B22", "#30363D", "#262C36", "#F0F6FC", "#E3B341", "#9198A1"
FONT = "-apple-system,BlinkMacSystemFont,Segoe UI,Noto Sans,Helvetica,Arial,sans-serif"


def get(url):
    head = {"User-Agent": "profile-readme"}
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        head["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=30) as r:
            return r.read().decode()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def month(d):
    return d.strftime("%b %Y")


def lookup(repo, artifact):
    stars = json.loads(get(f"https://api.github.com/repos/yuroyami/{repo}"))["stargazers_count"]
    found = [r for r in json.loads(get(f"https://api.github.com/repos/yuroyami/{repo}/releases?per_page=30") or "[]") if not r["draft"]]
    if found:
        last = max(found, key=lambda r: r["published_at"])
        version = re.search(r"\d+(\.\d+)+.*", last["tag_name"])
        when = datetime.datetime.fromisoformat(last["published_at"].replace("Z", "+00:00"))
        return stars, "v" + version[0] if version else last["tag_name"], month(when)
    xml = artifact and get(f"https://repo1.maven.org/maven2/io/github/yuroyami/{artifact}/maven-metadata.xml")
    if xml:
        when = datetime.datetime.strptime(re.search(r"<lastUpdated>(\d{8})", xml)[1], "%Y%m%d")
        return stars, "v" + re.search(r"<release>([^<]+)", xml)[1], month(when)
    return stars, None, None


def pill(stars, version, when, fallback, cx, y):
    parts = []
    if stars >= MIN_STARS:
        parts.append((f"★ {stars}", STAR, 700))
    if version:
        parts += [(version.replace("v0.0.0-", ""), TEXT, 600), (when, DIM, 500)]
    else:
        parts.append((fallback, DIM, 500))
    widths = [len(t) * 16.5 + (62 if t[0] == "★" else 48) for t, _, _ in parts]
    w = sum(widths) + 12
    x = cx - w / 2 + 6
    body = f'<rect x="{cx - w / 2:.1f}" y="{y}" width="{w:.1f}" height="56" rx="28" fill="{PILL}"/>'
    for i, ((t, color, weight), pw) in enumerate(zip(parts, widths)):
        if i:
            body += f'<path d="M{x:.1f} {y + 17}v22" stroke="#444C56" stroke-width="2"/>'
        body += f'<text x="{x + pw / 2:.1f}" y="{y + 38}" font-size="28" font-weight="{weight}" fill="{color}">{t}</text>'
        x += pw
    return body, ", ".join(t for t, _, _ in parts)


def logo(name, width, cx, cy):
    """Returns the logo as a nested SVG, centered on (cx, cy)."""
    svg = (ASSETS / "logos" / f"{name}.svg").read_text()
    root = re.search(r"<svg\b[^>]*>", svg)
    box = re.search(r'viewBox="([^"]+)"', root[0])[1]
    _, _, w, h = map(float, box.split())
    height = width * h / w
    return (f'<svg x="{cx - width / 2:.1f}" y="{cy - height / 2:.1f}" width="{width}" height="{height:.1f}" viewBox="{box}">'
            + svg[root.end():].strip())


def card(name, data, fallback):
    title, w, logo_width, dx, dy = CARDS[name]
    top = 254 if logo_width else 24  # where the title block starts
    h = top + 176
    art = logo(name, logo_width, w / 2 + dx, 144 + dy) if logo_width else ""
    stats, label = pill(*data, fallback, w / 2, top + 88)
    # The 17 units above the card match the padding of the table cell on the sides.
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h + 17}" viewBox="0 -17 {w} {h + 17}" role="img" aria-label="{title}: {label}">'
            f'<rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="28.5" fill="{BG}" stroke="{LINE}" stroke-width="3"/>{art}'
            f'<g font-family="{FONT}" text-anchor="middle">'
            f'<text x="{w / 2:g}" y="{top + 57}" font-size="54" font-weight="700" fill="{TEXT}">{title}</text>{stats}</g></svg>\n')


def main():
    given = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else None
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (repo, artifact, fallback) in PROJECTS.items():
        data = given[name] if given else lookup(repo, artifact)
        (OUT / f"{name}.svg").write_text(card(name, data, fallback))
        print(name, *data)


if __name__ == "__main__":
    main()
