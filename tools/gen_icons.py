#!/usr/bin/env python3
"""Generate docs/logo.svg, the README / social preview banner and the tray icons.

Run from the repo root:  uv run tools/gen_icons.py
Edit the shapes or colors here, not the generated SVGs.

Tray states:
  on     green             sensor running
  off    gray + slash      sensor stopped
  busy   yellow            connecting: starting or stopping
  error  red + "!" badge   unit failed, or the last start/stop failed
The slash and badge keep the states distinguishable without relying on color.

The output uses no <clipPath>: Qt's SVG renderer (KDE Plasma's tray) ignores it, so
shapes are clipped here, in Python, and written out as plain polygons.
"""

import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INK = "#16181d"

SHIELD = "M256 20 L452 84 V244 C452 370 370 450 256 492 C142 450 60 370 60 244 V84 Z"
INNER = "M256 34 L438 94 V244 C438 362 362 436 256 476 C150 436 74 362 74 244 V94 Z"
# Head silhouette (white). The hood is drawn larger and clipped to this shape.
HEAD = (
    "M140 490 C128 380 146 262 206 200 C246 160 306 144 352 162 C374 171 388 186 394 204 "
    "L386 252 C378 292 356 318 348 354 C340 394 346 444 362 490 Z"
)
# Dark hood: follows the head outline over the crown and nape, then the malar stripe
# below the eye, leaving a white cheek.
HOOD = (
    "M140 490 C128 380 146 262 206 200 C246 160 306 144 352 162 C374 171 388 186 394 204 L392 216 "
    "C380 226 370 240 362 252 C342 276 316 302 302 350 C294 316 286 294 274 282 C258 268 240 270 228 286 "
    "C208 314 198 368 192 420 L188 490 Z"
)
SHEEN = "M200 196 C246 158 306 150 348 168 C300 166 250 184 214 220 Z"
CHEST = "M286 402 q12 -7 24 0 M262 432 q14 -8 28 0 M300 446 q12 -7 24 0 M276 468 q14 -8 28 0"
BEAK = "M370 186 C404 184 432 204 436 238 C438 254 433 264 424 272 C420 256 410 247 396 245 L378 244 Z"
BEAK_EDGE = "M396 245 C410 247 420 256 424 272"
CERE = "M368 186 Q392 182 402 198 Q386 204 378 218 Q370 204 368 186 Z"

# ---------- path flattening and convex clipping ----------


def flatten(d, steps=24):
    toks = re.findall(r"[MLCVQZ]|-?\d+(?:\.\d+)?", d)
    pts, i, cur, cmd = [], 0, (0, 0), None

    def num():
        nonlocal i
        v = float(toks[i])
        i += 1
        return v

    while i < len(toks):
        if toks[i] in "MLCVQZ":
            cmd = toks[i]
            i += 1
            if cmd == "Z":
                continue
        if cmd in "ML":
            cur = (num(), num())
            pts.append(cur)
        elif cmd == "V":
            cur = (cur[0], num())
            pts.append(cur)
        elif cmd == "C":
            p1, p2, p3 = (num(), num()), (num(), num()), (num(), num())
            p0 = cur
            for k in range(1, steps + 1):
                t = k / steps
                u = 1 - t
                pts.append(
                    tuple(
                        u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * e
                        for a, b, c, e in zip(p0, p1, p2, p3)
                    )
                )
            cur = p3
        elif cmd == "Q":
            p1, p2 = (num(), num()), (num(), num())
            p0 = cur
            for k in range(1, steps + 1):
                t = k / steps
                u = 1 - t
                pts.append(tuple(u * u * a + 2 * u * t * b + t * t * c for a, b, c in zip(p0, p1, p2)))
            cur = p2
    return pts


def clip(subject, clipper):
    """Sutherland-Hodgman; clipper must be convex."""

    def area(poly):
        return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]))

    sign = 1 if area(clipper) > 0 else -1

    def inside(p, a, b):
        return sign * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) >= 0

    def inter(p, q, a, b):
        x1, y1, x2, y2, x3, y3, x4, y4 = *p, *q, *a, *b
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))

    out = subject
    for a, b in zip(clipper, clipper[1:] + clipper[:1]):
        inp, out = out, []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(inter(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(inter(s, e, a, b))
            s = e
    return out


def to_path(pts):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"


_INNER = flatten(INNER)
HEAD_SHAPE = to_path(clip(flatten(HEAD), _INNER))
HOOD_SHAPE = to_path(clip(flatten(HOOD), _INNER))
SHEEN_SHAPE = to_path(clip(flatten(SHEEN), flatten(HEAD_SHAPE)))

# name: (gradient top, middle, bottom, eye ring)
PALETTES = {
    "green": ("#5ee08a", "#1fa64f", "#0d4f27", "#ffc23d"),
    "yellow": ("#ffe066", "#f2b705", "#8a5a00", "#fff6f0"),
    "gray": ("#a7adb5", "#6b717a", "#3c4047", "#d7dade"),
    "red": ("#ff6a3d", "#e0283f", "#7d0f24", "#ffc23d"),
}


def defs(colors):
    top, mid, bottom, _ = colors
    return (
        '<defs><linearGradient id="s" x1="0" y1="0" x2="0.6" y2="1">'
        f'<stop offset="0" stop-color="{top}"/><stop offset="0.5" stop-color="{mid}"/>'
        f'<stop offset="1" stop-color="{bottom}"/></linearGradient>'
        '<linearGradient id="w" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e6e0da"/></linearGradient>'
        '<linearGradient id="b" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#3a3f48"/><stop offset="1" stop-color="{INK}"/></linearGradient>'
        "</defs>"
    )


def falcon(eye_ring, detail):
    """The falcon head. detail=True adds the sheen, chest bars and eye highlight."""
    extras = (
        f'<path d="{SHEEN_SHAPE}" fill="#ffffff" opacity="0.10"/>'
        f'<path d="{CHEST}" stroke="{INK}" stroke-width="9" stroke-linecap="round" fill="none" opacity="0.35"/>'
        if detail
        else ""
    )
    eye_r, pupil_r = (21, 13) if detail else (27, 16)
    glint = '<circle cx="333" cy="209" r="4.5" fill="#ffffff"/>' if detail else ""
    return (
        f'<path d="{HEAD_SHAPE}" fill="url(#w)"/><path d="{HOOD_SHAPE}" fill="{INK}"/>{extras}'
        f'<path d="{BEAK}" fill="url(#b)"/>'
        + (f'<path d="{BEAK_EDGE}" stroke="#5b616c" stroke-width="4" fill="none"/>' if detail else "")
        + f'<path d="{CERE}" fill="#ffc23d"/>'
        f'<circle cx="326" cy="214" r="{eye_r}" fill="{eye_ring}"/>'
        f'<circle cx="328" cy="214" r="{pupil_r}" fill="#0b0c0f"/>{glint}'
    )


def logo():
    colors = PALETTES["green"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <title>Falcon Tray</title>
  {defs(colors)}
  <path d="{SHIELD}" fill="url(#s)"/>
  {falcon(colors[3], detail=True)}
  <path d="{SHIELD}" fill="none" stroke="{INK}" stroke-width="14" stroke-linejoin="round"/>
</svg>
"""


SLASH = (
    f'<path d="M96 432 L416 112" stroke="{INK}" stroke-width="56" stroke-linecap="round"/>'
    '<path d="M96 432 L416 112" stroke="#fff6f0" stroke-width="24" stroke-linecap="round"/>'
)
BADGE = (
    f'<circle cx="392" cy="392" r="104" fill="{INK}"/>'
    '<circle cx="392" cy="392" r="82" fill="#ff3b3b"/>'
    '<rect x="374" y="330" width="36" height="78" rx="14" fill="#ffffff"/>'
    '<circle cx="392" cy="444" r="20" fill="#ffffff"/>'
)


def tray_icon(palette, extra=""):
    colors = PALETTES[palette]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="64" height="64">
  {defs(colors)}
  <path d="{SHIELD}" fill="url(#s)"/>
  {falcon(colors[3], detail=False)}
  <path d="{SHIELD}" fill="none" stroke="{INK}" stroke-width="22" stroke-linejoin="round"/>
  {extra}
</svg>
"""


BANNER_FONT = "Noto Sans, DejaVu Sans, sans-serif"


def banner():
    """1280x640 banner: README header and GitHub social preview."""
    art = logo().split("\n", 2)[2].rsplit("</svg>", 1)[0]  # drop the <svg> and <title> lines
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="640" viewBox="0 0 1280 640">
  <defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#1b1e24"/><stop offset="1" stop-color="#0d2a18"/></linearGradient></defs>
  <rect width="1280" height="640" fill="url(#bg)"/>
  <g transform="translate(110 120) scale(0.78125)">{art}</g>
  <text x="580" y="300" font-family="{BANNER_FONT}" font-size="96" font-weight="700" fill="#ffffff">Falcon Tray</text>
  <text x="584" y="370" font-family="{BANNER_FONT}" font-size="34" fill="#c9d1d9">Tray menu for the CrowdStrike Falcon</text>
  <text x="584" y="418" font-family="{BANNER_FONT}" font-size="34" fill="#c9d1d9">sensor on Linux, with work hours</text>
</svg>
"""


def main():
    (ROOT / "docs" / "logo.svg").write_text(logo())
    icons = ROOT / "data" / "icons"
    icons.mkdir(parents=True, exist_ok=True)
    for name, svg in {
        "falcon-tray-on": tray_icon("green"),
        "falcon-tray-off": tray_icon("gray", SLASH),
        "falcon-tray-busy": tray_icon("yellow"),
        "falcon-tray-error": tray_icon("red", BADGE),
    }.items():
        (icons / f"{name}.svg").write_text(svg)
    docs = ROOT / "docs"
    (docs / "social-preview.svg").write_text(banner())
    if shutil.which("rsvg-convert"):
        subprocess.run(
            ["rsvg-convert", str(docs / "social-preview.svg"), "-o", str(docs / "social-preview.png")], check=True
        )
        png = "rendered docs/social-preview.png"
    else:
        png = "rsvg-convert not found, docs/social-preview.png not re-rendered"
    print(f"wrote docs/logo.svg, docs/social-preview.svg and 4 icons in {icons.relative_to(ROOT)}; {png}")


if __name__ == "__main__":
    main()
