#!/usr/bin/env python3
"""Record retained request classifications and check native instruction anchors."""
import csv
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path('/workspaces/repository')
RAW = Path('/workspaces/kprog-raw/xrest7')
TOOLS = Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
OUT = ROOT / 'kprog/results/verify-tasks/xrest7'

def run(*args):
    return subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, text=True)

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def load(path):
    return json.loads(Path(path).read_text())

records = {r['post']: r for r in load('/workspaces/kprog-raw/xrest1/records.json')}
indexed = {p: [] for p in records}
with Path('/workspaces/kprog-raw/coordinator/vindex.tsv').open() as stream:
    for row in csv.DictReader(stream, delimiter='\t'):
        post = 'post-' + row['request'].split('-post-')[-1]
        if post in indexed and row['verdict'] in ('accepted', 'refused'):
            indexed[post].append(row)

signed = {
    'post-2kO4j3': (0x16b3, 0x16b6, 0x16b9, 0x1723, 0x1727),
    'post-BGAWas': (0xf18, 0xf1b, 0xf1e, 0xf88, 0xf8c),
    'post-ZnDwkv': (0x13f8, 0x13fb, 0x13fe, 0x1468, 0x146c),
    'post-ymB6y0': (0x109d, 0x10a0, 0x10a3, 0x110d, 0x1111),
}
tables = {'post-GZE1UT', 'post-Gx7hFK', 'post-ei9IjK', 'post-fQC7PG', 'post-i1uoaS', 'post-y674rb'}
focused = set(signed) | {'post-Odott1', 'post-8wjan3', 'post-JnbpzZ'}
prior_native = {r['request']: r for r in csv.DictReader((ROOT/'kprog/results/verify-tasks/xrange16/programs.tsv').open(), delimiter='\t')}
evidence = []
for post, rec in records.items():
    accepted = [r for r in indexed[post] if r['verdict'] == 'accepted']
    retained = (accepted or indexed[post])[-1]
    item = {'request': post, 'application': rec['app'], 'verdict': retained['verdict'],
            'retained': retained, 'new_generations': 0, 'new_loads': 0}
    if accepted:
        item.update(classification='retained acceptance', evidence='existing indexed acceptance; no regeneration, comparison or load')
        evidence.append(item)
        continue
    context = RAW / (post + '.context.json')
    generation_path = Path(retained['object']).parent/'gen.json'
    if generation_path.exists():
        generation = load(generation_path)
        item['retained_generation_identity'] = {k: generation[k] for k in ('source_commit','source_commit_end','source_diff','source_content','source_identity_history') if k in generation}
    if not item.get('retained_generation_identity', {}).get('source_commit'):
        item['retained_generation_evidence'] = 'xrest6/instruction-evidence.json' if rec['app'] == 'cilium' else 'original indexed task receipt'
    context.write_text(json.dumps(json.loads(retained['context']), indent=2) + '\n')
    lookup = run(sys.executable, str(TOOLS/'vindex.py'), 'lookup', retained['object'], str(context))
    assert lookup.returncode == 0, (post, lookup.stderr)
    item['lookup'] = json.loads(lookup.stdout)
    assert item['lookup']['verdict'] == 'refused'
    vlog = run(sys.executable, str(TOOLS/'vlog.py'), retained['log'])
    assert vlog.returncode == 0
    (RAW/(post+'.vlog.txt')).write_text(vlog.stdout)
    item['vlog'] = vlog.stdout.strip().split('\t')
    if rec['app'] == 'cilium':
        item.update(classification='native division-fault contract', evidence='xrest6/instruction-evidence.json')
    elif post in tables:
        item.update(classification='native finite-table source boundary', evidence='xrest3/diagnosis.json')
    elif post in signed:
        item.update(classification='native signed fill-length contract', evidence='xrange16/README.md; signed upper cap supplies no nonnegative length')
    elif post == 'post-Odott1':
        item.update(classification='native division-fault contract', evidence='fresh ruby_procs byte divisor; nonzero contract not established')
    elif post == 'post-8wjan3':
        item.update(classification='native source boundary plus generated destination relation loss', evidence='xrange11/post-8wjan3.cause.md; xrange16/README.md')
    elif post == 'post-JnbpzZ':
        item.update(classification='native incoming-map string boundary', evidence='xrange16/README.md')
    elif post == 'post-jFjsww':
        item.update(classification='generated entry frame plus independent native string boundary', evidence='xrest4/result.md; xrest5/result.md; xrange16/README.md')
    else:
        raise AssertionError(post)
    if post in focused:
        old = load('/workspaces/kprog-raw/xrest1/instruction-evidence/'+post+'.json')
        proof = Path(rec['object']).with_name('trusted_x86.proof.o')
        item['native_proof'] = str(proof)
        item['native_proof_sha256'] = digest(proof)
        assert item['native_proof_sha256'] == old['proof_sha256']
        if post in prior_native:
            assert item['native_proof_sha256'] == prior_native[post]['proof_sha256']
        comparison = run(sys.executable, str(TOOLS/'bsame.py'), retained['object'], rec['object'])
        assert comparison.returncode == 0 and comparison.stdout.strip().split()[0] == 'same', (post, comparison.stdout)
        item['comparison'] = 'same retained B; no generation or load'
        text = run('objdump', '-d', '--no-show-raw-insn', '-M', 'intel', str(proof))
        assert text.returncode == 0
        native = {}
        for line in text.stdout.splitlines():
            match = re.match(r'^\s*([a-f0-9]+):\s+(.*)', line)
            if match:
                native[int(match[1], 16)] = match[2]
        if post in signed:
            a, cap, branch, count, call = signed[post]
            assert native[a] == 'add    ecx,0xfffffffe'
            assert native[cap] == 'cmp    ecx,0x6c'
            assert native[branch].startswith('jl ')
            assert native[count] == 'mov    edx,ecx'
            assert native[call].startswith('call ')
            item['native_instructions'] = {hex(i): native[i] for i in signed[post]}
        elif post == 'post-Odott1':
            assert native[0xa81] == 'movzx  esi,BYTE PTR [r15+0x23]'
            assert native[0xa95] == 'div    rsi'
            item['native_instructions'] = {hex(i): native[i] for i in (0xa81,0xa86,0xa89,0xa8d,0xa93,0xa95)}
        item['first_refusal'] = old['B']
        item['native_site'] = old['native']
        item['compared_xrest1_generation_commit'] = old['generated_commit']
        item['checker_state'] = old['checker_tail']
    evidence.append(item)

assert len(evidence) == 22
assert sum(r['verdict'] == 'accepted' for r in evidence) == 3
source_evidence = {}
for path, first, last in [
    ('vendor/repos/tracee/pkg/ebpf/c/common/network.h',391,407),
    ('vendor/repos/opentelemetry-ebpf-profiler/support/ebpf/ruby_tracer.ebpf.c',189,199),
]:
    p = ROOT/path
    source_evidence[path] = {'sha256': digest(p), 'lines': [{'line': n, 'text': s} for n,s in enumerate(p.read_text().splitlines(),1) if first <= n <= last]}
report = {'inspection_commit': run('git','-C',str(ROOT),'rev-parse','HEAD').stdout.strip(),
          'requests': evidence, 'source_evidence': source_evidence,
          'new_generations': 0, 'new_loads': 0, 'claims': 0, 'production_changes': 0,
          'completion': 'All 22 classified; no remaining refused request lacks a recorded native semantic obstruction or unestablished input contract.'}
(RAW/'classification.json').write_text(json.dumps(report, indent=2)+'\n')
(OUT/'classification.json').write_text(json.dumps(report, indent=2)+'\n')
fields = ['request','application','verdict','classification','first_refusal','native_site','evidence']
with (OUT/'programs.tsv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=fields, delimiter='\t', extrasaction='ignore')
    writer.writeheader()
    writer.writerows(evidence)
print('Classified22; retained accepted3/refused19; focused native identity checks7; canonical same7; refused indexed lookups19.')
print('Generations0; claims0; loads0; production changes0.')
