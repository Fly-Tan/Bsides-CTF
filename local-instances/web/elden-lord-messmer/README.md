# Elden Lord: Messmer — local website

The full challenge source was provided, so this replica is a direct copy of
`web/challenges/elden-lord-messmer/files/`.

## Run
```bash
docker compose up --build
```
Site: <http://localhost:7000>

## Verify
```bash
curl -s http://localhost:7000/healthz
```
The flag is a local placeholder from `MESSMER_FLAG` in `docker-compose.yml`.

## Status
The challenge is still unsolved. `ANALYSIS.md` in the original challenge folder
contains the partial SSTI analysis and next steps; use this instance to test
new payloads safely.
