"""Tests for the work-hours schedule in bin/falcon-tray.

Run from the repo root:  uv run pytest
"""

from datetime import datetime, timedelta

import pytest

MON = datetime(2026, 12, 28)  # a Monday


def at(day_offset, hour, minute=0):
    return (MON + timedelta(days=day_offset)).replace(hour=hour, minute=minute)


@pytest.fixture
def weekdays(ft):
    return ft.Schedule({"days": [0, 1, 2, 3, 4], "start": "08:00", "stop": "17:00"})


@pytest.fixture
def overnight(ft):
    return ft.Schedule({"days": [0], "start": "22:00", "stop": "06:00"})


@pytest.mark.parametrize(
    ("when", "expected"),
    [
        (at(1, 7, 59), False),
        (at(1, 8, 0), True),
        (at(1, 16, 59), True),
        (at(1, 17, 0), False),
        (at(5, 10), False),  # Saturday
        (at(6, 10), False),  # Sunday
    ],
)
def test_weekday_window(weekdays, when, expected):
    assert weekdays.in_window(when) is expected


def test_next_start_tomorrow(weekdays):
    assert weekdays.next_start(at(1, 19)) == at(2, 8)


def test_next_start_friday_to_monday(weekdays):
    assert weekdays.next_start(at(4, 19)) == datetime(2027, 1, 4, 8)


def test_window_end(weekdays):
    assert weekdays.window_end(at(1, 12)) == at(1, 17)


def test_describe(weekdays):
    assert weekdays.describe() == "Mon-Fri 08:00-17:00"


def test_overnight_spans_midnight(overnight):
    assert overnight.in_window(at(0, 23))  # Monday night
    assert overnight.in_window(at(1, 5))  # early Tuesday, same window
    assert not overnight.in_window(at(1, 23))  # Tuesday is not a work day


def test_overnight_window_end_is_next_day(overnight):
    assert overnight.window_end(at(0, 23)) == at(1, 6)


def test_bad_times_fall_back_to_defaults(ft):
    s = ft.Schedule({"days": [0], "start": "25:00", "stop": "nope"})
    assert f"{s.start:%H:%M}" == ft.DEFAULT_CONFIG["start"]
    assert f"{s.stop:%H:%M}" == ft.DEFAULT_CONFIG["stop"]


@pytest.mark.parametrize(("text", "expected"), [("7:05", "07:05"), ("23:59", "23:59"), ("24:00", None), ("x", None)])
def test_parse_hm(ft, text, expected):
    parsed = ft.parse_hm(text)
    assert (f"{parsed:%H:%M}" if parsed else None) == expected
