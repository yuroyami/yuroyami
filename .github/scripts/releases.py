#!/usr/bin/env python3
"""Draws one pill per project: stars, last release and its month.
Reads GitHub releases, or Maven Central when a project has none there."""
import datetime, json, os, pathlib, re, sys, urllib.error, urllib.request

OUT = pathlib.Path(__file__).resolve().parents[2] / "assets" / "releases"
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
THEMES = {
    "light": dict(bg="#7F52FF", bg_o=".10", line="#7F52FF", line_o=".35", text="#4A2BB0", star="#B26A00", dim="#59636E"),
    "dark": dict(bg="#7F52FF", bg_o=".20", line="#A58BFF", line_o=".40", text="#CDBEFF", star="#F2C04B", dim="#9198A1"),
}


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


def pill(stars, version, when, fallback, c):
    parts = []
    if stars >= MIN_STARS:
        parts.append((f"★ {stars}", c["star"], 700))
    if version:
        parts += [(version.replace("v0.0.0-", ""), c["text"], 700), (when, c["dim"], 500)]
    else:
        parts.append((fallback, c["dim"], 500))
    widths = [len(t) * 7.1 + (28 if t[0] == "★" else 22) for t, _, _ in parts]
    w = round(sum(widths) + 8)
    x, body = 4, ""
    for i, ((t, color, weight), pw) in enumerate(zip(parts, widths)):
        if i:
            body += f'<path d="M{x:.1f} 7V17" stroke="{c["line"]}" stroke-opacity="{c["line_o"]}"/>'
        body += f'<text x="{x + pw / 2:.1f}" y="16.4" text-anchor="middle" font-weight="{weight}" fill="{color}">{t}</text>'
        x += pw
    label = ", ".join(t for t, _, _ in parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="32" viewBox="0 -8 {w} 32" role="img" aria-label="{label}">'
            f'<rect x=".5" y=".5" width="{w - 1}" height="23" rx="11.5" fill="{c["bg"]}" fill-opacity="{c["bg_o"]}" stroke="{c["line"]}" stroke-opacity="{c["line_o"]}"/>'
            f'<g font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Noto Sans,Helvetica,Arial,sans-serif" font-size="12">{body}</g></svg>\n')


def main():
    given = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else None
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (repo, artifact, fallback) in PROJECTS.items():
        data = given[name] if given else lookup(repo, artifact)
        for theme, colors in THEMES.items():
            (OUT / f"{name}-{theme}.svg").write_text(pill(*data, fallback, colors))
        print(name, *data)


if __name__ == "__main__":
    main()
