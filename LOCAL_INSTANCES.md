# Local re-creations of provider-hosted instances

Some challenges were only reachable as a **live instance** from the challenge
provider (a TCP service, a website, or a blockchain RPC). This directory
contains self-contained, runnable local replicas so the solutions can be
tested again in the future without the provider.

| Challenge | Original dependency | Local replica | Port |
|---|---|---|---|
| [Pickle Forge](local-instances/web/pickle-forge/) | Website, no source supplied | Reconstructed Flask app from the writeup | 8000 |
| [Space Miner](local-instances/reverse/space-miner/) | Hidden HTTP API behind the binary | Reconstructed Flask API | 11500 |
| [The Casbah Wraith](local-instances/blockchain/the-casbah-wraith/) | Blockchain RPC + deployed contracts | Anvil + local deployment | 8545 |
| [Four Of A Kind](local-instances/crypto/four-of-a-kind/) | TCP service | `server.py` + socat | 11337 |
| [Rains of Castamere](local-instances/crypto/rains-of-castamere/) | TCP service | `server.py` + socat | 11338 |
| [Gauloises](local-instances/crypto/gauloises/) | TCP service | `server.py` + socat | 11104 |
| [64ToWhat](local-instances/pwn/64towhat/) | TLS TCP service | compiled `main.c` + socat | 11443 |
| [FauxPassport](local-instances/pwn/fauxpassport/) | TCP service | compiled `main.c` + socat | 11405 |
| [Elden Lord: Messmer](local-instances/web/elden-lord-messmer/) | Website | Provided source + Docker | 7000 |

Every replica uses a **fake local flag**. No real credentials or real flags
are committed.

## General usage

```bash
cd local-instances/<category>/<challenge>
docker compose up --build
```

Then follow that folder's `README.md`. To stop:

```bash
docker compose down
```

## Challenges NOT recreated here

These did not require a provider-hosted live instance; they are offline files
or need the original binary that was never preserved:

- `reverse/codecracker`, `reverse/edge-echo`, `reverse/lastmission`,
  `reverse/trickytricks` — original binaries are missing from this repo.
- `network/dead-air` — original capture/files are missing.
- `forensics/anonymous-launch`, `ml/patchwork` — static files only.
- `pwn/babybof`, `pwn/babyheap`, `pwn/babyret2win` — source provided; build
  locally with `gcc -no-pie -fno-stack-protector` if you want a binary.
