"""Compare observed BPF shapes in the closed ARM functional cases."""
from pathlib import Path
import importlib.util
import json
import os

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CHECK = HERE.parent / 'native-local-data-20261128/arm-map-ops-check-20261129'


def main():
    os.sched_setaffinity(0, {16, 18})
    controller = json.loads((CHECK / 'controller.json').read_text())
    spec = importlib.util.spec_from_file_location('existing_case_reader',
        HERE.parent / 'x86-run28-29-regressions-20261129/compare.py')
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    report = dict(image=controller['image'], controller_status_at_read=controller['status'], cases=[],
        scope='All closed cases available in the same frozen ARM batch at analysis time.',
        limits=['Shapes use BPF type/name/translated bytes. Multiple instances can share a shape.',
                'Native shapes come from the original BPF installation receipt; unmatched rows remain explicit.',
                'Presence and invocation counts establish observed activity, not equal policy events, attachments or map contents.',
                'Every counter row is retained; positive counts label activity and impose no measurement admission rule.'])
    for record in controller['checks']:
        app = record['app']
        data = json.loads(Path(record['app_json']).read_text())
        row = dict(app=app, status=data['status'], error=data['error'], run=record['run'])
        if not all(isinstance(data.get(phase), dict) for phase in ('baseline', 'post_rejit')):
            row.update(baseline=data.get('baseline'), post_rejit=data.get('post_rejit'),
                       scope='Original incomplete phase records retained.')
            report['cases'].append(row)
            continue
        case = reader.case('arm-map-ops-shape-review', app, str(Path(record['run']).relative_to(ROOT)))
        groups, phases = {}, {}
        for phase in ('baseline', 'post_rejit'):
            counters = case['phases'][phase]['rows']
            unmatched = []
            for counter in counters:
                if phase == 'post_rejit':
                    install = counter['installation']
                    if install is None:
                        unmatched.append(counter)
                        continue
                    original = install['original']
                    key = (counter['type'], original['name'], original['xlated_bytes'])
                else:
                    key = (counter['type'], counter['name'], counter['bytes_xlated'])
                groups.setdefault(key, dict(shape=key, baseline=[], post_rejit=[]))[phase].append(counter)
            phases[phase] = dict(rows=len(counters), positive_count_rows=sum(r['run_cnt_delta'] > 0 for r in counters),
                                 unmatched_rows=unmatched)
        for group in groups.values():
            group['activity'] = {phase: dict(instances=len(group[phase]),
                active_instances=sum(r['run_cnt_delta'] > 0 for r in group[phase]),
                calls=sum(r['run_cnt_delta'] for r in group[phase]),
                time_ns=sum(r['run_time_ns_delta'] for r in group[phase])) for phase in ('baseline', 'post_rejit')}
        row.update(phases=phases, groups=list(groups.values()),
            active_shape_presence_differences=[g['shape'] for g in groups.values()
                if bool(g['activity']['baseline']['calls']) != bool(g['activity']['post_rejit']['calls'])])
        report['cases'].append(row)
        print(json.dumps({key: value for key, value in row.items() if key not in ('groups', 'error')}))
    with (HERE / 'map-ops-arm-shapes.json').open('x') as stream:
        stream.write(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
