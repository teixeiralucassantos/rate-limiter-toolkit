"""Fixed window counter: conta requisicoes dentro de janelas de tamanho
fixo alinhadas ao relogio (ex.: 00:00-00:01, 00:01-00:02) -- barato em
memoria (um contador por chave), mas permite ate 2x o limite numa
rajada bem no limite entre duas janelas (o motivo de existir o sliding
window counter abaixo).
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable


@dataclass
class _WindowState:
    window_start: float
    count: int


class FixedWindowLimiter:
    def __init__(self, limit: int, window_seconds: float, clock: Callable[[], float] = time.monotonic):
        if limit <= 0 or window_seconds <= 0:
            raise ValueError("limit e window_seconds devem ser positivos")
        self.limit = limit
        self.window_seconds = window_seconds
        self._clock = clock
        self._windows: dict[str, _WindowState] = {}

    def _current_window_start(self, now: float) -> float:
        return (now // self.window_seconds) * self.window_seconds

    def allow(self, key: str) -> bool:
        now = self._clock()
        window_start = self._current_window_start(now)
        state = self._windows.get(key)
        if state is None or state.window_start != window_start:
            state = _WindowState(window_start=window_start, count=0)
            self._windows[key] = state

        if state.count < self.limit:
            state.count += 1
            return True
        return False
