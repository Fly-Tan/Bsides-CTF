"""Local reconstruction of the Space Miner HTTP API.

The original binary talked to a provider-hosted server:

  GET  /token                 -> {"token": "..."}
  POST /score  (Bearer token, form field score)
                              -> returns the flag for score >= 1000

The server trusts the client-submitted score, which is the vulnerability.
"""
import secrets

from flask import Flask, request

FLAG = "shellmates{local_test_space_miner_flag}"
TOKENS = set()

app = Flask(__name__)


@app.get("/token")
def token():
    value = secrets.token_hex(16)
    TOKENS.add(value)
    return {"token": value}


@app.post("/score")
def score():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer ") or auth[7:] not in TOKENS:
        return {"error": "invalid token"}, 401
    try:
        value = int(request.form.get("score", "-1"))
    except ValueError:
        return {"error": "bad score"}, 400
    if value >= 1000:
        return {"message": FLAG}
    return {"message": f"score {value} is not enough"}


@app.get("/healthz")
def healthz():
    return {"ok": True}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=11500)
