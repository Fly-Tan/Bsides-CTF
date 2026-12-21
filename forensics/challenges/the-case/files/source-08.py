from evtx import PyEvtxParser

p = PyEvtxParser("Windows PowerShell.evtx", recover_records=True, skip_errors=True)
for record in p.records_json():
    if record["recovered"]:
        print(record["timestamp"], record["event_record_id"], record["data"])
