"""架空の名前だけで、一行の確認と仕分けを試す。"""

import sys
import unittest

if __package__:
    from . import buggy, fixed
else:
    import buggy
    import fixed


screen_labels = fixed.screen_labels


class ScreenLabelsTest(unittest.TestCase):
    def test_preserves_names_and_order(self):
        labels = ["朝の点検", " 受付 A ", "朝の点検"]
        self.assertEqual(screen_labels(labels), (labels, []))

    def test_rejects_blank_and_non_text(self):
        labels = ["", "   ", None, 7, True, b"sample"]
        self.assertEqual(screen_labels(labels), ([], [1, 2, 3, 4, 5, 6]))

    def test_rejects_control_characters_before_trimming(self):
        for mark in ("\r", "\n", "\t", "\x00", "\x7f", "\x85", "\u2028", "\u2029"):
            with self.subTest(mark=mark):
                self.assertEqual(screen_labels(["点検" + mark]), ([], [1]))

    def test_isolates_rejected_entries_by_position(self):
        labels = ["朝の点検", "昼\tの点検", None, "夜の点検"]
        original = labels.copy()
        self.assertEqual(screen_labels(labels), (["朝の点検", "夜の点検"], [2, 3]))
        self.assertEqual(labels, original)

    def test_empty_input(self):
        self.assertEqual(screen_labels([]), ([], []))


if __name__ == "__main__":
    if sys.argv[1:] == ["--dummy"]:
        screen_labels = buggy.screen_labels
        sys.argv.pop()
    unittest.main()
