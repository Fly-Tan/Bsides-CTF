from flask import Flask, request
from jinja2 import Environment

app = Flask(__name__)
env = Environment()

WARDS = [
    "{{", "}}",
    "_", ".", "[", "]", "'", '"', "\\", "~",
    "class", "base", "mro", "subclass", "global", "builtin", "import",
    "os", "popen", "system", "subprocess", "eval", "exec", "open", "read",
    "flag", "config", "self", "lipsum", "cycler", "url", "flashed",
    "getattr", "char", "chr",
]


def warded(s: str):
    low = s.lower()
    return next((w for w in WARDS if w in low), None)


@app.get("/")
def index():
    return {
        "speaker": "Messmer, the Impaler",
        "realm": "Shadow Keep",
        "rite": "Speak a decree into the flame — POST /decree (field 'decree'). "
                "The flame reads it aloud, but recoils from blasphemy.",
    }


@app.post("/decree")
def decree():
    d = request.values.get("decree", "")
    bad = warded(d)
    if bad is not None:
        return {"speaker": "Messmer", "warded": True,
                "message": "The flame recoils; that word is blasphemy, and the ward holds."}, 400
    if len(d) > 8000:
        return {"speaker": "Messmer", "message": "Thy decree runs longer than the crusade."}, 400
    try:
        out = env.from_string(d).render(request=request)
        return {"speaker": "Messmer, the Impaler", "flame": out}
    except Exception as e:
        return {"speaker": "Messmer", "error": type(e).__name__,
                "message": "The flame sputters on thy words."}


@app.get("/healthz")
def healthz():
    return {"ok": True}
