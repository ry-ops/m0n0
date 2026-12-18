"""m0n0 line icons: one stroke weight, no fill, no colour.

Drawn on a 24-unit grid. Every icon carries KDE's current-color-scheme
stylesheet, so Plasma recolours it with the colour scheme (ink or paper,
and inverted on a selected row). Names come from Breeze's own lists
(desktop/icons/breeze-names.json) so a m0n0 icon replaces every Breeze
variant of the same thing; names m0n0 does not draw fall through to Breeze.
"""
import json, math, os, re

# ------------------------------------------------------------ primitives
def P(d): return '<path d="%s"/>' % d
def C(cx, cy, r): return '<circle cx="%g" cy="%g" r="%g"/>' % (cx, cy, r)
def E(cx, cy, rx, ry): return '<ellipse cx="%g" cy="%g" rx="%g" ry="%g"/>' % (cx, cy, rx, ry)
def R(x, y, w, h, rx=0): return '<rect x="%g" y="%g" width="%g" height="%g" rx="%g"/>' % (x, y, w, h, rx)
def F(el): return '<g fill="currentColor" stroke="none">%s</g>' % el
def dot(x, y, r=1.0): return F(C(x, y, r))


def poly(pts, close=True):
    return P("M" + " L".join("%.2f %.2f" % p for p in pts) + (" Z" if close else ""))


def gear(cx=12, cy=12, ro=8.5, ri=6.6, n=8):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        for da, r in ((-0.20, ri), (-0.12, ro), (0.12, ro), (0.20, ri)):
            pts.append((cx + r * math.cos(a + da * 2), cy + r * math.sin(a + da * 2)))
    return [poly(pts), C(cx, cy, 2.6)]


def star(cx=12, cy=12.5, ro=8.5, ri=3.6):
    pts = []
    for i in range(10):
        r = ro if i % 2 == 0 else ri
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return [poly(pts)]


def glint(cx=12, cy=12, ro=9, ri=2.6):
    """A straight-edged four-point star (sparkle draws the curved one)."""
    pts = []
    for i in range(8):
        r = ro if i % 2 == 0 else ri
        a = -math.pi / 2 + i * math.pi / 4
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return [poly(pts)]


def globe():
    return [C(12, 12, 8.5), E(12, 12, 3.6, 8.5), P("M3.5 12h17"), P("M5 7.6h14"), P("M5 16.4h14")]


def sphere():
    # the m0n0 wireframe sphere: meridians and a tilted equator
    out = [C(12, 12, 9)]
    for rx in (3.2, 6.4):
        out.append(E(12, 12, rx, 9))
    out.append('<ellipse cx="12" cy="12" rx="9" ry="3" transform="rotate(-24 12 12)"/>')
    return out


G = {
    "folder": [P("M2.5 5.5h7l2 2h10v12h-19z")],
    "folder-open": [P("M2.5 19.5v-14h7l2 2h8v3"), P("M2.5 19.5l3-9h16l-3 9z")],
    "page": [P("M5.5 2.5h9l4 4v15h-13z"), P("M14.5 2.5v4h4")],
    "pages": [P("M7.5 2.5h8l3 3v13h-11z"), P("M5.5 5.5v16h10")],
    "home": [P("M4 11.5l8-7 8 7"), P("M6.5 9.5v10h11v-10"), P("M10.5 19.5v-5h3v5")],
    "lines": [P("M5 6.5h14"), P("M5 10.5h14"), P("M5 14.5h14"), P("M5 18.5h9")],
    "down": [P("M12 3.5v12"), P("M6.5 10.5l5.5 5.5 5.5-5.5"), P("M4.5 20.5h15")],
    "note": [P("M9.5 17.5v-12l10-2v12"), C(7.5, 17.5, 2), C(17.5, 15.5, 2)],
    "image": [R(3.5, 4.5, 17, 15), P("M3.5 16.5l5-5 4 4 2.5-2.5 5.5 5.5"), C(15.5, 8.5, 1.5)],
    "play": [R(3.5, 5.5, 17, 13), P("M10 9v6l5-3z")],
    "monitor": [R(2.5, 3.5, 19, 13), P("M8.5 20.5h7"), P("M12 16.5v4")],
    "laptop": [R(4.5, 5.5, 15, 10), P("M2.5 18.5h19")],
    "tv": [R(2.5, 5.5, 19, 13), P("M8.5 2.5l3.5 3 3.5-3"), P("M7 21h10")],
    "globe": globe(),
    # an original browser mark (window + wireframe globe), not Firefox's logo
    "browser": [R(2.5, 3.5, 19, 17, 1), P("M2.5 7.5h19"), C(12, 14, 4.6), E(12, 14, 1.9, 4.6), P("M7.4 14h9.2")],
    "sphere": sphere(),
    "cloud": [P("M7 18.5h10.5a3.5 3.5 0 0 0 .4-7A5.5 5.5 0 0 0 7.3 10 4.25 4.25 0 0 0 7 18.5z")],
    "lock": [R(5.5, 10.5, 13, 10), P("M8.5 10.5V7.5a3.5 3.5 0 0 1 7 0v3"), P("M12 14v3")],
    "unlock": [R(5.5, 10.5, 13, 10), P("M8.5 10.5V7.5a3.5 3.5 0 0 1 6.8-1.2"), P("M12 14v3")],
    "star": star(),
    "bookmark": [P("M6.5 3.5h11v17l-5.5-4.5-5.5 4.5z")],
    "clock": [C(12, 12, 8.5), P("M12 7v5l3.5 2.5")],
    "trash": [P("M4.5 6.5h15"), P("M9.5 6.5v-2.5h5v2.5"), P("M6.5 6.5l1 14h9l1-14")],
    "trash-full": [P("M4.5 6.5h15"), P("M9.5 6.5v-2.5h5v2.5"), P("M6.5 6.5l1 14h9l1-14"), P("M10 10v7"), P("M14 10v7")],
    "code": [P("M8.5 7.5L4 12l4.5 4.5"), P("M15.5 7.5L20 12l-4.5 4.5"), P("M13.5 5l-3 14")],
    "terminal": [R(2.5, 4.5, 19, 15), P("M6.5 9l3 3-3 3"), P("M11.5 15.5h6")],
    "prompt": [P("M5 7l5 5-5 5"), P("M12 18h7")],
    "gear": gear(),
    "sliders": [P("M4 6.5h16"), P("M4 12h16"), P("M4 17.5h16"), F(R(7, 4.5, 3, 4)), F(R(14, 10, 3, 4)), F(R(9, 15.5, 3, 4))],
    "search": [C(10.5, 10.5, 6), P("M15 15l5.5 5.5")],
    "box": [P("M3.5 7.5l8.5-4 8.5 4v9l-8.5 4-8.5-4z"), P("M3.5 7.5l8.5 4 8.5-4"), P("M12 11.5v9")],
    "zip": [P("M12 3v2.5m0 2v2.5m0 2v2.5"), R(10, 14, 4, 5)],
    "letter": [P("M5.5 20L12 4l6.5 16"), P("M8 14h8")],
    "mail": [R(2.5, 5.5, 19, 13), P("M2.5 6.5l9.5 7.5 9.5-7.5")],
    "person": [C(12, 8, 3.8), P("M4.5 20.5a7.5 7.5 0 0 1 15 0")],
    "people": [C(9, 8.5, 3.2), P("M2.5 19.5a6.5 6.5 0 0 1 13 0"), P("M15 5.6a3.2 3.2 0 0 1 0 5.8"), P("M17.5 13.8a6.5 6.5 0 0 1 4 5.7")],
    "server": [R(3.5, 3.5, 17, 7), R(3.5, 13.5, 17, 7), dot(7, 7), dot(7, 17), P("M11 7h6"), P("M11 17h6")],
    "database": [E(12, 6, 7.5, 2.5), P("M4.5 6v12c0 1.4 3.4 2.5 7.5 2.5s7.5-1.1 7.5-2.5V6"), P("M4.5 12c0 1.4 3.4 2.5 7.5 2.5s7.5-1.1 7.5-2.5")],
    "drive": [P("M3.5 13.5l3-8h11l3 8"), R(3.5, 13.5, 17, 6), dot(16.5, 16.5)],
    "usb": [R(7.5, 9.5, 9, 11), P("M9.5 9.5v-6h5v6"), P("M11 6h0.01M13 6h0.01")],
    "disc": [C(12, 12, 8.5), C(12, 12, 2)],
    "floppy": [P("M4.5 3.5h12l3 3v14h-15z"), P("M8 3.5v5h7v-5"), R(7.5, 13.5, 9, 7)],
    "card": [P("M7.5 2.5h6l4 4v15h-10z"), P("M10 2.5v3M12.5 2.5v3")],
    "phone": [R(7, 2.5, 10, 19, 1.5), P("M11 18.5h2")],
    "tablet": [R(4.5, 2.5, 15, 19, 1.5), P("M11 18.5h2")],
    "keyboard": [R(2.5, 6.5, 19, 11, 1), P("M6 10h.01M9 10h.01M12 10h.01M15 10h.01M18 10h.01"), P("M7.5 14h9")],
    "mouse": [R(7, 3.5, 10, 17, 5), P("M12 3.5v5")],
    "touchpad": [R(3.5, 4.5, 17, 15, 1), P("M3.5 15.5h17"), P("M12 15.5v4")],
    "headphones": [P("M4.5 15.5v-3a7.5 7.5 0 0 1 15 0v3"), R(3.5, 14.5, 4, 6), R(16.5, 14.5, 4, 6)],
    "speaker": [P("M3.5 9.5h4l5-4.5v14l-5-4.5h-4z"), P("M16 9a4 4 0 0 1 0 6"), P("M18.5 6.5a7.5 7.5 0 0 1 0 11")],
    "mic": [R(9, 3, 6, 11, 3), P("M5.5 11a6.5 6.5 0 0 0 13 0"), P("M12 17.5v3")],
    "camera": [P("M2.5 7.5h4l2-3h7l2 3h4v12h-19z"), C(12, 13, 3.8)],
    "webcam": [C(12, 10, 6.5), C(12, 10, 2.5), P("M7.5 20.5h9"), P("M12 16.5v4")],
    "printer": [P("M6.5 9.5v-6h11v6"), R(3.5, 9.5, 17, 7), R(6.5, 14.5, 11, 6)],
    "scanner": [R(3.5, 11.5, 17, 7), P("M3.5 11.5l15-6"), P("M6.5 15h3")],
    "battery": [R(2.5, 7.5, 17, 9), P("M21.5 10.5v3"), F(R(4.5, 9.5, 7, 5))],
    "chip": [R(6.5, 6.5, 11, 11), R(9.5, 9.5, 5, 5), P("M9 3v3.5M12 3v3.5M15 3v3.5M9 17.5V21M12 17.5V21M15 17.5V21M3 9h3.5M3 12h3.5M3 15h3.5M17.5 9H21M17.5 12H21M17.5 15H21")],
    "wired": [R(7.5, 10.5, 9, 7), P("M9.5 10.5v-3h5v3"), P("M12 17.5v4"), P("M10 13h.01M12 13h.01M14 13h.01")],
    "wifi": [P("M2.5 9a14 14 0 0 1 19 0"), P("M5.5 12.3a9.5 9.5 0 0 1 13 0"), P("M8.5 15.6a5 5 0 0 1 7 0"), dot(12, 19, 1.2)],
    "bluetooth": [P("M7 7.5l10 9-5 4.5v-18l5 4.5-10 9")],
    "gamepad": [P("M7 7.5h10a4.5 4.5 0 0 1 4.4 3.6l1 5a2.5 2.5 0 0 1-4.3 2.2L15.5 15.5h-7l-2.6 2.8a2.5 2.5 0 0 1-4.3-2.2l1-5A4.5 4.5 0 0 1 7 7.5z"), P("M8 10v4M6 12h4"), dot(15.5, 11), dot(17.5, 13)],
    "bell": [P("M6 16.5v-5a6 6 0 0 1 12 0v5l1.5 2h-15z"), P("M10 21h4")],
    "palette": [C(12, 12, 8.5), F(P("M12 3.5a8.5 8.5 0 0 1 0 17z"))],
    "pen": [P("M4 20l1-4.5L16 4.5l3.5 3.5-11 11z"), P("M14 6.5l3.5 3.5")],
    "window": [R(2.5, 4.5, 19, 15), P("M2.5 8.5h19"), P("M15 6.5h.01M17.5 6.5h.01M20 6.5h.01")],
    "windows": [R(6.5, 3.5, 15, 12), P("M6.5 6.5h15"), P("M3.5 7.5v13h14")],
    "grid": [R(3.5, 3.5, 7, 7), R(13.5, 3.5, 7, 7), R(3.5, 13.5, 7, 7), R(13.5, 13.5, 7, 7)],
    "grid9": [R(3.5, 3.5, 17, 17), P("M9.2 3.5v17M14.8 3.5v17M3.5 9.2h17M3.5 14.8h17")],
    "sparkle": [P("M12 3c.8 5 3.5 8.2 8.5 9-5 .8-7.7 4-8.5 9-.8-5-3.5-8.2-8.5-9 5-.8 7.7-4 8.5-9z")],
    "power": [P("M12 3.5v8"), P("M7 6.5a7.5 7.5 0 1 0 10 0")],
    "bolt": [P("M13.5 2.5L5.5 13.5h6l-1 8 8-11h-6z")],
    "plug": [P("M9 2.5v5M15 2.5v5"), P("M6.5 7.5h11v4a5.5 5.5 0 0 1-11 0z"), P("M12 17v4.5")],
    "shield": [P("M12 2.5l8 3v6c0 5-3.5 8.5-8 10-4.5-1.5-8-5-8-10v-6z")],
    "key": [C(8, 15.5, 4.5), P("M11.2 12.3L20 3.5"), P("M17 6.5l2.5 2.5"), P("M14.5 9l2 2")],
    "pulse": [P("M2.5 12.5h4l3-7 4 13 3-6h5")],
    "chart": [P("M3.5 3.5v17h17"), P("M7.5 16.5v-4M11.5 16.5v-8M15.5 16.5v-6M19.5 16.5v-10")],
    "calc": [R(5.5, 2.5, 13, 19, 1), R(8, 5, 8, 4), P("M8.5 13h.01M12 13h.01M15.5 13h.01M8.5 16.5h.01M12 16.5h.01M15.5 16.5h.01")],
    "bubble": [P("M3.5 5.5h17v11h-9l-5 4v-4h-3z")],
    # an original assistant mark (a plain four-point star), not Claude's logo
    "glint": glint(),
    # an original virtual machine mark (a window inside a screen), not QEMU's logo
    "vm": [R(2.5, 3.5, 19, 13), R(6.5, 6.5, 11, 7), P("M8.5 20.5h7"), P("M12 16.5v4")],
    # a handheld: screen on the left, round pad and a back button on the right (qFlipper; not the dolphin)
    "handheld": [R(2.5, 5.5, 19, 13, 4), R(5.5, 8.5, 8, 6, 1), C(17, 11.5, 2.6), dot(17, 11.5, 0.8), dot(18.6, 15.6, 0.7)],
    # an original browser mark for Chrome (window, tab divider, ring and core), not Google's logo;
    # Firefox keeps the window + globe, so the two stay apart in the menu and the task bar
    "browser-ring": [R(2.5, 3.5, 19, 17, 1), P("M2.5 7.5h19"), P("M9.5 3.5v4"), C(12, 14, 3.6), dot(12, 14, 1)],
    "error": [C(12, 12, 8.5), P("M8.8 8.8l6.4 6.4M15.2 8.8l-6.4 6.4")],
    "ok": [C(12, 12, 8.5), P("M7.8 12.3l2.8 2.8 5.6-5.8")],
    "question": [C(12, 12, 8.5), P("M9.3 9.5a2.8 2.8 0 1 1 3.9 2.6c-.8.4-1.2 1-1.2 1.9v.5"), dot(12, 17, 1)],
    "info": [C(12, 12, 8.5), P("M12 11v6"), dot(12, 7.8, 1)],
    "warning": [P("M12 3.5l9.5 16.5h-19z"), P("M12 9.5v5"), dot(12, 17.3, 1)],
    "screenshot": [P("M3.5 8V3.5H8M16 3.5h4.5V8M20.5 16v4.5H16M8 20.5H3.5V16"), C(12, 12, 3.5)],
    "clipboard": [R(5.5, 4.5, 13, 17, 1), R(9, 2.5, 6, 4), P("M8.5 11h7M8.5 14.5h7M8.5 18h4")],
    "wallet": [R(3.5, 6.5, 17, 13, 1), P("M5.5 6.5l9-3 2 3"), R(14.5, 11, 6, 4)],
    "bag": [P("M5.5 8.5h13l-1 12h-11z"), P("M9 8.5V7a3 3 0 0 1 6 0v1.5")],
    "refresh": [P("M19.5 12a7.5 7.5 0 0 1-13.4 4.6"), P("M4.5 12a7.5 7.5 0 0 1 13.4-4.6"), P("M18.5 3.5v4.5H14"), P("M5.5 20.5V16H10")],
    "calendar": [R(3.5, 5.5, 17, 15), P("M3.5 9.5h17"), P("M8 3v4M16 3v4"), P("M7.5 13h.01M12 13h.01M16.5 13h.01M7.5 16.5h.01M12 16.5h.01")],
    "book": [P("M12 6.5c-2-1.5-5-2-8.5-2v14c3.5 0 6.5.5 8.5 2 2-1.5 5-2 8.5-2v-14c-3.5 0-6.5.5-8.5 2z"), P("M12 6.5v14")],
    "logout": [P("M14.5 3.5h-10v17h10"), P("M10 12h11"), P("M17.5 8.5L21 12l-3.5 3.5")],
    "cursor": [P("M5.5 3.5v15l4-3.5 3 6.5 2.5-1.2-3-6.3h5.5z")],
    "access": [C(12, 12, 8.5), dot(12, 7.5, 1.3), P("M7.5 10.5h9M12 10.5v3.5l-2.5 4.5M12 14l2.5 4.5")],
    "smile": [C(12, 12, 8.5), P("M8.5 14a4.5 4.5 0 0 0 7 0"), dot(9.3, 9.8, 1), dot(14.7, 9.8, 1)],
    "bulb": [P("M9 17.5h6"), P("M10 20.5h4"), P("M9 17.5c0-2.5-3-4-3-7.5a6 6 0 0 1 12 0c0 3.5-3 5-3 7.5")],
    "bug": [R(7.5, 7.5, 9, 12, 4.5), P("M9.5 7.5a2.5 2.5 0 0 1 5 0"), P("M12 10v9.5"), P("M3.5 11.5h4M16.5 11.5h4M4 17h3.5M16.5 17H20M5 5.5l3 3M19 5.5l-3 3")],
    "list": [P("M8.5 6.5h12M8.5 12h12M8.5 17.5h12"), dot(4.5, 6.5), dot(4.5, 12), dot(4.5, 17.5)],
    "flask": [P("M9.5 3.5h5M10.5 3.5v6l-5.5 10v1h14v-1l-5.5-10v-6"), P("M7.5 15.5h9")],
    "wrench": [P("M14.5 3.8a5 5 0 0 0-5.2 6.6L3.5 16.2l4.3 4.3 5.8-5.8a5 5 0 0 0 6.6-5.2l-3 3-3-.8-.8-3z")],
    "remote": [R(2.5, 3.5, 19, 13), P("M8.5 20.5h7M12 16.5v4"), P("M9 12.5l6-6M11 6.5h4v4")],
    "partition": [C(12, 12, 8.5), P("M12 3.5V12h8.5")],
    "qr": [R(3.5, 3.5, 6, 6), R(14.5, 3.5, 6, 6), R(3.5, 14.5, 6, 6), P("M14.5 14.5h2v2h-2zM18.5 18.5h2v2h-2zM14.5 18.5h.01M18.5 14.5h.01")],
    "sigma": [P("M18 5.5V3.5H6l6.5 8.5L6 20.5h12v-2")],
    "presentation": [R(3.5, 3.5, 17, 12), P("M12 15.5v5M8 20.5h8"), P("M7.5 12v-2M11 12V7.5M14.5 12V9")],
    "shapes": [C(9, 9, 5), R(11.5, 11.5, 9, 9)],
    "move": [P("M12 3v18M3 12h18"), P("M9 6l3-3 3 3M9 18l3 3 3-3M6 9l-3 3 3 3M18 9l3 3-3 3")],
}

# battery levels for the tray (status/battery-NNN[-charging]): the same case as
# "battery", with a bar as long as the charge. Charging adds a bolt drawn
# even-odd with the bar, so it reads as a cut-out where the bar covers it
# and as ink where it does not.
BOLT = "M12.6 8.6L8.6 12.6h2.6l-0.8 2.8 4-4h-2.6z"
LEVELS = range(0, 101, 10)


def battery_level(level, charging=False):
    out = [R(2.5, 7.5, 17, 9), P("M21.5 10.5v3")]
    w = 13.0 * level / 100
    d = "M4.5 9.5h%gv5h-%gz" % (w, w) if w else ""
    if charging:
        d += BOLT
    if d:
        out.append('<path d="%s" fill="currentColor" fill-rule="evenodd" stroke="none"/>' % d)
    return out


for _lv in LEVELS:
    G["battery-%03d" % _lv] = battery_level(_lv)
    G["battery-%03d-charging" % _lv] = battery_level(_lv, True)

# Breeze's named levels, and its suffixes: each one gets the same drawing
BATTERY_NAMED = {"full": 100, "good": 70, "low": 20, "caution": 10, "empty": 0, "missing": 0}
BATTERY_SUFFIXES = ("", "-symbolic", "-profile-balanced", "-profile-performance", "-profile-powersave")


def battery_names():
    """status icon name -> glyph, for every battery name Breeze has"""
    out = {}
    for lv in LEVELS:
        for ch in ("", "-charging"):
            for suf in BATTERY_SUFFIXES:
                out["battery-%03d%s%s" % (lv, ch, suf)] = "battery-%03d%s" % (lv, ch)
    for name, lv in BATTERY_NAMED.items():
        for ch in ("",) if name == "missing" else ("", "-charging"):
            for suf in ("", "-symbolic"):
                out["battery-%s%s%s" % (name, ch, suf)] = "battery-%03d%s" % (lv, ch)
    return out


# emblems sit inside a folder (lower body) or a page (middle)
FOLDER_EMB = (12, 13.6, 0.36)
PAGE_EMB = (12, 14.2, 0.40)


def compose(base, emblem=None, at=None):
    out = list(G[base])
    if emblem:
        cx, cy, k = at
        out.append('<g transform="translate(%g %g) scale(%g) translate(-12 -12)" stroke-width="@SW%g@">%s</g>'
                   % (cx, cy, k, k, "".join(G[emblem])))
    return out


def render(elems, sw, color, size):
    body = "".join(elems)
    body = re.sub(r"@SW([0-9.]+)@", lambda m: "%.3g" % (sw / float(m.group(1))), body)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 24 24">'
            '<style id="current-color-scheme" type="text/css">.ColorScheme-Text{color:%s;}</style>'
            '<g class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="%g" '
            'stroke-linecap="round" stroke-linejoin="round">%s</g></svg>' % (size, size, color, sw, body))


# ---------------------------------------------------------------- mapping
FOLDER_KEYS = [
    (r"home", "home"), (r"documents?|text|txt|notes|book|library|log", "lines"),
    (r"downloads?", "down"), (r"music|sound|podcast", "note"),
    (r"pictures?|images?|image-people|drawing|paint|design|comic", "image"), (r"videos?", "play"),
    (r"desktop", "monitor"), (r"cloud|gdrive|dropbox|onedrive|owncloud", "cloud"),
    (r"network|remote|public|publicshare|html", "globe"), (r"templates", "page"),
    (r"locked|encrypted", "lock"), (r"unlocked|decrypted", "unlock"),
    (r"favorites|important|bookmark", "star"), (r"recent|temp", "clock"),
    (r"development|git|build|script|java|extension|godot|docker|flatpak|snap|appimage|android", "code"),
    (r"trash", "trash"), (r"games", "gamepad"), (r"mail", "mail"), (r"root|sign", "key"),
    (r"database", "database"), (r"chart|table|calculate", "chart"), (r"presentation", "presentation"),
    (r"print", "printer"), (r"activities", "grid"), (r"tar|deb|rpm", "box"), (r"crash", "warning"),
    (r"language", "letter"),
]

PLACES = {
    "folder-open": ("folder-open",), "user-home": ("folder", "home"), "user-desktop": ("monitor",),
    "desktop": ("monitor",), "user-trash": ("trash",), "user-trash-full": ("trash-full",),
    "network-workgroup": ("globe",), "network-server": ("server",), "network-server-database": ("database",),
    "server-database": ("database",), "repository": ("database",), "favorites": ("star",),
    "document-multiple": ("pages",), "mail-message": ("mail",), "user-identity": ("person",),
    "library-music": ("note",), "certificate-server": ("shield",), "org.xfce.gigolo": ("globe",),
    "stock_folder": ("folder",), "folder_html": ("folder", "globe"),
}

DEVICES = [
    (r"^drive-removable|^media-flash", "usb"), (r"^drive|^preferences-system-disks", "drive"),
    (r"^media-optical|^media-write", "disc"), (r"^media-floppy", "floppy"),
    (r"^computer-laptop", "laptop"), (r"^computer|^video-display|^monitor", "monitor"),
    (r"^video-television", "tv"), (r"^phone-battery", "battery"), (r"^(phone|smartphone)", "phone"),
    (r"^tablet|^input-tablet|^input-touchscreen", "tablet"), (r"^input-keyboard|^keyboard-", "keyboard"),
    (r"^input-mouse", "mouse"), (r"^input-touchpad", "touchpad"), (r"^input-gam", "gamepad"),
    (r"^audio-head", "headphones"), (r"^audio-input", "mic"),
    (r"^audio-|^multimedia-player|radio", "speaker"), (r"^camera-web", "webcam"), (r"^camera", "camera"),
    (r"^printer|^cups", "printer"), (r"^scanner", "scanner"), (r"^battery", "battery"),
    (r"^cpu|^memory", "chip"), (r"bluetooth", "bluetooth"), (r"^network-wireless", "wifi"),
    (r"^network-vpn", "lock"), (r"^network-", "wired"),
]

MIME = [
    (r"^inode-directory$|^folder$", ("folder",)),
    (r"^image-|-image$|opendocument\.image|x-xcf|x-krita", ("page", "image")),
    (r"^audio-|podcast|x-media-|mpegurl|playlist", ("page", "note")),
    (r"^video-|matroska|x-flash-video|realmedia", ("page", "play")),
    (r"font", ("page", "letter")),
    (r"spreadsheet|calc|excel|sheet|csv|kspread|gnumeric|lotus", ("page", "grid9")),
    (r"presentation|impress|powerpoint|kpresenter|stage", ("page", "presentation")),
    (r"draw|graphics|karbon|visio|kivio|diagram|tgif|wmf", ("page", "shapes")),
    (r"zip|tar|gzip|bzip|-xz|7z|rar|compress|archive|lzma|zstd|cpio|ace|arj|lha|lz|deb|rpm|package|appimage|iso|cd-image|squashfs|cab|cbr|cbz|-ar$|xpinstall|flatpak|snap|msi|dmg|apk", ("page", "box")),
    (r"executable|shellscript|sharedlib|x-desktop|x-ms-dos|x-msdownload|x-object|x-bat|x-ms-shortcut", ("page", "prompt")),
    (r"python|perl|ruby|php|java|javascript|json|xml|html|css|c\+\+|csrc|chdr|x-c$|x-go|rust|makefile|cmake|sql|typescript|qml|lua|patch|diff|haskell|kotlin|tcl|yaml|toml|x-script|x-src|fortran|pascal|asm|scala|-sh$|csharp|objc|vala|ocaml|lisp|scheme|r-source|matlab|octave|julia|dart|swift|gettext|x-m4|x-moc|x-qml|uri|x-sqlite|database|kexi", ("page", "code")),
    (r"message|mail|mbox|rfc822|news", ("mail",)),
    (r"calendar|vcard|contact|ics", ("page", "calendar")),
    (r"cert|pgp|pkcs|key|gpg|keyring|signature|kwallet", ("page", "key")),
    (r"pdf|postscript|epub|djvu|dvi|viewps|oxps|xps|ebook|mobi", ("page", "book")),
    (r"^text-|rtf|document|word|writer|msword|abiword|kword|markdown|x-generic|template|onenote|wps|x-tex|bibtex|latex|log$|readme|copying|authors|install|changelog", ("page", "lines")),
    (r"partial-download", ("page", "down")),
    (r"unknown|octet-stream", ("page", "question")),
    (r".", ("page",)),
]

STATUS = {
    "dialog-error": "error", "data-error": "error", "dialog-information": "info", "data-information": "info",
    "dialog-warning": "warning", "data-warning": "warning", "dialog-question": "question",
    "dialog-password": "key", "dialog-positive": "ok", "data-success": "ok",
    "security-high": "shield", "security-medium": "shield", "security-low": "shield",
}

CATEGORIES = {
    "applications-development": "code", "applications-games": "gamepad", "applications-graphics": "image",
    "applications-internet": "globe", "applications-network": "globe", "applications-multimedia": "play",
    "applications-office": "page", "applications-science": "flask", "applications-education": "book",
    "applications-education-language": "letter", "applications-education-mathematics": "sigma",
    "applications-education-science": "flask", "applications-engineering": "wrench",
    "applications-system": "gear", "applications-utilities": "wrench", "applications-accessories": "wrench",
    "applications-other": "grid", "applications-all": "grid",
}

# apps that ship on Kubuntu (Icon= of its .desktop files) plus common KDE names
APPS = {
    "gear": "systemsettings preferences-system preferences-desktop preferences emblem-system-symbolic jockey",
    "folder": "org.kde.dolphin system-file-manager dolphin",
    "terminal": "utilities-terminal org.kde.konsole konsole yakuake org.kde.yakuake htop",
    "pen": "kate org.kde.kate kwrite org.kde.kwrite accessories-text-editor gvim",
    "page": "libreoffice-startcenter libreoffice-main",
    "lines": "libreoffice-writer utilities-log-viewer",
    "grid9": "libreoffice-calc ksudoku org.kde.ksudoku",
    "presentation": "libreoffice-impress",
    "shapes": "libreoffice-draw",
    "sigma": "libreoffice-math",
    "bag": "plasmadiscover kubuntu-manage-software system-software-install org.kde.discover muondiscover synaptic",
    "refresh": "system-software-update update-low kup",
    "pulse": "utilities-system-monitor org.kde.plasma-systemmonitor ksysguardd utilities-energy-monitor",
    "book": "okular org.kde.okular",
    "image": "gwenview org.kde.gwenview",
    "screenshot": "spectacle org.kde.spectacle accessories-screenshot-tool",
    "box": "ark org.kde.ark utilities-file-archiver",
    "calc": "accessories-calculator kcalc org.kde.kcalc",
    "letter": "accessories-character-map kfontview preferences-desktop-font-installer",
    "note": "elisa org.kde.elisa",
    "play": "haruna org.kde.haruna dragonplayer system-run",
    "question": "help-browser system-help",
    "info": "hwinfo",
    "phone": "kdeconnect org.kde.kdeconnect.app smartphone",
    "wallet": "kwalletmanager kwalletmanager2 org.kde.kwalletmanager5 org.kde.kwalletmanager",
    "clipboard": "klipper",
    "list": "kmenuedit",
    "partition": "partitionmanager org.kde.partitionmanager",
    "scanner": "skanpage org.kde.skanpage skanlite",
    "usb": "usb-creator-kde",
    "bubble": "org.kde.neochat konversation",
    "glint": "claude-desktop com.anthropic.Claude",
    "vm": "qemu virt-manager",
    "handheld": "qFlipper qflipper",
    "browser-ring": "google-chrome google-chrome-stable google-chrome-beta google-chrome-unstable",
    "remote": "org.remmina.Remmina krdc org.kde.krdc",
    "bug": "tools-report-bug apport drkonqi",
    "sphere": "start-here-kde-plasma start-here-kde start-here-kubuntu start-here plasma plasmashell kde kde-frameworks",
    "gamepad": "kmahjongg kmines kpat org.kde.kmahjongg org.kde.kmines org.kde.kpat",
    "globe": "kubuntu-web-link knetattach",
    "browser": "firefox firefox-esr org.mozilla.firefox internet-web-browser web-browser falkon org.kde.falkon konqueror",
    "bulb": "ktip",
    "search": "baloo krunner plasma-search kfind",
    "monitor": "xorg",
    "qr": "org.kde.qrca",
    "key": "pinentry",
    "printer": "printer",
    "camera": "camera-photo",
    "keyboard": "input-keyboard",
    "palette": "kvantum kcolorchooser",
    "logout": "system-log-out",
}

PREFS = [
    (r"theme-global|desktop-theme|plasma-theme|desktop-plasma|color|gtk-config|kde-gtk-config|gtkconfig", "palette"),
    (r"windowdecorations|windows|window-duplicate|tabs", "window"), (r"cursors", "cursor"),
    (r"icons|virtual|activities", "grid"), (r"font", "letter"), (r"wallpaper", "image"),
    (r"splash", "sphere"), (r"effects|animations|launch-feedback", "sparkle"),
    (r"display|screensaver|lock-screen", "monitor"), (r"keyboard", "keyboard"), (r"mouse|scroll", "mouse"),
    (r"touchpad", "touchpad"), (r"touchscreen|tablet|gestures", "tablet"),
    (r"sound|multimedia|text-to-speech|mediacontrol", "speaker"), (r"notification|feedback|device-notifier", "bell"),
    (r"locale|language", "globe"), (r"accessibility|kaccess", "access"),
    (r"password|login|kerberos|cryptography|sudo", "key"), (r"security|firewall|apparmor", "shield"),
    (r"user|online-accounts", "person"), (r"bluetooth", "bluetooth"),
    (r"network|web-browser", "globe"), (r"power|performance|battery|thunderbolt", "bolt"),
    (r"time|ntp", "clock"), (r"printer", "printer"), (r"scanner", "scanner"), (r"cpu|devices-tree|peripherals", "chip"),
    (r"disks|drive|smart-status", "drive"), (r"default-applications", "star"), (r"filetype|document", "page"),
    (r"search|baloo|filter|krunner", "search"), (r"session|services|startup|ksmserver|kded", "power"),
    (r"backup", "refresh"), (r"gaming", "gamepad"), (r"virtualization", "monitor"), (r"log|releasenotes", "lines"),
    (r"emoticons|face-smile", "smile"), (r"kdeconnect|kde-connect", "phone"), (r"plasma", "sphere"),
    (r"menu-edit|navigation", "list"), (r"git", "code"), (r"plugin", "grid"),
    (r"^preferences", "sliders"),
]


def mapping(names):
    """name -> (context, base, emblem-or-None, emblem-pos)"""
    m = {}
    for n in names["places"]:
        if n.startswith("start-here"):
            m[n] = ("places", "sphere", None)
        elif n in PLACES:
            v = PLACES[n]
            m[n] = ("places", v[0], v[1] if len(v) > 1 else None)
        elif n.startswith("folder") or n.startswith("mail-folder"):
            if n.startswith("mail-folder"):
                m[n] = ("places", "folder", "mail")
                continue
            rest = n[len("folder-"):] if n.startswith("folder-") else ""
            emb = None
            for pat, e in FOLDER_KEYS:
                if rest and re.fullmatch(r"(%s)" % pat, rest):
                    emb = e
                    break
            m[n] = ("places", "folder", emb)
    for n in names["mimetypes"]:
        for pat, v in MIME:
            if re.search(pat, n):
                m[n] = ("mimetypes", v[0], v[1] if len(v) > 1 else None)
                break
    for n in names["devices"]:
        for pat, g in DEVICES:
            if re.search(pat, n):
                m[n] = ("devices", g, None)
                break
    for n, g in STATUS.items():
        m[n] = ("status", g, None)
    for n, g in battery_names().items():
        m[n] = ("status", g, None)
    for n in names["categories"]:
        if n in CATEGORIES:
            m[n] = ("categories", CATEGORIES[n], None)
    for g, ns in APPS.items():
        for n in ns.split():
            m[n] = ("apps", g, None)
    for n in names["preferences"]:
        if n.startswith("yast-") or n in m:
            continue
        for pat, g in PREFS:
            if re.search(pat, n):
                m[n] = ("preferences", g, None)
                break
    # a few that sit in Breeze's places but read better as apps
    m["inode-directory"] = ("mimetypes", "folder", None)
    return m


SIZES = (("s", 24, 16, 32, 1.5), ("m", 48, 33, 96, 1.0), ("l", 128, 97, 512, 0.6))
CONTEXTS = {"places": "Places", "mimetypes": "MimeTypes", "devices": "Devices", "apps": "Applications",
            "preferences": "Applications", "categories": "Categories", "status": "Status"}


def build(out, root, modes, ink, paper):
    names = json.load(open(os.path.join(root, "desktop", "icons", "breeze-names.json")))
    m = mapping(names)
    count = 0
    for mode, (title, color, inherits) in modes.items():
        theme = os.path.join(out, "icons", "m0n0-" + mode)
        dirs = []
        for ctx in CONTEXTS:
            for tag, size, lo, hi, sw in SIZES:
                d = "%s/%s" % (ctx, tag)
                dirs.append((d, ctx, size, lo, hi))
                os.makedirs(os.path.join(theme, d), exist_ok=True)
                drawn = {}
                for n, (c, base, emb) in sorted(m.items()):
                    if c != ctx:
                        continue
                    key = base + ("+" + emb if emb else "")
                    if key not in drawn:
                        at = FOLDER_EMB if base == "folder" else PAGE_EMB
                        fn = "m0n0-" + key.replace("+", "-") + ".svg"
                        with open(os.path.join(theme, d, fn), "w") as f:
                            f.write(render(compose(base, emb, at), sw, color, size))
                        drawn[key] = fn
                    link = os.path.join(theme, d, n + ".svg")
                    if not os.path.lexists(link):
                        os.symlink(drawn[key], link)
                        count += 1
        with open(os.path.join(theme, "index.theme"), "w") as f:
            f.write("[Icon Theme]\nName=%s\nComment=m0n0 monochrome line icons; Breeze for the rest\n"
                    "Inherits=%s\nFollowsColorScheme=true\nKDE-Extensions=.svg\nExample=folder\n"
                    "DisplayDepth=32\nDirectories=%s\n\n" % (title, inherits, ",".join(d for d, *_ in dirs)))
            for d, ctx, size, lo, hi in dirs:
                f.write("[%s]\nSize=%d\nMinSize=%d\nMaxSize=%d\nContext=%s\nType=Scalable\n\n" % (d, size, lo, hi, CONTEXTS[ctx]))
    return len(m), count


def sheet(color, bg, keys=None):
    """A contact sheet of the glyphs (for review)."""
    keys = keys or sorted(G)
    cols, cell = 12, 56
    rows = (len(keys) + cols - 1) // cols
    parts = []
    for i, k in enumerate(keys):
        base, _, emb = k.partition("+")
        at = FOLDER_EMB if base == "folder" else PAGE_EMB
        body = re.sub(r"@SW([0-9.]+)@", lambda mm: "%.3g" % (1.0 / float(mm.group(1))), "".join(compose(base, emb or None, at)))
        parts.append('<g transform="translate(%d %d) scale(1.6)">%s</g>' % ((i % cols) * cell + 14, (i // cols) * cell + 10, body))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="100%%" height="100%%" fill="%s"/>'
            '<g fill="none" stroke="%s" color="%s" stroke-width="1" stroke-linecap="round" stroke-linejoin="round">%s</g></svg>'
            % (cols * cell + 14, rows * cell + 10, bg, color, color, "".join(parts)))
