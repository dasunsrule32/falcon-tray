"""Load bin/falcon-tray for tests without needing GTK or a desktop session.

The tests cover the schedule and config logic only, so `gi` is replaced with a stub
before the script is imported. This lets `uv run pytest` work in a plain virtualenv,
without the distro's PyGObject.
"""

import importlib.machinery
import importlib.util
import sys
import types
from pathlib import Path
from unittest import mock

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "bin" / "falcon-tray"


def _stub_gi():
    gi = types.ModuleType("gi")
    gi.require_version = lambda *_a, **_k: None
    repo = types.ModuleType("gi.repository")
    glib = mock.MagicMock(name="GLib")
    glib.get_user_data_dir.return_value = "/nonexistent"
    for name, value in {
        "GLib": glib,
        "Gio": mock.MagicMock(name="Gio"),
        "Gtk": mock.MagicMock(name="Gtk"),
        "AyatanaAppIndicator3": mock.MagicMock(name="AyatanaAppIndicator3"),
    }.items():
        setattr(repo, name, value)
    gi.repository = repo
    return {"gi": gi, "gi.repository": repo}


@pytest.fixture(scope="session")
def ft():
    sys.dont_write_bytecode = True  # the extensionless script would leave a stray .pyc
    with mock.patch.dict(sys.modules, _stub_gi()):
        loader = importlib.machinery.SourceFileLoader("falcon_tray", str(SCRIPT))
        spec = importlib.util.spec_from_loader("falcon_tray", loader)
        module = importlib.util.module_from_spec(spec)
        loader.exec_module(module)
    return module
