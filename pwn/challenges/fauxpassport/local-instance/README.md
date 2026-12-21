# FauxPassport — local TCP service

Provider-hosted TCP service reproduced from the provided `main.c`.

## Run
```bash
docker compose up --build
```
Service: `localhost:11405`

## Verify
```bash
python3 local_solve.py
```
Expected flag: `shellmates{local_test_fauxpassport_flag}`.

## Note on the heap setup
The base image is Ubuntu 18.04 (glibc 2.27) on purpose. Even glibc 2.27 routes
small frees through tcache first and aborts a double-free with
`free(): double free detected in tcache 2`. `docker-compose.yml` therefore sets

```yaml
GLIBC_TUNABLES: "glibc.malloc.tcache_count=0"
```

which disables tcache so the frees land in the fastbin, where the classic
double-free + off-by-one forgery works. This tunable is supported by the glibc
2.27 in the image.

The solve script uses `FAKE_CHUNK = 0x602120`, the address of the global
`passport` struct in the non-PIE binary. That address comes from the pinned
compile flags (`-no-pie`) and Ubuntu 18.04 toolchain; verify with:

```bash
nm challenge | grep passport
```

If your toolchain places it elsewhere, update `FAKE_CHUNK` in `local_solve.py`.
The rest of the exploit (fastbin dup + off-by-one) is unchanged.
