from rate_limiter.sliding_window_log import SlidingWindowLogLimiter


def test_allows_up_to_limit_within_window():
    clock = iter([0.0, 0.0, 0.0, 0.0])
    limiter = SlidingWindowLogLimiter(limit=3, window_seconds=10, clock=lambda: next(clock))
    assert limiter.allow("k") is True
    assert limiter.allow("k") is True
    assert limiter.allow("k") is True
    assert limiter.allow("k") is False


def test_old_entries_leave_the_window():
    times = iter([0.0, 0.0, 15.0, 15.0])
    limiter = SlidingWindowLogLimiter(limit=2, window_seconds=10, clock=lambda: next(times))
    assert limiter.allow("k") is True
    assert limiter.allow("k") is True
    # em t=15, as entradas de t=0 ja saíram da janela de 10s (cutoff=5).
    assert limiter.allow("k") is True
    assert limiter.count_in_window("k") == 1


def test_no_burst_effect_at_window_boundary():
    # ao contrario do fixed window, nao permite 2x o limite perto da borda.
    times = iter([9.9, 9.9, 10.1])
    limiter = SlidingWindowLogLimiter(limit=2, window_seconds=10, clock=lambda: next(times))
    limiter.allow("k")
    limiter.allow("k")
    # em t=10.1, a requisicao de t=9.9 ainda esta dentro da janela (cutoff=0.1).
    assert limiter.allow("k") is False
