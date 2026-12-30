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
FACE = "M150 446 L140 330 L180 222 L262 168 L344 172 L388 200 L392 214 L366 262 L340 296 L304 334 L292 446 Z"
HOOD = (
    "M150 446 L140 330 L180 222 L262 168 L344 172 L388 200 L348 226 L300 210 "
    "L252 236 L222 300 L210 380 L196 446 Z"
)
BEAK = "M378 204 C420 206 444 240 426 300 C416 282 402 272 384 270 L366 262 Z"
STREAKS = "M236 372 L256 362 L246 386 Z M262 404 L282 394 L272 418 Z M226 418 L246 408 L236 432 Z"
MALAR = "M306 254 L290 336 L272 312 L296 250 Z"

# name: (gradient top, middle, bottom, eye ring)
PALETTES = {
    "green": ("#5ee08a", "#1fa64f", "#0d4f27", "#ffc23d"),
    "yellow": ("#ffe066", "#f2b705", "#8a5a00", "#fff6f0"),
    "gray": ("#a7adb5", "#6b717a", "#3c4047", "#d7dade"),
    "red": ("#ff6a3d", "#e0283f", "#7d0f24", "#ffc23d"),
}


def gradient(colors):
    top, mid, bottom, _ = colors
    return (
        '<linearGradient id="s" x1="0" y1="0" x2="0.6" y2="1">'
        f'<stop offset="0" stop-color="{top}"/><stop offset="0.5" stop-color="{mid}"/>'
        f'<stop offset="1" stop-color="{bottom}"/></linearGradient>'
    )


def logo():
    colors = PALETTES["green"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <title>falcon-tray</title>
  <defs>{gradient(colors)}<clipPath id="in"><path d="{INNER}"/></clipPath></defs>
  <path d="{SHIELD}" fill="url(#s)"/>
  <g clip-path="url(#in)">
    <path d="{FACE}" fill="#fff6f0"/>
    <path d="{HOOD}" fill="{INK}"/>
    <path d="{STREAKS}" fill="{INK}" opacity="0.55"/>
    <path d="{MALAR}" fill="{INK}"/>
  </g>
  <path d="{BEAK}" fill="{INK}"/>
  <path d="M372 206 L390 210 L380 236 L364 232 Z" fill="#ffc23d"/>
  <circle cx="320" cy="238" r="19" fill="{colors[3]}"/>
  <circle cx="320" cy="238" r="12" fill="{INK}"/>
  <circle cx="325" cy="233" r="4" fill="#ffffff"/>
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
  <defs>{gradient(colors)}<clipPath id="in"><path d="{INNER}"/></clipPath></defs>
  <path d="{SHIELD}" fill="url(#s)"/>
  <g clip-path="url(#in)">
    <path d="{FACE}" fill="#fff6f0"/>
    <path d="{HOOD}" fill="{INK}"/>
  </g>
  <path d="{BEAK}" fill="{INK}"/>
  <circle cx="320" cy="238" r="26" fill="{colors[3]}"/>
  <circle cx="320" cy="238" r="14" fill="{INK}"/>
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
