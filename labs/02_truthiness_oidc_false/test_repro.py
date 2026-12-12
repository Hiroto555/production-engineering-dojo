"""メール確認の判定を、手元の練習用データだけで確かめる。"""

import sys
import unittest

from fixed import EmailStatus

if __name__ == "__main__" and sys.argv[1:] == ["--double"]:
    from buggy import classify_email_verified

    sys.argv.pop()
else:
    from fixed import classify_email_verified


class EmailVerifiedTests(unittest.TestCase):
    def test_true_is_verified(self):
        self.assertIs(classify_email_verified(True), EmailStatus.VERIFIED)

    def test_false_is_rejected(self):
        self.assertIs(classify_email_verified(False), EmailStatus.UNVERIFIED)

    def test_omission_is_kept_separate(self):
        self.assertIs(classify_email_verified(), EmailStatus.MISSING)

    def test_wrong_types_are_quarantined(self):
        for value in ("false", "true", "", 0, 1, None, [], {}):
            with self.subTest(value=value):
                self.assertIs(classify_email_verified(value), EmailStatus.INVALID_TYPE)


if __name__ == "__main__":
    unittest.main(verbosity=2)
