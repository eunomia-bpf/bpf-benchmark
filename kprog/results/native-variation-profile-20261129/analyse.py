"""Resolve retained guest PMU samples, with explicit warmup and measurement limits."""
from pathlib import Path
import bisect
import collections
import datetime
import importlib.util
import json
import os
import re
import subprocess

ROOT = Path('/workspaces/repository')
HERE = Path(__file__).resolve().parent
OUT = HERE / 'tetragon-work-fixed'
PERF = '/workspaces/.agent-state/kprog-ck/perf-tool/perf'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def kernel_table(path):
    groups = collections.defaultdict(dict)
    all_symbols = {}
    for line in path.read_text().splitlines():
        address, typ, name, *owner = line.split()
        value = int(address, 16)
        all_symbols[name] = value
        if typ not in 'tTwW' or name.startswith('bpf_prog_'):
            continue
        groups[owner[0] if owner else 'core'][value] = name
    return dict(groups={name: (sorted(rows), rows) for name, rows in groups.items()},
                text_start=all_symbols['_stext'], text_end=all_symbols['_etext'])


def captured_code(phase):
    rows = []
    folder = OUT / 'observations' / phase / 'progs'
    for path in sorted(folder.glob('*.funcs.txt')):
        match = re.fullmatch(r'prog-(\d+)-(.*)\.funcs.txt', path.name)
        if not match:
            raise ValueError(('Unrecognized captured filename', path))
        ident, name = int(match[1]), match[2]
        for index, line in enumerate(path.read_text().splitlines()):
            address, size = line.split()
            rows.append(dict(start=int(address, 16), end=int(address, 16) + int(size),
                label=f'bpf:{ident}:{name}:func{index}', id=ident, source=str(path)))
    return rows


def index(rows):
    rows = sorted(rows, key=lambda row: row['start'])
    return rows, [r['start'] for r in rows], max((r['end'] - r['start'] for r in rows), default=0)


def containing(table, ip, guest_time):
    rows, starts, span = table
    lo, hi = bisect.bisect_right(starts, ip - span), bisect.bisect_right(starts, ip)
    matches = [r for r in rows[lo:hi] if ip < r['end'] and
               ('born' not in r or r['born'] <= guest_time)]
    if not matches:
        return None
    return max(matches, key=lambda row: row['born'] if 'born' in row else 0)


def resolve(phase, ip, guest_time, tables, code, native):
    if ip < 0xffff800000000000:
        return '[guest-user]', 0
    if phase == 'post_rejit':
        row = containing(native, ip, guest_time)
        if row is not None:
            return row['label'], ip - row['start']
    row = containing(code[phase], ip, guest_time)
    if row is not None:
        return row['label'], ip - row['start']
    table = tables[phase]
    for owner, (keys, names) in table['groups'].items():
        if not keys or (owner == 'core' and not table['text_start'] <= ip < table['text_end']):
            continue
        if owner != 'core' and not keys[0] <= ip < keys[-1]:
            continue
        position = bisect.bisect_right(keys, ip) - 1
        if position >= 0:
            return f'{owner}:{names[keys[position]]}', ip - keys[position]
    return '[unresolved-kernel-or-module]', ip


def main():
    os.sched_setaffinity(0, {16, 18})
    controller = json.loads((OUT / 'controller.json').read_text())
    if controller['status'] != 'complete':
        raise ValueError('PMU recorder has not finished')
    observer = json.loads((OUT / 'observations/observer.json').read_text())
    reader = module('profile_case_reader', ROOT / 'kprog/results/x86-run28-29-regressions-20261129/compare.py')
    run = Path(controller['run'])
    case = reader.case('b26-profile', 'tetragon/observer', str(run.relative_to(ROOT)))
    app = json.loads(Path(case['source']).read_text())
    lines = Path(case['log']).read_text().splitlines()
    native = []
    captured = {phase: captured_code(phase) for phase in ('baseline', 'post_rejit')}
    captured_ids = {r['id'] for r in captured['post_rejit']}
    for receipt in case['installs']:
        record, original = receipt['native'], receipt['original']
        line = lines[record['line'] - 1]
        match = re.search(r'nr_jited_ksyms=(\d+) ksym0=(0x[0-9a-f]+)', line)
        if not match or int(match[1]) != 1:
            raise ValueError(('Unsupported native function address record', line))
        start = int(match[2], 16)
        native.append(dict(start=start, end=start + record['jited_bytes'], born=record['seconds'],
            label=f'native:{record["id"]}:{original["name"]}:{original["tag"]}',
            id=record['id'], original=original, captured_code=record['id'] in captured_ids))
    tables = {ph: kernel_table(OUT / 'observations' / ph / 'kallsyms.txt') for ph in captured}
    code = {ph: index(rows) for ph, rows in captured.items()}
    native_index = index(native)
    windows = {}
    for phase in ('baseline', 'post_rejit'):
        text = (run / 'details/shim-logs' / f'tetragon__observer.{phase}.log').read_text()
        times = {}
        for event in ('start', 'finish'):
            matches = re.findall(r'^\[([\d.]+) .*cmd=measure_' + event + r'\b', text, re.M)
            if len(matches) != 1:
                raise ValueError(('Unexpected measure command count', phase, event, matches))
            times[event] = float(matches[0])
        duration = sum(w['duration_s'] for w in app[phase]['workloads'])
        snap = observer['phases'][phase]
        windows[phase] = dict(request=[times['start'], times['finish']],
            inferred_worker=[times['finish'] - duration, times['finish']],
            capture=[snap['started']['monotonic'], snap['ended']['monotonic']],
            raw_workload_duration=duration)
    host_offset = controller['host_clock']['realtime'] - controller['host_clock']['monotonic']
    guest_offset = observer['started']['realtime'] - observer['started']['monotonic']
    pattern = re.compile(r'^\d+ (\d+) \S+ \[\S+\]: PERF_RECORD_SAMPLE\(IP, 0x([45])\): '
                         r'(\d+)/(\d+): 0x([0-9a-f]+) period: (\d+)')
    samples = collections.defaultdict(collections.Counter)
    periods = collections.defaultdict(collections.Counter)
    offsets = collections.defaultdict(collections.Counter)
    pid_counts = collections.Counter()
    parsed = 0
    examples = []
    raw = Path(controller['raw']) / 'host-perf.data'
    command = [PERF, 'report', '-D', '-i', str(raw)]
    with (HERE / 'perf-report.stderr').open('x') as error:
        proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=error, text=True)
        for line in proc.stdout:
            match = pattern.match(line)
            if not match:
                if 'PERF_RECORD_SAMPLE(IP, 0x4)' in line or 'PERF_RECORD_SAMPLE(IP, 0x5)' in line:
                    raise ValueError(('Unparsed guest sample', line))
                continue
            if len(examples) < 2:
                examples.append(line.strip())
            parsed += 1
            guest_time = int(match[1]) / 1e9 + host_offset - guest_offset
            pid, ip, period = int(match[3]), int(match[5], 16), int(match[6])
            pid_counts[pid] += 1
            for phase, kinds in windows.items():
                for kind in ('request', 'inferred_worker', 'capture'):
                    low, high = kinds[kind]
                    if low <= guest_time < high:
                        name, offset = resolve(phase, ip, guest_time, tables, code, native_index)
                        samples[phase, kind, pid][name] += 1
                        periods[phase, kind, pid][name] += period
                        if name.startswith('native:'):
                            offsets[phase, kind, pid, name][offset] += period
        proc.stdout.close()
        rc = proc.wait()
    if rc:
        raise RuntimeError(('perf report failed', rc))
    result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        source_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        controller=controller, observer=observer, windows=windows, native_programs=native,
        captured_code_counts={ph: len(rows) for ph, rows in captured.items()},
        case=case, perf_command=command, perf_returncode=rc, parsed_guest_samples=parsed,
        host_pid_sample_counts=dict(pid_counts), sample_header_examples=examples,
        clock_offsets=dict(host_realtime_minus_monotonic=host_offset,
                           guest_realtime_minus_monotonic=guest_offset), profiles=[],
        limits=['CPU16-19 E-core diagnostic, not the three P-core timing runs or their reproduction.',
                'Snapshots started before measure_start requests: these capture warmup, not the later measured workers.',
                'Worker window is inferred from raw duration and finish-request time; callback and IPC overhead are not separately timestamped.',
                'Guest clock alignment follows recorded realtime/monotonic pairs; scheduler delay and clock drift remain possible.',
                'Late native address bounds come from load receipts, not captured instruction bytes; code presence is explicit per program.',
                'Kernel/module resolution uses captured function symbols; offsets include padding/skid and unknown symbols remain unresolved.',
                'All guest PIDs and raw counter rows retained; no minimum count or sample filter.',
                'Flat kernel samples are not automatically BPF costs; helper callers are not established by this report.',
                'No production, flags, kernel, image, benchmark or paper change; no source cause inferred from samples alone.'])
    for key in sorted(samples):
        phase, kind, pid = key
        cs, ps = samples[key], periods[key]
        result['profiles'].append(dict(phase=phase, window_kind=kind, host_pid=pid,
            sample_count=sum(cs.values()), period_sum=sum(ps.values()),
            symbols=[dict(symbol=name, samples=cs[name], period_sum=ps[name],
                hot_offsets=list(offsets[phase, kind, pid, name].most_common(30)))
                for name in sorted(cs, key=lambda n: ps[n], reverse=True)]))
    with (HERE / 'pmu-analysis.json').open('x') as stream:
        stream.write(json.dumps(result, indent=2) + '\n')
    print('Guest samples', parsed, 'PIDs', dict(pid_counts), 'windows', windows)
    for row in result['profiles']:
        if row['window_kind'] == 'inferred_worker':
            print(row['phase'], row['host_pid'], 'samples', row['sample_count'],
                  [(x['symbol'], x['samples']) for x in row['symbols'][:12]])


if __name__ == '__main__':
    main()
