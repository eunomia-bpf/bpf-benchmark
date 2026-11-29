"""Retain frozen collector output and independently locate every saved app result."""
from pathlib import Path
import datetime
import importlib.util
import json
import os
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RECIPES = HERE.parent / 'core-header-route-20261128'


def main():
    os.sched_setaffinity(0, {16, 18})
    check = json.loads((RECIPES / 'x86-check-map-ops-20261129-controller.json').read_text())
    parent = json.loads((HERE / 'x86-map-ops/controller.json').read_text())
    assert check['status'] == 'complete'
    spec = importlib.util.spec_from_file_location('closed_cases', HERE.parent / 'x86-run28-29-regressions-20261129/compare.py')
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    rows = []
    for item in check['checks']:
        app = item['app']
        observers = [o for o in check['observers'] if o['app'] == app]
        assert len(observers) == 1
        run = item['run'] or observers[0]['run']
        case = reader.case('map-ops-functional', app, str(Path(run).relative_to(ROOT)))
        raw = json.loads(Path(case['source']).read_text())
        assert raw['app'] == app
        rows.append(dict(app=app, ended_utc=item['ended_utc'],
            frozen_returncode=item['returncode'], frozen_recorded_run=item['run'], evidence_run=run,
            recovered_run_from_observer=not bool(item['run']),
            observer_run=observers[0]['run'], status=case['status'], error=case['error'],
            installations=len(case['installs']), load_errors=case['load_errors'],
            unfinished_loads=case['unfinished_loads'],
            active_without_native_receipt=[r for r in case['native_rows_without_install_receipt'] if r['run_cnt_delta'] > 0],
            raw_workers={p: raw[p]['workloads'] for p in ('baseline', 'post_rejit')}, case=case))
    katran = next(r for r in rows if r['app'] == 'katran')
    console, = (RECIPES / 'x86-check-map-ops-20261129/logs').glob('*-check-katran.log')
    markers = [dict(line=i, text=line) for i, line in enumerate(console.read_text().splitlines(), 1)
               if re.search(r'I/O error|reboot:|Kernel panic|BUG:|Oops:|NULL pointer', line)]
    katran_log = Path(katran['case']['log'])
    finish = [line for line in katran_log.read_text().splitlines() if 'cmd=measure_finish ' in line]
    policy_path = RECIPES / 'x86-map-ops-policy-20261129.json'
    policy = json.loads(policy_path.read_text())
    tetragon = next(r for r in rows if r['app'] == 'tetragon/observer')
    windows = {}
    for phase in ('baseline', 'post_rejit'):
        request = policy['phases'][phase]['window']
        duration = sum(w['duration_s'] for w in tetragon['raw_workers'][phase])
        windows[phase] = dict(request_window=request, raw_worker_duration=duration,
                             inferred_worker_window=[request[1] - duration, request[1]])
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), image=check['image'],
        original_collector=dict(status=check['status'], make_returncode=check['make_returncode'],
            functional_pass=check['functional_pass'], image_unchanged=check['image_unchanged'], ended_utc=check['ended_utc']),
        original_parent=dict(status=parent['status'], exception=parent.get('exception'), ended_utc=parent['ended_utc']),
        cases=rows, all_saved_apps_report_ok=all(r['status'] == 'ok' for r in rows),
        katran_console=dict(path=str(console), markers=markers, native_finish_markers=finish),
        policy=dict(source=str(policy_path), request_vs_worker_windows=windows,
                    limits='Cumulative POST levels and changing map sets are not matched event deltas. Worker start is inferred from raw duration and finish, with IPC/clock caveats.'),
        limits=['Original collector false and empty run field preserved; observer ledger identifies saved Katran result without rewriting benchmark output.',
                'Saved worker trees retain pktgen error counters; no zero-error or counter-count admission gate.',
                'Per-app functional evidence, installed-code binding and policy parity are separate observations.',
                'No retry, new guest, image change, benchmark modification or timing/speedup claim.'])
    with (HERE / 'map-ops-final-ledger.json').open('x') as out:
        out.write(json.dumps(report, indent=2) + '\n')
    print('original_collector', report['original_collector'])
    for row in rows:
        print(row['app'], row['status'], row['frozen_returncode'], row['installations'],
              'load_errors', len(row['load_errors']), 'active_unbacked', len(row['active_without_native_receipt']),
              'recovered_run', row['recovered_run_from_observer'])
    print('policy_windows', json.dumps(windows))


if __name__ == '__main__':
    main()
