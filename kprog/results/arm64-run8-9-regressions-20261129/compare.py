"""Compare retained ARM counters, pairing native programs by original BPF tag."""
from pathlib import Path
import collections
import datetime
import importlib.util
import json
import os
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
spec = importlib.util.spec_from_file_location(
    'retained_cilium', HERE.parent / 'arm64-cilium-loadtime-20261129/spark.py')
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


def groups(rows, key):
    result = {}
    total = sum(r['run_cnt_delta'] for r in rows)
    for row in rows:
        k = key(row)
        g = result.setdefault(k, dict(key=list(k), rows=[], calls=0, time_ns=0))
        g['rows'].append(row)
        g['calls'] += row['run_cnt_delta']
        g['time_ns'] += row['run_time_ns_delta']
    for g in result.values():
        g.update(ns_per_call=g['time_ns']/g['calls'] if g['calls'] else None,
                 call_fraction=g['calls']/total if total else None,
                 aggregate_contribution_ns=g['time_ns']/total if total else None)
    return result


def case(run, host, app):
    root = Path(f'/workspaces/kprog-raw/arm64-spark-run{run}/{host}/root/workspaces/repository/corpus/results')
    candidates = []
    for path in sorted(root.glob(f'*/details/apps/{app}.json')):
        suite = json.loads((path.parent.parent / 'result.json').read_text())
        if suite['bpf_stats']:
            candidates.append((path, suite))
    if len(candidates) != 1:
        raise ValueError(('Expected one stats-on case', run, app, candidates))
    path, suite = candidates[0]
    data = json.loads(path.read_text())
    log = path.parent.parent / 'shim-logs' / f'{app}.post_rejit.log'
    loads = reader.loader.calls(log.read_text())
    installs = {}
    for call in loads['completed'] + loads['unfinished']:
        if 'replacement_line' not in call:
            continue
        original, native = reader.info(call['original_info']), reader.info(call['native_info'])
        ident = native['id']
        if ident in installs:
            raise ValueError(('Duplicate native ID', run, app, ident))
        installs[ident] = dict(original=original, native=native,
                              load_start_line=call['start_line'], pid=call['pid'])
    if len(installs) != loads['replacements']:
        raise ValueError(('Replacement count mismatch', run, app))
    phases = {}
    unmatched = []
    for phase in ('baseline', 'post_rejit'):
        rows = []
        for source in data[phase]['bpf'].values():
            row = dict(source)
            if phase == 'post_rejit':
                row['installation'] = installs.get(row['id'])
                if row['installation'] is None:
                    unmatched.append(row)
            rows.append(row)
        named = groups(rows, lambda r: (r['type'], r['name']))
        calls = sum(r['run_cnt_delta'] for r in rows)
        elapsed = sum(r['run_time_ns_delta'] for r in rows)
        tagged = groups([r for r in rows if r.get('installation')], lambda r: (
            r['installation']['original']['type'],
            r['installation']['original']['name'],
            r['installation']['original']['tag'],
            r['installation']['original']['xlated_bytes'])) if phase == 'post_rejit' else {}
        phases[phase] = dict(rows=rows, named_groups=list(named.values()),
            tagged_groups=list(tagged.values()), calls=calls, time_ns=elapsed,
            ns_per_call=elapsed/calls if calls else None)
    return dict(run=run, app=app, source=str(path), log=str(log),
        status=data['status'], error=data['error'], samples=suite['samples'],
        workload_seconds=suite['workload_seconds'], phases=phases,
        installs=list(installs.values()), replacements=loads['replacements'],
        load_errors=loads['errors'], unfinished_loads=loads['unfinished'],
        native_rows_without_install_receipt=unmatched)


def comparisons(a, b, kind):
    before, after = ({tuple(g['key']): g for g in c['phases']['post_rejit'][kind]}
                     for c in (a, b))
    result = []
    for key in sorted(before.keys() | after.keys()):
        old, new = before.get(key), after.get(key)
        delta = new['ns_per_call']-old['ns_per_call'] if (
            old and new and old['calls'] and new['calls']) else None
        # A contribution change also includes the changed invocation mix.
        contribution = ((new['aggregate_contribution_ns'] if new else 0) -
                        (old['aggregate_contribution_ns'] if old else 0))
        result.append(dict(key=list(key), run8=old, run9=new,
            ns_per_call_change=delta, contribution_change_ns=contribution))
    return sorted(result, key=lambda g: g['contribution_change_ns'], reverse=True)


def main():
    os.sched_setaffinity(0, {16, 18})
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        scope='Coordinator04:19Z resume: existing ARM run8/run9 stats-on records, no image/build/benchmark change.',
        limits=[
            'All program rows and zero counts retained; no minimum-count admission filter.',
            'Native original tag/type/name/xlated size matches bytecode groups, not map contents or attachment identity.',
            'Baseline name groups may combine truncated names; baseline has no matching original-tag log.',
            'Contribution changes include invocation mix; per-call changes and raw counts remain separate.',
            'Installed bytes_jited is a kernel length, not a machine-code capture.'], apps={})
    for app, host in [('cilium__agent', 'spark-9773'), ('tracee__monitor', 'spark-d5fe'),
                      ('bcc__set', 'spark-9773')]:
        a, b = (case(run, host, app) for run in (8, 9))
        tagged = comparisons(a, b, 'tagged_groups')
        named = comparisons(a, b, 'named_groups')
        report['apps'][app] = dict(run8=a, run9=b, native_tag_comparison=tagged,
                                   native_name_comparison=named)
        print(app, 'native', a['phases']['post_rejit']['ns_per_call'],
              b['phases']['post_rejit']['ns_per_call'],
              'unmatched', len(a['native_rows_without_install_receipt']),
              len(b['native_rows_without_install_receipt']))
        for group in tagged[:10]:
            old, new = group['run8'], group['run9']
            print(group['key'], 'ns', old['ns_per_call'] if old else None,
                  new['ns_per_call'] if new else None, 'contribution', group['contribution_change_ns'],
                  'calls', old['calls'] if old else None, new['calls'] if new else None,
                  'bytes', sorted({r['bytes_jited'] for r in old['rows']}) if old else None,
                  sorted({r['bytes_jited'] for r in new['rows']}) if new else None)
    (HERE / 'comparison.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
