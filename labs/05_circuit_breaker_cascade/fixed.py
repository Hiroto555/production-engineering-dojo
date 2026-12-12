"""本文を取りに行く前に、係全員で最近の失敗を確認する版。"""

from collections import deque
from threading import Lock
from time import monotonic


class BodyAPI:
    WINDOW_SECONDS = 60
    FAILURE_LIMIT = 4

    def __init__(self, storage, clock=monotonic):
        self.storage = storage
        self.clock = clock
        # 直近の4件が分かれば、1分以内に4回失敗したか判断できるよ。
        self.failures = deque(maxlen=self.FAILURE_LIMIT)
        self.lock = Lock()
        self.probing = False

    def _forget_old_failures(self, now):
        while self.failures and now - self.failures[0] >= self.WINDOW_SECONDS:
            self.failures.popleft()

    def read_body(self):
        with self.lock:
            if self.probing:
                return 503, None

            was_open = len(self.failures) == self.FAILURE_LIMIT
            self._forget_old_failures(self.clock())
            if len(self.failures) == self.FAILURE_LIMIT:
                return 503, None
            # 最初の失敗から1分たったら、まず1人だけ試しに行こう。
            self.probing = was_open

        # 保管先を待つ間も、ほかの係が失敗の記録を見られるようにする。
        try:
            return 200, self.storage.get_object(timeout=5)
        except TimeoutError:
            with self.lock:
                now = self.clock()
                self._forget_old_failures(now)
                self.failures.append(now)
            return 503, None
        finally:
            if was_open:
                with self.lock:
                    self.probing = False
