"""API de demonstracao: aplica um rate limiter por cliente (header
X-Client-Id) a um endpoint protegido, devolvendo 429 quando o limite e
excedido.
"""
from __future__ import annotations

from fastapi import FastAPI, Header, HTTPException

from .token_bucket import TokenBucketLimiter

app = FastAPI(title="Rate Limiter Toolkit", version="1.0.0")

_limiter = TokenBucketLimiter(capacity=5, refill_rate_per_second=1.0)


@app.get("/protected")
def protected_endpoint(x_client_id: str = Header(default="anonimo")) -> dict[str, str]:
    if not _limiter.allow(x_client_id):
        raise HTTPException(status_code=429, detail="limite de requisicoes excedido")
    return {"status": "ok", "cliente": x_client_id}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
