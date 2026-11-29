"""Read retained Spark Cilium load intervals and match counters by original BPF tag."""
from pathlib import Path
import datetime
import importlib.util
import json
import os
import re
import statistics
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('cilium_retained_loads', HERE / 'review.py')
loader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(loader)
INFO = re.compile(r'native-loader jit-info (original|native) fd=(\d+) id=(\d+) type=(\d+) '
                  r'name=(\S*) tag=(\S+) jited_len=(\d+) xlated_len=(\d+)')
STAMP = re.compile(r'^\[([\d.]+) pid=(\d+) tid=(\d+)\] (.*)$')


def info(record):
    m = INFO.match(record['message'])
    if not m:
        raise ValueError(('Unrecognized JIT information', record))
    kind, fd, ident, typ, name, tag, jited, xlated = m.groups()
    return dict(kind=kind, fd=int(fd), id=int(ident), type=int(typ), name=name,
                tag=tag, jited_bytes=int(jited), xlated_bytes=int(xlated),
                line=record['line'], seconds=record['seconds'])


def case(path, run):
    app = json.loads(path.read_text())
    folder = path.parents[2]
    suite = json.loads((folder / 'details/result.json').read_text())
    log = folder / 'details/shim-logs/cilium__agent.post_rejit.log'
    text = log.read_text()
    calls = loader.calls(text)
    pairs = []
    for call in calls['completed']:
        if 'replacement_line' in call:
            original, native = info(call['original_info']), info(call['native_info'])
            if native['id'] != call['kernel_prog_id'] or native['fd'] != call['fd']:
                raise ValueError(('Replacement/return identity mismatch', call))
            pairs.append(dict(load=call, original=original, native=native))
    unreturned = [r for r in calls['unfinished'] if 'replacement_line' in r]
    if len(pairs)+len(unreturned) != calls['replacements'] or len({p['native']['id'] for p in pairs}) != len(pairs):
        raise ValueError('Completed replacement ledger differs from native identities')
    events = []
    for number, line in enumerate(text.splitlines(), 1):
        m = STAMP.match(line)
        if m and ('cmd=measure_' in m[4] or 'cmd=list_progs' in m[4]):
            events.append(dict(line=number, seconds=float(m[1]), pid=int(m[2]), message=m[4]))
    starts = [e for e in events if 'cmd=measure_start' in e['message']]
    finishes = [e for e in events if 'cmd=measure_finish' in e['message']]
    if len(starts) != 1 or len(finishes) != 1:
        raise ValueError(('Measurement command count', log, starts, finishes))
    start, finish = starts[0]['seconds'], finishes[0]['seconds']
    measured = (app['post_rejit'] or {}).get('bpf', {})
    by_id = {p['native']['id']: p for p in pairs}
    groups = {}
    for pair in pairs:
        original, native, load = pair['original'], pair['native'], pair['load']
        key = (original['type'], original['name'], original['tag'], original['xlated_bytes'])
        group = groups.setdefault(key, dict(type=key[0], name=key[1], original_tag=key[2],
            original_xlated_bytes=key[3], native_ids=[], observed_native_ids=[],
            original_jited_bytes=[], native_jited_bytes=[], inclusive_load_seconds=[],
            run_cnt_delta=0, run_time_ns_delta=0))
        group['native_ids'].append(native['id'])
        group['original_jited_bytes'].append(original['jited_bytes'])
        group['native_jited_bytes'].append(native['jited_bytes'])
        group['inclusive_load_seconds'].append(load['inclusive_seconds'])
        counter = measured.get(str(native['id']))
        if counter is not None:
            group['observed_native_ids'].append(native['id'])
            group['run_cnt_delta'] += counter['run_cnt_delta']
            group['run_time_ns_delta'] += counter['run_time_ns_delta']
    for g in groups.values():
        g['ns_per_call'] = g['run_time_ns_delta']/g['run_cnt_delta'] if g['run_cnt_delta'] else None
        g['median_inclusive_load_seconds'] = statistics.median(g['inclusive_load_seconds'])
    intervals = [(p['load']['start_seconds'], p['load']['end_seconds']) for p in pairs]
    before = [p for p in pairs if p['load']['end_seconds'] <= start]
    overlap = [p for p in pairs if p['load']['start_seconds'] < finish and p['load']['end_seconds'] > start]
    after = [p for p in pairs if p['load']['start_seconds'] >= finish]
    first = min(pairs, key=lambda p: p['load']['start_seconds'])
    return dict(run=run, source=str(path), log=str(log), app_status=app['status'],
                app_error=app['error'], stats=suite['bpf_stats'], samples=suite['samples'],
                workload_seconds=suite['workload_seconds'], warmups=suite['warmups'],
                baseline_programs=app['baseline']['bpf'], post_programs=measured,
                captured_calls=calls, installed_pairs=pairs, tag_groups=list(groups.values()),
                unreturned_replacements=unreturned,
                installed_load_union=loader.interval_union(intervals),
                first_installed_pair=first,
                inclusive_load_range_seconds=[min(b-a for a, b in intervals), max(b-a for a, b in intervals)],
                median_inclusive_load_seconds=statistics.median(b-a for a, b in intervals),
                measurement_start_request=starts[0], measurement_finish_request=finishes[0],
                last_list_request_before_start=next(e for e in reversed(events)
                    if 'cmd=list_progs' in e['message'] and e['seconds'] <= start),
                completed_before_measure_request=len(before),
                overlap_measure_command_interval=len(overlap),
                start_after_measure_finish_request=len(after),
                union_before_measure_request=loader.interval_union([
                    (p['load']['start_seconds'], p['load']['end_seconds']) for p in before]),
                active_post_without_install_receipt=[p for p in measured.values()
                    if p['run_cnt_delta'] and p['id'] not in by_id])


def key(group):
    return (group['type'], group['name'], group['original_tag'], group['original_xlated_bytes'])


def main():
    os.sched_setaffinity(0, {16, 18})
    cases = []
    for run in (8, 9):
        folder = Path(f'/workspaces/kprog-raw/arm64-spark-run{run}/spark-9773/root/workspaces/repository/corpus/results')
        paths = sorted(folder.glob('*/details/apps/cilium__agent.json'))
        if len(paths) != 2:
            raise ValueError(('Expected two retained Cilium stats segments', run, paths))
        cases.extend(case(p, run) for p in paths)
    old = next(c for c in cases if c['run'] == 8 and c['stats'])
    new = next(c for c in cases if c['run'] == 9 and c['stats'])
    before, after = ({key(g): g for g in c['tag_groups']} for c in (old, new))
    comparison = []
    for k in sorted(before.keys() | after.keys()):
        a, b = before.get(k), after.get(k)
        delta = b['ns_per_call']-a['ns_per_call'] if (
            a and b and a['ns_per_call'] is not None and b['ns_per_call'] is not None) else None
        comparison.append(dict(type=k[0], name=k[1], original_tag=k[2], original_xlated_bytes=k[3],
                               run8=a, run9=b, native_ns_per_call_change=delta))
    tcg = json.loads((HERE / 'review.json').read_text())['ordinary_tcg']
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                  scope='Retained Spark KVM run8/run9 plus published ordinary TCG comparison; no new build/guest/setting change.',
                  run9_image='43f4b317480f', cases=cases, native_tag_comparison=comparison,
                  tcg_reference=dict(source='review.json', image=tcg['image'], status=tcg['app_status'],
                    first_installed=next(r for r in tcg['native']['completed'] if 'replacement_line' in r),
                    installed_union=tcg['native']['completed_replacement_union']),
                  limits=[
                      'Intercepted load duration combines original kernel verification/JIT, context/maps, native compiler queue/compile/link, upload and stub load.',
                      'Measurement socket records are command entry times, including any later wait; overlaps refer to command intervals, not exact worker boundaries.',
                      'Warmup and program reloading remain in the captured timeline; all completed loads and unfinished calls remain recorded.',
                      'Original BPF tag/type/name/xlated size identify an instruction group, not its map contents, runtime context, native symbol or policy parity.',
                      'Repeated tag instances are grouped with their native IDs retained. Kernel names can be truncated, so distinct tags stay separate.',
                      'All counters and unmatched groups remain; zero-count groups have null ns_per_call rather than an admission filter.',
                      'Different TCG/KVM duration, acceleration and runtime circumstances remain separate from compiler/linker causality.',
                      'Detailed phase diagnostics from ce804e2e2 are source-only pending an explicitly released image; these older records contain inclusive load intervals.'])
    (HERE / 'spark-run8-9.json').write_text(json.dumps(report, indent=2)+'\n')
    for c in cases:
        print(json.dumps(dict(run=c['run'], stats=c['stats'], status=c['app_status'],
            replacements=len(c['installed_pairs']), first_load_seconds=c['first_installed_pair']['load']['inclusive_seconds'],
            union_seconds=c['installed_load_union']['seconds'], median=c['median_inclusive_load_seconds'],
            load_range=c['inclusive_load_range_seconds'], before=c['completed_before_measure_request'],
            overlap=c['overlap_measure_command_interval'], after=c['start_after_measure_finish_request'],
            native_load_errors=len(c['captured_calls']['errors']),
            active_unmatched=len(c['active_post_without_install_receipt']))))
    ranked = sorted((c for c in comparison if c['native_ns_per_call_change'] is not None),
                    key=lambda c: c['run9']['run_time_ns_delta'], reverse=True)
    for c in ranked[:12]:
        print(c['name'], c['original_tag'], c['run8']['ns_per_call'], c['run9']['ns_per_call'],
              'calls', c['run8']['run_cnt_delta'], c['run9']['run_cnt_delta'],
              'bytes', sorted(set(c['run8']['native_jited_bytes'])), sorted(set(c['run9']['native_jited_bytes'])))


if __name__ == '__main__':
    main()
