# Local re-creations of provider-hosted instances

Some challenges were only reachable as a **live instance** from the challenge
provider (a TCP service, a website, or a blockchain RPC). Each provider-dependent
challenge has a `local-instance/` folder inside its own challenge directory,
containing a self-contained, runnable replica so the solution can be tested
again in the future without the provider.

| Challenge | Original dependency | Local replica | Port |
|---|---|---|---|
| [Pickle Forge](web/challenges/pickle-forge/local-instance/) | Website, no source supplied | Reconstructed Flask app from the writeup | 8000 |
| [Space Miner](reverse/challenges/space-miner/local-instance/) | Hidden HTTP API behind the binary | Reconstructed Flask API | 11500 |
| [The Casbah Wraith](blockchain/challenges/the-casbah-wraith/local-instance/) | Blockchain RPC + deployed contracts | Anvil + local deployment | 8545 |
| [Four Of A Kind](crypto/challenges/four-of-a-kind/local-instance/) | TCP service | `server.py` + socat | 11337 |
| [Rains of Castamere](crypto/challenges/rains-of-castamere/local-instance/) | TCP service | `server.py` + socat | 11338 |
| [Gauloises](crypto/challenges/gauloises/local-instance/) | TCP service | `server.py` + socat | 11104 |
| [64ToWhat](pwn/challenges/64towhat/local-instance/) | TLS TCP service | compiled `main.c` + socat | 11443 |
| [FauxPassport](pwn/challenges/fauxpassport/local-instance/) | TCP service | compiled `main.c` + socat | 11405 |
| [Elden Lord: Messmer](web/challenges/elden-lord-messmer/local-instance/) | Website | Provided source + Docker | 7000 |
| [BabyBof](pwn/challenges/babybof/local-instance/) | TCP service (pwn) | `main.c` + socat | 12002 |
| [BabyHeap](pwn/challenges/babyheap/local-instance/) | TCP service (pwn) | `main.c` + socat | 12003 |
| [BabyRet2Win](pwn/challenges/babyret2win/local-instance/) | TCP service (pwn) | `main.c` + socat | 12004 |


## Two variants in some folders

Some challenges have both a tested replica and a `faithful/` subfolder. The
`faithful/` copy uses the exact base images, build flags and (for
FauxPassport) the bundled glibc loader shipped with the original challenge.
Both are kept so you can compare behaviour; each has its own `README.md`.
The ports listed above are the ones used by the top-level `local-instance/`
replica and its `local_solve.py` script.

Every replica uses a **fake local flag**. No real credentials or real flags
are committed.

## General usage

```bash
cd <category>/challenges/<challenge>/local-instance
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
