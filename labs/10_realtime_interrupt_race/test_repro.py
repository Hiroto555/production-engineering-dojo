"""同じ会話を buggy と fixed で試そう。"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from threading import Event
import unittest

import buggy
import fixed


class VoiceOutputTest(unittest.TestCase):
    output_class = fixed.VoiceOutput

    def setUp(self):
        self.output = self.output_class()

    def test_late_frame(self):
        """停止が間に合わなくても、新しい言葉の間に古い音が入らない。"""
        old = self.output.generation
        started = Event()
        deliver = Event()

        def make_old_frame():
            started.set()
            deliver.wait()
            return self.output.offer(old, "午前")

        with ThreadPoolExecutor(max_workers=1) as pool:
            job = pool.submit(make_old_frame)
            try:
                self.assertTrue(started.wait(timeout=5), "古い音の作成が始まりませんでした")
                # 作り始めた仕事には、もう cancel() が間に合わない。
                self.assertFalse(job.cancel())
                self.output.interrupt()
                new = self.output.generation
                self.output.offer(new, "午後")
            finally:
                # 途中でテストが失敗しても、待っている作業を解放する。
                deliver.set()
            accepted = job.result()

        self.output.offer(new, "ですね")
        self.assertEqual(self.output.take_all(), [(new, "午後"), (new, "ですね")])
        self.assertFalse(accepted)

    def test_waiting_audio(self):
        """割り込みより前から再生を待っていた音も消える。"""
        self.output.offer(self.output.generation, "午前")
        self.output.interrupt()
        self.assertEqual(self.output.take_all(), [])

    def test_two_interruptions(self):
        """続けて言い直したら、最初と二番目の返事はどちらも受け取らない。"""
        first = self.output.generation
        self.output.interrupt()
        second = self.output.generation
        self.output.interrupt()
        latest = self.output.generation
        self.assertTrue(self.output.offer(latest, "夕方"))
        self.assertFalse(self.output.offer(second, "午後"))
        self.assertFalse(self.output.offer(first, "午前"))
        self.assertEqual(self.output.take_all(), [(latest, "夕方")])

    def test_normal_reply(self):
        """割り込みのない会話では、届いた順に一度ずつ取り出せる。"""
        current = self.output.generation
        self.output.offer(current, "午前")
        self.output.offer(current, "ですね")
        self.assertEqual(self.output.take_all(), [(current, "午前"), (current, "ですね")])
        self.assertEqual(self.output.take_all(), [])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=["buggy", "fixed"])
    args = parser.parse_args()
    if args.version == "buggy":
        VoiceOutputTest.output_class = buggy.VoiceOutput
    unittest.main(argv=[parser.prog], verbosity=2)
