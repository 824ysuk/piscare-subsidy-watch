"""週報の確定日を表示する範囲と異常入力の扱いを確認する。"""
from __future__ import annotations

import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from weekly_reminder import classify  # noqa: E402


class TestClassifyFixedDate(unittest.TestCase):
    today = date(2026, 9, 1)

    def test_fixed_dates_include_today_and_day_180_in_date_order(self) -> None:
        today_item = {"status": "upcoming", "schedule": {"type": "fixed_date", "next_event": self.today}}
        cutoff_item = {
            "status": "open",
            "schedule": {"type": "fixed_date", "next_event": (self.today + timedelta(days=180)).isoformat()},
        }

        sections = classify([cutoff_item, today_item], self.today)

        self.assertEqual(sections["upcoming"], [today_item, cutoff_item])

    def test_out_of_window_fixed_dates_leave_other_sections_intact(self) -> None:
        monitoring = {"status": "monitoring", "schedule": {"type": "monitoring"}}
        for status, offset in (("upcoming", -1), ("open", -1), ("upcoming", 181)):
            with self.subTest(status=status, offset=offset):
                item = {
                    "status": status,
                    "schedule": {"type": "fixed_date", "next_event": self.today + timedelta(days=offset)},
                }

                sections = classify([item, monitoring], self.today)

                self.assertEqual(
                    sections,
                    {"upcoming": [], "open_since": [], "monitoring": [monitoring], "ongoing": []},
                )

    def test_fixed_date_without_valid_event_raises(self) -> None:
        for next_event in (None, "invalid-date"):
            with self.subTest(next_event=next_event):
                item = {
                    "id": "invalid-fixed-date",
                    "status": "upcoming",
                    "schedule": {"type": "fixed_date", "next_event": next_event},
                }

                with self.assertRaisesRegex(ValueError, "invalid-fixed-date"):
                    classify([item], self.today)
