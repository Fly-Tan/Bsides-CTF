# four-of-a-kind — local instance

**Type:** TCP  
**Local port:** `11103`  
**Original service:** `nc crypto-four-of-a-kind.challenges.bsides.shellmates.club 11103`

Find 4 distinct inputs whose 64-bit truncated SHA-256 hashes XOR to zero (birthday attack).

## Run

```bash
cd .. && docker compose up -d --build four-of-a-kind
```

Then connect to `localhost:11103` (`nc localhost 11103` for TCP, or a browser
for the web app). The instance uses a placeholder flag — see the top-level
`README.md` for how to inject your own.
