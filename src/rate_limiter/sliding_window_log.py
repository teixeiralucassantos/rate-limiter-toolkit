"""Sliding window log: guarda o timestamp de cada requisicao por chave e
conta quantas caem dentro da janela mais recente -- preciso (sem efeito
de borda entre janelas), ao custo de memoria proporcional ao numero de
requisicoes na janela.
"""
from __future__ import annotations

import time
from collections import deque
from typing import Callable


class SlidingWindowLogLimiter:
    def __init__(self, limit: int, window_seconds: float, clock: Callable[[], float] = time.monotonic):
        if limit <= 0 or window_seconds <= 0:
            raise ValueError("limit e window_seconds devem ser positivos")
        self.limit = limit
        self.window_seconds = window_seconds
        self._clock = clock
        self._logs: dict[str, deque[float]] = {}

    def _prune(self, key: str, now: float) -> deque[float]:
        log = self._logs.setdefault(key, deque())
        cutoff = now - self.window_seconds
        while log and log[0] <= cutoff:
            log.popleft()
        return log

    def allow(self, key: str) -> bool:
        now = self._clock()
        log = self._prune(key, now)
        if len(log) < self.limit:
            log.append(now)
            return True
        return False

    def count_in_window(self, key: str) -> int:
        return len(self._prune(key, self._clock()))
