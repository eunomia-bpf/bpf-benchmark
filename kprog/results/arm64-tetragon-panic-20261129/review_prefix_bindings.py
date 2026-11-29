"""Retain full-name prefix-map descriptors from captured Tetragon link plans."""
from pathlib import Path
import datetime
import hashlib
import json
import subprocess
import sys

observations, destination = map(Path, sys.argv[1:])
names = {"string_prefix_maps", "string_prefix_maps_heap"}
records = []
for path in sorted(observations.rglob("*.link-plan.json")):
    raw = path.read_bytes()
    plan = json.loads(raw)
    descriptors = [row for row in plan["lookup_maps"] if row["name"] in names]
    if not descriptors:
        continue
    records.append(dict(
        path=str(path), sha256=hashlib.sha256(raw).hexdigest(),
        descriptors=descriptors,
        truncated_sites=[row for row in plan["lookup_sites"]
                         if row.get("map_name") == "string_prefix_m"],
    ))
result = dict(
    utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    revision=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
    observations=str(observations), records=records,
    scope=("Captured full-name descriptors and colliding truncated sites. "
           "Descriptor kinds show loader plan identity; this does not prove "
           "which callsite executed or every hardware policy path."),
)
with destination.open("x") as stream:
    json.dump(result, stream, indent=2)
    stream.write("\n")
print(json.dumps(dict(plans=len(records), output=str(destination))))
