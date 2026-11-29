"""Pair subsequent Spark runs with the existing original-tag counter reader."""
from pathlib import Path
import datetime
import importlib.util
import json
import os
import subprocess
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("retained_arm_groups", HERE / "compare.py")
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


def compare(before, after, phase, group_kind):
    old, new = ({tuple(g["key"]): g for g in case["phases"][phase][group_kind]}
                for case in (before, after))
    rows = []
    for key in sorted(old.keys() | new.keys()):
        a, b = old.get(key), new.get(key)
        delta = (b["ns_per_call"] - a["ns_per_call"]
                 if a and b and a["calls"] and b["calls"] else None)
        rows.append(dict(key=list(key), before=a, after=b,
                         ns_per_call_change=delta,
                         contribution_change_ns=(
                             (b["aggregate_contribution_ns"] if b else 0) -
                             (a["aggregate_contribution_ns"] if a else 0))))
    return sorted(rows, key=lambda row: abs(row["contribution_change_ns"]), reverse=True)


def main():
    before_run, after_run = map(int, sys.argv[1:3])
    destination = Path(sys.argv[3])
    os.sched_setaffinity(0, {16, 18})
    report = dict(
        utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        before_run=before_run, after_run=after_run,
        scope="Retained stats-on Spark counters; common local-callee lookup follow-up. No build, guest or timing rerun.",
        limits=[
            "Every raw program row and zero count is retained; no count threshold.",
            "Native groups pair original type/name/tag/xlated size, not live maps or attachment identity.",
            "Baseline groups pair truncated type/name only and may combine distinct programs.",
            "All-row aggregates are diagnostic; official May29-evaluator summaries remain unchanged.",
            "Contribution changes include invocation mix; host variation and workload state remain possible.",
            "Installed code lengths are metadata, not instruction or executed-path captures.",
        ], apps={},
    )
    for app, host in (("cilium__agent", "spark-9773"),
                      ("bcc__set", "spark-9773"),
                      ("tracee__monitor", "spark-d5fe")):
        before, after = (reader.case(run, host, app) for run in (before_run, after_run))
        pairs = compare(before, after, "post_rejit", "tagged_groups")
        for pair in pairs:
            pair["baseline_shape_control"] = {}
            for side, case in (("before", before), ("after", after)):
                native = pair[side]
                control_rows = [row for row in case["phases"]["baseline"]["rows"]
                                if native and row["type"] == native["rows"][0]["type"]
                                and row["name"] == pair["key"][1]
                                and row["bytes_xlated"] == pair["key"][3]]
                calls = sum(row["run_cnt_delta"] for row in control_rows)
                time_ns = sum(row["run_time_ns_delta"] for row in control_rows)
                pair["baseline_shape_control"][side] = dict(
                    rows=control_rows, calls=calls, time_ns=time_ns,
                    ns_per_call=time_ns / calls if calls else None,
                    scope="Type/name/xlated-size match only; baseline tag and attachment identity are unavailable.")
        report["apps"][app] = dict(
            before=before, after=after, native_tag_comparison=pairs,
            baseline_name_comparison=compare(before, after, "baseline", "named_groups"),
        )
        print(app, json.dumps({phase: [case["phases"][phase]["ns_per_call"]
                                      for case in (before, after)]
                               for phase in ("baseline", "post_rejit")}))
        for row in pairs[:5]:
            print(json.dumps(dict(key=row["key"],
                                  before=row["before"]["ns_per_call"] if row["before"] else None,
                                  after=row["after"]["ns_per_call"] if row["after"] else None,
                                  contribution_change_ns=row["contribution_change_ns"])))
    with destination.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
