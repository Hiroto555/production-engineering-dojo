"""PE-0002 の予防策。メールの確認結果を型と値で分ける。"""

from enum import Enum


class EmailStatus(Enum):
    VERIFIED = "確認済み"
    UNVERIFIED = "未確認"
    MISSING = "項目なし"
    INVALID_TYPE = "型違い"


# 項目の省略と、値として渡された None を見分けるための目印。
_MISSING = object()


def classify_email_verified(value: object = _MISSING) -> EmailStatus:
    """確認済みとして扱えるのは、真偽値の True だけ。"""
    if value is True:
        return EmailStatus.VERIFIED
    if value is False:
        return EmailStatus.UNVERIFIED
    if value is _MISSING:
        return EmailStatus.MISSING
    return EmailStatus.INVALID_TYPE
