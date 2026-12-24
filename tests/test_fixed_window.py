from rate_limiter.fixed_window import FixedWindowLimiter


def test_allows_up_to_limit_within_one_window():
    clock = iter([1.0, 2.0, 3.0, 4.0])  # todos dentro da janela [0,10)
    limiter = FixedWindowLimiter(limit=3, window_seconds=10, clock=lambda: next(clock))
    assert limiter.allow("k") is True
    assert limiter.allow("k") is True
    assert limiter.allow("k") is True
    assert limiter.allow("k") is False


def test_resets_at_window_boundary():
    times = iter([9.0, 9.5, 10.0])  # as duas primeiras na janela [0,10), a terceira na [10,20)
    limiter = FixedWindowLimiter(limit=2, window_seconds=10, clock=lambda: next(times))
    assert limiter.allow("k") is True
    assert limiter.allow("k") is True
    assert limiter.allow("k") is True  # nova janela, contador reiniciado


def test_burst_effect_allows_almost_double_near_boundary():
    # Demonstra o efeito de rajada conhecido do fixed window puro: 2 req em
    # t=9.9 (janela [0,10)) + 2 req em t=10.1 (janela [10,20)) = 4 passam,
    # mesmo o limite sendo 2 por janela de 10s.
    times = iter([9.9, 9.9, 10.1, 10.1])
    limiter = FixedWindowLimiter(limit=2, window_seconds=10, clock=lambda: next(times))
    results = [limiter.allow("k") for _ in range(4)]
    assert results == [True, True, True, True]
