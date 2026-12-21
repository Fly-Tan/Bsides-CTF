#!/usr/bin/env python3
"""Solveur « tidb ayayay » (forensics, id 85).

Chaîne d'attribution :
  - logs nginx + inventaire : IP conteneur -> site -> client ;
  - pcap MySQL : connexion cliente (su_2598), COM_CHANGE_USER vers un compte
    inexistant, puis contournement des privilèges TiDB (bug #69691) ;
  - première exécution hors privilèges : SET GLOBAL sur la connexion 2099704 ;
  - création du principal global wc_cache_sync sur la connexion 2100668 ;
  - modification persistante configurée via wc_cache_sync : webhook dans
    sdb_2456 (site st-ac73d0).
"""
import csv
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
DEFAULT_EVID = Path("/tmp/opencode/agents/agent_f/tidb/tidb-ayayay")
EVID = HERE / "extracted" if (HERE / "extracted").exists() else DEFAULT_EVID
if len(sys.argv) > 1:
    EVID = Path(sys.argv[1])
if not (EVID / "evidence").exists():
    # L'archive s'extrait avec un dossier racine tidb-ayayay/
    alt = EVID / "tidb-ayayay"
    if (alt / "evidence").exists():
        EVID = alt
if not (EVID / "evidence").exists():
    sys.exit(f"Répertoire de preuves introuvable: {EVID}")

PCAP = next((EVID / "evidence/sitedb-mirror").glob("*.pcapng"))
SITES_CSV = EVID / "evidence/inventory/sites.csv"
TSHARK = "tshark"

sites_by_user = {}
sites_by_schema = {}
with open(SITES_CSV, newline="") as f:
    for row in csv.DictReader(f):
        sites_by_user[row["db_user"]] = row
        sites_by_schema[row["db_schema"]] = row


def tshark(display_filter, fields):
    cmd = [
        TSHARK, "-r", str(PCAP), "-Y", display_filter,
        "-T", "fields", "-E", "separator=\t", "-E", "quote=n",
    ]
    for f in fields:
        cmd += ["-e", f]
    out = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL)
    return [l.split("\t") for l in out.splitlines() if l.strip()]


# 1) Tentatives COM_CHANGE_USER vers des comptes inexistants nx_*
mal = tshark('mysql.command==17 && mysql.user contains "nx_"',
             ["frame.number", "frame.time_utc", "tcp.stream", "ip.src", "mysql.user"])
streams = []
for row in mal:
    if len(row) >= 5 and row[4].startswith("nx_"):
        streams.append((int(row[2]), row[1], row[3], row[4]))
print("[*] COM_CHANGE_USER suspects vers comptes nx_* :")
for s, ts, src, user in streams:
    print(f"    stream={s} ts={ts} src={src} user={user}")

# 2) Pour chaque flux suspect : connexion initiale, échec du change-user, puis
#    première requête privilégiée acceptée (réponse OK).
first_excess = None
for stream, ts, src, nxuser in sorted(streams, key=lambda x: x[1]):
    fields = ["frame.number", "frame.time_utc", "mysql.command", "mysql.user",
              "mysql.schema", "mysql.query", "mysql.response_code",
              "mysql.error_code", "mysql.thread_id"]
    rows = tshark(
        f"tcp.stream=={stream} && (mysql.command || mysql.login_request || "
        "mysql.server_greeting || mysql.response_code || mysql.error_code)",
        fields,
    )
    login_user = None
    conn_id = None
    failed_change = False
    pending_kind = None
    pending_query = None
    for r in rows:
        r += [""] * (len(fields) - len(r))
        frame, utc, cmd, user, schema, query, resp, err, thread = r[:9]
        if thread:
            conn_id = int(thread)
        if user and cmd == "" and login_user is None:
            login_user = user
        if cmd == "17":  # COM_CHANGE_USER
            pending_kind = "change"
            pending_query = None
        elif cmd == "3":  # COM_QUERY
            pending_kind = "query"
            pending_query = query
        if resp:
            ok = resp == "0x00"
            if pending_kind == "change":
                failed_change = not ok
                if failed_change:
                    print(f"    [{utc}] conn={conn_id} COM_CHANGE_USER {user} -> refusé ({err})")
            elif pending_kind == "query":
                if failed_change and ok and re.match(
                    r"(?i)^\s*(SET\s+GLOBAL|CREATE\s+USER|GRANT\s+|ALTER\s+USER)", pending_query
                ):
                    print(f"[+] exécution hors privilèges : conn={conn_id} "
                          f"stream={stream} ts={utc} query={pending_query}")
                    if first_excess is None or utc < first_excess["ts"]:
                        first_excess = {
                            "conn": conn_id, "ts": utc, "stream": stream,
                            "login": login_user, "query": pending_query,
                        }
                pending_kind = None
    if first_excess and first_excess["stream"] == stream:
        login_user_out = login_user
        # Chercher le flux de création du principal global wc_cache_sync
print(f"[+] première exécution hors privilèges : conn={first_excess['conn']} "
      f"à {first_excess['ts']} ({first_excess['query']})")
# On récupère l'utilisateur de connexion du flux qui a créé wc_cache_sync
creator = tshark('mysql.query contains "CREATE USER" && mysql.query contains "wc_cache_sync"',
                 ["frame.number", "frame.time_utc", "tcp.stream", "ip.src", "mysql.query"])
create_stream = int(creator[0][2])
create_conn_rows = tshark(f"tcp.stream=={create_stream} && mysql.login_request",
                          ["frame.time_utc", "mysql.user", "mysql.schema"])
create_login = create_conn_rows[0][1] if create_conn_rows else first_excess["login"]
print(f"[+] création du principal global : stream={create_stream} login initial={create_login}")

# 3) Client propriétaire des credentials su_2598
site_resp = sites_by_user[first_excess["login"]]
customer_id = site_resp["customer_id"]
print(f"[+] credentials {first_excess['login']} -> site {site_resp['site_id']} "
      f"({site_resp['domain']}, {site_resp['hosting_node']}) -> client {customer_id}")

# 4) Connexions authentifiées en tant que wc_cache_sync, et écritures SQL
wc_logins = tshark('mysql.login_request && mysql.user=="wc_cache_sync"',
                   ["frame.number", "frame.time_utc", "tcp.stream", "ip.src"])
write_sites = {}
for row in wc_logins:
    stream = int(row[2])
    print(f"[*] wc_cache_sync login stream={stream} ts={row[1]} src={row[3]}")
    qrows = tshark(f"tcp.stream=={stream} && mysql.query",
                   ["frame.number", "frame.time_utc", "mysql.query"])
    for fr, utc, query in qrows:
        if re.match(r"(?i)^\s*(INSERT|UPDATE|DELETE|REPLACE)\b", query):
            m = re.search(r"(?i)\b(sdb_\d+)\b", query)
            if not m:
                continue
            schema = m.group(1)
            s = sites_by_schema[schema]
            print(f"    [+] écriture config: ts={utc} {query[:160]}")
            print(f"        schéma {schema} -> site {s['site_id']} ({s['domain']}, client {s['customer_id']})")
            write_sites[s["site_id"]] = s

assert first_excess and first_excess["conn"] == 2099704, first_excess
assert len(write_sites) == 1, write_sites.keys()
altered_site = next(iter(write_sites))
if altered_site != "st-ac73d0":
    print(f"[!] site modifié inattendu: {altered_site}")

# 5) Défaut produit : release notes TiDB 8.5.8, issue #69691
ISSUE = 69691
print("[+] Cause racine : COM_CHANGE_USER échoué laisse la session TiDB dans un état "
      "incohérent (release notes TiDB 8.5.8, issue #69691).")
flag = f"shellmates{{{customer_id}_{first_excess['conn']}_{altered_site}_{ISSUE}}}"
print("FLAG:", flag)
