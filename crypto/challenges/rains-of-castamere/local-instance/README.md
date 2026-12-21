# The Rains of Castamere — local TCP service

Provider-hosted TCP service reproduced from the provided `server.py`.

## Run
```bash
docker compose up --build
```
Service: `localhost:11338`

## Verify
```bash
python3 local_solve.py
```
Requires `fpylll` on the host (same as the original writeup). The local
`flag.txt` contains `shellmates{local_test_rains_flag}`.

## Protocol
Menu: `1` prints `mod`, `M`, `ciphertext`; `2` gives one of five partial linear
hints. Recover the secret vector with LLL, then AES-decrypt the ciphertext.
