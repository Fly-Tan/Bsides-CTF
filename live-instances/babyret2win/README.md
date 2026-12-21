# babyret2win — local instance

**Type:** TCP  
**Local port:** `12004`  
**Original service:** `nc warmup-baby-ret2win.challenges.bsides.shellmates.club 12004`

Overflow name[32] and overwrite the return address with win() at 0x4011f6 (use ret 0x40101a for alignment).

## Run

```bash
cd .. && docker compose up -d --build babyret2win
```

Then connect to `localhost:12004` (`nc localhost 12004` for TCP, or a browser
for the web app). The instance uses a placeholder flag — see the top-level
`README.md` for how to inject your own.
