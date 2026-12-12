"""会話ひとつ分の音声を、世代番号と短い言葉の組で受け取る。"""

from threading import Lock


class VoiceOutput:
    def __init__(self):
        self._lock = Lock()
        self._generation = 1
        self._pending = []

    @property
    def generation(self) -> int:
        """返事を作り始めるときに、この番号を控えておく。"""
        with self._lock:
            return self._generation

    def interrupt(self) -> None:
        """割り込みが確定したら、番号を進めて再生待ちの音を消す。"""
        with self._lock:
            self._generation += 1
            self._pending.clear()

    def offer(self, generation: int, frame: str) -> bool:
        """音を再生待ちの列に入れたら True を返す。"""
        with self._lock:
            # 停止を頼んで列も空にしたから、届く音は全部新しいはず？
            self._pending.append((generation, frame))
            return True

    def take_all(self) -> list[tuple[int, str]]:
        """今、再生を待っている音を到着順にまとめて取り出す。"""
        with self._lock:
            frames = self._pending
            self._pending = []
            return frames
