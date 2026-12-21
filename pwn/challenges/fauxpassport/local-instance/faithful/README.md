# fauxpassport — local instance

**Type:** TCP  
**Local port:** `11405`  
**Original service:** `nc pwn-fauxpassport.challenges.bsides.shellmates.club 11405`

glibc 2.23 heap: fastbin dup + off-by-one to forge a chunk over passport; set cleared=0x1337.

## Run

```bash
cd .. && docker compose up -d --build fauxpassport
```

Then connect to `localhost:11405` (`nc localhost 11405` for TCP, or a browser
for the web app). The instance uses a placeholder flag — see the top-level
`README.md` for how to inject your own.
