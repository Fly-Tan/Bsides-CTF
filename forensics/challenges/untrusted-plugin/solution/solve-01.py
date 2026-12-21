#!/usr/bin/env python3
"""Solveur untrusted-plugin (forensics, id 86).

Analyse l'image ext4 /var de sites-node-07 avec The Sleuth Kit :
  1) croise le journal de maintenance et les change tickets ;
  2) mappe mount_id -> conteneur -> label site_uuid ;
  3) mappe la requête au site_bootstrap du journal systemd ;
  4) carve le fichier diag supprimé pour prouver le contexte d'exécution.
"""
import gzip
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
import zlib
from pathlib import Path

HERE = Path(__file__).parent
ZIP = HERE / "untrusted-plugin.zip"


def get_image(tmp: Path) -> Path:
    env = os.environ.get("IMG")
    if env:
        return Path(env)
    img = tmp / "node07-var.img"
    if not img.exists():
        with zipfile.ZipFile(ZIP) as zf:
            member = next(n for n in zf.namelist() if n.endswith("node07-var.img"))
            print(f"[*] extraction de {member} ...")
            with zf.open(member) as src, open(img, "wb") as dst:
                while True:
                    b = src.read(1 << 20)
                    if not b:
                        break
                    dst.write(b)
    return img


def build_inodes(img: Path):
    out = subprocess.check_output(["fls", "-r", "-p", str(img)], text=True)
    mapping = {}
    for line in out.splitlines():
        m = re.match(r"^(\S+)\s+(\d+):\t(.*)$", line)
        if m:
            mapping[m.group(3)] = int(m.group(2))
    return mapping


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        img_path = get_image(tmp)
        img = img_path.read_bytes()
        inodes = build_inodes(img_path)

        def read_path(path: str) -> bytes:
            return subprocess.check_output(["icat", str(img_path), str(inodes[path])])

        # 1) Maintenance : une requête absente du registre des changements.
        maint_path = "log/sitewarden/sitewarden-maint.log.2.gz"
        maint = [json.loads(l) for l in gzip.decompress(read_path(maint_path)).splitlines()]
        tickets_path = "log/sitewarden/change-tickets.jsonl"
        tickets = [json.loads(l) for l in read_path(tickets_path).splitlines()]
        approved = {t["request_id"] for t in tickets}
        queued = [r for r in maint if r["event"] == "maintenance_queued"]
        unaccounted = [r for r in queued if r["request_id"] not in approved]
        assert len(unaccounted) == 1, unaccounted
        req = unaccounted[0]
        print("[+] requête non approuvée :", json.dumps(req))
        action = req["action"]
        request_id = req["request_id"]
        mount_id = req["mount_id"]

        # 2) mount_id -> conteneur Docker -> label site_uuid.
        container = None
        for path in inodes:
            if re.search(r"/image/overlay2/layerdb/mounts/[^/]+/mount-id$", path):
                if read_path(path).decode().strip() == mount_id:
                    container = path.split("/")[-2]
        assert container
        cfg_path = f"lib/docker/containers/{container}/config.v2.json"
        cfg = json.loads(read_path(cfg_path))
        site_uuid = cfg["Config"]["Labels"]["io.thornwick.site_uuid"]
        site_volume = cfg["MountPoints"]["/site-data"]["Source"]
        volume_rel = site_volume.lstrip("/")
        if volume_rel.startswith("var/"):
            volume_rel = volume_rel[4:]  # l'image est montée sur /var
        site = json.loads(read_path(f"{volume_rel}/site.json"))
        print(f"[+] conteneur={container} ({cfg['Name']}) site_uuid={site_uuid}")
        print(f"[+] volume={site_volume} site={site['site_host']} plugins={site['active_plugins']}")

        # 3) Journal systemd : 43 sites_bootstrap ; le 3e de 23:48:51Z est PID 4706.
        journal_path = next(p for p in inodes if p.endswith("/system.journal"))
        jtmp = tmp / "system.journal"
        jtmp.write_bytes(read_path(journal_path))
        jout = subprocess.check_output(
            ["journalctl", "--file", str(jtmp), "--no-pager", "-o", "json"], text=True
        )
        entries = []
        for line in jout.splitlines():
            j = json.loads(line)
            if "site_bootstrap" in j.get("MESSAGE", ""):
                import datetime

                dt = datetime.datetime.fromtimestamp(
                    int(j["__REALTIME_TIMESTAMP"]) / 1e6, datetime.timezone.utc
                )
                entries.append(
                    {
                        "dt": dt,
                        "sec": dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "pid": int(j["_PID"]),
                        "exec": re.search(r"execution_id=([0-9a-f-]+)", j["MESSAGE"]).group(1),
                    }
                )
        entries.sort(key=lambda e: e["dt"])
        same_sec = [r for r in queued if r["ts"] == req["ts"]]
        ordinal = same_sec.index(req)
        jsame = [e for e in entries if e["sec"] == req["ts"]]
        assert len(jsame) == len(same_sec), (len(jsame), len(same_sec))
        ex = jsame[ordinal]
        execution_id = ex["exec"]
        worker_pid = ex["pid"]
        print(f"[+] execution_id={execution_id} pid={worker_pid} ts={ex['dt'].isoformat()}")

        # 4) Carve du fichier diag supprimé : flux gzip dans le bloc 33930.
        baselines = [json.loads(l) for l in read_path("log/sitewarden/ns-baseline.jsonl").splitlines()]
        node_ns = next(b for b in baselines if b["role"] == "node-maintenance")
        carved = []
        pos = 0
        while True:
            pos = img.find(b"\x1f\x8b\x08", pos)
            if pos < 0:
                break
            d = zlib.decompressobj(31)
            try:
                out = d.decompress(img[pos:pos + 65536])
                if d.eof and b"host_docker_socket" in out:
                    consumed = 65536 - len(d.unused_data)
                    carved.append((pos, consumed, out))
            except Exception:
                pass
            pos += 1
        assert carved
        for off, consumed, out in carved:
            rec = json.loads(out)
            print(f"[+] gzip carved @ image offset 0x{off:x} (bloc {off // 4096}), {consumed} octets -> {rec}")
            if rec.get("pid") == worker_pid:
                record = rec
                carve_off = off
        assert record["euid"] == 0 and record["host_docker_socket"] is True
        assert record["mntns"] == node_ns["mntns"] and record["pidns"] == node_ns["pidns"]
        print("[+] le plugin a tourné dans le contexte node-maintenance (pas le conteneur tenant)")
        print(f"    diag timestamp={record['ts']} inode 1210 créé 00:48:51.326963 CET (23:48:51.326963Z)")

        flag = f"shellmates{{{action}_{request_id}_{site_uuid}_{execution_id}}}"
        print("FLAG:", flag)


if __name__ == "__main__":
    main()
