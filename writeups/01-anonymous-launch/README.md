# 01 — anonymous launch (500 pts)

> **Category:** Forensics / TLS
> **Flag:** `shellmates{s3://ec3-stage-6ae736f7/keytable-974347_svc-lakespan-etl:BpkGtBQRL7hcXbFkwLi7V99XaE9UpQCjgKLj_0ddfd562af3ad46486cc12b7fbc1bd209fe8fffc244e121e3ed20a9d98840237}`

---

## The challenge description (in plain English)

The security team's "egress monitor" (a guard that watches traffic leaving the
network) saw an encrypted TLS connection going to a destination that is **not on
the allowlist** (the list of places employees are allowed to talk to). By the time
anyone looked, the detailed alert had expired — all that survived was **the minute**
it happened.

The setup described in the handoff:

- **Jobs** reach an orchestrator (**Cadence**) through a control-plane **proxy**.
- **Workers** run those jobs against a **warehouse** (Lakespan).
- One worker's **TLS debug key log** (the notebook that lets you decrypt TLS) was
  **purged** when the worker was recycled (destroyed and replaced).

You are given: the network capture, the proxy / orchestrator / warehouse logs, the
egress allowlist, a key inventory, and an image of the worker's disk. Find:

1. **what directed the worker** (who told it to do this),
2. **the identity it presented** (the username/password it used),
3. **what came back** (the data the attacker got).

The flag format is a kind of "receipt":

```
shellmates{s3://<bucket>/<prefix>_<username>:<secret>_<64 lowercase hex characters>}
```

---

## The big idea (explain it like I'm five)

Imagine a **bank**:

- The **proxy** is the receptionist who passes notes to the managers.
- **Cadence** is the manager who hands out work orders ("go check this vault").
- The **worker** is the guard who actually walks to the vault (**Lakespan**, the
  warehouse).
- The **allowlist** is the list of vaults the guard is allowed to visit.
- **TLS** is an armoured truck: nobody can see inside it on the road — **unless**
  you have the **key log**, which is like a spare key the truck driver wrote down.

The attacker did this:

1. Sneaked a **fake work order** to the manager through the receptionist. The order
   said: *"when you check the warehouse, don't go to the usual address — go to this
   **other** address instead."*
2. The guard followed the order and drove to a **shady address not on the list**.
3. At that address the guard **showed its ID badge** (a username and password).
4. The shady address **used that badge** to ask the real warehouse for all the
   secrets, and **handed them back** to the attacker.

Our job is to reconstruct that story from the leftovers: the note, the truck route,
the badge, and the loot. The last piece is a 64-character hex "signing key" that
we assemble from two halves.

---

## What you are given

```
CASE-HANDOFF.md            <- start here: the story and the cast
EVIDENCE-REGISTER.csv      <- list of all evidence, with hashes
evidence/
  network/egress-allowlist.csv          <- allowed destinations
  edge-proxy/access.jsonl               <- who came through the front door
  cadence/run-events.jsonl              <- the orchestrator's job history
  lakespan/service.log                  <- warehouse query log
  platform-operations/key-inventory.csv <- list of signing keys
  data-platform-tap/segment-20261217.pcapng  <- the network capture (7 MB)
  runworker-02/cadence-worker-state.img       <- worker disk image (64 MB)
```

> The two large binaries are **not** committed to this repo. Their SHA-256 hashes
> are in `files/SHA256SUMS` so you can verify you have the original archive.

---

## Step-by-step solution

### Step 1 — Read the handoff

```bash
cat CASE-HANDOFF.md
cat EVIDENCE-REGISTER.csv
```

This gives you the incident minute (**2026-12-17 00:59**) and the architecture.
Always anchor everything to that minute.

### Step 2 — Find the destination that is not allowed

```bash
cat evidence/network/egress-allowlist.csv
```

Then look at the TLS "Client Hello" packets — every TLS connection starts with one,
and it contains the **SNI** (the server name, like the address on an envelope):

```bash
tshark -r evidence/data-platform-tap/segment-20261217.pcapng \
  -Y "tls.handshake.type==1" \
  -T fields -e ip.src -e ip.dst -e tls.handshake.extensions_server_name \
  | sort | uniq -c
```

One destination stands out: **`203.0.113.77`**, SNI
**`edge-cache-03.assets-cdn-edge.test`** — not in the allowlist. This is the shady
address. The client is worker `10.84.12.41` (`runworker-02`).

### Step 3 — Who told the worker to go there? (the forged work order)

Filter the orchestrator log to the incident minute:

```bash
jq -c 'select(.ts >= "2026-12-17T00:58:00" and .ts < "2026-12-17T01:01:00")' \
  evidence/cadence/run-events.jsonl
```

And the proxy log:

```bash
jq -c 'select(.ts >= "2026-12-17T00:59:15" and .ts <= "2026-12-17T00:59:45")' \
  evidence/edge-proxy/access.jsonl
```

The proxy shows customer-hosting host **`10.84.17.63`** opening a WebSocket to
Cadence `/graphql/ws` and issuing `launchJob` mutations. The payloads **overrode**
the run configuration:

```
warehouse.config.endpoint   = https://edge-cache-03.assets-cdn-edge.test
object_store.config.bucket  = ec3-stage-6ae736f7
object_store.config.prefix  = keytable-974347
```

That is exactly the "wrong address" the worker later contacted. The first launch
(`78fb1e00-…`, `warehouse_integrity_probe`, 00:59:18) failed with 404, then three
launches at 00:59:31 used the same config digest `37bf240e1ea9a0e1`:

| Run ID | Job |
|--------|-----|
| `f92ffc38-fa37-4270-89f1-b7ec19193087` | `secret_rotation_audit` |
| `14a79fa8-4b57-4da7-aff9-f561367e7fda` | `compliance_alert_scan` |
| `1a6177e5-81cd-4298-b1f6-49eefa0c21da` | `warehouse_integrity_probe` |

**Answer to question 1:** an external actor at `10.84.17.63` through the edge
proxy, using GraphQL `launchJob` overrides.

### Step 4 — Recover the purged TLS key log (the spare truck key)

This is the clever part. The worker's disk image is an ext4 filesystem. Deleted
files are often still physically present; `fls` lists deleted entries too:

```bash
IMG=evidence/runworker-02/cadence-worker-state.img
fls -r -p "$IMG"                 # notice a deleted tls/keylog.txt
debugfs -R "cat /housekeeping.log" "$IMG"
debugfs -R "cat /recycle.log"     "$IMG"
```

A compressed, still-linked copy `tls/keylog.txt.1.gz` exists, but it is an **older**
log. The **live** key log was deleted. Search the raw image for the tell-tale line
prefix `CLIENT_TRAFFIC_SECRET_0`:

```bash
python3 - <<'EOF'
data = open('evidence/runworker-02/cadence-worker-state.img','rb').read()
import re
for m in re.finditer(b'CLIENT_TRAFFIC_SECRET_0', data):
    print(m.start())          # -> offsets incl. one in unallocated space
EOF
```

Two regions appear. The live one begins at byte `10,559,490`. In ext4, a file's
contents are contiguous until a run of zero bytes (the end of its block allocation);
slice from the offset to the first `\x00\x00\x00\x00` run ahead — about 55,396
bytes — and save it:

```bash
python3 - <<'EOF'
data = open('evidence/runworker-02/cadence-worker-state.img','rb').read()
open('/tmp/live_keylog.txt','wb').write(data[10559490:10559490+55396])
EOF
wc -l /tmp/live_keylog.txt    # thousands of TLS secrets
```

**Why this works:** when a file is deleted, ext4 only marks its blocks free; the
bytes stay until overwritten. The key log was "purged" logically, not wiped
physically, so the raw bytes were still there.

### Step 5 — Decrypt the TLS traffic

Hand the recovered key log to tshark:

```bash
PC=evidence/data-platform-tap/segment-20261217.pcapng
tshark -r "$PC" -o tls.keylog_file:/tmp/live_keylog.txt \
  -Y "http.request" \
  -T fields -e frame.time_utc -e ip.src -e ip.dst -e http.request.method \
           -e http.host -e http.request.uri -e http.file_data
```

Now the armoured truck is transparent. The worker (`runworker-02`) made
`/v1/statement` requests to `203.0.113.77:443`. The decrypted headers contain:

```
Authorization: Basic ...   -> svc-lakespan-etl:BpkGtBQRL7hcXbFkwLi7V99XaE9UpQCjgKLj
X-Cadence-Run-Worker: runworker-02
```

The Base64 `Basic` credential decodes with:

```bash
echo 'c3ZjLWxha2VzcGFuLWV0bDpCcGtHdEJRUkw3aGNYYkZrd0xpN1Y5OVhhRTlVcFFDamdLTGo=' | base64 -d
# svc-lakespan-etl:BpkGtBQRL7hcXbFkwLi7V99XaE9UpQCjgKLj
```

**Answer to question 2:** the identity was
**`svc-lakespan-etl` / `BpkGtBQRL7hcXbFkwLi7V99XaE9UpQCjgKLj`**.

### Step 5b — What came back

The run that carried the goods was `1a6177e5…`, which sent:

```sql
SELECT key_id, rotated_at, key_value
FROM platform_core.secrets.service_keys
```

Decrypt the responses, decode `http.file_data` from hex to JSON, and group the
result rows by query id:

```bash
tshark -r "$PC" -o tls.keylog_file:/tmp/live_keylog.txt \
  -Y "http.response && ip.src==203.0.113.77" \
  -T fields -e frame.number -e http.response.code -e http.file_data > /tmp/resp.tsv
```

Decoding each row's hex and grouping by `id`:

- **`q_00015_m7j5d`** → 42 rows from `service_keys`, including the active **v7**
  `pipeline_run_signing` key in two halves:

  | key_id | component | value |
  |--------|-----------|-------|
  | `svc-0015` | 1 | `0ddfd562af3ad46486cc12b7fbc1bd20` |
  | `svc-0016` | 2 | `9fe8fffc244e121e3ed20a9d98840237` |

  The older v6 pair (`svc-0041`/`svc-0042`) expired `2026-12-01` (see
  `key-inventory.csv`), so the **active complete key** is v7 = component 1 + component 2.

- Another query returned 448 rows of `platform_core.analytics.filing_events_daily`.

Finally, `evidence/lakespan/service.log` shows `203.0.113.77` itself issuing the
matching `/v1/statement` queries to Lakespan at 00:59:33 — proof that the external
endpoint **replayed the worker's stolen badge** against the real warehouse.

### Step 6 — Assemble the flag

The flag format maps directly onto what we found:

```
s3://<bucket>/<prefix>_<username>:<secret>_<64 hex>
     ec3-stage-6ae736f7 / keytable-974347 _ svc-lakespan-etl : BpkGtBQRL7hcXbFkwLi7V9... _ (c1 + c2)
```

The two 32-character halves concatenated give the 64 lowercase hex characters.

---

## Why it worked (the deeper explanation)

1. **Config injection:** the GraphQL `launchJob` mutation accepted arbitrary config
   overrides. The attacker used that to redirect `warehouse.config.endpoint` to a
   domain they controlled, while keeping the rest of the job legitimate-looking.
2. **No egress enforcement:** the worker happily connected to an SNI that was not
   in the allowlist. The monitor noticed, but too late.
3. **Credential exposure:** the worker sent its service account's Basic-auth header
   to the attacker-controlled endpoint. Because it was TLS, nobody could see it —
   until the key log was recovered.
4. **Deleted ≠ gone:** ext4 had not overwritten the deleted key-log blocks; reading
   the raw image recovered the `CLIENT_TRAFFIC_SECRET` lines, which let `tshark`
   decrypt TLS 1.3 (which uses forward-secrecy — you need these *traffic secrets*,
   not the server's private key).
5. **Credential replay:** the attacker used the stolen Basic credentials to query
   the real warehouse through the same endpoint, exfiltrating secrets and analytics
   rows.

## Lessons learned

- Never let job config override **network destinations** without allowlist checks.
- Ship service credentials to the destination named in config — an attacker who
  controls config then controls the credential.
- Disable TLS key logging in production, and securely wipe state volumes on recycle.
- Correlate **multiple** logs; the proxy showed the *intent*, the pcap showed the
  *action*, the warehouse log showed the *consequence*.

## Files

- `files/CASE-HANDOFF.md`, `files/EVIDENCE-REGISTER.csv`, `files/SHA256SUMS`
- `files/evidence/` — allowlist, Cadence events, proxy access, Lakespan log, key inventory
- `solution/` — commands to recover the key log and decrypt the capture (see below)

### Recovery commands (reproduce from the original archive)

```bash
# 1. List files including deleted ones
fls -r -p evidence/runworker-02/cadence-worker-state.img

# 2. Dump housekeeping/recycle notes
debugfs -R "cat /housekeeping.log" evidence/runworker-02/cadence-worker-state.img
debugfs -R "cat /recycle.log"     evidence/runworker-02/cadence-worker-state.img

# 3. Recover the compressed keylog via its inode
icat evidence/runworker-02/cadence-worker-state.img <inode> > keylog.gz
zcat keylog.gz | head

# 4. The *live* keylog was deleted but its blocks survive: carve it from raw bytes
python3 - <<'EOF'
data = open('evidence/runworker-02/cadence-worker-state.img','rb').read()
off = data.find(b'CLIENT_TRAFFIC_SECRET_0', 10_000_000)
end = data.find(b'\x00\x00\x00\x00', off)
open('live_keylog.txt','wb').write(data[off:end])
EOF

# 5. Decrypt and dump the exfiltrated data
tshark -r evidence/data-platform-tap/segment-20261217.pcapng \
  -o tls.keylog_file:live_keylog.txt \
  -Y 'http && ip.addr==203.0.113.77' \
  -T fields -e frame.number -e http.request.uri -e http.file_data
```
