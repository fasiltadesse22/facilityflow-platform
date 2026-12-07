"""CI gate: assert both current startup contracts ran and passed after clean verify."""
from pathlib import Path
import xml.etree.ElementTree as ET
for name in ("FacilityFlowTest", "FacilityFlowLaunchTest"):
    path = Path("target/surefire-reports") / ("TEST-com.facilityflow." + name + ".xml")
    suite = ET.parse(path).getroot()
    counts = tuple(int(suite.attrib[x]) for x in ("tests", "failures", "errors", "skipped"))
    print(path, counts)
    assert counts == (1, 0, 0, 0), (name, counts)
print("REQUIRED REPORTS PASS")
