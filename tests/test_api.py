from fastapi.testclient import TestClient

from rate_limiter.api import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_protected_endpoint_eventually_rate_limits_one_client():
    responses = [client.get("/protected", headers={"X-Client-Id": "cliente-teste-unico"}) for _ in range(10)]
    statuses = [r.status_code for r in responses]
    assert 429 in statuses
    assert 200 in statuses


def test_different_clients_have_independent_limits():
    r1 = client.get("/protected", headers={"X-Client-Id": "cliente-A"})
    r2 = client.get("/protected", headers={"X-Client-Id": "cliente-B"})
    assert r1.status_code == 200
    assert r2.status_code == 200
