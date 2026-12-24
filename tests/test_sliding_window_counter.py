from rate_limiter.sliding_window_counter import SlidingWindowCounterLimiter


def test_allows_up_to_limit_within_window():
    clock = iter([1.0, 2.0, 3.0])
    limiter = SlidingWindowCounterLimiter(limit=2, window_seconds=10, clock=lambda: next(clock))
    assert limiter.allow("k") is True
    assert limiter.allow("k") is True
    assert limiter.allow("k") is False


def test_smooths_burst_near_window_boundary_better_than_fixed_window():
    # Preenche a janela [0,10) ate o limite, depois tenta logo apos a borda:
    # com peso ainda alto da janela anterior, a requisicao deve ser negada
    # (ao contrario do fixed window puro, que permitiria 2x).
    times = iter([1.0, 2.0, 11.0])
    limiter = SlidingWindowCounterLimiter(limit=2, window_seconds=10, clock=lambda: next(times))
    limiter.allow("k")
    limiter.allow("k")
    assert limiter.allow("k") is False  # em t=11, peso da janela anterior ainda e 0.9


def test_allows_again_once_overlap_with_previous_window_decays():
    times = iter([1.0, 2.0, 15.0])  # t=15 esta na metade da nova janela
    limiter = SlidingWindowCounterLimiter(limit=2, window_seconds=10, clock=lambda: next(times))
    limiter.allow("k")
    limiter.allow("k")
    assert limiter.allow("k") is True  # peso da janela anterior ja caiu para 0.5


def test_history_resets_if_more_than_one_window_passes_without_requests():
    times = iter([1.0, 25.0])  # mais de uma janela de 10s se passa sem uso
    limiter = SlidingWindowCounterLimiter(limit=2, window_seconds=10, clock=lambda: next(times))
    limiter.allow("k")
    assert limiter.allow("k") is True  # historico antigo nao deveria contar mais
