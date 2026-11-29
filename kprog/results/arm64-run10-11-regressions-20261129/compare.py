"""Compare retained run10/11 programs for the13:17Z binding diagnosis."""
from pathlib import Path
import datetime
import importlib.util
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('spark_followup', ROOT /
    'kprog/results/arm64-run8-9-regressions-20261129/compare_followup.py')
followup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(followup)


def main():
    os.sched_setaffinity(0, {16, 18})
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        order='Coordinator2026-11-29T13:17Z item1 under15:52Z block', apps={},
        limits=['All program rows and zero counts retained; no threshold.',
                'Native identity is original BPF type/name/tag/translated length.',
                'Baseline controls use type/name/translated length only, not attachment identity.',
                'Contribution changes include invocation mix; code lengths are not code bytes.',
                'Counter changes alone do not prove generic fallback or a source regression.',
                'Cilium is an additional control; no benchmark, image or runtime change.'])
    for app, host in [('otelcol-ebpf-profiler__profiling', 'spark-9773'),
                      ('bcc__set', 'spark-9773'), ('tracee__monitor', 'spark-d5fe'),
                      ('cilium__agent', 'spark-9773')]:
        before, after = [followup.reader.case(run, host, app) for run in (10, 11)]
        rows = followup.compare(before, after, 'post_rejit', 'tagged_groups')
        for row in rows:
            controls = {}
            for side, case in [('before', before), ('after', after)]:
                native = row[side]
                candidates = [r for r in case['phases']['baseline']['rows']
                    if native and r['type'] == native['rows'][0]['type'] and
                    r['name'] == row['key'][1] and r['bytes_xlated'] == row['key'][3]]
                calls = sum(r['run_cnt_delta'] for r in candidates)
                elapsed = sum(r['run_time_ns_delta'] for r in candidates)
                controls[side] = dict(rows=candidates, calls=calls, time_ns=elapsed,
                                     ns_per_call=elapsed / calls if calls else None)
            row['baseline_shape_control'] = controls
        report['apps'][app] = dict(before=before, after=after, native_tag_comparison=rows,
            baseline_name_comparison=followup.compare(before, after, 'baseline', 'named_groups'))
        print(app, json.dumps({phase: [c['phases'][phase]['ns_per_call'] for c in (before, after)]
                              for phase in ('baseline', 'post_rejit')}), flush=True)
        for row in rows[:5]:
            print(json.dumps(dict(key=row['key'], contribution_change_ns=row['contribution_change_ns'],
                before_ns=row['before']['ns_per_call'] if row['before'] else None,
                after_ns=row['after']['ns_per_call'] if row['after'] else None,
                before_bytes=sorted({r['bytes_jited'] for r in row['before']['rows']}) if row['before'] else None,
                after_bytes=sorted({r['bytes_jited'] for r in row['after']['rows']}) if row['after'] else None)), flush=True)
    with (HERE / 'comparison.json').open('x') as stream:
        stream.write(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
