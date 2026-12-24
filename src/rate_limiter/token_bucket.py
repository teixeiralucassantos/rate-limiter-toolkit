"""Token bucket: cada chave tem um balde que reenche a uma taxa constante
e esvazia a cada requisicao -- permite rajadas ate a capacidade do
balde, mas limita a taxa sustentada.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable


@dataclass
class _BucketState:
    tokens: float
    last_refill: float


class TokenBucketLimiter:
    def __init__(self, capacity: float, refill_rate_per_second: float, clock: Callable[[], float] = time.monotonic):
        if capacity <= 0 or refill_rate_per_second <= 0:
            raise ValueError("capacity e refill_rate_per_second devem ser positivos")
        self.capacity = capacity
        self.refill_rate = refill_rate_per_second
        self._clock = clock
        self._buckets: dict[str, _BucketState] = {}

    def _refill(self, key: str) -> _BucketState:
        now = self._clock()
        state = self._buckets.get(key)
        if state is None:
            state = _BucketState(tokens=self.capacity, last_refill=now)
            self._buckets[key] = state
            return state
        elapsed = now - state.last_refill
        state.tokens = min(self.capacity, state.tokens + elapsed * self.refill_rate)
        state.last_refill = now
        return state

    def allow(self, key: str, cost: float = 1.0) -> bool:
        state = self._refill(key)
        if state.tokens >= cost:
            state.tokens -= cost
            return True
        return False

    def tokens_remaining(self, key: str) -> float:
        return self._refill(key).tokens
