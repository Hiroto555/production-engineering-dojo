"""手元の架空の教室だけで、確保・拒否・隔離の約束を確かめる。"""

import sqlite3
import sys
import unittest

from fixed import RESERVE_ONE, decide


class SeatTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("""
            CREATE TABLE seats (
                room TEXT PRIMARY KEY NOT NULL,
                remaining INTEGER NOT NULL CHECK (remaining >= 0)
            )
        """)
        with self.db:
            self.db.executemany(
                "INSERT INTO seats VALUES (?, ?)", [("A", 1), ("B", 2), ("C", 0)]
            )

    def reserve(self, room, expected):
        with self.db:
            result = self.db.execute(RESERVE_ONE, {"room": room, "expected": expected})
        # 保存が済んでから、書き換えた行の数を渡す。
        return decide(result.rowcount)

    def balances(self):
        return dict(self.db.execute("SELECT room, remaining FROM seats"))

    def test_last_seat_has_one_owner(self):
        outcomes = [self.reserve("A", 1), self.reserve("A", 1)]
        self.assertEqual(outcomes, ["reserved", "rejected"])
        self.assertEqual(self.balances(), {"A": 0, "B": 2, "C": 0})

    def test_reserve_one_in_chosen_room_only(self):
        self.assertEqual(self.reserve("B", 2), "reserved")
        self.assertEqual(self.balances(), {"A": 1, "B": 1, "C": 0})

    def test_reject_stale_count_even_when_seats_remain(self):
        self.assertEqual(self.reserve("B", 1), "rejected")
        self.assertEqual(self.balances(), {"A": 1, "B": 2, "C": 0})

    def test_reject_full_or_missing_room(self):
        self.assertEqual(self.reserve("C", 0), "rejected")
        self.assertEqual(self.reserve("D", 1), "rejected")
        self.assertEqual(self.balances(), {"A": 1, "B": 2, "C": 0})

    def test_quarantine_unexpected_results(self):
        for count in (None, -1, 2, True, 1.0, "1"):
            with self.subTest(count=count):
                self.assertEqual(decide(count), "quarantined")


if __name__ == "__main__":
    if "--stub" in sys.argv:
        sys.argv.remove("--stub")
        from buggy import decide

    unittest.main()
