#!/usr/bin/env python3
"""Per May/June arm64 run and app (BCC, Cilium, Katran, OTel, Tetragon): per-call numbers, the first commit (from 9f3855f6fa on) that holds the
run's results, and whether vendor/bpf in that commit is the tree of bd6fae74be. Usage: runs_table.py OUT.tsv"""
import csv, subprocess, sys
R = '/workspaces/repository'
def g(*a): return subprocess.check_output(['git', '-C', R, *a], text=True).strip()
ref = g('rev-parse', 'bd6fae74be:vendor/bpf')
apps = {'BCC', 'Cilium', 'Katran', 'OTel', 'Tetragon'}
rows = ['run\tapp\tebpf_ns\tnative_ns\tper_call\tcommit_with_run_results\tcommit_date\tvendor_bpf_equals_bd6fae74be']
# commits from 9f3855f6fa (2026-05-28) on, oldest first; the run is looked up under its name at the time (the qemu runs
# carried 19700101 in the id until the 2026-10 rename)
cands = g('rev-list', '--reverse', '--first-parent', '9f3855f6fa..577429b920').split()
def has(c, path): return subprocess.run(['git', '-C', R, 'cat-file', '-e', f'{c}:{path}'], capture_output=True).returncode == 0
def first_commit(run):
    names = [run] + ([run.replace('recorded_20260529_vmclock_', '19700101_').replace('recorded_20260530_vmclock_', '19700101_')] if 'recorded' in run else [])
    for c in cands:
        if any(has(c, f'corpus/results/{n}/metadata.json') or has(c, f'corpus/results/aborted/{n}/metadata.json') for n in names): return c
    return None
cache = {}
for r in csv.DictReader(open(f'{R}/kprog/results/timing-history-20261127/all-runs.tsv'), delimiter='\t'):
    run = r['run']
    if r['app'] not in apps or not (run.startswith(('arm64_qemu_corpus_recorded_2026052', 'arm64_qemu_corpus_recorded_2026053', 'arm64_qemu_corpus_recorded_202606')) or run.startswith('aws_arm64_corpus_202606')): continue
    if run not in cache:
        c = first_commit(run)
        cache[run] = (c[:10], g('log', '-1', '--format=%ad', '--date=short', c), str(g('rev-parse', f'{c}:vendor/bpf') == ref)) if c else ('-', '-', '-')
    rows.append('\t'.join([run, r['app'], r['ebpf_ns'], r['native_ns'], r['ratio'], *cache[run]]))
open(sys.argv[1], 'w').write('\n'.join(rows) + '\n'); print(len(rows) - 1)
