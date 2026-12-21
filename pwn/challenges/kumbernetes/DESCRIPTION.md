# kumbernetes

| Field | Value |
|---|---|
| Category | pwn |
| Points | 1000 |
| Difficulty | Hard |
| Event | AlphaCTF 2026 |
| Author | derrm |
| Status | solved |
| Flag | `Alphactf{madirch_rohk_fahm_w_tktb_kuberernetes_plugins_whdk}` |

**Tags:** kubernetes, csi, toctou, container escape

## Description

A Kubernetes namespace, a C++ CSI driver and a check-then-mount race. Flip a symlink until kubelet mounts the node root.

## Source

- Writeup: https://marouanemess.github.io/ctf-writeups/writeups/kumbernetes.html
- Index: https://marouanemess.github.io/ctf-writeups/index.html#writeups
