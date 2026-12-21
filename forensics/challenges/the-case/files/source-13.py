from evtx import PyEvtxParser

p = PyEvtxParser("Windows PowerShell.evtx", recover_records=True, skip_errors=True)
for r in p.records_json():
    if r["recovered"]:
        print(r["timestamp"], r["event_record_id"], r["data"])
