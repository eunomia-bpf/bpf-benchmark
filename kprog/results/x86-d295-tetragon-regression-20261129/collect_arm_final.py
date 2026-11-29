"""Retain the finished ARM batch verdict and the evidence for each saved case."""
from pathlib import Path
import importlib.util
import json
import os

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CHECK = HERE.parent / 'native-local-data-20261128/arm-map-ops-check-20261129'


def main():
    os.sched_setaffinity(0, {16, 18})
    check = json.loads((CHECK / 'controller.json').read_text())
    parent = json.loads((HERE / 'arm-map-ops/controller.json').read_text())
    if check['status'] == 'running' or parent['status'] == 'running':
        raise RuntimeError('Batch is still running; final records are pending')
    spec = importlib.util.spec_from_file_location('existing_case_reader',
        HERE.parent / 'x86-run28-29-regressions-20261129/compare.py')
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    spec = importlib.util.spec_from_file_location('existing_load_audit', HERE / 'tail_updates.py')
    timing = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(timing)
    cases = []
    for record in check['checks']:
        data = json.loads(Path(record['app_json']).read_text())
        item = dict(record=record, raw_app=data)
        if all(isinstance(data.get(phase), dict) for phase in ('baseline', 'post_rejit')):
            case = reader.case('arm-map-ops-final', record['app'], str(Path(record['run']).relative_to(ROOT)))
            item.update(parsed_case=case, installed_programs=len(case['installs']),
                load_errors=case['load_errors'], unfinished_loads=case['unfinished_loads'],
                active_rows_without_native_receipt=[r for r in case['native_rows_without_install_receipt'] if r['run_cnt_delta'] > 0],
                activity={phase: dict(rows=len(p['rows']), positive_count_rows=sum(r['run_cnt_delta'] > 0 for r in p['rows']),
                                      calls=p['calls'], time_ns=p['time_ns']) for phase, p in case['phases'].items()})
            if record['app'] in ('tetragon/observer', 'tracee/monitor'):
                item['native_load_activity'] = timing.audit(record['app'], case)
        cases.append(item)
    report = dict(order='todo0 2026-11-28T15:52Z item5; coordinator2026-11-29T17:17Z',
        original_check=check, original_parent=parent, cases=cases,
        limits=['Original Make, app and batch statuses are retained separately.',
                'Installation receipts establish installed code; positive counters establish observed activity.',
                'Zero counters and unfinished loads are retained as coverage gaps, with original workload records intact.',
                'Load intervals span syscall entry through native JIT-info, including queueing and compilation.',
                'Tetragon/Tracee worker bounds are inferred from one raw worker duration and finish request, with IPC/clock caveats.',
                'This TCG functional batch supplies diagnostics; the coordinator owns hardware and official timing.'])
    with (HERE / 'map-ops-arm-final-ledger.json').open('x') as stream:
        stream.write(json.dumps(report, indent=2) + '\n')
    print(json.dumps(dict(check_status=check['status'], functional_pass=check.get('functional_pass'),
                          make_returncode=check.get('make_returncode'), parent_status=parent['status'])))
    for item in cases:
        print(json.dumps(dict(app=item['record']['app'], status=item['raw_app']['status'],
            native=item['record'].get('native'), activity=item.get('activity'),
            unfinished_loads=item.get('unfinished_loads'))))


if __name__ == '__main__':
    main()
