from abc import ABC, abstractmethod
from dataclasses import dataclass
from hashlib import sha256

JEV_USD_PER_MILLION = 0.042
DECISIONS_USD_PER_MILLION = 0.10


def estimate_tokens(text: str) -> int:
    return (len(text) + 3) // 4


def estimate_cost_usd(tokens: int, usd_per_million: float) -> float:
    return tokens * usd_per_million / 1_000_000


@dataclass(frozen=True)
class DecisionResult:
    score: float
    input_tokens: int | None
    cost_usd: float


class DecisionClient(ABC):
    @abstractmethod
    def score(self, text: str) -> DecisionResult:
        """Score a single, already prepared input on a scale from 0 to 1."""


class MockDecisionClient(DecisionClient):
    def __init__(self, model: str, usd_per_million: float):
        self.model = model
        self.usd_per_million = usd_per_million

    def score(self, text: str) -> DecisionResult:
        digest = sha256(f"{self.model}\0{text}".encode("utf-8")).digest()
        score = int.from_bytes(digest[:8], "big") / (2**64 - 1)
        input_tokens = estimate_tokens(text)
        return DecisionResult(score, input_tokens, estimate_cost_usd(input_tokens, self.usd_per_million))
