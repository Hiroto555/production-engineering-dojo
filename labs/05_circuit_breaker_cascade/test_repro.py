"""python3 test_repro.py buggy または python3 test_repro.py fixed で比べよう。"""

import argparse
from concurrent.futures import ThreadPoolExecutor, wait
from threading import Event, Lock
import unittest

import buggy
import fixed


class Storage:
    """手元の保管先。返事を止めたり、待っている係を帰したりできるよ。"""

    def __init__(self):
        self.calls = 0
        self.lock = Lock()
        self.started = Event()
        self.reply = Event()
        self.reply.set()
        self.healthy = True

    def get_object(self, timeout):
        with self.lock:
            self.calls += 1
        self.started.set()
        if not self.reply.wait(timeout) or not self.healthy:
            raise TimeoutError
        return "動いたよ"


def receive_ping():
    return 200


class Reproduction(unittest.TestCase):
    version = "fixed"

    def setUp(self):
        self.now = 0
        self.storage = Storage()
        if self.version == "buggy":
            self.api = buggy.BodyAPI(self.storage)
        else:
            self.api = fixed.BodyAPI(self.storage, clock=lambda: self.now)

    def fail_four_times(self):
        # 最初の4回は待ち時間を省き、時間切れの知らせだけを渡す。
        self.storage.healthy = False
        for self.now in (0, 1, 2, 3):
            self.assertEqual(self.api.read_body(), (503, None))
        self.assertEqual(self.storage.calls, 4)

    def test_healthy(self):
        self.assertEqual(self.api.read_body(), (200, "動いたよ"))
        self.assertEqual(receive_ping(), 200)

    def test_ping_survives_slow_storage(self):
        self.fail_four_times()
        self.storage.reply.clear()
        with ThreadPoolExecutor(max_workers=2) as workers:
            try:
                reads = [workers.submit(self.api.read_body) for _ in range(2)]
                pings = [workers.submit(receive_ping) for _ in range(3)]
                done, late = wait(pings, timeout=0.5)
                for ping in late:
                    ping.cancel()
            finally:
                # 判定が済んだら、5秒を待たずに係を帰してあげよう。
                self.storage.reply.set()

        for read in reads:
            self.assertEqual(read.result(), (503, None))
        received = sum(ping.result() == 200 for ping in done)
        extra = self.storage.calls - 4
        print(f"\n追加の読み出し {extra}回 ／ 期限内の Ping {received}/3件", flush=True)
        self.assertEqual(received, 3, "本文を使わない Ping まで待たされたよ")
        self.assertEqual(extra, 0, "お休み中に取りに行っているよ")

    def test_allows_retry_at_window_boundary(self):
        self.fail_four_times()
        self.storage.healthy = True
        self.now = 59
        self.assertEqual(self.api.read_body(), (503, None))
        self.assertEqual(self.storage.calls, 4)
        self.now = 60
        self.assertEqual(self.api.read_body(), (200, "動いたよ"))
        self.assertEqual(self.storage.calls, 5)

    def test_failed_retry_counts_again(self):
        self.fail_four_times()
        self.now = 60
        self.assertEqual(self.api.read_body(), (503, None))
        self.assertEqual(self.storage.calls, 5)
        self.assertEqual(self.api.read_body(), (503, None))
        self.assertEqual(self.storage.calls, 5, "1、2、3、60秒の4回でまたお休みだよ")

    def test_only_one_recovery_read_at_a_time(self):
        self.fail_four_times()
        self.now = 60
        self.storage.healthy = True
        self.storage.started.clear()
        self.storage.reply.clear()
        with ThreadPoolExecutor(max_workers=2) as workers:
            try:
                first = workers.submit(self.api.read_body)
                self.assertTrue(self.storage.started.wait(1))
                second = workers.submit(self.api.read_body)
                done, _ = wait([second], timeout=0.5)
                self.assertIn(second, done, "試し読みの間は次の係を待たせないでね")
                self.assertEqual(second.result(), (503, None))
            finally:
                self.storage.reply.set()
        self.assertEqual(first.result(), (200, "動いたよ"))
        self.assertEqual(self.storage.calls, 5)
        self.assertEqual(self.api.read_body(), (200, "動いたよ"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("version", choices=("buggy", "fixed"))
    Reproduction.version = parser.parse_args().version
    unittest.main(argv=["test_repro.py"], verbosity=2)
