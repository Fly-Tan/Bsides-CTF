import gzip, json
maint = [json.loads(l) for l in gzip.open(".../sitewarden-maint.log.2.gz", "rt")]
queued = [r for r in maint if r["event"] == "maintenance_queued"]
tickets = [json.loads(l) for l in open(".../change-tickets.jsonl")]
approved = {t["request_id"] for t in tickets}
unaccounted = [r for r in queued if r["request_id"] not in approved]
print(unaccounted)
