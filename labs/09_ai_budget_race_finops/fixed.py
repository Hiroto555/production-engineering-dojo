"""1つの予算枠で、出力にかかる費用だけを整数のポイントで扱う。"""

from dataclasses import dataclass, replace
from typing import Optional, Tuple


@dataclass(frozen=True)
class Entry:
    request_id: str
    reserved: int
    actual: Optional[int] = None


@dataclass(frozen=True)
class Budget:
    limit: int
    entries: Tuple[Entry, ...] = ()
    paused: bool = False

    @property
    def available(self) -> int:
        used = sum(
            entry.reserved if entry.actual is None else entry.actual
            for entry in self.entries
        )
        return self.limit - used


@dataclass(frozen=True)
class Result:
    status: str
    budget: Budget


def reserve(
    budget: Budget,
    request_id: str,
    *,
    effective_limit: int,
    unit_price: Optional[int],
    store_ready: bool,
) -> Result:
    """最新の台帳から、送信前に保存する次の台帳を計算する。"""
    rejected = Result("rejected", budget)
    if budget.paused or store_ready is not True:
        return rejected
    if not isinstance(request_id, str) or not request_id.strip():
        return rejected
    if any(entry.request_id == request_id for entry in budget.entries):
        return rejected

    # Python では True も整数の一種なので、整数そのものかを確かめる。
    for value in (budget.limit, effective_limit, unit_price):
        if type(value) is not int or value <= 0:
            return rejected

    estimate = effective_limit * unit_price
    if estimate > budget.available:
        return rejected
    entries = budget.entries + (Entry(request_id, estimate),)
    return Result("reserved", replace(budget, entries=entries))


def settle(budget: Budget, request_id: str, actual: int) -> Result:
    """確定した実費で一度だけ精算する。照合できないときは確認を待つ。"""
    quarantined = Result("quarantined", replace(budget, paused=True))
    if budget.paused or type(actual) is not int or actual < 0:
        return quarantined

    for index, entry in enumerate(budget.entries):
        if entry.request_id != request_id:
            continue
        if actual > entry.reserved:
            return quarantined
        if entry.actual is not None:
            if actual == entry.actual:
                return Result("unchanged", budget)
            return quarantined

        settled = replace(entry, actual=actual)
        entries = budget.entries[:index] + (settled,) + budget.entries[index + 1:]
        return Result("settled", replace(budget, entries=entries))

    return quarantined
