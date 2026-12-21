# elden-lord-messmer — local instance

**Type:** Web  
**Local port:** `7000`  
**Original service:** `https://web-elden-lord.challenges.bsides.shellmates.club`

Jinja2 SSTI through POST /decree; ward list blocks {{ }} etc. Local SSTI works (unsolved remotely).

## Run

```bash
docker compose up -d --build
```

Then connect to `localhost:7000` (`nc localhost 7000` for TCP, or a browser
for the web app). The instance uses a placeholder flag — see the root
`README.md` for how to inject your own.
