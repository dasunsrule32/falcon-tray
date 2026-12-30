#!/usr/bin/env python3
"""Generate docs/logo.svg and the tray icons in data/icons/.

Run from the repo root:  uv run tools/gen_icons.py
Edit the shapes or colors here, not the generated SVGs.

Tray states:
  on     green             sensor running
  off    gray + slash      sensor stopped
  busy   yellow            connecting: starting or stopping
  error  red + "!" badge   unit failed, or the last start/stop failed
The slash and badge keep the states distinguishable without relying on color.
"""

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
# Dark hood: crown, nape and the malar stripe below the eye, leaving a white cheek.
HOOD = (
    "M90 90 L430 90 L430 206 C404 214 378 232 362 252 C342 276 316 302 302 350 "
    "C294 316 286 294 274 282 C258 268 240 270 228 286 C208 314 198 368 192 420 L188 490 L90 490 Z"
)
SHEEN = "M200 196 C246 158 306 150 348 168 C300 166 250 184 214 220 Z"
CHEST = "M286 402 q12 -7 24 0 M262 432 q14 -8 28 0 M300 446 q12 -7 24 0 M276 468 q14 -8 28 0"
BEAK = "M370 186 C404 184 432 204 436 238 C438 254 433 264 424 272 C420 256 410 247 396 245 L378 244 Z"
BEAK_EDGE = "M396 245 C410 247 420 256 424 272"
CERE = "M368 186 Q392 182 402 198 Q386 204 378 218 Q370 204 368 186 Z"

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
        f'<clipPath id="in"><path d="{INNER}"/></clipPath>'
        f'<clipPath id="head"><path d="{HEAD}"/></clipPath></defs>'
    )


def falcon(eye_ring, detail):
    """The falcon head. detail=True adds the sheen, chest bars and eye highlight."""
    extras = (
        f'<path d="{SHEEN}" fill="#ffffff" opacity="0.10"/>'
        f'<path d="{CHEST}" stroke="{INK}" stroke-width="9" stroke-linecap="round" fill="none" opacity="0.35"/>'
        if detail
        else ""
    )
    eye_r, pupil_r = (21, 13) if detail else (27, 16)
    glint = '<circle cx="333" cy="209" r="4.5" fill="#ffffff"/>' if detail else ""
    return (
        f'<g clip-path="url(#in)"><path d="{HEAD}" fill="url(#w)"/>'
        f'<g clip-path="url(#head)"><path d="{HOOD}" fill="{INK}"/>{extras}</g></g>'
        f'<path d="{BEAK}" fill="url(#b)"/>'
        + (f'<path d="{BEAK_EDGE}" stroke="#5b616c" stroke-width="4" fill="none"/>' if detail else "")
        + f'<path d="{CERE}" fill="#ffc23d"/>'
        f'<circle cx="326" cy="214" r="{eye_r}" fill="{eye_ring}"/>'
        f'<circle cx="328" cy="214" r="{pupil_r}" fill="#0b0c0f"/>{glint}'
    )


def logo():
    colors = PALETTES["green"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <title>falcon-tray</title>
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
    print(f"wrote docs/logo.svg and 4 icons in {icons.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
