#!/usr/bin/env python3
"""Render a terminal capture (tmux capture-pane -e) as HTML in m0n0's colours.

The 16 terminal colours are the m0n0 ink Konsole scheme
(desktop/plasma/konsole/M0n0Ink.colorscheme), the font is IBM Plex Mono from
design/fonts, and every cell is exactly COLS x ROWS so Chrome can screenshot
the page at a known size.

Usage: tools/term_to_html.py CAPTURE COLS ROWS > page.html
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = ROOT / "design" / "fonts"

# Color0..7, then Color0Intense..Color7Intense, from M0n0Ink.colorscheme
PALETTE = ["#231F20", "#FFFFFF", "#A8A4A5", "#F2F0F0", "#8E8A8B", "#BDBABA", "#CFCCCC", "#E6E4E4",
           "#5C5859", "#FFFFFF", "#C4C1C1", "#FFFFFF", "#A8A4A5", "#D9D6D6", "#E6E4E4", "#FFFFFF"]
FG, BG = "#E6E4E4", "#231F20"
FONT_PX, LINE_PX, PAD = 14, 18, 16
CHAR_PX = FONT_PX * 0.6  # IBM Plex Mono advance width


def colour(n):
    return PALETTE[n] if n < 16 else FG


def convert(text):
    rows = []
    fg = bg = None
    bold = inv = False
    for line in text.split("\n"):
        out = []
        for tok in re.split(r"(\x1b\[[0-9;]*m)", line):
            m = re.fullmatch(r"\x1b\[([0-9;]*)m", tok)
            if m:
                codes = [int(c) if c else 0 for c in m.group(1).split(";")]
                i = 0
                while i < len(codes):
                    c = codes[i]
                    if c == 0:
                        fg = bg = None
                        bold = inv = False
                    elif c == 1:
                        bold = True
                    elif c == 22:
                        bold = False
                    elif c == 7:
                        inv = True
                    elif c == 27:
                        inv = False
                    elif 30 <= c <= 37:
                        fg = PALETTE[c - 30]
                    elif 90 <= c <= 97:
                        fg = PALETTE[c - 90 + 8]
                    elif c == 39:
                        fg = None
                    elif 40 <= c <= 47:
                        bg = PALETTE[c - 40]
                    elif 100 <= c <= 107:
                        bg = PALETTE[c - 100 + 8]
                    elif c == 49:
                        bg = None
                    elif c in (38, 48) and i + 2 < len(codes) and codes[i + 1] == 5:
                        if c == 38:
                            fg = colour(codes[i + 2])
                        else:
                            bg = colour(codes[i + 2])
                        i += 2
                    i += 1
                continue
            if not tok:
                continue
            f, b = fg or FG, bg or BG
            if inv:
                f, b = b, f
            weight = 600 if bold else 400
            out.append(f'<span style="color:{f};background:{b};font-weight:{weight}">{html.escape(tok)}</span>')
        rows.append("".join(out))
    return "\n".join(rows)


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__.strip().splitlines()[-1])
    capture, cols, rows = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    body = convert(pathlib.Path(capture).read_text().rstrip("\n"))
    w = round(cols * CHAR_PX) + 2 * PAD
    h = rows * LINE_PX + 2 * PAD
    print(f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Plex;font-weight:400;src:url({(FONTS / 'IBMPlexMono-400.woff2').as_uri()})}}
@font-face{{font-family:Plex;font-weight:600;src:url({(FONTS / 'IBMPlexMono-600.woff2').as_uri()})}}
html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:{BG}}}
pre{{margin:0;padding:{PAD}px;font:{FONT_PX}px/{LINE_PX}px Plex,monospace;color:{FG};white-space:pre}}
</style></head><body><pre>{body}</pre></body></html>""")


if __name__ == "__main__":
    main()
