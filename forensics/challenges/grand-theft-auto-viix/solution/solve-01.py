#!/usr/bin/env python3
"""Solveur Grand Theft Auto VIIX (forensics, id 84).

Décode les CAM UPER (EN 302 637-2 v1.4.1 / TS 102 894-2 v1.3.1) présents
dans le core dump, isole les 7 pseudonymes du véhicule compromis et lit le
canal caché dans exteriorLights (lowFrequencyContainer).
"""
import collections
import re
import struct
import sys
import urllib.request
import zlib
from pathlib import Path

try:
    import asn1tools
except ImportError:
    sys.exit("pip install asn1tools")

HERE = Path(__file__).parent
CORE = HERE / "v2x-client.core"
ASN_DIR = HERE / "asn1"
ASN_FILES = ["EN302637-2v141-CAM.asn", "TS102894-2v131-CDD.asn"]
BASE_URL = "https://raw.githubusercontent.com/riebl/vanetza/master/asn1/"

for name in ASN_FILES:
    p = ASN_DIR / name
    if not p.exists():
        ASN_DIR.mkdir(exist_ok=True)
        print(f"[*] téléchargement {name}")
        urllib.request.urlretrieve(BASE_URL + name, p)

spec = asn1tools.compile_files([str(ASN_DIR / n) for n in ASN_FILES], "uper")
core = CORE.read_bytes()

# Segments PT_LOAD du core.
e_phoff = struct.unpack_from("<Q", core, 32)[0]
e_phentsize, e_phnum = struct.unpack_from("<HH", core, 54)
segments = []
for i in range(e_phnum):
    off = e_phoff + i * e_phentsize
    p_type, p_flags = struct.unpack_from("<II", core, off)
    p_offset, p_vaddr, _, p_filesz, _, _ = struct.unpack_from("<QQQQQQ", core, off + 8)
    if p_type == 1:
        segments.append((p_vaddr, core[p_offset:p_offset + p_filesz]))

# Scan des CAM : en-tête ITS PDU 02 02 (protocolVersion=2, messageID=cam(2)).
cams = []
for vaddr, seg in segments:
    for m in re.finditer(rb"\x02\x02", seg):
        off = m.start()
        try:
            v = spec.decode("CAM", seg[off:off + 400])
            cp = v["cam"]["camParameters"]
            lfc = cp.get("lowFrequencyContainer")
            if not lfc:
                continue
            lfc = lfc[1]
            lights = lfc["exteriorLights"][0][0]
            rp = cp["basicContainer"]["referencePosition"]
            cams.append(
                {
                    "seg": vaddr,
                    "off": off,
                    "sid": v["header"]["stationID"],
                    "gen": v["cam"]["generationDeltaTime"],
                    "station_type": cp["basicContainer"]["stationType"],
                    "lights": lights,
                    "lat": rp["latitude"],
                    "lon": rp["longitude"],
                }
            )
        except Exception:
            continue
print(f"[*] {len(cams)} CAM décodés dans les segments du core")

# Le véhicule compromis est celui dont les feux varient (0x80..0x8f).
# Les autres stations (RSU/voisins) ont exteriorLights == 0x80 en permanence.
by_sid = collections.defaultdict(list)
for c in cams:
    by_sid[c["sid"]].append(c)
own_sids = {}
for sid, lst in by_sid.items():
    distinct = {c["lights"] for c in lst}
    if len(distinct) >= 4 and any(c["lights"] & 0x0F for c in lst):
        own_sids[sid] = lst
print(f"[*] pseudonymes du véhicule (rotation de tickets) : {[hex(s) for s in sorted(own_sids)]}")

# Déduplication (le heap contient des copies ring/cache). Quelques copies
# corrompues ont exteriorLights=0x00 ; on garde la version non nulle.
chosen = {}
for sid, lst in own_sids.items():
    grouped = collections.defaultdict(list)
    for c in lst:
        grouped[(sid, c["gen"])].append(c)
    for key, copies in grouped.items():
        nz = [c for c in copies if c["lights"] != 0]
        chosen[key] = (nz or copies)[0]

# L'identifiant de station initial du log est 2040966425 = 0x79a6ad19.
initial_sid = 2040966425
start_gen = min(c["gen"] for (sid, g), c in chosen.items() if sid == initial_sid)
seq = []
for (sid, gen), c in chosen.items():
    t = (gen - start_gen) % 65536
    seq.append((t, sid, gen, c["lights"]))
seq.sort()
print(f"[*] {len(seq)} CAM uniques ordonnés à partir de generationDeltaTime={start_gen}")

# Les 4 bits bas de exteriorLights sont des chiffres hexadécimaux (ASCII hex).
hex_stream = "".join(format(x[3] & 0x0F, "x") for x in seq)
cyc = hex_stream + hex_stream
pat = b"shellmates{".hex()
starts = [i for i in range(len(hex_stream)) if cyc.startswith(pat, i)]
flags = []
for st in starts:
    seg = cyc[st:st + 300]
    q = next((j for j in range(0, min(len(seg) - 1, 200), 2) if seg[j:j + 2] == "7d"), None)
    if q is None:
        continue
    try:
        msg = bytes.fromhex(seg[:q + 2]).decode("ascii")
    except Exception:
        continue
    if msg not in flags:
        flags.append(msg)
    print(f"[+] copie complète @ index {st}: {msg} (séparateur suivant: {seg[q+2:q+14]})")

assert len(flags) == 1, flags
print("FLAG:", flags[0])
