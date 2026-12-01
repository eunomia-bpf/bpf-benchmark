#!/usr/bin/env python3
"""Per May/June arm64 run and app (BCC, Cilium, Katran, OTel, Tetragon): per-call numbers, the commit that first holds the
run's results, and whether vendor/bpf in that commit is the tree of bd6fae74be. Usage: runs_table.py OUT.tsv"""
import csv, subprocess, sys
R = '/workspaces/repository'
def g(*a): return subprocess.check_output(['git', '-C', R, *a], text=True).strip()
ref = g('rev-parse', 'bd6fae74be:vendor/bpf')
apps = {'BCC', 'Cilium', 'Katran', 'OTel', 'Tetragon'}
rows = ['run\tapp\tebpf_ns\tnative_ns\tper_call\tcommit_with_run_results\tcommit_date\tvendor_bpf_equals_bd6fae74be']
cache = {}
for r in csv.DictReader(open(f'{R}/kprog/results/timing-history-20261127/all-runs.tsv'), delimiter='\t'):
    run = r['run']
    if r['app'] not in apps or not (run.startswith(('arm64_qemu_corpus_recorded_2026052', 'arm64_qemu_corpus_recorded_2026053', 'arm64_qemu_corpus_recorded_202606')) or run.startswith('aws_arm64_corpus_202606')): continue
    if run not in cache:
        c = g('log', '--diff-filter=A', '--format=%h %ad', '--date=short', '-1', '--', f'corpus/results/{run}/metadata.json').split()
        cache[run] = (c[0], c[1], str(g('rev-parse', f'{c[0]}:vendor/bpf') == ref)) if c else ('-', '-', '-')
    rows.append('\t'.join([run, r['app'], r['ebpf_ns'], r['native_ns'], r['ratio'], *cache[run]]))
open(sys.argv[1], 'w').write('\n'.join(rows) + '\n'); print(len(rows) - 1)
