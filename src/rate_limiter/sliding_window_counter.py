"""Sliding window counter (aproximacao estilo Cloudflare): combina o
contador da janela fixa atual com uma fracao ponderada do contador da
janela anterior, proporcional a sobreposicao com a janela deslizante
real -- memoria O(1) por chave, sem o efeito de rajada 2x do fixed
window puro.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable


@dataclass
class _WindowState:
    window_start: float
    current_count: int
    previous_count: int


class SlidingWindowCounterLimiter:
    def __init__(self, limit: int, window_seconds: float, clock: Callable[[], float] = time.monotonic):
        if limit <= 0 or window_seconds <= 0:
            raise ValueError("limit e window_seconds devem ser positivos")
        self.limit = limit
        self.window_seconds = window_seconds
        self._clock = clock
        self._windows: dict[str, _WindowState] = {}

    def _window_start(self, now: float) -> float:
        return (now // self.window_seconds) * self.window_seconds

    def _weighted_count(self, state: _WindowState, now: float) -> float:
        elapsed_in_current = now - state.window_start
        overlap_with_previous = max(0.0, 1.0 - elapsed_in_current / self.window_seconds)
        return state.current_count + state.previous_count * overlap_with_previous

    def allow(self, key: str) -> bool:
        now = self._clock()
        window_start = self._window_start(now)
        state = self._windows.get(key)

        if state is None:
            state = _WindowState(window_start=window_start, current_count=0, previous_count=0)
            self._windows[key] = state
        elif window_start != state.window_start:
            windows_advanced = round((window_start - state.window_start) / self.window_seconds)
            # so a janela imediatamente anterior influencia a janela atual;
            # se mais de uma janela se passou sem requisicoes, o historico zera.
            new_previous = state.current_count if windows_advanced == 1 else 0
            state = _WindowState(window_start=window_start, current_count=0, previous_count=new_previous)
            self._windows[key] = state

        if self._weighted_count(state, now) + 1 <= self.limit:
            state.current_count += 1
            return True
        return False
