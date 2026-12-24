import pytest

from rate_limiter.token_bucket import TokenBucketLimiter


def test_allows_burst_up_to_capacity():
    clock = iter([0.0] * 10)
    limiter = TokenBucketLimiter(capacity=3, refill_rate_per_second=1.0, clock=lambda: next(clock))
    assert limiter.allow("k") is True
    assert limiter.allow("k") is True
    assert limiter.allow("k") is True
    assert limiter.allow("k") is False  # balde vazio


def test_refills_over_time():
    times = iter([0.0, 0.0, 0.0, 1.0])  # 3 consumos no tempo 0, depois 1s se passa
    limiter = TokenBucketLimiter(capacity=2, refill_rate_per_second=2.0, clock=lambda: next(times))
    limiter.allow("k")
    limiter.allow("k")
    assert limiter.allow("k") is False  # balde vazio em t=0
    assert limiter.allow("k") is True  # em t=1, reencheu 2 tokens (taxa 2/s)


def test_refill_never_exceeds_capacity():
    times = iter([0.0, 100.0])  # muito tempo se passa sem consumo
    limiter = TokenBucketLimiter(capacity=3, refill_rate_per_second=5.0, clock=lambda: next(times))
    limiter.allow("k")  # inicializa o balde
    assert limiter.tokens_remaining("k") <= 3


def test_different_keys_have_independent_buckets():
    clock = iter([0.0] * 10)
    limiter = TokenBucketLimiter(capacity=1, refill_rate_per_second=1.0, clock=lambda: next(clock))
    assert limiter.allow("a") is True
    assert limiter.allow("a") is False
    assert limiter.allow("b") is True  # chave diferente, balde cheio


def test_invalid_parameters_raise():
    with pytest.raises(ValueError):
        TokenBucketLimiter(capacity=0, refill_rate_per_second=1.0)
    with pytest.raises(ValueError):
        TokenBucketLimiter(capacity=1, refill_rate_per_second=0)
