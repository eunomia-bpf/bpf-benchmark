"""Compare retained work-time policy configurations without starting a guest."""
from collections import Counter
from pathlib import Path
import datetime
import hashlib
import json
import subprocess
import sys

root, destination = map(Path, sys.argv[1:])
phases = {}
configurations = {}
for phase in ("baseline-work", "post_rejit-work"):
    path = root / phase / "maps/snapshot.json"
    data = json.loads(path.read_bytes())
    rows = []
    values = Counter()
    for mapping in data["maps"]:
        if mapping["name"] != "config_map":
            continue
        query = next(q for q in mapping["queries"] if q["key"] == 0)
        if query["returncode"] != 0:
            raise RuntimeError((path, mapping["id"], query))
        raw = bytes.fromhex(query["value"])
        if len(raw) != mapping["value_size"] or len(raw) < 4:
            raise ValueError((path, mapping["id"], "configuration size"))
        values[raw] += 1
        rows.append(dict(map_id=mapping["id"], value_bytes=len(raw),
                         func_id=int.from_bytes(raw[:4], "little"),
                         all_zero=not any(raw),
                         sha256=hashlib.sha256(raw).hexdigest()))
    configurations[phase] = values
    phases[phase] = dict(
        snapshot=str(path), uptime=data["uptime"],
        stress_pids=data["stress_pids"], configurations=rows,
        output_error_maps=[mapping for mapping in data["maps"]
                           if mapping["name"] == "tg_stats_map"],
    )
before, after = (configurations[p] for p in ("baseline-work", "post_rejit-work"))


def retained_values(values):
    return [dict(sha256=hashlib.sha256(raw).hexdigest(), count=count,
                 func_id=int.from_bytes(raw[:4], "little"), all_zero=not any(raw))
            for raw, count in sorted(values.items())]


result = dict(
    utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    revision=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
    phases=phases, shared=retained_values(before & after),
    baseline_only=retained_values(before - after),
    native_only=retained_values(after - before),
    source=dict(configuration="bpf/process/event_config.h:struct event_config",
                success_counter="bpf/lib/process.h:perf_event_output_metric/event_output_metric",
                error_counter="bpf/lib/process.h:event_output_update_error_metric",
                tetragon_revision=subprocess.check_output(
                    ["git", "-C", "vendor/repos/tetragon", "rev-parse", "HEAD"],
                    text=True).strip()),
    scope=("Work-time map values compared as multisets, not by unstable map IDs. "
           "func_id is the first u32 in the captured source ABI. Shared values "
           "do not prove which map an installed callsite used. Zero-filled "
           "configuration and absent per-CPU output-error queries are explicit "
           "observations, not proof of the whole POST-gap cause or event parity."),
)
with destination.open("x") as stream:
    json.dump(result, stream, indent=2)
    stream.write("\n")
print(json.dumps(dict(
    configurations={phase: sum(values.values())
                    for phase, values in configurations.items()},
    shared=sum((before & after).values()),
    baseline_only=sum((before - after).values()),
    native_only=sum((after - before).values()), output=str(destination))))
