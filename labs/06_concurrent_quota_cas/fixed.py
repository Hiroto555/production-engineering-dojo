"""PE-0006 の考え方で、指定した教室の席を 1 席だけ確保する。"""

# 教室ごとに表の行は 1 つ。条件の確認と引き算を 1 回にまとめる。
RESERVE_ONE = """
    UPDATE seats
       SET remaining = remaining - 1
     WHERE room = :room
       AND remaining = :expected
       AND remaining > 0
"""


def decide(updated_rows: object) -> str:
    """確定した更新行数だけを見て、次に進んでよいかを返す。"""
    # Python では True も 1 と等しいので、先に整数かどうかを見る。
    if type(updated_rows) is not int:
        return "quarantined"
    if updated_rows == 1:
        return "reserved"
    if updated_rows == 0:
        return "rejected"
    return "quarantined"
