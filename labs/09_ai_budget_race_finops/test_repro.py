"""外部への通信なしで、予算の判断と台帳の中身を確かめる。"""

import sys
import unittest
from unittest.mock import Mock

import fixed as policy
from fixed import Budget, Entry, Result


class BudgetTests(unittest.TestCase):
    def setUp(self):
        # A の予約を保存した直後の、共有台帳の読み取り役。
        self.read_budget = Mock(return_value=Budget(100, (Entry("A", 60),)))

    def test_reserve_then_settle_returns_only_the_difference(self):
        start = Budget(100)
        first = policy.reserve(
            start, "A", effective_limit=30, unit_price=2, store_ready=True
        )
        self.assertEqual(first, Result("reserved", self.read_budget()))
        self.assertEqual(start.available, 100)
        self.assertEqual(first.budget.available, 40)

        paid = policy.settle(first.budget, "A", 35)
        expected = Budget(100, (Entry("A", 60, 35),))
        self.assertEqual(paid, Result("settled", expected))
        self.assertEqual(first.budget.available, 40)
        self.assertEqual(paid.budget.available, 65)

    def test_reject_when_pending_reservation_leaves_too_little(self):
        current = self.read_budget()
        result = policy.reserve(
            current, "B", effective_limit=25, unit_price=2, store_ready=True
        )
        self.assertEqual(result, Result("rejected", current))

    def test_exact_fit_and_out_of_order_completion(self):
        current = self.read_budget()
        second = policy.reserve(
            current, "B", effective_limit=20, unit_price=2, store_ready=True
        )
        self.assertEqual(second.status, "reserved")
        self.assertEqual(second.budget.available, 0)
        paid = policy.settle(second.budget, "B", 40)
        self.assertEqual(paid.budget.entries, (Entry("A", 60), Entry("B", 40, 40)))
        cancelled = policy.settle(paid.budget, "A", 0)
        self.assertEqual(cancelled.status, "settled")
        self.assertEqual(cancelled.budget.available, 60)

    def test_reject_unverified_cost_or_unavailable_store(self):
        current = self.read_budget()
        for limit, price, ready in [
            (10, None, True),
            (10, 2, False),
            (0, 2, True),
            (10, -1, True),
            (10, True, True),
            (1.5, 2, True),
        ]:
            with self.subTest(limit=limit, price=price, ready=ready):
                result = policy.reserve(
                    current, "B", effective_limit=limit,
                    unit_price=price, store_ready=ready
                )
                self.assertEqual(result, Result("rejected", current))

    def test_reject_missing_or_reused_id(self):
        for current, request_id in [
            (self.read_budget(), " "),
            (self.read_budget(), "A"),
            (Budget(100, (Entry("A", 60, 35),)), "A"),
        ]:
            with self.subTest(current=current, request_id=request_id):
                result = policy.reserve(
                    current, request_id, effective_limit=10,
                    unit_price=2, store_ready=True
                )
                self.assertEqual(result, Result("rejected", current))

    def test_repeated_settlement_never_returns_more_points(self):
        paid = policy.settle(self.read_budget(), "A", 35)
        again = policy.settle(paid.budget, "A", 35)
        self.assertEqual(again, Result("unchanged", paid.budget))
        self.assertEqual(again.budget.available, 65)

    def test_quarantine_keeps_entries_and_pauses_new_reservations(self):
        current = self.read_budget()
        for request_id, actual in [("B", 20), ("A", 61), ("A", -1), ("A", False)]:
            with self.subTest(request_id=request_id, actual=actual):
                result = policy.settle(current, request_id, actual)
                paused = Budget(100, current.entries, paused=True)
                self.assertEqual(result, Result("quarantined", paused))
                next_result = policy.reserve(
                    result.budget, "C", effective_limit=1, unit_price=2, store_ready=True
                )
                self.assertEqual(next_result, Result("rejected", result.budget))

    def test_quarantine_conflicting_settlement(self):
        paid = policy.settle(self.read_budget(), "A", 35)
        conflict = policy.settle(paid.budget, "A", 30)
        self.assertEqual(conflict.status, "quarantined")
        self.assertEqual(conflict.budget.entries, (Entry("A", 60, 35),))
        self.assertTrue(conflict.budget.paused)


if __name__ == "__main__":
    if "--buggy" in sys.argv:
        sys.argv.remove("--buggy")
        import buggy as policy

    unittest.main()
