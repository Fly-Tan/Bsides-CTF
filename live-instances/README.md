# Local live instances

This folder recreates **every challenge that required a live service from the
challenge provider** (a `nc` TCP service or a web app), so you can test your
exploits offline at any time in the future. Each service ships with a
**placeholder flag** — swap in your own to test flag-handling code.

> Challenges that were purely local (you were given `output.txt`, a binary,
> or files and solved them offline) do **not** need an instance here.

---

## Quick start

```bash
cd live-instances

# Build and start all 8 services
docker compose up -d --build

# Check they are up
docker compose ps

# Stop everything
docker compose down
```

Ports on the host map 1:1 to the original challenge ports (see the table).
Connect with `nc localhost <port>` or a browser for the web challenge.

---

## Services

| Service | Type | Host port | Connect | Source folder |
|---------|------|-----------|---------|---------------|
| Gauloises | TCP (Python/RSA) | 1732 | `nc localhost 1732` | `gauloises/` |
| The Rains of Castamere | TCP (Python/lattice) | 6767 | `nc localhost 6767` | `castamere/` |
| Four Of A Kind | TCP (Python/hash) | 11103 | `nc localhost 11103` | `four-of-a-kind/` |
| BabyRet2Win | TCP (pwn) | 12004 | `nc localhost 12004` | `babyret2win/` |
| BabyHeap | TCP (pwn) | 12003 | `nc localhost 12003` | `babyheap/` |
| BabyBof | TCP (pwn) | 12002 | `nc localhost 12002` | `babybof/` |
| FauxPassport | TCP (pwn/glibc 2.23) | 11405 | `nc localhost 11405` | `fauxpassport/` |
| Elden Lord: Messmer | Web (Flask/Jinja2) | 7000 | http://localhost:7000 | `elden-lord-messmer/` |

Dockerfiles are faithful to the ones shipped with the challenges (same base
images, same `socat` wiring, same build flags). The pwn binaries are the exact
ones provided in the handouts. FauxPassport is run through its bundled
glibc 2.23 loader, exactly as in the original container.

---

## Using your own flag

Most services bake the flag into the image at build time via a `FLAG` build arg:

```bash
docker compose build --build-arg FLAG='shellmates{your_test_flag}' gauloises
docker compose up -d gauloises
```

Two services read the flag from an environment variable at runtime — edit the
`environment:` block in `docker-compose.yml`:

- **four-of-a-kind** → `FLAG`
- **elden-lord-messmer** → `MESSMER_FLAG` (written to `/srv/flag.txt` at start)

If you rebuild with a build arg after a cached build, add `--no-cache` so the
placeholder `flag.txt` is regenerated:

```bash
docker compose build --no-cache --build-arg FLAG='shellmates{...}' castamere
```

---

## Running a single service

Every subfolder has its own `docker-compose.yml`, so you can run just one:

```bash
cd live-instances/gauloises
docker compose up -d --build
nc localhost 1732
```

---

## Verify a service behaves like the original

A quick smoke test after starting everything:

```bash
# gauloises should print n, e, w and ask for p =
printf '\n' | timeout 5 nc localhost 1732

# castamere should show a menu
printf '1\n3\n' | timeout 5 nc localhost 6767

# a pwn warmup should print its banner then prompt
printf '\n' | timeout 5 nc localhost 12004

# the web app should answer
curl -s http://localhost:7000/ | head
```

---

## Challenges intentionally not here

| Challenge | Why no instance |
|-----------|-----------------|
| Baby ECC / Baby ECC 2 | Offline: `output.txt` was given; solved from the two signatures. |
| Zucker | Offline: `output.txt` was given; Coppersmith on the ciphertext. |
| Patchwork | Offline: model + gradients were given; iDLG reconstruction. |
| TheEscape | Offline Pygame game; the key is rebuilt from source. |
| Space Miner | Offline: reversing the binary reveals the API; no server source was ever provided by the event to reproduce. |
| Tetris | Offline: a local ELF; solved by search over the binary. |
| Dead Air | Unsolved, and no challenge files were distributed. |
