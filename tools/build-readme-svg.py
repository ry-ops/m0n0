#!/usr/bin/env python3
"""Render design/style-board.html into one animated SVG per theme for the README.

GitHub shows README images as <img>, which runs no scripts and loads no web fonts.
So this script:
  - pre-renders everything the board's <script> generates (palettes, chips, swatches),
  - replaces the JavaScript sphere with a SMIL animation (same rings, same timing),
  - embeds the OFL fonts from design/fonts as data URIs,
  - resolves light-dark() for each theme,
  - wraps the board's own HTML and CSS in an SVG <foreignObject>.

The board stays the single source of truth: data is read from its <script>.
Needs Google Chrome (headless) to measure the page height; set CHROME to
point at it if it is not found.

Usage: tools/build-readme-svg.py
"""
import base64
import html
import json
import math
import pathlib
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "design" / "style-board.html"
FONTS = ROOT / "design" / "fonts"
OUT = ROOT / "assets" / "readme"
WIDTH = 1280
import os
import shutil

# Chrome: $CHROME, else the macOS app, else google-chrome or chromium on PATH.
CHROME = os.environ.get("CHROME") or next(
    (c for c in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                 shutil.which("google-chrome"), shutil.which("chromium"))
     if c and os.path.exists(c)),
    None,
)

FONT_FILES = [
    ("Titillium Web", 300, "TitilliumWeb-300.woff2"),
    ("Titillium Web", 400, "TitilliumWeb-400.woff2"),
    ("Titillium Web", 600, "TitilliumWeb-600.woff2"),
    ("Titillium Web", 700, "TitilliumWeb-700.woff2"),
    ("IBM Plex Mono", 400, "IBMPlexMono-400.woff2"),
    ("IBM Plex Mono", 600, "IBMPlexMono-600.woff2"),
]

# Sphere: same geometry and timing as the board's script.
R, E, N = 100, 0.38, 11
STEP_S = 2.6           # seconds per ring spacing (2600 ms in the board)
SAMPLES = 48           # keyframes per ring cycle


def js_value(src, name):
    """Read `const NAME=<literal>;` from the board's script as JSON."""
    m = re.search(r"const " + name + r"=(.*?);\n", src, re.S)
    if not m:
        sys.exit(f"could not find {name} in style-board.html")
    lit = m.group(1).replace("'", '"')
    lit = re.sub(r"([{,])\s*([A-Za-z_]\w*)\s*:", r'\1"\2":', lit)
    return json.loads(lit)


def lum(h):
    n = int(h[1:], 16)
    return (n >> 16) * 0.299 + ((n >> 8) & 255) * 0.587 + (n & 255) * 0.114


def txt(h):
    return "#231F20" if lum(h) > 140 else "#FFFFFF"


def ring_path(f):
    la = (f * 2 - 1) * math.pi / 2 * 0.98
    cy = -R * math.sin(la) * math.cos(E)
    rx = R * math.cos(la)
    ry = rx * math.sin(E)
    a = f"M{-rx:.1f} {cy:.1f}A{rx:.1f} {ry:.1f} 0 0 "
    return a + f"0 {rx:.1f} {cy:.1f}", a + f"1 {rx:.1f} {cy:.1f}"


def sphere_def():
    dur = N * STEP_S
    rings = []
    for i in range(N):
        fronts, backs = zip(*(ring_path(k / SAMPLES) for k in range(SAMPLES + 1)))
        f0, b0 = ring_path(i / N)
        begin = f"-{i * STEP_S:.1f}s"
        anim = 'attributeName="d" dur="{d}s" begin="{b}" repeatCount="indefinite" values="{v}"'
        rings.append(
            f'<path d="{f0}"><animate {anim.format(d=dur, b=begin, v=";".join(fronts))}/></path>'
            f'<path class="bk" d="{b0}"><animate {anim.format(d=dur, b=begin, v=";".join(backs))}/></path>'
        )
    return f'<g id="m0n0-sph" class="sph" transform="rotate(-24)"><circle r="{R}"/>{"".join(rings)}</g>'


VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
SVG_ATTRS = {"viewbox": "viewBox", "preserveaspectratio": "preserveAspectRatio"}


class XHTML(HTMLParser):
    """Re-serialise HTML as well-formed XHTML for <foreignObject>."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []

    def _attrs(self, tag, attrs):
        parts = []
        if tag == "svg":
            parts.append(' xmlns="http://www.w3.org/2000/svg"')
        for k, v in attrs:
            k = SVG_ATTRS.get(k, k)
            parts.append(f' {k}="{html.escape(k if v is None else v, quote=True)}"')
        return "".join(parts)

    def handle_starttag(self, tag, attrs):
        self.out.append(f"<{tag}{self._attrs(tag, attrs)}{'/' if tag in VOID else ''}>")

    def handle_startendtag(self, tag, attrs):
        self.out.append(f"<{tag}{self._attrs(tag, attrs)}/>")

    def handle_endtag(self, tag):
        if tag not in VOID:
            self.out.append(f"</{tag}>")

    def handle_data(self, data):
        self.out.append(html.escape(data, quote=False))


def static_body(src):
    body = re.search(r"<body>(.*?)<script>", src, re.S).group(1)
    gr, roles, names, pal = (js_value(src, n) for n in ("GR", "ROLES", "NAMES", "PAL"))

    modes = "".join(
        f'<div class="mode {m}"><h3>{m} mode</h3><div class="roles">'
        + "".join(f'<div class="role"><i style="background:{h}"></i><small>{r}<br>{h}</small></div>' for r, h in rs)
        + "</div></div>"
        for m, rs in roles.items()
    )
    ramp = "".join(f'<div style="background:{h};color:{txt(h)}">{n}<br>{h}</div>' for n, h in gr)

    def chips(p):
        return "".join(
            f'<div class="chip" style="background:{h};color:{txt(h)}">{i:02d} {names[i]}<br>{h}</div>'
            for i, h in enumerate(p["c"])
        )

    body = body.replace('<div class="modes" id="modes"></div>', f'<div class="modes" id="modes">{modes}</div>')
    body = body.replace('<div class="ramp" id="ramp"></div>', f'<div class="ramp" id="ramp">{ramp}</div>')
    body = body.replace('<div class="chips" id="chipsK"></div>', f'<div class="chips" id="chipsK">{chips(pal["K"])}</div>')
    body = body.replace('<div class="chips" id="chipsP"></div>', f'<div class="chips" id="chipsP">{chips(pal["P"])}</div>')
    for key, p in pal.items():
        style = ";".join(f"--a{i}:{h}" for i, h in enumerate(p["c"]))
        body = body.replace(f'<div class="term" data-pal="{key}">', f'<div class="term" data-pal="{key}" style="{style}">')

    parser = XHTML()
    parser.feed(body)
    parser.close()
    xb = "".join(parser.out)

    # First sphere holds the animated definition; the others reuse it.
    count = 0

    def fill(m):
        nonlocal count
        count += 1
        inner = sphere_def() if count == 1 else '<use href="#m0n0-sph"/>'
        return m.group(1) + inner + "</svg>"

    xb = re.sub(r'(<svg xmlns="http://www.w3.org/2000/svg" class="sphere"[^>]*>)</svg>', fill, xb)
    if count == 0:
        sys.exit("no sphere placeholders found")
    return xb


def themed_css(src, theme):
    css = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
    pick = 0 if theme == "light" else 1

    def ld(m):
        return [m.group(1), m.group(2)][pick].strip()

    css = re.sub(r"light-dark\(([^,()]+),([^,()]+)\)", ld, css)
    css = re.sub(r"^:root\[data-theme=\w+\]\{[^}]*\}\n", "", css, flags=re.M)
    css = css.replace("color-scheme:light dark", f"color-scheme:{theme}")
    css = re.sub(r"^html\{[^}]*\}\n", "", css, flags=re.M)
    css = css.replace(":root{", ".m0{").replace("body{", ".m0{")
    # Freeze the desktop layout. Inside an SVG shown as <img>, media queries and vw
    # follow the *displayed* width (about 870px on GitHub), which would reflow the
    # board into its tablet layout and push the bottom out of the fixed height.
    css = re.sub(r"^@media\(max-width:[^\n]*\n", "", css, flags=re.M)
    css = re.sub(r"(\d+(?:\.\d+)?)vw", lambda m: f"{float(m.group(1)) * WIDTH / 100:g}px", css)
    faces = "".join(
        "@font-face{font-family:'%s';font-weight:%d;font-style:normal;src:url(data:font/woff2;base64,%s) format('woff2')}\n"
        % (fam, w, base64.b64encode((FONTS / f).read_bytes()).decode())
        for fam, w, f in FONT_FILES
    )
    return faces + css + f"\n.m0{{width:{WIDTH}px;min-height:100%}}\n"


def measure(css, body):
    page = (
        "<!DOCTYPE html><html><head><meta charset='utf-8'><style>"
        + css
        + "html,body{margin:0}</style></head><body><div class='m0'>"
        + body
        + "</div><script>document.fonts.ready.then(()=>{document.body.setAttribute('data-h',"
        "Math.ceil(document.querySelector('.m0').getBoundingClientRect().height))})</script></body></html>"
    )
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as fh:
        fh.write(page)
    if not CHROME:
        sys.exit("Google Chrome not found: set CHROME to its path")
    dom = subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", f"--window-size={WIDTH},1000",
         "--virtual-time-budget=4000", "--dump-dom", "file://" + fh.name],
        capture_output=True, text=True, timeout=60,
    ).stdout
    pathlib.Path(fh.name).unlink()
    m = re.search(r'data-h="(\d+)"', dom)
    if not m:
        sys.exit("could not measure page height with Chrome")
    return int(m.group(1))


def main():
    src = SRC.read_text()
    body = static_body(src)
    OUT.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        css = themed_css(src, theme)
        h = measure(css, body)
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{h}" viewBox="0 0 {WIDTH} {h}">'
            f'<title>m0n0 style board</title>'
            f'<foreignObject x="0" y="0" width="{WIDTH}" height="{h}">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" class="m0">'
            f"<style><![CDATA[{css}]]></style>{body}</div></foreignObject></svg>\n"
        )
        path = OUT / f"m0n0-board-{theme}.svg"
        path.write_text(svg)
        print(f"{path.relative_to(ROOT)}  {WIDTH}x{h}  {len(svg) // 1024} KB")


if __name__ == "__main__":
    main()
