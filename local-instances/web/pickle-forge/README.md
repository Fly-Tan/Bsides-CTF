# Pickle Forge — local reconstruction

The original challenge was a **website only**; no source files were supplied.
This folder rebuilds the service from the public writeup so the exploit can be
tested offline.

## Run

```bash
docker compose up --build
```

Site: <http://localhost:8000>

## Verify

```bash
python3 local_solve.py 'cat /flag.txt'
```

Expected output:

```
shellmates{local_test_pickle_forge_flag}
```

## What is reproduced

- `SECRET = "ashcombe-sso-client-secret-7f3d9a2c"` is both the SSO client secret
  and the Flask `secret_key` (the reuse bug).
- `/login` stores a **pickled** `OAuthFlow` object in the signed session cookie.
- `/login/callback` unpickles it before checking its type and reflects the
  object in the error message, giving the RCE output channel used by the writeup.

## Difference from the live site

The real flag is replaced by `shellmates{local_test_pickle_forge_flag}` in
`/flag.txt`. HTML styling is intentionally minimal; the protocol is identical.
