from pathlib import Path
import hashlib
import json
import subprocess

ROOT = Path('/workspaces/repository')
RAW = Path('/workspaces/kprog-raw/atetframe73')
OUT = RAW / 'receipt'
OUT.mkdir(exist_ok=True)

def run(*args):
    return subprocess.check_output(args, stdin=subprocess.DEVNULL, text=True).strip()

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

specs = [
    ('kprog/docs/design.md', [(130, 139), (769, 780)]),
    ('kprog/formal/KProgFormal/ClightRefinement/Arm64Registers.lean', [(5, 9), (21, 28)]),
    ('kprog/formal/KProgFormal/Reference/Provenance.lean', [(14, 30)]),
    ('kprog/formal/KProgFormal/ClightRefinement/Arm64PointerValueFrame.lean', [(98, 113)]),
    ('kprog/arm64/arm64_sim_local_bpf.h', [(131, 141), (398, 412), (2508, 2513), (2533, 2534)]),
    ('kprog/arm64/trusted_specializer.py', [(69, 76)]),
    ('vendor/linux-framework/kernel/bpf/arraymap.c', [(33, 46), (253, 262)]),
    ('vendor/linux-framework/kernel/bpf/syscall.c', [(577, 588)]),
    ('vendor/linux-framework/mm/percpu.c', [(1891, 1906)]),
    ('vendor/linux-framework/Documentation/arch/arm64/memory.rst', [(21, 24)]),
    ('vendor/linux-framework/arch/arm64/include/asm/memory.h', [(37, 45), (287, 309)]),
    ('vendor/linux-framework/include/linux/kasan-tags.h', [(5, 13)]),
]
manifest = []
extracts = []
for name, ranges in specs:
    p = ROOT / name
    lines = p.read_text().splitlines()
    manifest.append(dict(path=name, sha256=digest(p), ranges=ranges))
    for low, high in ranges:
        extracts.append(f'\n{name}:{low}-{high}')
        extracts.extend(f'{i}: {lines[i-1]}' for i in range(low, high+1))
(OUT / 'contract-excerpts.txt').write_text('\n'.join(extracts) + '\n')

base = Path('/workspaces/kprog-raw/atetframe63/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ')
prior = json.loads((ROOT / 'kprog/results/verify-tasks/atetframe71/instruction-evidence.json').read_text())
assert digest(base / 'trusted_arm64.proof.o') == prior['P_sha256']
assert digest(base / 'trusted_arm64.bpf.o') == prior['B_sha256']
context = json.loads((ROOT / 'kprog/results/verify-tasks/atetframe67/JJoagQ.context.json').read_text())
shape = next(m for m in context['maps'] if m['name'] == 'process_call_heap')
assert shape['value_size'] == 25632 and shape['map_type'] == 6
assert (prior['offset_interval'], prior['halfword_end_max']) == ([152, 6299], 6301)

offsets = range(152, 6300)
mask = (1 << 64) - 1
witnesses = []
for origin, expected in [(0x100000000, 0), (0xffff000000000000, 1)]:
    values = [((origin + offset) & mask) >> 63 for offset in offsets]
    assert all(bit == expected for bit in values)
    assert origin + shape['value_size'] - 1 <= mask
    witnesses.append(dict(origin=hex(origin), offset_min=152, offset_max=6299,
        offsets_checked=len(values), high_bit=expected, full_object_does_not_wrap=True,
        interpretation='ValueRep arithmetic witness; not an observed kernel allocation'))

tag_witnesses = []
for tag in (0, 0x7f, 0x80, 0xff):
    word = (tag << 56) | 0x00ff000000000000
    tag_witnesses.append(dict(word=hex(word), bit55=(word >> 55) & 1, bit63=word >> 63,
        interpretation='Generic representation witness; no claim that this allocator returns this tag'))

lookup = json.loads((RAW / 'index-lookup.json').read_text())
assert lookup['verdict'] == 'refused' and lookup['matching_loads'] == 1
(OUT / 'index-lookup.json').write_text(json.dumps(lookup, indent=2) + '\n')
verdict = json.loads((ROOT / 'kprog/results/verify-tasks/atetframe71/retained-verdict.json').read_text())
(OUT / 'retained-verdict.json').write_text(json.dumps(verdict, indent=2) + '\n')
for name in ('P-origin.txt', 'B-spill-predicates.txt'):
    (OUT / name).write_bytes((ROOT / 'kprog/results/verify-tasks/atetframe71' / name).read_bytes())

result = dict(
    source_commit=run('git', '-C', str(ROOT), 'rev-parse', 'HEAD'),
    kernel_source_commit=run('git', '-C', str(ROOT / 'vendor/linux-framework'), 'rev-parse', 'HEAD'),
    request='post-JJoagQ', retained_source=prior['retained_source'],
    verify_source=prior['verify_source'], P_sha256=prior['P_sha256'], B_sha256=prior['B_sha256'],
    shape=shape, contract_sources=manifest,
    pointer_representation='exists base, addresses block = some base and word = base + offset.setWidth 64',
    map_materialization='tag 6 leaves the supplied full word unchanged',
    origin=prior['origin'], argument=prior['argument'], result=prior['result'],
    flags=prior['flags'], correlation=prior['correlation'],
    relative_interval=prior['offset_interval'], halfword_end_max=prior['halfword_end_max'],
    origin_witnesses=witnesses, tag_witnesses=tag_witnesses,
    condition_for_constant_one='Bind this invocation H to a range with bit63(H+offset)=1 for every offset in [152,6299], including tags and nonwrapping object allocation; retain that binding across copies and spills.',
    contract_outcome='The current generic pointer-origin relation has no such target-range premise. The Linux allocator/layout evidence is separate from that relation.',
    semantic_verdict='No new semantic verdict on P',
    operations=dict(generation=0, bsame=0, claims=0, loads=0, lookup=1),
    retained_verdict=verdict,
)
(OUT / 'address-contract.json').write_text(json.dumps(result, indent=2) + '\n')
(OUT / 'counts.tsv').write_text('application\tscope\taccepted_before\taccepted_after\tprograms\n'
    'tetragon\tpost-JJoagQ\t0\t0\t1\n'
    'tetragon\tretained-frame-group-atetframe69\t0\t0\t16\n')
print('Contract witnesses:', sum(w['offsets_checked'] for w in witnesses), 'offset checks; 4 tag words')
print('Retained:', verdict['verdict'], 'processed', verdict['processed'], 'first instruction', verdict['first_refusal_instruction'])
print('Generation 0; bsame 0; claim 0; load 0; lookup 1')
