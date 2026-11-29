"""Audit retained addresses and invocation mix; never execute a guest or compiler."""
from pathlib import Path
import datetime
import hashlib
import importlib.util
import json
import os
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def module(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def address(record, lines):
    line = lines[record['line'] - 1]
    match = re.search(r' id=(\d+).* nr_jited_ksyms=(\d+) ksym0=(0x[0-9a-f]+)', line)
    if not match or int(match[1]) != record['id']:
        raise ValueError(('JIT address identity missing', record, line))
    value = int(match[3], 16)
    return dict(id=record['id'], address=hex(value), symbols=int(match[2]),
                offset16=value % 16, offset64=value % 64, offset4096=value % 4096,
                source_line=record['line'])


def retain(case):
    lines = Path(case['log']).read_text().splitlines()
    for install in case['installs']:
        for side in ('original', 'native'):
            install[side]['placement'] = address(install[side], lines)
    # Tagged group rows share their install dictionary with case['installs'].
    case['input_sha256'] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in (Path(case['source']), Path(case['log']))}
    return case


def decomposition(before, after):
    """Exact symmetric split on common active groups; retain support changes."""
    phases = [case['phases']['post_rejit'] for case in (before, after)]
    groups = [{tuple(g['key']): g for g in phase['tagged_groups']} for phase in phases]
    rows = []
    common_cost = common_mix = support = 0.0
    for key in sorted(set(groups[0]) | set(groups[1])):
        a, b = [g.get(key) for g in groups]
        weights = [g['calls'] / p['calls'] if g else 0.0
                   for g, p in zip((a, b), phases)]
        costs = [g['ns_per_call'] if g else None for g in (a, b)]
        contributions = [g['time_ns'] / p['calls'] if g else 0.0
                         for g, p in zip((a, b), phases)]
        delta = contributions[1] - contributions[0]
        if all(g and g['calls'] for g in (a, b)):
            cost = sum(weights) * (costs[1] - costs[0]) / 2
            mix = sum(costs) * (weights[1] - weights[0]) / 2
            common_cost += cost
            common_mix += mix
            support_delta = 0.0
        else:
            cost = mix = None
            support_delta = delta
            support += delta
        rows.append(dict(key=list(key), contribution_change_ns=delta,
            cost_change_ns=cost, mix_change_ns=mix, support_change_ns=support_delta,
            before=a, after=b))
    unmatched = [(sum(r['run_time_ns_delta'] for r in p['rows']
                      if not r.get('installation')) / p['calls']) for p in phases]
    total = phases[1]['ns_per_call'] - phases[0]['ns_per_call']
    residual = total - common_cost - common_mix - support - (unmatched[1] - unmatched[0])
    if abs(residual) > 1e-8:
        raise ValueError(('Decomposition does not account for raw counters', residual))
    rows.sort(key=lambda row: abs(row['contribution_change_ns']), reverse=True)
    return dict(total_change_ns=total, common_cost_change_ns=common_cost,
                common_mix_change_ns=common_mix, support_change_ns=support,
                unmatched_change_ns=unmatched[1] - unmatched[0], residual_ns=residual,
                programs=rows)


def main():
    os.sched_setaffinity(0, {16, 18})
    x86 = module('placement_x86', 'kprog/results/x86-run28-29-regressions-20261129/compare.py')
    arm = module('placement_arm', 'kprog/results/arm64-run8-9-regressions-20261129/compare.py')
    cases = {}
    for label, run in [('x86-4ac', '20261129_031935_123087'),
                       ('x86-d295', '20261129_142751_966728'),
                       ('x86-repeat', '20261129_161924_845761')]:
        cases[label] = retain(x86.case(label, 'tetragon/observer',
                                      'corpus/results/x86_kvm_corpus_' + run))
    for app, host in [('otelcol-ebpf-profiler__profiling', 'spark-9773'),
                      ('bcc__set', 'spark-9773'), ('tracee__monitor', 'spark-d5fe')]:
        for run in (10, 11):
            cases[f'arm{run}-{app}'] = retain(arm.case(run, host, app))
    pairs = [('x86-4ac', 'x86-d295'), ('x86-d295', 'x86-repeat')]
    pairs += [(f'arm10-{app}', f'arm11-{app}') for app in
              ('otelcol-ebpf-profiler__profiling', 'bcc__set', 'tracee__monitor')]
    comparisons = {a + ':' + b: decomposition(cases[a], cases[b]) for a, b in pairs}
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        order='Coordinator2026-11-29T17:17Z under15:52Z block', cases=cases,
        comparisons=comparisons,
        limits=['All raw groups, zero counts and unmatched programs retained; no filter.',
                'Original tag/type/name/translated length identifies bytecode, not map instance or work.',
                'Addresses identify installed entry, not loop/body start; 64B is a reported modulus, not a cache claim.',
                'Original JIT addresses are from the native startup, not baseline startup.',
                'Two-factor split is arithmetic attribution, not source causality or cycle profiling.',
                'Map/per-CPU virtual and physical addresses and loop execution counts are not in these JIT-info lines.',
                'No production, allocation, flags, kernel, framework or measurement changes.'])
    with (HERE / 'placement.json').open('x') as stream:
        stream.write(json.dumps(report, indent=2) + '\n')
    for label, comp in comparisons.items():
        print(label, json.dumps({k: v for k, v in comp.items() if k != 'programs'}))
        for row in comp['programs'][:4]:
            print(json.dumps(dict(key=row['key'], delta_ns=row['contribution_change_ns'],
                cost_ns=row['cost_change_ns'], mix_ns=row['mix_change_ns'],
                sides={s: dict(calls=row[s]['calls'], ns=row[s]['ns_per_call'],
                    placements=[r['installation']['native']['placement'] for r in row[s]['rows']])
                    if row[s] else None for s in ('before', 'after')})))


if __name__ == '__main__':
    main()
