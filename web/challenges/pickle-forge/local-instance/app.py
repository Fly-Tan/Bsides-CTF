"""Local reconstruction of the Pickle Forge web service.

This is based entirely on the public writeup: the original site had no
downloadable source. It reproduces the vulnerable flow:

  * The SSO client secret is reused as the Flask session key.
  * /login places a pickled OAuthFlow object in the session cookie.
  * /login/callback unpickles that object BEFORE checking its type and
    reflects the resulting object in an error message.

All flags are fake local placeholders.
"""
import pickle
import secrets

from flask import Flask, redirect, request, session

SECRET = "ashcombe-sso-client-secret-7f3d9a2c"
CLIENT_ID = "pickle-forge.apps.ashcombe.test"
REDIRECT_URI = "http://localhost:8000/login/callback"

app = Flask(__name__)
app.secret_key = SECRET


class OAuthFlow:
    def __init__(self, state, return_url="/"):
        self.client_id = CLIENT_ID
        self.client_secret = SECRET
        self.redirect_uri = REDIRECT_URI
        self.state = state
        self.return_url = return_url
        self.metadata = {"scope": "profile"}


@app.get("/")
def index():
    return """<!doctype html><html><body>
    <h1>The Quiet Museum</h1>
    <p>A missing flag. A little bit guessy.</p>
    <a href="/login">Sign in with SSO</a>
    </body></html>"""


@app.get("/login")
def login():
    state = secrets.token_hex(8)
    flow = OAuthFlow(state)
    session["_permanent"] = True
    session["am_sso_csrf_token"] = state
    session["am_sso_flow_" + state] = pickle.dumps(flow)
    return redirect("/sso/authorize?state=" + state)


@app.get("/sso/authorize")
def authorize():
    state = request.args.get("state", "")
    return f"""<!doctype html><html><body>
    <h1>SSO authorize</h1><p>state: {state}</p>
    <a href="/login/callback?code=x&state={state}">Approve</a>
    </body></html>"""


@app.get("/login/callback")
def callback():
    state = request.args.get("state", "")
    flow = session.get("am_sso_flow_" + state)
    if flow is None:
        return "unknown oauth flow. Return to the museum"
    # VULNERABLE: unpickle before validating the type.
    obj = pickle.loads(flow)
    if not isinstance(obj, OAuthFlow):
        return f"unexpected oauth flow object: {obj!r} Return to the museum"
    session.pop("am_sso_flow_" + state, None)
    return redirect(obj.return_url or "/")


@app.get("/healthz")
def healthz():
    return {"ok": True}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
