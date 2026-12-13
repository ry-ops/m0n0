#!/usr/bin/env python3
"""Generate m0n0's desktop assets from one palette.

Usage: tools/gen-desktop.py OUTDIR
Writes SVG sources and renders PNGs (rsvg-convert, Pillow for JPEG) for:
wallpapers, the Plasma style, the Aurorae window frame, the Kvantum widget
style, KSplash, SDDM, GRUB, Plymouth and the global-theme previews, plus
the icon, cursor and sound themes and the extra wallpapers (gen_*.py).
Everything is drawn here: no third-party artwork.
"""
import json, math, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "desktop"))

INK, PAPER = "#231F20", "#FFFFFF"
G1, G2, G3, G4, G5 = "#3A3637", "#5C5859", "#8E8A8B", "#BDBABA", "#E6E4E4"
MODES = {
    "ink":   dict(bg=INK, surface="#2E2A2B", rule=G2, dim=G4, text=PAPER, hover=G1, soft=G1),
    "paper": dict(bg=PAPER, surface="#F2F0F0", rule=INK, dim=G2, text=INK, hover=G5, soft=G5),
}
FONT = "Titillium Web"


def path(*p):
    full = os.path.join(OUT, *p)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    return full


def put(rel, text):
    with open(path(rel), "w") as f:
        f.write(text)


def fontconf():
    conf = os.path.join(OUT, ".fontconfig", "fonts.conf")
    os.makedirs(os.path.dirname(conf), exist_ok=True)
    with open(conf, "w") as f:
        f.write('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
                '<dir>%s</dir><include ignore_missing="yes">/etc/fonts/fonts.conf</include>'
                '<cachedir>%s</cachedir></fontconfig>' % (os.path.join(ROOT, "desktop", "fonts"), os.path.join(OUT, ".fontconfig", "cache")))
    return conf


ENV = dict(os.environ)


def png(svg_rel, png_rel, w=None, h=None):
    cmd = ["rsvg-convert"]
    if w: cmd += ["-w", str(w)]
    if h: cmd += ["-h", str(h)]
    cmd += ["-o", path(png_rel), path(svg_rel)]
    subprocess.run(cmd, check=True, env=ENV)


def jpg(png_rel, jpg_rel):
    from PIL import Image
    Image.open(path(png_rel)).convert("RGB").save(path(jpg_rel), quality=92)


# ---------------------------------------------------------------- the sphere
def sphere(cx, cy, r, stroke, width=1.0, n=11, tilt=-24, phase=0.5, back=None):
    """Wireframe sphere from the style board: outline, latitude ellipses,
    solid front halves, dashed back halves."""
    e = 0.38
    back = back or stroke
    s = ['<g transform="translate(%g %g) rotate(%g)" fill="none" stroke-width="%g">' % (cx, cy, tilt, width)]
    s.append('<circle r="%g" stroke="%s"/>' % (r, stroke))
    for i in range(n):
        f = ((i + phase) % n) / n
        la = (f * 2 - 1) * math.pi / 2 * 0.98
        y = -r * math.sin(la) * math.cos(e)
        rx = r * math.cos(la)
        ry = rx * math.sin(e)
        if rx < 2:
            continue
        s.append('<path stroke="%s" d="M%.2f %.2fA%.2f %.2f 0 0 0 %.2f %.2f"/>' % (stroke, -rx, y, rx, ry, rx, y))
        s.append('<path stroke="%s" stroke-dasharray="%g %g" d="M%.2f %.2fA%.2f %.2f 0 0 1 %.2f %.2f"/>'
                 % (back, 3 * width, 3 * width, -rx, y, rx, ry, rx, y))
    s.append("</g>")
    return "".join(s)


def svg(w, h, body, bg=None):
    rect = '<rect width="%d" height="%d" fill="%s"/>' % (w, h, bg) if bg else ""
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s%s</svg>'
            % (w, h, w, h, rect, body))


def text(x, y, s, size, color, weight=400, anchor="start", spacing=0, family=FONT):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return ('<text x="%g" y="%g" font-family="%s" font-size="%g" font-weight="%d" fill="%s" text-anchor="%s" letter-spacing="%g">%s</text>'
            % (x, y, family, size, weight, color, anchor, spacing, s))


# ------------------------------------------------------------- wallpapers
def wallpaper(mode, w=3840, h=2160):
    m = MODES[mode]
    r = h * 0.30
    cx, cy = w * 0.68, h * 0.48
    u = h / 1080.0
    body = sphere(cx, cy, r, m["dim"] if mode == "ink" else m["rule"], width=1.4 * u, back=m["rule"] if mode == "ink" else G4)
    # Only the sphere: labels near the edges get cropped at other aspect
    # ratios and collide with panels and the login screen's own footer.
    return svg(w, h, body, m["bg"])


def wallpapers():
    base = "plasma/wallpapers/m0n0"
    put(base + "/metadata.json", json.dumps({"KPlugin": {"Id": "m0n0", "Name": "m0n0", "License": "MIT",
        "Authors": [{"Name": "ry-ops"}]}}, indent=2) + "\n")
    for mode, sub in (("paper", "images"), ("ink", "images_dark")):
        put("src/wallpaper-%s.svg" % mode, wallpaper(mode))
        for w, h in ((3840, 2160), (2560, 1440), (1920, 1080), (1366, 768)):
            png("src/wallpaper-%s.svg" % mode, "%s/contents/%s/%dx%d.png" % (base, sub, w, h), w, h)
        png("src/wallpaper-%s.svg" % mode, "%s/contents/screenshot%s.png" % (base, "" if mode == "paper" else "_dark"), 400, 225)


# --------------------------------------------------- plasma style (svg frames)
CS_STYLE = ('<style id="current-color-scheme" type="text/css">'
            '.ColorScheme-Background{color:#231F20}.ColorScheme-Text{color:#FFFFFF}'
            '.ColorScheme-Highlight{color:#FFFFFF}.ColorScheme-HighlightedText{color:#231F20}'
            '.ColorScheme-ViewBackground{color:#231F20}.ColorScheme-ButtonBackground{color:#2E2A2B}'
            '.ColorScheme-NegativeText{color:#FFFFFF}</style>')


def frame(prefix, fill_cls, border_cls, t=4, fill_opacity=1.0, border=True, border_opacity=1.0, inset=False):
    """A FrameSvg: nine pieces, square corners, a 1px border on the outside."""
    p = (prefix + "-") if prefix else ""
    def piece(name, x, y, w, h, edges):
        s = '<g id="%s%s">' % (p, name)
        s += '<rect x="%g" y="%g" width="%g" height="%g" fill="currentColor" class="%s" opacity="%g"/>' % (x, y, w, h, fill_cls, fill_opacity) if fill_cls else \
             '<rect x="%g" y="%g" width="%g" height="%g" fill="none"/>' % (x, y, w, h)
        if border:
            for e in edges:
                ex, ey, ew, eh = {"t": (x, y, w, 1), "b": (x, y + h - 1, w, 1), "l": (x, y, 1, h), "r": (x + w - 1, y, 1, h)}[e]
                s += '<rect x="%g" y="%g" width="%g" height="%g" fill="currentColor" class="%s" opacity="%g"/>' % (ex, ey, ew, eh, border_cls, border_opacity)
        return s + "</g>"
    o = 0
    out = [piece("topleft", o, o, t, t, "tl"), piece("top", o + t, o, t, t, "t"), piece("topright", o + 2 * t, o, t, t, "tr"),
           piece("left", o, o + t, t, t, "l"), piece("center", o + t, o + t, t, t, ""), piece("right", o + 2 * t, o + t, t, t, "r"),
           piece("bottomleft", o, o + 2 * t, t, t, "bl"), piece("bottom", o + t, o + 2 * t, t, t, "b"), piece("bottomright", o + 2 * t, o + 2 * t, t, t, "br")]
    return "".join(out)


def frames_svg(groups, size=400):
    body = CS_STYLE
    y = 0
    for g in groups:
        body += '<g transform="translate(0 %d)">%s</g>' % (y, g)
        y += 20
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d">%s</svg>' % (size, max(y, 20), body)


def hints(prefix, margin):
    p = (prefix + "-") if prefix else ""
    return "".join('<rect id="%shint-%s-margin" width="%d" height="%d" fill="none"/>' % (p, s, margin, margin) for s in ("top", "bottom", "left", "right"))


def plasma_style():
    base = "plasma/desktoptheme/m0n0"
    put(base + "/metadata.json", json.dumps({
        "KPackageStructure": "Plasma/Theme",
        "KPlugin": {"Id": "m0n0", "Name": "m0n0", "Description": "Monochrome, flat, square. Follows the colour scheme (ink or paper).",
                    "License": "MIT", "Version": "0.2.0", "Authors": [{"Name": "ry-ops"}], "Website": "https://github.com/ry-ops/m0n0"},
        "X-Plasma-API-Minimum-Version": "6.0"}, indent=2) + "\n")
    put(base + "/plasmarc", "[ContrastEffect]\nenabled=false\n\n[BlurBehindEffect]\nenabled=false\n\n[AdaptiveTransparency]\nenabled=false\n")
    bg, tx, hl = "ColorScheme-Background", "ColorScheme-Text", "ColorScheme-Highlight"
    files = {
        "dialogs/background.svg": [frame("", bg, tx, border_opacity=0.35), hints("", 8)],
        "widgets/background.svg": [frame("", bg, tx, border_opacity=0.35), hints("", 8)],
        "widgets/panel-background.svg": [frame("", bg, tx, border_opacity=0.35), hints("", 2)]
            + [frame(loc, bg, tx, border_opacity=0.35) for loc in ("north", "south", "east", "west")],
        "widgets/tooltip.svg": [frame("", bg, tx), hints("", 6)],
        "widgets/frame.svg": [frame("plain", None, tx, border_opacity=0.35), frame("sunken", None, tx, border_opacity=0.35), frame("raised", None, tx, border_opacity=0.35)],
        "widgets/lineedit.svg": [frame("base", bg, tx, border_opacity=0.5), frame("focus", None, tx), hints("base", 4)],
        "widgets/button.svg": [frame("normal", "ColorScheme-ButtonBackground", tx, border_opacity=0.5), frame("pressed", hl, hl),
                               frame("focus", None, tx), frame("hover", None, tx), hints("normal", 4), hints("pressed", 4)],
        "widgets/viewitem.svg": [frame("normal", None, tx, border=False), frame("hover", tx, tx, fill_opacity=0.12, border=False),
                                 frame("selected", hl, hl, border=False), frame("selected+hover", hl, hl, border=False), hints("hover", 4)],
        # attention is a 1px outline, not an inverted fill: the task manager keeps
        # its icons in the text colour, so on a filled tile they disappeared
        "widgets/tasks.svg": [frame("normal", None, tx, border=False), frame("hover", tx, tx, fill_opacity=0.12, border=False),
                              frame("focus", tx, tx, fill_opacity=0.20, border=False), frame("attention", None, tx),
                              frame("minimized", None, tx, border=False), hints("normal", 4)],
        "widgets/tabbar.svg": [frame("north-active-tab", None, tx), frame("south-active-tab", None, tx),
                               frame("east-active-tab", None, tx), frame("west-active-tab", None, tx)],
        "widgets/scrollbar.svg": [frame("slider", tx, tx, fill_opacity=0.45, border=False), frame("mouseover-slider", tx, tx, border=False),
                                  frame("sunken-slider", tx, tx, border=False), frame("background-vertical", None, tx, border=False),
                                  frame("background-horizontal", None, tx, border=False)],
    }
    for rel, groups in files.items():
        put(base + "/" + rel, frames_svg(groups))


# -------------------------------------------------- aurorae window frame
def aurorae(mode):
    m = MODES[mode]
    name = "m0n0-" + mode
    base = "plasma/aurorae/" + name
    tb, r = 30, 6
    # Frame: 1px border, title bar in the surface colour, 6px top corners (the only radius in m0n0).
    def deco(prefix, fill, border):
        p = "decoration-" + (prefix + "-" if prefix else "")
        t = 10
        s = ""
        s += '<g id="%stopleft"><path d="M0 %d V%d A%d %d 0 0 1 %d 0 H%d V%d Z" fill="%s"/><path d="M0.5 %d V%d A%d %d 0 0 1 %d 0.5 H%d" fill="none" stroke="%s"/></g>' % (p, tb, r, r, r, r, t, tb, fill, tb, r + .5, r - .5, r - .5, r, t, border)
        s += '<g id="%stop" transform="translate(20 0)"><rect width="%d" height="%d" fill="%s"/><rect width="%d" height="1" fill="%s"/></g>' % (p, t, tb, fill, t, border)
        s += '<g id="%stopright" transform="translate(40 0)"><path d="M0 0 H%d A%d %d 0 0 1 %d %d V%d H0 Z" fill="%s"/><path d="M0 0.5 H%g A%g %g 0 0 1 %g %g V%d" fill="none" stroke="%s"/></g>' % (p, t - r, r, r, t, r, tb, fill, t - r, r - .5, r - .5, t - .5, r, tb, border)
        s += '<g id="%sleft" transform="translate(0 40)"><rect width="1" height="10" fill="%s"/></g>' % (p, border)
        s += '<g id="%scenter" transform="translate(20 40)"><rect width="10" height="10" fill="%s"/></g>' % (p, m["bg"])
        s += '<g id="%sright" transform="translate(40 40)"><rect width="1" height="10" fill="%s"/></g>' % (p, border)
        s += '<g id="%sbottomleft" transform="translate(0 60)"><rect width="1" height="1" fill="%s"/></g>' % (p, border)
        s += '<g id="%sbottom" transform="translate(20 60)"><rect width="10" height="1" fill="%s"/></g>' % (p, border)
        s += '<g id="%sbottomright" transform="translate(40 60)"><rect width="1" height="1" fill="%s"/></g>' % (p, border)
        return s
    body = deco("", m["surface"], m["rule"] if mode == "ink" else INK) + deco("inactive", m["bg"], m["rule"] if mode == "ink" else G3)
    # maximized: title bar only, no border
    for pre, fill in (("maximized", m["surface"]), ("maximized-inactive", m["bg"])):
        for i, part in enumerate(("left", "center", "right")):
            body += '<rect id="decoration-%s-%s" x="%d" y="100" width="10" height="%d" fill="%s"/>' % (pre, part, 60 + i * 12, tb, fill)
    put(base + "/decoration.svg", '<svg xmlns="http://www.w3.org/2000/svg" width="120" height="140">%s</svg>' % body)
    # Buttons: open circles; hover fills, pressed fills and dims. The glyph appears on hover only.
    glyphs = {"close": "M5 5L11 11M11 5L5 11", "minimize": "M4.5 8H11.5", "maximize": "M5 5H11V11H5Z", "restore": "M5 6H10V11H5ZM6.5 4.5H11.5V9.5",
              "alldesktops": "M8 5V11M5 8H11", "keepabove": "M5 9.5L8 6.5L11 9.5", "keepbelow": "M5 6.5L8 9.5L11 6.5",
              "shade": "M5 6H11M5 8.5H11", "help": "M6.3 6.3A1.8 1.8 0 1 1 8 8.2V9.2M8 10.8V11.2"}
    text_c, dim_c = m["text"], m["dim"]
    for b, d in glyphs.items():
        s = ""
        states = [("active", text_c, None, False), ("hover", text_c, text_c, True), ("pressed", dim_c, dim_c, True),
                  ("inactive", dim_c, None, False), ("deactivated", G3, None, False),
                  ("pressed-hover", text_c, text_c, True), ("pressed-active", text_c, text_c, False), ("pressed-inactive", dim_c, dim_c, False)]
        for i, (st, stroke, fill, glyph) in enumerate(states):
            gx = (i % 4) * 20
            gy = (i // 4) * 20
            s += '<g id="%s-center" transform="translate(%d %d)"><rect width="16" height="16" fill="none"/>' % (st, gx, gy)
            s += '<circle cx="8" cy="8" r="6.5" fill="%s" stroke="%s"/>' % (fill or "none", stroke)
            if glyph:
                s += '<path d="%s" fill="none" stroke="%s" stroke-width="1.2" stroke-linecap="square"/>' % (d, m["bg"] if fill else stroke)
            s += "</g>"
        put(base + "/%s.svg" % b, '<svg xmlns="http://www.w3.org/2000/svg" width="80" height="40">%s</svg>' % s)
    def rgb(h): return "%d,%d,%d" % (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
    put(base + "/%src" % name, "\n".join([
        "[General]", "ActiveTextColor=" + rgb(text_c), "InactiveTextColor=" + rgb(dim_c), "TitleAlignment=Left",
        "TitleVerticalAlignment=Center", "Animation=0", "UseTextShadow=false", "HaloActive=false", "HaloInactive=false",
        "Shadow=false", "DecorationPosition=0", "", "[Layout]", "BorderLeft=1", "BorderRight=1", "BorderBottom=1", "TitleEdgeTop=7",
        "TitleEdgeBottom=7", "TitleEdgeLeft=10", "TitleEdgeRight=10", "TitleBorderLeft=10", "TitleBorderRight=10", "TitleHeight=16",
        "ButtonWidth=16", "ButtonHeight=16", "ButtonSpacing=6", "ButtonMarginTop=0", "ExplicitButtonSpacer=10",
        "PaddingTop=0", "PaddingBottom=0", "PaddingLeft=0", "PaddingRight=0",
        "TitleEdgeTopMaximized=7", "TitleEdgeBottomMaximized=7", "TitleEdgeLeftMaximized=10", "TitleEdgeRightMaximized=10", ""]))
    put(base + "/metadata.desktop", "\n".join(["[Desktop Entry]", "Name=m0n0 " + mode, "Comment=m0n0 window frame, %s mode" % mode,
        "X-KDE-PluginInfo-Author=ry-ops", "X-KDE-PluginInfo-Name=" + name, "X-KDE-PluginInfo-Version=0.2.0",
        "X-KDE-PluginInfo-License=MIT", "X-KDE-PluginInfo-Website=https://github.com/ry-ops/m0n0", ""]))
    put(base + "/metadata.json", json.dumps({"KPlugin": {"Id": name, "Name": "m0n0 " + mode, "Description": "m0n0 window frame, %s mode" % mode,
        "License": "MIT", "Version": "0.2.0", "Authors": [{"Name": "ry-ops"}]}}, indent=2) + "\n")


# ----------------------------------------------------- kvantum widget style
def kvantum(mode):
    m = MODES[mode]
    name = "M0n0" + mode.capitalize()
    base = "plasma/kvantum/%s/%s" % (name, name)
    ids = json.load(open(os.path.join(ROOT, "desktop", "kvantum", "elements.json")))
    inv_bg, inv_fg = m["text"], m["bg"]
    pieces = ("topleft", "topright", "bottomleft", "bottomright", "top", "bottom", "left", "right")
    states = ("normal", "focused", "pressed", "toggled", "disabled")
    def split(i):
        st = next((s for s in states if "-" + s in i), "normal")
        pc = next((p for p in pieces if i.endswith("-" + p) or i.endswith("-" + p + "0") or ("-" + p + "-") in i), None)
        name_ = i.split("-" + st)[0] if ("-" + st) in i else i
        return name_, st, pc
    def border(el, st):
        if st == "disabled": return G2 if mode == "ink" else G4
        if el in ("button", "tbutton", "lineedit", "combo") and st in ("focused", "pressed", "toggled"): return m["text"]
        if el in ("menuitem", "itemview", "toolbar", "progress-pattern"): return None
        if el in ("scrollbarslider", "scrollbargroove", "slider", "progress"): return None
        if el in ("tab",) and st == "normal": return None
        return m["rule"] if mode == "ink" else (G3 if el not in ("button", "tbutton", "lineedit") else INK)
    def interior(el, st):
        if el in ("button", "tbutton", "floating-tab"):
            return {"normal": m["surface"], "focused": m["hover"], "pressed": inv_bg, "toggled": inv_bg, "disabled": m["bg"]}[st]
        if el == "lineedit": return m["bg"]
        if el in ("menuitem", "itemview"):
            # toggled = selected in a view without focus: a gray bar, ink text
            # (callers such as KIO's places panel then paint plain text colour).
            return {"normal": "none", "focused": m["hover"], "pressed": inv_bg, "toggled": m["hover"], "disabled": "none"}[st]
        if el == "tab": return {"normal": m["bg"], "focused": m["hover"], "pressed": m["surface"], "toggled": m["surface"], "disabled": m["bg"]}[st]
        if el == "menu": return m["surface"]
        if el in ("progress", "progress-pattern"): return m["text"]
        if el == "scrollbarslider": return {"normal": G2 if mode == "ink" else G4, "focused": m["dim"], "pressed": m["text"], "toggled": m["text"], "disabled": m["hover"]}[st]
        if el == "scrollbargroove": return "none"
        if el == "slider": return m["rule"] if mode == "ink" else G4
        if el in ("titlebar",): return m["surface"]
        return "none"
    def glyph_color(st):
        return {"normal": m["text"], "focused": m["text"], "pressed": m["text"], "toggled": m["text"], "disabled": G3}[st]
    out, x, y = [], 0, 0
    def place(w, h):
        nonlocal x, y
        pos = (x, y)
        x += w + 4
        if x > 600:
            x, y = 0, y + 24
        return pos
    for i in ids:
        if any(k in i for k in ("shadow", "glow", "hint")):
            continue
        el, st, pc = split(i)
        gc = glyph_color(st)
        if el.startswith(("arrow", "checkbox", "radio", "resize-grip", "splitter-grip", "toolbar-handle", "tab-tear", "dial", "header-separator", "slidercursor")) and pc is None:
            px, py = place(16, 16)
            g = '<g id="%s" transform="translate(%d %d)"><rect width="16" height="16" fill="none"/>' % (i, px, py)
            if el.startswith("arrow"):
                d = {"arrow-up": "M4 10L8 6L12 10", "arrow-down": "M4 6L8 10L12 6", "arrow-left": "M10 4L6 8L10 12", "arrow-right": "M6 4L10 8L6 12",
                     "arrow-plus": "M8 4V12M4 8H12", "arrow-minus": "M4 8H12"}
                key = next((k for k in d if el.startswith(k)), "arrow-down")
                g += '<path d="%s" fill="none" stroke="%s" stroke-width="1.4" stroke-linecap="square"/>' % (d[key], gc)
            elif el.startswith("checkbox"):
                fill = inv_bg if ("checked" in el or "tristate" in el) else "none"
                g += '<rect x="1.5" y="1.5" width="13" height="13" fill="%s" stroke="%s"/>' % (fill, gc)
                if "checked" in el: g += '<path d="M4.5 8.2L7 10.7L11.5 5.5" fill="none" stroke="%s" stroke-width="1.5"/>' % inv_fg
                if "tristate" in el: g += '<path d="M4.5 8H11.5" stroke="%s" stroke-width="1.5"/>' % inv_fg
            elif el.startswith("radio"):
                g += '<circle cx="8" cy="8" r="6.5" fill="none" stroke="%s"/>' % gc
                if "checked" in el: g += '<circle cx="8" cy="8" r="3.5" fill="%s"/>' % gc
            elif el.startswith("slidercursor"):
                g += '<rect x="2.5" y="2.5" width="11" height="11" fill="%s" stroke="%s"/>' % (m["bg"] if st == "normal" else inv_bg, gc)
            elif el.startswith(("resize-grip", "splitter-grip", "toolbar-handle")):
                g += '<path d="M5 8H11" stroke="%s"/>' % G3
            elif el.startswith("dial"):
                g += '<circle cx="8" cy="8" r="6.5" fill="none" stroke="%s"/>' % gc
            g += "</g>"
            out.append(g)
            continue
        if pc:
            c = border(el, st)
            px, py = place(4, 4)
            out.append('<rect id="%s" x="%d" y="%d" width="4" height="4" fill="%s"/>' % (i, px, py, c or "none"))
        else:
            c = interior(el, st)
            px, py = place(16, 16)
            out.append('<rect id="%s" x="%d" y="%d" width="16" height="16" fill="%s"/>' % (i, px, py, c))
    put(base + ".svg", '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="%d">%s</svg>' % (y + 40, "".join(out)))
    tpl = open(os.path.join(ROOT, "desktop", "kvantum", "m0n0.kvconfig.in")).read()
    for k, v in dict(BG=m["bg"], SURFACE=m["surface"], RULE=m["rule"], DIM=m["dim"], TEXT=m["text"], HOVER=m["hover"],
                     INV_BG=inv_bg, INV_FG=inv_fg, G3=G3, MODE=mode, DARK="true" if mode == "ink" else "false").items():
        tpl = tpl.replace("@%s@" % k, v)
    put(base + ".kvconfig", tpl)


# ----------------------------------------------------------- previews
def preview(mode, w=1600, h=900):
    m = MODES[mode]
    u = h / 900.0
    body = wallpaper(mode, w, h).split(">", 1)[1].rsplit("</svg>", 1)[0]
    # a window: title bar with three open circles, a 1px frame
    wx, wy, ww, wh = 140 * u, 120 * u, 760 * u, 470 * u
    body += '<rect x="%g" y="%g" width="%g" height="%g" fill="%s" stroke="%s"/>' % (wx, wy, ww, wh, m["bg"], m["rule"])
    body += '<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>' % (wx, wy, ww, 34 * u, m["surface"])
    for i in range(3):
        body += '<circle cx="%g" cy="%g" r="%g" fill="none" stroke="%s"/>' % (wx + ww - (22 + i * 24) * u, wy + 17 * u, 6.5 * u, m["text"])
    body += text(wx + 14 * u, wy + 23 * u, "001 / FILES", 13 * u, m["text"], 600)
    rows = ["001  DOCUMENTS", "002  DOWNLOADS", "003  PROJECTS", "004  PICTURES"]
    for i, r_ in enumerate(rows):
        yy = wy + (70 + i * 40) * u
        if i == 2:
            body += '<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>' % (wx + 1, yy - 26 * u, ww - 2, 36 * u, m["text"])
        body += text(wx + 20 * u, yy, r_, 16 * u, m["bg"] if i == 2 else m["text"], 400)
    body += text(wx + 20 * u, wy + wh - 24 * u, "[!!] 1 FAILED / NGINX.SERVICE", 14 * u, m["bg"], 600)
    body = body.replace(text(wx + 20 * u, wy + wh - 24 * u, "[!!] 1 FAILED / NGINX.SERVICE", 14 * u, m["bg"], 600),
                        '<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>' % (wx + 14 * u, wy + wh - 44 * u, 300 * u, 28 * u, m["text"])
                        + text(wx + 20 * u, wy + wh - 24 * u, "[!!] 1 FAILED / NGINX.SERVICE", 14 * u, m["bg"], 600))
    # panel
    ph = 44 * u
    body += '<rect x="0" y="%g" width="%g" height="%g" fill="%s"/><rect x="0" y="%g" width="%g" height="1" fill="%s"/>' % (h - ph, w, ph, m["bg"], h - ph, w, m["rule"])
    body += text(24 * u, h - 16 * u, ">M0N0_", 16 * u, m["text"], 700)
    body += text(w - 24 * u, h - 16 * u, "THU 10 DEC / 16:25", 15 * u, m["text"], 400, "end")
    return svg(w, h, body, m["bg"])


# ------------------------------------------------------------- splash
def splash_assets(mode):
    m = MODES[mode]
    base = "plasma/look-and-feel/io.github.ryops.m0n0.%s/contents" % mode
    put(base + "/splash/images/sphere.svg", svg(240, 240, sphere(120, 120, 110, m["text"], 1.2, back=m["dim"])))
    put("src/lnf-preview-%s.svg" % mode, preview(mode))
    png("src/lnf-preview-%s.svg" % mode, base + "/previews/fullscreenpreview.png", 1600, 900)
    jpg(base + "/previews/fullscreenpreview.png", base + "/previews/fullscreenpreview.jpg")
    os.remove(path(base + "/previews/fullscreenpreview.png"))
    png("src/lnf-preview-%s.svg" % mode, base + "/previews/preview.png", 400, 225)
    png("src/lnf-preview-%s.svg" % mode, base + "/previews/splash.png", 400, 225)


# --------------------------------------------------------------- sddm
def sddm_assets():
    base = "plasma/sddm/m0n0"
    put("src/sddm-bg.svg", wallpaper("ink", 1920, 1080))
    png("src/sddm-bg.svg", base + "/background.png", 1920, 1080)
    put("src/sddm-preview.svg", wallpaper("ink", 1600, 900))
    png("src/sddm-preview.svg", base + "/preview.png", 800, 450)


# --------------------------------------------------------------- grub
def grub_assets():
    base = "grub/m0n0"
    # The selected entry is an inverted bar; the side pieces pad the text by 14px.
    for piece, w in (("c", 8), ("w", 14), ("e", 14)):
        put("src/select_%s.svg" % piece, svg(w, 8, "", PAPER))
        png("src/select_%s.svg" % piece, base + "/select_%s.png" % piece, w, 8)
    put("src/rule.svg", svg(8, 1, "", G2))
    png("src/rule.svg", base + "/rule.png", 8, 1)


# ------------------------------------------------------------ plymouth
def plymouth_assets():
    base = "plymouth/m0n0"
    put("src/ply-sphere.svg", svg(240, 240, sphere(120, 120, 110, PAPER, 1.4, back=G3)))
    png("src/ply-sphere.svg", base + "/sphere.png", 240, 240)
    put("src/ply-booting.svg", svg(360, 48, text(180, 36, ">BOOTING_", 34, PAPER, 600, "middle", 1)))
    png("src/ply-booting.svg", base + "/booting.png", 360, 48)
    put("src/ply-head.svg", svg(360, 24, text(180, 17, "000 / BOOT", 14, G4, 400, "middle", 0.5)))
    png("src/ply-head.svg", base + "/head.png", 360, 24)
    put("src/ply-dot.svg", svg(4, 4, "", PAPER))
    png("src/ply-dot.svg", base + "/dot.png", 4, 4)
    put("src/ply-box.svg", svg(14, 14, '<rect x=".5" y=".5" width="13" height="13" fill="#FFFFFF"/>'))
    png("src/ply-box.svg", base + "/bullet.png", 14, 14)
    put("src/ply-field.svg", svg(360, 36, '<rect x=".5" y=".5" width="359" height="35" fill="none" stroke="#8E8A8B"/>'))
    png("src/ply-field.svg", base + "/field.png", 360, 36)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for sub in ("plasma", "grub", "plymouth"):
        shutil.copytree(os.path.join(ROOT, "desktop", sub), os.path.join(OUT, sub))
    ENV["FONTCONFIG_FILE"] = fontconf()
    wallpapers()
    plasma_style()
    for mode in MODES:
        aurorae(mode)
        kvantum(mode)
        splash_assets(mode)
    sddm_assets()
    grub_assets()
    plymouth_assets()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gen_icons, gen_cursors, gen_sounds, gen_wallpapers
    gen_icons.build(OUT, ROOT, {"ink": ("m0n0 ink", PAPER, "breeze-dark,hicolor"),
                                # paper's own stroke is a dark gray, not ink: Plasma recolours it to the
                                # scheme's text colour, and the gray stays visible where it does not
                                # (the icon chooser's preview on a dark scheme)
                                "paper": ("m0n0 paper", G2, "breeze,hicolor")}, INK, PAPER)
    gen_cursors.build(OUT, os.path.join(ROOT, "desktop", "fonts", "titillium-web", "TitilliumWeb-SemiBold.ttf"))
    gen_sounds.build(OUT)
    gen_wallpapers.build(OUT, {k: dict(v, bg=MODES[k]["bg"]) for k, v in MODES.items()}, sphere)
    shutil.rmtree(os.path.join(OUT, ".fontconfig"), ignore_errors=True)
    print("generated", OUT)


if __name__ == "__main__":
    main()
