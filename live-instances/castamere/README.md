# castamere — local instance

**Type:** TCP  
**Local port:** `6767`  
**Original service:** `nc crypto-the-rains-of-castamere.challenges.bsides.shellmates.club 11102`

Lattice: 5 hints give middle bits of a secret vector; recover it and AES-decrypt the flag.

## Run

```bash
cd .. && docker compose up -d --build castamere
```

Then connect to `localhost:6767` (`nc localhost 6767` for TCP, or a browser
for the web app). The instance uses a placeholder flag — see the top-level
`README.md` for how to inject your own.
