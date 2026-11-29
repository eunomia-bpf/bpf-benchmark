"""Report kernel code lengths from the archived, unchanged six-app checks."""
from pathlib import Path
import datetime
import json
import os
import re
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
DATA = ROOT / 'kprog/results/native-local-data-20261128'
os.sched_setaffinity(0, {16, 18})


def x86_logs(names):
    parts = sorted((DATA / 'retry-closed').glob('check.tar.zst.part-*'))
    cat = subprocess.Popen(['cat', *map(str, parts)], stdout=subprocess.PIPE)
    decoder = subprocess.Popen(['zstd', '-dc'], stdin=cat.stdout,
                               stdout=subprocess.PIPE)
    cat.stdout.close()
    found = {}
    with tarfile.open(fileobj=decoder.stdout, mode='r|') as archive:
        for member in archive:
            if member.name in names:
                found[member.name] = archive.extractfile(member).read().decode()
    while decoder.stdout.read(1 << 20):
        pass
    decoder.stdout.close()
    statuses = [decoder.wait(), cat.wait()]
    if any(statuses):
        raise RuntimeError('Cannot decode the published x86 raw archive')
    if set(found) != set(names):
        raise RuntimeError(('Missing x86 logs', set(names) - set(found)))
    return found


INFO = re.compile(
    r'^\[(\d+\.\d+) pid=(\d+) tid=(\d+)\] native-loader jit-info '
    r'(original|native) fd=(\d+) id=(\d+) type=(\d+) name=(\S*) '
    r'tag=(\S+) jited_len=(\d+) xlated_len=(\d+) nr_jited_ksyms=(\d+)')
REPLACED = re.compile(
    r'^\[(\d+\.\d+) pid=(\d+) tid=(\d+)\] native-loader replaced '
    r'prog=(\S*) original_fd=(\d+) native_fd=(\d+) ')


def paired_lengths(text):
    pending = {}
    pairs = []
    for number, line in enumerate(text.splitlines(), 1):
        match = INFO.match(line)
        if match:
            time, pid, tid, kind, fd, ident, typ, name, tag, length, xlated, funcs = match.groups()
            pending.setdefault((pid, tid), {})[kind] = dict(
                line=number, monotonic_seconds=float(time), fd=int(fd), id=int(ident),
                type=int(typ), name=name, jited_bytes=int(length),
                xlated_bytes=int(xlated), jited_functions=int(funcs))
        match = REPLACED.match(line)
        if match:
            time, pid, tid, name, original_fd, native_fd = match.groups()
            records = pending.pop((pid, tid))
            original, native = records['original'], records['native']
            if original['fd'] != int(original_fd) or native['fd'] != int(native_fd):
                raise RuntimeError(('Mismatched replacement descriptors', number, records))
            pairs.append(dict(replacement_line=number, monotonic_seconds=float(time),
                              pid=int(pid), tid=int(tid), program=name,
                              original=original, native=native))
    if len({p['native']['id'] for p in pairs}) != len(pairs):
        raise RuntimeError('Repeated native ID in a single application boot')
    return pairs


def row(arch, app, image, status, member, text, expected):
    pairs = paired_lengths(text)
    if len(pairs) != expected:
        raise RuntimeError(('Replacement count differs from terminal ledger', app, len(pairs), expected))
    jit = sum(p['original']['jited_bytes'] for p in pairs)
    native = sum(p['native']['jited_bytes'] for p in pairs)
    return dict(architecture=arch, app=app, image=image, app_status=status,
                log_member=member, paired_loads=len(pairs), jit_bytes=jit,
                native_bytes=native, native_over_jit=native / jit,
                native_percent_of_jit=100 * native / jit, pairs=pairs)


def main():
    x86 = json.loads((DATA / 'retry-final-20261128T2245Z.json').read_text())
    members = {app['run'] + '/details/shim-logs/' + app['app'].replace('/', '__') +
               '.post_rejit.log' for app in x86['applications']}
    logs = x86_logs(members)
    rows = []
    for app in x86['applications']:
        member = app['run'] + '/details/shim-logs/' + app['app'].replace('/', '__') + '.post_rejit.log'
        rows.append(row('x86_64', app['app'], x86['image'], app['app_status'],
                        member, logs[member], app['native_replacements']))
    arm = json.loads((DATA / 'arm-final-result.json').read_text())
    archives = dict(zip([a['app'] for a in arm['cases']], [
        'arm-otel-raw.tar.gz', 'arm-bcc-raw.tar.gz',
        'arm-cilium-failure/raw-records.tar.gz', 'arm-tetragon-raw.tar.gz',
        'arm-tracee-raw.tar.gz', 'arm-katran-raw.tar.gz']))
    for app in arm['cases']:
        member = str(Path(app['native']['log']).relative_to(ROOT))
        with tarfile.open(DATA / archives[app['app']], 'r:gz') as archive:
            text = archive.extractfile(member).read().decode()
        result = row('aarch64', app['app'], arm['image'], app['app_status'],
                     member, text, app['native']['installed'])
        result['archive'] = str((DATA / archives[app['app']]).relative_to(ROOT))
        rows.append(result)
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  source_revision=subprocess.check_output(
                      ['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                  definition='Sum BPF_OBJ_GET_INFO_BY_FD jited_prog_len for every completed '
                  'original/native replacement pair in each post-phase load log. Pair by '
                  'PID/TID and verified original/native descriptors; no name or activity filter. '
                  'Counts loaded program instances, including repeated code; not unique-code '
                  'deduplication or ELF/file size. The kernel sums JIT subprogram lengths.',
                  scope='Existing frozen functional-check evidence only. ARM Cilium is partial '
                  'startup with an application error; ARM Tracee has zero measured BPF calls. '
                  'Load counts do not imply equal workload or functional coverage. No tuning, '
                  'byte trimming, new run, image change or runtime gate.', rows=rows)
    (HERE / 'sizes.json').write_text(json.dumps(report, indent=2) + '\n')
    lines = [
        'Kernel-reported code size from the completed frozen checks on x86 image',
        '`4ac11a36f634` and ARM image `43f4b317480f`. The table sums every completed',
        'original/native replacement pair in each application startup. Each pair',
        'uses the original eBPF JIT compiled in that same native startup, paired',
        'by process/thread and descriptors. No activity or program-name filter is',
        'applied. Repeated program instances count separately.',
        '',
        '| Architecture | App | Paired loads | JIT bytes | Native bytes | Native / JIT |',
        '|---|---|---:|---:|---:|---:|',
    ]
    for item in rows:
        lines.append(f'| {item["architecture"]} | {item["app"]} | {item["paired_loads"]} | '
                     f'{item["jit_bytes"]:,} | {item["native_bytes"]:,} | '
                     f'{item["native_percent_of_jit"]:.2f}% |')
    lines += [
        '',
        'The operator\'s half-code-size reference corresponds to 50% in the last',
        'column. These are measurements, not a new acceptance threshold or tuning',
        'result. ARM Cilium has only its completed startup loads and no native',
        'workload result; ARM Tracee records zero BPF calls in both measurement',
        'windows. Program sets differ between architectures and startup states;',
        'do not infer cross-architecture parity from the totals.',
        '',
        '`jited_prog_len` is in-memory executable program length, including JIT',
        'subprograms, not ELF/debug data, maps, compiler binaries or allocation',
        'padding. See `vendor/linux-framework/kernel/bpf/syscall.c:5114` and',
        '`bpfopt/shim/shim_native_loader.h:219`. Full per-load records, line numbers',
        'and source log members are in `sizes.json`; raw logs remain in the',
        'published original archives. `measure.py` reads those archives in place.',
        '',
    ]
    (HERE / 'README.md').write_text('\n'.join(lines))
    for item in rows:
        print(item['architecture'], item['app'], item['paired_loads'],
              item['jit_bytes'], item['native_bytes'],
              f'{item["native_percent_of_jit"]:.2f}%')


if __name__ == '__main__':
    main()
