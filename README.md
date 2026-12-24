# Rate Limiter Toolkit

Quatro algoritmos de **rate limiting** implementados do zero — **token
bucket**, **sliding window log**, **fixed window** e **sliding window
counter** (a aproximação estilo Cloudflare) — cada um com seus próprios
trade-offs explícitos de memória e precisão, com relógio injetável para
testes determinísticos.

## Problema resolvido

"Implementar um rate limiter" é tratado como se fosse um algoritmo só,
mas na prática há pelo menos quatro abordagens com trade-offs
diferentes: fixed window é barato mas permite rajada de até 2x perto da
borda da janela; sliding window log é preciso mas gasta memória
proporcional ao tráfego; token bucket permite rajada controlada até a
capacidade do balde; sliding window counter aproxima o comportamento do
log com memória O(1). Este projeto implementa os quatro e, nos testes,
demonstra concretamente a diferença de comportamento entre eles — em
particular, o efeito de rajada do fixed window puro, que o sliding
window counter suaviza.

## Funcionalidades

- **Token bucket** (`token_bucket.py`): capacidade + taxa de reenchimento
  por segundo, com reenchimento preguiçoso (calculado sob demanda, sem
  thread de background).
- **Sliding window log** (`sliding_window_log.py`): timestamps exatos
  por chave, sem efeito de borda, memória proporcional ao tráfego na
  janela.
- **Fixed window** (`fixed_window.py`): contador por janela alinhada ao
  relógio, memória O(1) por chave, mas com o efeito de rajada 2x
  documentado e testado explicitamente.
- **Sliding window counter** (`sliding_window_counter.py`): combina o
  contador da janela atual com uma fração ponderada da anterior,
  proporcional à sobreposição real — memória O(1), sem a rajada do
  fixed window puro.
- **API de demonstração** (`api.py`): endpoint protegido por token
  bucket, por cliente (`X-Client-Id`), devolvendo HTTP 429 quando o
  limite é excedido.

## Arquitetura

```
src/rate_limiter/
├── token_bucket.py             # rajada controlada ate a capacidade
├── sliding_window_log.py          # preciso, memoria O(trafego)
├── fixed_window.py                   # barato, com efeito de rajada na borda
├── sliding_window_counter.py            # aproximacao O(1) sem a rajada do fixed window
└── api.py                                  # demonstracao via API REST
```

Zero dependências além do FastAPI para a demonstração via API.

## Instalação

```bash
pip install -r requirements.txt
```

## Execução

```bash
uvicorn rate_limiter.api:app --app-dir src --reload --port 8007
```

```bash
for i in 1 2 3 4 5 6; do curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8007/protected -H "X-Client-Id: teste"; done
# 200 200 200 200 200 429 (capacidade do balde = 5)
```

## Testes

```bash
pytest
```

Os testes usam um relógio falso para controlar exatamente o tempo em
cada algoritmo: o token bucket é verificado reenchendo na taxa exata
configurada; o sliding window log nunca permite rajada na borda da
janela (teste que falharia com um fixed window); o fixed window tem seu
efeito de rajada 2x demonstrado explicitamente como comportamento
esperado (não como bug); e o sliding window counter é verificado
negando uma requisição logo após a borda (peso alto da janela anterior)
e permitindo a mesma requisição mais tarde, quando o peso já decaiu.

## Limitações conhecidas

- Em memória, por processo — um ambiente com múltiplas instâncias
  precisaria de um backend compartilhado (ex.: Redis) para os contadores,
  fora do escopo de custo zero deste projeto.
- Sliding window counter assume tráfego relativamente uniforme dentro da
  janela anterior; é uma aproximação, não um sliding window log exato.

## Licença

MIT — ver [LICENSE](LICENSE).
