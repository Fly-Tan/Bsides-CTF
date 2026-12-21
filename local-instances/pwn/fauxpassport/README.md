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

## Note on the hardcoded address
The base image is Ubuntu 18.04 (glibc 2.27) on purpose. Modern glibc (2.29+)
detects the fastbin/tcache double-free immediately and the exploit fails with
`free(): double free detected in tcache 2`.

The original solve script uses `FAKE_CHUNK = 0x602120`, the address of the
global `passport` struct in the provider's non-PIE binary. Recompile the local
binary with `-no-pie` and check the address with:

```bash
nm challenge | grep passport
```

If your toolchain places it elsewhere, update `FAKE_CHUNK` in `local_solve.py`.
The rest of the exploit (fastbin dup + off-by-one) is unchanged.
