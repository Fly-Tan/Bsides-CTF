LANGS = [
    ("python3", ["python3"], "reversed",  lambda t: t[::-1]),
    ("node",    ["node"],    "uppercase", lambda t: t.upper()),
    ("ruby",    ["ruby"],    "twice",     lambda t: t * 2),
    ("bash",    ["bash"],    "length",    lambda t: str(len(t))),
]
...
for name, cmd, _, expect in LANGS:
    out = run(cmd, path, token)
    want = expect(token)
    if out.decode().strip() == want:
        ...
