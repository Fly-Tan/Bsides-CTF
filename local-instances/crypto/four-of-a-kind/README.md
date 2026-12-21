# Four Of A Kind — local TCP service

Provider-hosted TCP service reproduced from the provided `server.py`.

## Run
```bash
docker compose up --build
```
Service: `localhost:11337`

## Verify
```bash
python3 local_solve.py
```
The fake flag is `shellmates{local_test_four_of_a_kind_flag}` (set via `FLAG` env in the Dockerfile).

## Protocol
The server prints an 8-byte salt, then asks for four cards (hex). The four
truncated SHA-256 hashes must be distinct and XOR to zero.
