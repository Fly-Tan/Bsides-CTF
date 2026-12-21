# Gauloises — local TCP service

Provider-hosted TCP service reproduced from the provided `server.py`.

## Run
```bash
docker compose up --build
```
Service: `localhost:11104`

## Verify
```bash
python3 local_solve.py
```
Expected flag: `shellmates{local_test_gauloises_flag}`.

## Protocol
The server prints `n`, `e`, `w` and asks for `p` and `q` within 5 seconds.
The solver in this repo recovers them bit by bit.
