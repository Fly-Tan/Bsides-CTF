# Messmer, the Impaler — the Shadow Keep's Flame

Messmer's flame reads aloud any **decree** you speak into it — but it recoils from
blasphemy. A ward blocks a list of forbidden tokens before the decree is ever read.

The complete, runnable challenge source is in this archive. Read it, run it, break
it locally, then bring what you learn to the live keep.

## Run it

```bash
docker compose up --build
```

The keep answers at <http://localhost:7000>.

## The rite

| Method | Path        | Purpose                                             |
|--------|-------------|-----------------------------------------------------|
| GET    | `/`         | Messmer greets you                                  |
| POST   | `/decree`   | Speak a decree — form/query field `decree`          |
| GET    | `/healthz`  | Liveness                                            |

Example:

```bash
curl -s http://localhost:7000/decree --data-urlencode 'decree=Arise, Messmer.'
```

## Goal

The flame guards a `flag.txt` on its own filesystem. Make the flame give it up.

> The flag is read from the `MESSMER_FLAG` environment variable at start and written
> to `flag.txt` — the value in `docker-compose.yml` is a local placeholder, not the
> real flag.
