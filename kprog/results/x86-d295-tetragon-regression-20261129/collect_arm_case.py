"""Retain a closed ARM case, including partial phases from failed startup."""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    os.sched_setaffinity(0, {16, 18})
    check_dir, output_name, label, parent_pid, app = sys.argv[1:]
    check = ROOT / check_dir
    controller = json.loads((check / 'controller.json').read_text())
    matches = [row for row in controller['checks'] if row['app'] == app]
    if len(matches) != 1:
        raise ValueError(('Expected one closed case', app, matches))
    row, = matches
    run = Path(row['run'])
    data = json.loads(Path(row['app_json']).read_text())
    console, = check.joinpath('logs').glob('*-check-' + app.replace('/', '_') + '.log')
    raw = [dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())
           for path in sorted(run.rglob('*')) if path.is_file()]
    report = dict(order='todo0 2026-11-28T15:52Z item5; coordinator2026-11-29T17:17Z',
        parent_make_pid=int(parent_pid), check_pid=controller['pid'], image=controller['image'],
        case=row, console=str(console.relative_to(ROOT)), raw_files=raw,
        raw_bytes=sum(path['bytes'] for path in raw),
        scope='Closed case of the same frozen TCG functional check; raw status, counters and workers retained.',
        limits=['Native installation receipts and app status are distinct observations.',
                'This case supplies functional diagnostics; equal policy events and timing causality remain separate.'])
    spec = importlib.util.spec_from_file_location('existing_case_reader',
        HERE.parent / 'x86-run28-29-regressions-20261129/compare.py')
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    loads = reader.reader.reader.loader.calls(Path(row['native']['log']).read_text())
    report.update(label=label, parsed_loads=loads,
        installed_programs=loads['replacements'], load_errors=loads['errors'],
        unfinished_loads=loads['unfinished'],
        phase_records={phase: data[phase] for phase in ('baseline', 'post_rejit')})
    if all(isinstance(data.get(phase), dict) for phase in ('baseline', 'post_rejit')):
        case = reader.case(label, app, str(run.relative_to(ROOT)))
        report.update(installed_programs=len(case['installs']), load_errors=case['load_errors'],
            unfinished_loads=case['unfinished_loads'],
            active_rows_without_native_receipt=[entry for entry in case['native_rows_without_install_receipt']
                                                if entry['run_cnt_delta'] > 0],
            workers={phase: data[phase]['workloads'] for phase in ('baseline', 'post_rejit')},
            parsed_case=case)
    output = HERE / output_name
    with output.open('x') as stream:
        stream.write(json.dumps(report, indent=2) + '\n')
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ('parsed_case', 'workers', 'raw_files', 'case',
                                     'parsed_loads', 'phase_records')}))


if __name__ == '__main__':
    main()
