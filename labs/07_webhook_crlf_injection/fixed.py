"""完成した名前を一つずつ調べ、使える名前と、見直す番号に分ける。"""

from typing import Iterable, List, Tuple


def screen_labels(labels: Iterable[object]) -> Tuple[List[str], List[int]]:
    """一行の名前を順に残す。拒否した名前は、1から数えた番号だけを返す。"""
    accepted = []
    rejected = []
    for position, label in enumerate(labels, start=1):
        # 先に空白を取り除くと、末尾の改行まで消えてしまう。
        if isinstance(label, str) and label.isprintable() and label.strip():
            accepted.append(label)
        else:
            rejected.append(position)
    return accepted, rejected
