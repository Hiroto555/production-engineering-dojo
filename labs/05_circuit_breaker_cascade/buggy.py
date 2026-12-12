"""本文を頼まれるたびに、同じ保管先へ取りに行く版。"""


class BodyAPI:
    def __init__(self, storage):
        self.storage = storage

    def read_body(self):
        try:
            return 200, self.storage.get_object(timeout=5)
        except TimeoutError:
            # この係は戻れる。でも、次の係もまた同じ時間を待つよ。
            return 503, None
