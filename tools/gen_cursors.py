"""m0n0 cursors: paper shapes with a 1px ink edge, flat, no shadow.

Shapes are drawn on a 24-unit grid with Pillow (4x supersampled) and
written as Xcursor files directly, so the build needs no xcursorgen.
The names and aliases follow Breeze's cursor theme; anything m0n0 does
not draw is inherited from breeze_cursors.
"""
import math, os, struct
from PIL import Image, ImageChops, ImageDraw, ImageFont

INK, PAPER = (0x23, 0x1F, 0x20, 255), (255, 255, 255, 255)
# Breeze's steps (Kubuntu defaults to 30), plus 96 for HiDPI
SIZES = (24, 30, 36, 48, 60, 72, 96)
SS = 4          # supersampling
EDGE = 1.0      # ink edge, in grid units
FRAMES, DELAY = 12, 60

# --- primitives: ("poly", pts) ("line", pts, w) ("disc", cx, cy, r) ("ring", cx, cy, r, w)
#     ("rr", x0, y0, x1, y1, r); kind "ink:" prefix draws ink detail without a paper body
ARROW = [("poly", [(3, 2), (3, 18.6), (7, 14.9), (9.9, 21.2), (12.4, 20.1), (9.6, 13.9), (14.9, 13.9)])]


def mirror(prims):
    out = []
    for p in prims:
        if p[0] == "poly":
            out.append(("poly", [(24 - x, y) for x, y in p[1]]))
        elif p[0] in ("line", "ink:line"):
            out.append((p[0], [(24 - x, y) for x, y in p[1]], p[2]))
        else:
            out.append(p)
    return out


def rot(prims, deg, c=(12, 12)):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    f = lambda x, y: (c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca)
    out = []
    for p in prims:
        if p[0] == "poly":
            out.append(("poly", [f(*q) for q in p[1]]))
        elif p[0].endswith("line"):
            out.append((p[0], [f(*q) for q in p[1]], p[2]))
        else:
            out.append(p)
    return out


def head(tip, back, w=3.2):
    """a triangular arrow head at tip, pointing away from back"""
    dx, dy = tip[0] - back[0], tip[1] - back[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    bx, by = tip[0] - ux * 4.2, tip[1] - uy * 4.2
    return ("poly", [tip, (bx - uy * w, by + ux * w), (bx + uy * w, by - ux * w)])


def double(a, b, w=1.8):
    return [("line", [a, b], w), head(a, b), head(b, a)]


def single(a, b, w=1.8):
    return [("line", [a, b], w), head(b, a)]


def badge(kind):
    if kind == "copy":
        return [("rr", 13.5, 13.5, 21.5, 21.5, 0), ("ink:line", [(17.5, 15.3), (17.5, 19.7)], 1.3), ("ink:line", [(15.3, 17.5), (19.7, 17.5)], 1.3)]
    if kind == "link":
        return [("rr", 13.5, 13.5, 21.5, 21.5, 0), ("ink:line", [(15.6, 19.4), (19.4, 15.6)], 1.2), ("ink:line", [(16.6, 15.6), (19.4, 15.6), (19.4, 18.4)], 1.2)]
    if kind == "menu":
        return [("rr", 13, 12.5, 22, 21.5, 0)] + [("ink:line", [(14.8, y), (20.2, y)], 1.0) for y in (15, 17, 19)]
    if kind == "no":
        return [("ring", 17.5, 17.5, 3.3, 1.6), ("line", [(15.2, 19.8), (19.8, 15.2)], 1.6)]
    if kind == "help":
        return [("disc", 17.5, 17.5, 4.6), ("ink:text", 17.5, 17.6, "?")]
    raise KeyError(kind)


def spinner(cx, cy, r, w, frame):
    a0 = frame * 360 / FRAMES
    return [("ring", cx, cy, r, w), ("ink:arc", cx, cy, r, w * 0.55, a0, a0 + 100)]


def hand_point():
    return [("rr", 9, 2, 12.6, 13.5, 1.8), ("rr", 12.4, 8.6, 15.6, 13.5, 1.6), ("rr", 15.4, 9.6, 18.6, 14.5, 1.6),
            ("poly", [(9.2, 12.5), (6.2, 10.6), (4.8, 12.2), (8.6, 17.5)]), ("rr", 8.2, 11.5, 18.6, 21.5, 3),
            ("ink:line", [(12.5, 10.5), (12.5, 13.2)], 0.8), ("ink:line", [(15.5, 11), (15.5, 13.8)], 0.8)]


def hand_open():
    return [("rr", 6.6, 5, 9.6, 14, 1.5), ("rr", 9.6, 3, 12.6, 13, 1.5), ("rr", 12.6, 3.6, 15.6, 13, 1.5), ("rr", 15.6, 5.6, 18.6, 14, 1.5),
            ("poly", [(7, 14), (3.6, 11.4), (2.6, 13), (6.8, 18.5)]), ("rr", 6.4, 11, 18.6, 21.5, 3.2),
            ("ink:line", [(9.6, 7), (9.6, 12.5)], 0.8), ("ink:line", [(12.6, 6), (12.6, 12.5)], 0.8), ("ink:line", [(15.6, 7), (15.6, 12.5)], 0.8)]


def hand_closed():
    return [("rr", 6.6, 9, 9.6, 14, 1.5), ("rr", 9.6, 8, 12.6, 13, 1.5), ("rr", 12.6, 8, 15.6, 13, 1.5), ("rr", 15.6, 9, 18.6, 14, 1.5),
            ("rr", 6.4, 11, 18.6, 21, 3.2), ("ink:line", [(9.6, 10), (9.6, 12.5)], 0.8), ("ink:line", [(12.6, 9.5), (12.6, 12.5)], 0.8),
            ("ink:line", [(15.6, 10), (15.6, 12.5)], 0.8)]


UP = [("poly", [(12, 2), (18.5, 9.5), (14, 9.5), (14, 21), (10, 21), (10, 9.5), (5.5, 9.5)])]
IBEAM = [("line", [(12, 4.5), (12, 19.5)], 1.6), ("line", [(8.8, 3.8), (11, 3.8), (12, 4.6), (13, 3.8), (15.2, 3.8)], 1.4),
         ("line", [(8.8, 20.2), (11, 20.2), (12, 19.4), (13, 20.2), (15.2, 20.2)], 1.4)]
SIDE = single((12, 20), (12, 7)) + [("line", [(5, 3.8), (19, 3.8)], 1.8)]
CORNER = single((19, 19), (7.5, 7.5)) + [("line", [(4, 12.5), (4, 4), (12.5, 4)], 1.8)]
MAG = [("ring", 10, 10, 6, 2.2), ("disc", 10, 10, 4.9), ("line", [(14.6, 14.6), (20.5, 20.5)], 3)]

C = {
    "default": ((3, 2), [ARROW]),
    "right_ptr": ((21, 2), [mirror(ARROW)]),
    "up-arrow": ((12, 2), [UP]), "center_ptr": ((12, 2), [UP]),
    "down-arrow": ((12, 22), [rot(UP, 180)]), "left-arrow": ((2, 12), [rot(UP, -90)]), "right-arrow": ((22, 12), [rot(UP, 90)]),
    "text": ((12, 12), [IBEAM]), "vertical-text": ((12, 12), [rot(IBEAM, 90)]),
    "crosshair": ((12, 12), [[("line", [(12, 3), (12, 9.5)], 1.6), ("line", [(12, 14.5), (12, 21)], 1.6),
                             ("line", [(3, 12), (9.5, 12)], 1.6), ("line", [(14.5, 12), (21, 12)], 1.6), ("disc", 12, 12, 1.1)]]),
    "cell": ((12, 12), [[("poly", [(10, 4), (14, 4), (14, 10), (20, 10), (20, 14), (14, 14), (14, 20), (10, 20), (10, 14), (4, 14), (4, 10), (10, 10)])]]),
    "pointer": ((10.8, 2), [hand_point()]),
    "openhand": ((12, 12), [hand_open()]), "dnd-move": ((12, 12), [hand_closed()]),
    "wait": ((12, 12), [spinner(12, 12, 7.5, 3, f) for f in range(FRAMES)]),
    "progress": ((3, 2), [ARROW + spinner(18, 18, 3.6, 2.2, f) for f in range(FRAMES)]),
    "help": ((3, 2), [ARROW + badge("help")]),
    "copy": ((3, 2), [ARROW + badge("copy")]), "alias": ((3, 2), [ARROW + badge("link")]),
    "context-menu": ((3, 2), [ARROW + badge("menu")]),
    "no-drop": ((3, 2), [ARROW + badge("no")]), "dnd-no-drop": ((3, 2), [ARROW + badge("no")]),
    "not-allowed": ((12, 12), [[("ring", 12, 12, 7.5, 2.6), ("line", [(6.7, 17.3), (17.3, 6.7)], 2.6)]]),
    "fleur": ((12, 12), [double((12, 2.5), (12, 21.5)) + double((2.5, 12), (21.5, 12))]),
    "all-scroll": ((12, 12), [double((12, 2.5), (12, 21.5)) + double((2.5, 12), (21.5, 12))]),
    "size_hor": ((12, 12), [double((3, 12), (21, 12))]), "size_ver": ((12, 12), [double((12, 3), (12, 21))]),
    "size_fdiag": ((12, 12), [double((5, 5), (19, 19))]), "size_bdiag": ((12, 12), [double((5, 19), (19, 5))]),
    "col-resize": ((12, 12), [double((3, 12), (21, 12)) + [("line", [(12, 4), (12, 20)], 1.8)]]),
    "row-resize": ((12, 12), [double((12, 3), (12, 21)) + [("line", [(4, 12), (20, 12)], 1.8)]]),
    "top_side": ((12, 4), [SIDE]), "bottom_side": ((12, 20), [rot(SIDE, 180)]),
    "left_side": ((4, 12), [rot(SIDE, -90)]), "right_side": ((20, 12), [rot(SIDE, 90)]),
    "top_left_corner": ((4, 4), [CORNER]), "top_right_corner": ((20, 4), [rot(CORNER, 90)]),
    "bottom_right_corner": ((20, 20), [rot(CORNER, 180)]), "bottom_left_corner": ((4, 20), [rot(CORNER, -90)]),
    "zoom-in": ((10, 10), [MAG + [("ink:line", [(7.3, 10), (12.7, 10)], 1.3), ("ink:line", [(10, 7.3), (10, 12.7)], 1.3)]]),
    "zoom-out": ((10, 10), [MAG + [("ink:line", [(7.3, 10), (12.7, 10)], 1.3)]]),
    "x-cursor": ((12, 12), [[("line", [(5, 5), (19, 19)], 2.6), ("line", [(5, 19), (19, 5)], 2.6)]]),
    "pirate": ((12, 12), [[("line", [(5, 5), (19, 19)], 2.6), ("line", [(5, 19), (19, 5)], 2.6)]]),
    "pencil": ((3, 21), [[("poly", [(3, 21), (4.2, 16), (16, 4.2), (19.8, 8), (8, 19.8)]), ("ink:line", [(13.8, 6.4), (17.6, 10.2)], 0.9)]]),
    "draft": ((3, 21), [[("poly", [(3, 21), (4.2, 16), (16, 4.2), (19.8, 8), (8, 19.8)]), ("ink:line", [(13.8, 6.4), (17.6, 10.2)], 0.9)]]),
    "wayland-cursor": ((3, 2), [ARROW]),
}

# Breeze's aliases (name -> file); only those whose target m0n0 draws are linked
ALIASES = {
    "3085a0e285430894940527032f8b26df": "alias", "640fb0e74195791501fd1ed57b41487f": "alias", "a2a266d0498c3104214a47bd64ab0fc8": "alias",
    "link": "alias", "plus": "cell", "grabbing": "dnd-move", "split_h": "col-resize",
    "1081e37283d90000800003c07f3ef6bf": "copy", "6407b0e94181790501fd1e167b474872": "copy", "b66166c04f8c3109214a4fbd64a50fc8": "copy",
    "dnd-copy": "copy", "cross": "crosshair", "tcross": "crosshair", "arrow": "default", "left_ptr": "default",
    "top_left_arrow": "default", "4498f0e0c1937ffe01fd06f973665830": "dnd-move", "9081237383d90e509aa00f00170e968f": "dnd-move",
    "closedhand": "dnd-move", "dnd-none": "dnd-move", "fcf21c00b30f7e3f83fe0dfd12e71cff": "dnd-move", "move": "dnd-move",
    "size_all": "fleur", "5c6cd98b3f3ebcb1f9c7f1c204630408": "help", "d9ce0ab605698f320427677b458ad60b": "help",
    "left_ptr_help": "help", "question_arrow": "help", "whats_this": "help", "forbidden": "no-drop",
    "circle": "not-allowed", "crossed_circle": "not-allowed", "03b6e0fcb3499374a867c041f52298f0": "not-allowed",
    "grab": "openhand", "9d800788f1b08800ae810202380a0822": "pointer", "e29285e634086352946a0e7090d73106": "pointer",
    "hand1": "pointer", "hand2": "pointer", "pointing_hand": "pointer", "00000000000000020006000e7e9ffc3f": "progress",
    "08e8e1c95fe2fc01f976f1e063a24ccd": "progress", "3ecb610c1bf2410f44200f48c40d3599": "progress", "half-busy": "progress",
    "left_ptr_watch": "progress", "split_v": "row-resize", "ne-resize": "size_bdiag", "nesw-resize": "size_bdiag",
    "sw-resize": "size_bdiag", "nw-resize": "size_fdiag", "nwse-resize": "size_fdiag", "se-resize": "size_fdiag",
    "e-resize": "size_hor", "ew-resize": "size_hor", "h_double_arrow": "size_hor", "sb_h_double_arrow": "size_hor",
    "w-resize": "size_hor", "00008160000006810000408080010102": "size_ver", "n-resize": "size_ver", "ns-resize": "size_ver",
    "s-resize": "size_ver", "sb_v_double_arrow": "size_ver", "v_double_arrow": "size_ver", "ibeam": "text", "xterm": "text",
    "watch": "wait", "size-hor": "size_hor", "size-ver": "size_ver", "size-fdiag": "size_fdiag", "size-bdiag": "size_bdiag",
    "028006030e0e7ebffc7f7070c0600140": "size_ver", "14fef782d02440884392942c11205230": "size_hor",
    "c7088f0f3e6c8088236ef8e1e3e70000": "size_bdiag", "fcf1c3c7cd4491d801f1e1c78f100000": "size_fdiag",
}


def draw(prims, n, font_path):
    k = n * SS / 24.0
    S = lambda v: v * k
    P = lambda pts: [(x * k, y * k) for x, y in pts]
    im = Image.new("RGBA", (n * SS, n * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    e = EDGE * k
    for layer in ("edge", "body", "ink"):
        for p in prims:
            kind = p[0]
            if kind.startswith("ink:") != (layer == "ink"):
                continue
            col = INK if layer != "body" else PAPER
            grow = e if layer == "edge" else 0
            if kind == "poly":
                d.polygon(P(p[1]), fill=col)
                if grow:
                    d.line(P(p[1] + [p[1][0]]), fill=col, width=int(round(2 * grow)), joint="curve")
            elif kind in ("line", "ink:line"):
                w = S(p[2]) + 2 * grow
                d.line(P(p[1]), fill=col, width=max(1, int(round(w))), joint="curve")
                for x, y in P([p[1][0], p[1][-1]]):  # round caps
                    d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=col)
            elif kind == "disc":
                r = S(p[3]) + grow
                d.ellipse((S(p[1]) - r, S(p[2]) - r, S(p[1]) + r, S(p[2]) + r), fill=col)
            elif kind == "ring":
                w = S(p[4]) + 2 * grow
                r = S(p[3]) + w / 2
                d.ellipse((S(p[1]) - r, S(p[2]) - r, S(p[1]) + r, S(p[2]) + r), outline=col, width=max(1, int(round(w))))
            elif kind == "rr":
                d.rounded_rectangle((S(p[1]) - grow, S(p[2]) - grow, S(p[3]) + grow, S(p[4]) + grow), radius=S(p[5]) + grow, fill=col)
            elif kind == "ink:arc":
                w = S(p[4])
                r = S(p[3]) + w / 2
                d.arc((S(p[1]) - r, S(p[2]) - r, S(p[1]) + r, S(p[2]) + r), p[5], p[6], fill=col, width=max(1, int(round(w))))
            elif kind == "ink:text":
                f = ImageFont.truetype(font_path, int(S(6.6)))
                d.text((S(p[1]), S(p[2])), p[3], fill=col, font=f, anchor="mm")
    return im.resize((n, n), Image.LANCZOS)


def argb(im):
    r, g, b, a = im.split()
    r, g, b = (ImageChops.multiply(c, a) for c in (r, g, b))
    return Image.merge("RGBA", (r, g, b, a)).tobytes("raw", "BGRA")


def xcursor(path, images):
    """images: list of (nominal, xhot, yhot, delay, PIL image)"""
    hdr = struct.pack("<4sIII", b"Xcur", 16, 0x10000, len(images))
    pos = 16 + 12 * len(images)
    toc, chunks = b"", b""
    for nominal, xh, yh, delay, im in images:
        w, h = im.size
        chunk = struct.pack("<IIIIIIIII", 36, 0xFFFD0002, nominal, 1, w, h, xh, yh, delay) + argb(im)
        toc += struct.pack("<III", 0xFFFD0002, nominal, pos)
        pos += len(chunk)
        chunks += chunk
    with open(path, "wb") as f:
        f.write(hdr + toc + chunks)


def build(out, font_path, name="m0n0"):
    base = os.path.join(out, "icons", name)
    cur = os.path.join(base, "cursors")
    os.makedirs(cur, exist_ok=True)
    for cname, ((hx, hy), frames) in C.items():
        images = []
        for n in SIZES:
            for fr in frames:
                im = draw(fr, n, font_path)
                images.append((n, int(round(hx * n / 24)), int(round(hy * n / 24)), DELAY if len(frames) > 1 else 0, im))
        xcursor(os.path.join(cur, cname), images)
    for a, t in ALIASES.items():
        if t in C and not os.path.lexists(os.path.join(cur, a)):
            os.symlink(t, os.path.join(cur, a))
    with open(os.path.join(base, "index.theme"), "w") as f:
        f.write("[Icon Theme]\nName=m0n0\nComment=m0n0 cursors: flat paper with an ink edge\nInherits=breeze_cursors\n")
    return len(C)


def sheet(path, font_path, n=48):
    names = list(C)
    cols = 10
    rows = (len(names) + cols - 1) // cols
    im = Image.new("RGBA", (cols * (n + 16), rows * (n + 16) * 2), (0, 0, 0, 0))
    for row_bg, off in (((0x23, 0x1F, 0x20, 255), 0), ((255, 255, 255, 255), rows * (n + 16))):
        im.paste(row_bg, (0, off, cols * (n + 16), off + rows * (n + 16)))
        for i, cname in enumerate(names):
            c = draw(C[cname][1][0], n, font_path)
            im.alpha_composite(c, ((i % cols) * (n + 16) + 8, off + (i // cols) * (n + 16) + 8))
    im.save(path)
