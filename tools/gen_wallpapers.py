"""Five m0n0 SVG wallpapers, each in paper (light) and ink (dark).

Plasma renders SVG wallpapers at any size, so each is one file per mode:
contents/images/3840x2160.svg (paper) and contents/images_dark/ (ink).
Lines only, no hue; drawn from the same palette as the rest of m0n0.
"""
import json, math, os

W, H = 3840, 2160
NAMES = {
    "horizon": "a wireframe sphere rising over a perspective grid",
    "orbit": "a small sphere and its tilted orbits",
    "drift": "sixty lines bent by slow interference",
    "moire": "two sets of rings, offset, interfering",
    "field": "a measured dot field with one circle",
}


def svg(body, bg):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
            '<rect width="%d" height="%d" fill="%s"/>%s</svg>' % (W, H, W, H, W, H, bg, body))


def pl(pts, stroke, w, op=1.0):
    return '<polyline fill="none" stroke="%s" stroke-width="%g" stroke-opacity="%g" points="%s"/>' % (
        stroke, w, op, " ".join("%.1f,%.1f" % p for p in pts))


def horizon(m, sphere):
    # Qt's SVG renderer (SVG Tiny) has no clipPath: draw the whole sphere,
    # then cover the half below the horizon with the ground
    hy = H * 0.62
    vx = W / 2
    out = [sphere(vx, hy, 520, m["text"], 2.2, back=m["dim"]),
           '<rect x="0" y="%.1f" width="%d" height="%.1f" fill="%s"/>' % (hy, W, H - hy, m["bg"])]
    for i in range(-24, 25):  # rays to the vanishing point
        x = vx + i * 260
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%d" stroke="%s" stroke-width="1.4" stroke-opacity="%.2f"/>'
                   % (vx + i * 6, hy, x, H, m["dim"], 0.55))
    for k in range(1, 15):  # horizontals, closer together toward the horizon
        y = hy + (H - hy) * (k / 14.0) ** 2
        out.append('<line x1="0" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" stroke-width="1.4" stroke-opacity="0.55"/>' % (y, W, y, m["dim"]))
    out.append('<line x1="0" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" stroke-width="2"/>' % (hy, W, hy, m["text"]))
    return "".join(out)


def orbit(m, sphere):
    cx, cy = W * 0.62, H * 0.5
    out = [sphere(cx, cy, 150, m["text"], 2.0, back=m["dim"])]
    for i, (rx, ry, rot) in enumerate(((420, 150, -14), (760, 270, -14), (1150, 410, -14), (1600, 570, -14), (2150, 760, -14))):
        out.append('<ellipse cx="%.1f" cy="%.1f" rx="%d" ry="%d" transform="rotate(%d %.1f %.1f)" fill="none" stroke="%s" stroke-width="1.6" stroke-opacity="%.2f"/>'
                   % (cx, cy, rx, ry, rot, cx, cy, m["text"] if i == 1 else m["dim"], 1.0 if i == 1 else 0.7))
        a = math.radians(200 + 47 * i)
        px, py = rx * math.cos(a), ry * math.sin(a)
        r = math.radians(rot)
        x, y = cx + px * math.cos(r) - py * math.sin(r), cy + px * math.sin(r) + py * math.cos(r)
        out.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/>' % (x, y, 14 if i == 1 else 9, m["text"]))
    return "".join(out)


def drift(m, sphere):
    out = []
    n = 60
    top, bot = H * 0.12, H * 0.88
    for i in range(n):
        y0 = top + (bot - top) * i / (n - 1)
        pts = []
        for k in range(0, 241):
            x = W * k / 240
            u = x / W
            d = (260 * math.sin(2 * math.pi * (u * 1.3 + i * 0.011))
                 * math.sin(2 * math.pi * (u * 0.55 - i * 0.017 + 0.2))
                 * math.exp(-((u - 0.58) ** 2) / 0.09))
            pts.append((x, y0 + d))
        emph = i == n // 2
        out.append(pl(pts, m["text"] if emph else m["dim"], 2.4 if emph else 1.4, 1.0 if emph else 0.75))
    return "".join(out)


def moire(m, sphere):
    out = []
    for (cx, cy), col, op in (((W * 0.42, H * 0.5), m["text"], 0.55), ((W * 0.58, H * 0.5), m["dim"], 0.7)):
        g = []
        for r in range(24, 2700, 24):
            g.append('<circle cx="%.1f" cy="%.1f" r="%d"/>' % (cx, cy, r))
        out.append('<g fill="none" stroke="%s" stroke-width="2" stroke-opacity="%.2f">%s</g>' % (col, op, "".join(g)))
    return "".join(out)


def field(m, sphere):
    out = []
    step = 64
    dots = []
    for y in range(step, H, step):
        for x in range(step, W, step):
            dots.append('<circle cx="%d" cy="%d" r="2.6"/>' % (x, y))
    out.append('<g fill="%s" fill-opacity="0.55">%s</g>' % (m["dim"], "".join(dots)))
    cx, cy, r = step * 37, step * 17, step * 9
    out.append('<circle cx="%d" cy="%d" r="%d" fill="%s" stroke="%s" stroke-width="2.4"/>' % (cx, cy, r, m["bg"], m["text"]))
    out.append('<circle cx="%d" cy="%d" r="6" fill="%s"/>' % (cx, cy, m["text"]))
    t = 40  # corner ticks around the circle's square
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = cx + sx * (r + step), cy + sy * (r + step)
            out.append('<polyline fill="none" stroke="%s" stroke-width="2.4" points="%d,%d %d,%d %d,%d"/>'
                       % (m["text"], x - sx * t, y, x, y, x, y - sy * t))
    return "".join(out)


def build(out, modes, sphere):
    for name, desc in NAMES.items():
        base = os.path.join(out, "wallpapers", "m0n0-" + name)
        for mode, sub in (("paper", "images"), ("ink", "images_dark")):
            m = modes[mode]
            os.makedirs(os.path.join(base, "contents", sub), exist_ok=True)
            body = globals()[name](m, sphere)
            with open(os.path.join(base, "contents", sub, "%dx%d.svg" % (W, H)), "w") as f:
                f.write(svg(body, m["bg"]))
        meta = {"KPlugin": {"Id": "m0n0-" + name, "Name": "m0n0 " + name, "Description": desc,
                            "Authors": [{"Name": "ry-ops"}], "License": "MIT"}}
        with open(os.path.join(base, "metadata.json"), "w") as f:
            json.dump(meta, f, indent=2)
            f.write("\n")
    return list(NAMES)
