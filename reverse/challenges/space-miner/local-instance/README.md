# Space Miner — local API reconstruction

The handout contained only the binary. The hidden HTTP endpoints were recovered
from `strings` and disassembly in the writeup. This folder rebuilds the server.

## Run

```bash
docker compose up --build
```

API: <http://localhost:11500>

## Verify

```bash
python3 local_solve.py
```

Expected output contains:

```
shellmates{local_test_space_miner_flag}
```

## Using the real binary locally

If you still have the original `spaceminer` binary, point it at this server
instead of the provider:

```bash
SPACEMINER_SERVER=http://localhost:11500 ./spaceminer
```

## Protocol

1. `GET /token` returns a JSON object with a freshly generated `token`.
2. `POST /score` with `Authorization: Bearer <token>` and form field `score=1000`
   returns the flag. The server does not verify that the game was played.
