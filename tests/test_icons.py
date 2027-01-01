"""Guard the generated artwork against SVG features Qt's renderer ignores.

KDE Plasma draws tray icons with QtSvg (SVG Tiny), which skips <clipPath>, <mask> and
filters. An icon using them looks fine in a browser but broken in the panel.
"""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
ARTWORK = sorted((ROOT / "data" / "icons").glob("*.svg")) + [
    ROOT / "docs" / "logo.svg",
    ROOT / "docs" / "social-preview.svg",
]


def test_all_states_present():
    names = {p.stem for p in ARTWORK}
    assert {"falcon-tray-on", "falcon-tray-off", "falcon-tray-busy", "falcon-tray-error"} <= names


@pytest.mark.parametrize("svg", ARTWORK, ids=lambda p: p.name)
@pytest.mark.parametrize("feature", ["clipPath", "clip-path", "<mask", "<filter"])
def test_no_qt_unsupported_features(svg, feature):
    assert feature not in svg.read_text()
