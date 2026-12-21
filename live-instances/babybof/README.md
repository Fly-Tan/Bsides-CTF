# babybof — local instance

**Type:** TCP  
**Local port:** `12002`  
**Original service:** `nc warmup-baby-bof.challenges.bsides.shellmates.club 12002`

Stack overflow: write past name[] to flip the admin field.

## Run

```bash
cd .. && docker compose up -d --build babybof
```

Then connect to `localhost:12002` (`nc localhost 12002` for TCP, or a browser
for the web app). The instance uses a placeholder flag — see the top-level
`README.md` for how to inject your own.
