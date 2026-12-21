# gauloises — local instance

**Type:** TCP  
**Local port:** `1732`  
**Original service:** `nc crypto-gauloises.challenges.bsides.shellmates.club 11104`

RSA with e=17; server leaks mixed 32-bit chunks of p/q/dp/dq and asks for p and q within 5s.

## Run

```bash
cd .. && docker compose up -d --build gauloises
```

Then connect to `localhost:1732` (`nc localhost 1732` for TCP, or a browser
for the web app). The instance uses a placeholder flag — see the top-level
`README.md` for how to inject your own.
