"""Tests for the work-hours schedule in bin/falcon-tray.

Run from the repo root:  python3 -m unittest discover tests
Needs the same GObject bindings as the tray itself (it imports the script).
"""

import importlib.machinery
import importlib.util
import unittest
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.dont_write_bytecode = True  # keep the extensionless script from leaving .pyc files

SCRIPT = Path(__file__).resolve().parent.parent / "bin" / "falcon-tray"


def load_tray():
    loader = importlib.machinery.SourceFileLoader("falcon_tray", str(SCRIPT))
    spec = importlib.util.spec_from_loader("falcon_tray", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


ft = load_tray()

# 2026-12-28 is a Monday.
MON = datetime(2026, 12, 28)


def at(day_offset, hour, minute=0):
    return (MON + timedelta(days=day_offset)).replace(hour=hour, minute=minute)


class WeekdaySchedule(unittest.TestCase):
    def setUp(self):
        self.s = ft.Schedule({"days": [0, 1, 2, 3, 4], "start": "08:00", "stop": "17:00"})

    def test_window_edges(self):
        self.assertFalse(self.s.in_window(at(1, 7, 59)))
        self.assertTrue(self.s.in_window(at(1, 8, 0)))
        self.assertTrue(self.s.in_window(at(1, 16, 59)))
        self.assertFalse(self.s.in_window(at(1, 17, 0)))

    def test_weekend_is_off(self):
        self.assertFalse(self.s.in_window(at(5, 10)))  # Saturday
        self.assertFalse(self.s.in_window(at(6, 10)))  # Sunday

    def test_next_start(self):
        self.assertEqual(self.s.next_start(at(1, 19)), at(2, 8))
        self.assertEqual(self.s.next_start(at(4, 19)), datetime(2027, 1, 4, 8))  # Fri -> Mon

    def test_window_end(self):
        self.assertEqual(self.s.window_end(at(1, 12)), at(1, 17))

    def test_describe(self):
        self.assertEqual(self.s.describe(), "Mon-Fri 08:00-17:00")


class OvernightSchedule(unittest.TestCase):
    def setUp(self):
        self.s = ft.Schedule({"days": [0], "start": "22:00", "stop": "06:00"})

    def test_spans_midnight(self):
        self.assertTrue(self.s.in_window(at(0, 23)))   # Monday night
        self.assertTrue(self.s.in_window(at(1, 5)))    # early Tuesday, same window
        self.assertFalse(self.s.in_window(at(1, 23)))  # Tuesday is not a work day

    def test_window_end_is_next_day(self):
        self.assertEqual(self.s.window_end(at(0, 23)), at(1, 6))


class ConfigParsing(unittest.TestCase):
    def test_bad_times_fall_back_to_defaults(self):
        s = ft.Schedule({"days": [0], "start": "25:00", "stop": "nope"})
        self.assertEqual(f"{s.start:%H:%M}", ft.DEFAULT_CONFIG["start"])
        self.assertEqual(f"{s.stop:%H:%M}", ft.DEFAULT_CONFIG["stop"])

    def test_parse_hm(self):
        self.assertEqual(f"{ft.parse_hm('7:05'):%H:%M}", "07:05")
        self.assertIsNone(ft.parse_hm("24:00"))


if __name__ == "__main__":
    unittest.main()
