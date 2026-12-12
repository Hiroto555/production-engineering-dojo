"""python3 test_repro.py buggy または python3 test_repro.py fixed で実行。"""

import argparse
import sqlite3
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

import buggy
import fixed


implementation = fixed
KEY = ("shop-A", "plan-1", "order-7")


class BillingTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "billing.sqlite"
        self.db = sqlite3.connect(self.path)
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE payments (
                organization_id TEXT NOT NULL,
                subscription_id TEXT NOT NULL,
                transaction_id TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('pending', 'paid')),
                PRIMARY KEY (organization_id, subscription_id, transaction_id)
            );
            CREATE TABLE charges (
                organization_id TEXT NOT NULL,
                subscription_id TEXT NOT NULL,
                transaction_id TEXT NOT NULL,
                yen INTEGER NOT NULL CHECK (yen > 0)
            );
        """)

    def status(self, key=KEY):
        row = self.db.execute(
            """SELECT status FROM payments
               WHERE organization_id = ? AND subscription_id = ? AND transaction_id = ?""",
            key,
        ).fetchone()
        return row[0] if row else None

    def charges(self, key=KEY):
        return self.db.execute(
            """SELECT COUNT(*), COALESCE(SUM(yen), 0) FROM charges
               WHERE organization_id = ? AND subscription_id = ? AND transaction_id = ?""",
            key,
        ).fetchone()

    def test_normal_order(self):
        implementation.receive(self.db, KEY, "pending", 1200)
        self.assertEqual(self.status(), "pending")
        self.assertEqual(self.charges(), (0, 0))
        implementation.receive(self.db, KEY, "paid", 1200)
        self.assertEqual(self.status(), "paid")
        self.assertEqual(self.charges(), (1, 1200))

    def test_duplicate_paid(self):
        implementation.receive(self.db, KEY, "paid", 1200)
        # 別の接続で再送を受けても、台帳に前回の記録が残っているはず。
        with closing(sqlite3.connect(self.path)) as other:
            implementation.receive(other, KEY, "paid", 1200)
        self.assertEqual(self.charges(), (1, 1200))

    def test_late_pending(self):
        implementation.receive(self.db, KEY, "paid", 1200)
        implementation.receive(self.db, KEY, "pending", 1200)
        self.assertEqual(self.status(), "paid")
        self.assertEqual(self.charges(), (1, 1200))

    def test_separate_transactions(self):
        keys = [
            KEY,
            ("shop-B", "plan-1", "order-7"),
            ("shop-A", "plan-2", "order-7"),
            ("shop-A", "plan-1", "order-8"),
        ]
        for key in keys:
            with self.subTest(key=key):
                implementation.receive(self.db, key, "paid", 1200)
                self.assertEqual(self.charges(key), (1, 1200))

    def test_retry_after_failed_charge(self):
        # 0 円の明細を拒む決まりを使い、台帳を書いた直後に失敗させる。
        with self.assertRaises(sqlite3.IntegrityError):
            implementation.receive(self.db, KEY, "paid", 0)
        self.assertIsNone(self.status())
        self.assertEqual(self.charges(), (0, 0))
        implementation.receive(self.db, KEY, "paid", 1200)
        self.assertEqual(self.charges(), (1, 1200))
        self.assertEqual(self.status(), "paid")

    def test_simultaneous_paid(self):
        ready = threading.Barrier(2, timeout=5)

        def deliver():
            with closing(sqlite3.connect(self.path)) as connection:
                ready.wait()
                implementation.receive(connection, KEY, "paid", 1200)

        with ThreadPoolExecutor(max_workers=2) as workers:
            deliveries = [workers.submit(deliver) for _ in range(2)]
            for delivery in deliveries:
                delivery.result()
        self.assertEqual(self.charges(), (1, 1200))
        self.assertEqual(self.status(), "paid")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("version", choices=["buggy", "fixed"])
    args = parser.parse_args()
    implementation = buggy if args.version == "buggy" else fixed
    unittest.main(argv=[parser.prog], verbosity=2)
