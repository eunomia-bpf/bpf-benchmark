"""Compare load overlap in original timing cases and the later E-core diagnostic."""
from pathlib import Path
import datetime
import importlib.util
import json
import os

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('timed_tail_audit', HERE / 'tail_updates.py')
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


def summary(case):
    return dict(label=case['label'], request_window=case['request_window'],
        inferred_worker_window=case['inferred_worker_window'],
        native_loads=len(case['native_load_intervals']), last_native_info=case['last_native_info'],
        final_native_info_to_start_request=case['request_window'][0] - case['last_native_info'],
        request_overlap_ids=[r['id'] for r in case['loads_overlapping_requests']],
        inferred_worker_overlap_ids=[r['id'] for r in case['loads_overlapping_inferred_workers']],
        unfinished_loads=case['unfinished_loads'], load_errors=case['load_errors'])


def main():
    os.sched_setaffinity(0, {16, 18})
    original = json.loads((HERE / 'tail-update-audit.json').read_text())
    profile_path = HERE.parent / 'native-variation-profile-20261129/pmu-analysis.json'
    profile = json.loads(profile_path.read_text())
    diagnostic = reader.audit('E-core-10s-diagnostic', profile['case'])
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        originals=[summary(row) for row in original['cases']],
        diagnostic=diagnostic, diagnostic_summary=summary(diagnostic),
        source_profile=str(profile_path),
        limits=['The original runs use three180s workers on8 P-cores; the diagnostic uses one10s worker on4 E-cores.',
                'Intervals span logged syscall entry through native JIT-info. No overlap is not proof of no other guest or host activity.',
                'Worker boundaries are inferred, not independent counter-response timestamps.',
                'No discarded measurements, workload changes, new guest or production source change.'])
    with (HERE / 'load-activity-comparison.json').open('x') as stream:
        stream.write(json.dumps(report, indent=2) + '\n')
    for row in report['originals'] + [report['diagnostic_summary']]:
        print(json.dumps(row))


if __name__ == '__main__':
    main()
