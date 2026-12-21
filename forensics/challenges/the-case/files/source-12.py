from Evtx.Evtx import Evtx
import xml.etree.ElementTree as ET

NS = "{http://schemas.microsoft.com/win/2004/08/events/event}"

with Evtx("Security.evtx") as log:
    for rec in log.records():
        root = ET.fromstring(rec.xml())
        system = root.find(NS + "System")
        tc = system.find(NS + "TimeCreated")
        print(
            tc.get("SystemTime"),
            system.findtext(NS + "EventID"),
            system.findtext(NS + "Channel"),
        )
