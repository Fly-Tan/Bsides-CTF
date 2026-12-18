# TRG-IR-20261217-07 | Data platform egress review

**Opened:** 17 December 2026, 01:51 UTC  
**Queue:** Security Operations / Data Platform  
**Priority:** High

## Shift handoff

On 17 December 2026, during the minute starting 00:59 UTC, the egress
monitor raised rule `EGR-04` ("TLS from the data-platform segment to a
destination with no allowlist entry"). The monitor keeps event detail for 30
minutes and the alert was not triaged in time, so the ticket carries only the
rule and the minute. The on-call engineer has no approved pipeline or network
change explaining it and has received no report of customer impact.

The data platform makes several approved outbound TLS connections to third
parties on `443`. They are listed in the egress allowlist export (EV-06).

Cadence receives job requests through the control-plane proxy, either as HTTP
POSTs to `/graphql` or over the GraphQL WebSocket at `/graphql/ws`, and
dispatches runs to two run workers. Workers use Lakespan for warehouse
queries. Cadence listens on `8275`; Lakespan has a legacy HTTP listener on
`8080` and a TLS listener on `8443`. The data-platform segment is
`10.84.12.0/24`, corporate systems are in `10.84.4.0/22`, and customer
hosting is in `10.84.17.0/24`.

## Evidence received

The `evidence/` directory is arranged by source system. The
`EVIDENCE-REGISTER.csv` records each item's source, collection method, path,
size, and SHA-256 hash. `SHA256SUMS` covers the complete handoff.

| ID | Collection |
| --- | --- |
| EV-01 | 12 minutes from the data-platform TAP |
| EV-02 | Edge-proxy access records, retained beyond the capture window |
| EV-03 | Cadence launch and run-state excerpt for the incident window |
| EV-04 | Lakespan service requests and response codes |
| EV-05 | Image of runworker-02's state volume, `/var/lib/cadence-worker` |
| EV-06 | Egress allowlist export from network engineering |
| EV-07 | Platform operations key inventory, including validity intervals |

A troubleshooting `SSLKEYLOGFILE` setting had been left enabled in the
run-worker job image. On runworker-02 it pointed at `tls/keylog.txt` on the
worker's state volume. Platform housekeeping rotates and compresses that file
on a schedule. When the worker was recycled at the end of the shift, the
recycle job purged the live `tls/keylog.txt` before releasing the volume, and
nobody copied it first. The volume was imaged afterwards (EV-05).
runworker-01's volume had already been reprovisioned and is not available.

All timestamps are UTC. The TAP covers the data-platform segment only.

## Analyst request

Establish the sequence from the control-plane request to the worker's
connection. Identify the run involved, the setting that directed the worker,
the identity it presented, and the data that passed through the destination.
Cite the records that support each conclusion. State what is confirmed by the
capture, what is only configured, what you would contain first, and what
additional evidence you would request.

## CTF submission

Submit **one flag** with the three findings in this order:

```text
shellmates{s3://<bucket>/<prefix>_<username>:<secret>_<64 lowercase hex characters>}
```

Use the object-storage destination named in the suspect launch, the service
credential presented by the worker on the run that exposed the signing
material, and the complete pipeline signing key active at the incident time
that crossed the out-of-policy endpoint. Keep the two `_` separators and do
not add spaces.

This package can be analyzed offline. The analyst workstation has Wireshark
or `tshark`, a JSON reader, The Sleuth Kit, and the usual command-line tools.
