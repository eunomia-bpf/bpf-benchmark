"""Decompose retained Spark run10/11 means using the May29 counting rule."""
from pathlib import Path
from fractions import Fraction
import ast
import hashlib
import importlib.util
import json
import math
import os

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def grouped(case, phase):
    rows, groups = [], {}
    for source in case['phases'][phase]['rows']:
        row = dict(source)
        original = row.get('installation')
        if phase == 'post_rejit':
            original = original['original'] if original else None
            key = ((original['type'], original['name'], original['tag'], original['xlated_bytes'])
                   if original else (row['type'], row['name'], 'unmatched:' + str(case['run']) + ':' + str(row['id']), row['bytes_xlated']))
        else:
            key = (row['type'], row['name'], row['bytes_xlated'])
        included = row['run_cnt_delta'] >= 100
        row.update(group=key, existing_parser_included=included)
        rows.append(row)
        counts = groups.setdefault(key, [0, 0])
        if included:
            counts[0] += row['run_cnt_delta']
            counts[1] += row['run_time_ns_delta']
    calls = sum(x[0] for x in groups.values())
    elapsed = sum(x[1] for x in groups.values())
    if calls == 0:
        raise ValueError(('Empty counted phase', case['source'], phase))
    return dict(rows=rows, groups=groups, calls=calls, time_ns=elapsed,
                ns_per_call=float(Fraction(elapsed, calls)))


def decompose(before, after):
    rows, totals = [], [Fraction(0), Fraction(0), Fraction(0)]
    for key in sorted(before['groups'].keys() | after['groups'].keys()):
        ac, at = before['groups'].get(key, [0, 0])
        bc, bt = after['groups'].get(key, [0, 0])
        aw, bw = Fraction(ac, before['calls']), Fraction(bc, after['calls'])
        am, bm = Fraction(at, ac) if ac else None, Fraction(bt, bc) if bc else None
        within, mix, appearance = Fraction(0), Fraction(0), Fraction(0)
        if ac and bc:
            within = (aw + bw) * (bm - am) / 2
            mix = (am + bm) * (bw - aw) / 2
        elif bc:
            appearance = bw * bm
        elif ac:
            appearance = -aw * am
        for i, term in enumerate([within, mix, appearance]):
            totals[i] += term
        rows.append(dict(group=key, calls=[ac, bc], weights=[float(aw), float(bw)],
            ns_per_call=[float(am) if am is not None else None, float(bm) if bm is not None else None],
            within_ns=float(within), mix_ns=float(mix), appearance_ns=float(appearance),
            contribution_ns=float(within + mix + appearance)))
    delta = Fraction(after['time_ns'], after['calls']) - Fraction(before['time_ns'], before['calls'])
    if sum(totals) != delta:
        raise ValueError('Exact decomposition identity failed')
    return dict(change_ns=float(delta), within_ns=float(totals[0]), mix_ns=float(totals[1]),
                appearance_ns=float(totals[2]), exact_identity=True,
                groups=sorted(rows, key=lambda row: abs(row['contribution_ns']), reverse=True))


def main():
    os.sched_setaffinity(0, {16, 18})
    spec = importlib.util.spec_from_file_location('retained_arm_reader',
        HERE.parent / 'arm64-run8-9-regressions-20261129/compare.py')
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    evaluator = ROOT / 'kprog/docs/archive/native_eval_20260529.py'
    tree = ast.parse(evaluator.read_text())
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'bpf_aggregate')
    namespace = dict(Any=object, math=math)
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(evaluator), 'exec'), namespace)
    report = dict(order='todo0 2026-11-28T15:52Z; coordinator2026-11-29T17:17Z second case', apps={},
        method='Exact symmetric decomposition of May29 >=100-call per-program aggregates; every raw row retained.',
        evaluator=str(evaluator.relative_to(ROOT)), evaluator_sha256=hashlib.sha256(evaluator.read_bytes()).hexdigest(),
        limits=['Native groups identify original BPF type/name/tag/translated size, with run-specific unmatched IDs.',
                'Baseline groups identify type/name/translated size; this is a shape control, not attachment or map identity.',
                'Within-group changes can include different instances, map contents, attachments and machine conditions.',
                'Installed lengths alone identify neither executed code nor a cause of timing variation.'])
    for app, host in [('otelcol-ebpf-profiler__profiling', 'spark-9773'), ('bcc__set', 'spark-9773'),
                      ('tracee__monitor', 'spark-d5fe'), ('cilium__agent', 'spark-9773')]:
        cases = [reader.case(run, host, app) for run in (10, 11)]
        result = dict(cases=[], phases={})
        for case in cases:
            source = Path(case['source'])
            result['cases'].append(dict(run=case['run'], source=str(source),
                source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(), log=case['log'],
                log_sha256=hashlib.sha256(Path(case['log']).read_bytes()).hexdigest(),
                status=case['status'], error=case['error'], load_errors=case['load_errors'],
                unfinished_loads=case['unfinished_loads']))
        for phase in ('baseline', 'post_rejit'):
            sides = [grouped(case, phase) for case in cases]
            checks = []
            for case, side in zip(cases, sides):
                expected = namespace['bpf_aggregate'](json.loads(Path(case['source']).read_text()), phase)
                actual = (side['ns_per_call'], sum(row['existing_parser_included'] for row in side['rows']), len(side['rows']))
                if actual != expected:
                    raise ValueError(('May29 aggregate disagreement', app, phase, actual, expected))
                checks.append(dict(run=case['run'], aggregate=actual))
            result['phases'][phase] = dict(decomposition=decompose(*sides), evaluator_checks=checks,
                cases=[{key: value for key, value in side.items() if key != 'groups'} for side in sides])
        report['apps'][app] = result
        print(json.dumps(dict(app=app, phases={phase: {key: value for key, value in row['decomposition'].items() if key != 'groups'}
                                              for phase, row in result['phases'].items()})), flush=True)
    with (HERE / 'composition.json').open('x') as stream:
        stream.write(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
