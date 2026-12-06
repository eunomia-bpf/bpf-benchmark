"""Record target-origin premises using source and retained instruction evidence."""
from pathlib import Path
import hashlib
import json
import subprocess

ROOT = Path('/workspaces/repository')
WORK = Path('/var/tmp/kprog-worktrees/kprog-atetframe74')
OUT = Path('/workspaces/kprog-raw/atetframe74/receipt')
OUT.mkdir(parents=True, exist_ok=True)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def git(*args):
    return subprocess.check_output(['git', *args], stdin=subprocess.DEVNULL,
                                   text=True).strip()

specs = [
    ('vendor/linux-framework/kernel/bpf/arraymap.c', [(33, 46), (253, 262)]),
    ('vendor/linux-framework/kernel/bpf/syscall.c', [(577, 588)]),
    ('vendor/linux-framework/mm/percpu.c', [(112, 129), (1891, 1906), (3314, 3322)]),
    ('vendor/linux-framework/include/linux/percpu-defs.h', [(230, 256)]),
    ('vendor/linux-framework/mm/percpu-vm.c', [(333, 355)]),
    ('vendor/linux-framework/mm/vmalloc.c', [(4883, 4888), (5024, 5044)]),
    ('vendor/linux-framework/mm/kasan/common.c', [(581, 607)]),
    ('vendor/linux-framework/mm/kasan/shadow.c', [(613, 639)]),
    ('vendor/linux-framework/mm/kasan/sw_tags.c', [(65, 73)]),
    ('vendor/linux-framework/mm/kasan/hw_tags.c', [(325, 353)]),
    ('vendor/linux-framework/include/linux/kasan.h', [(615, 642)]),
    ('vendor/linux-framework/include/linux/kasan-tags.h', [(5, 13)]),
    ('vendor/linux-framework/arch/arm64/include/asm/memory.h', [(287, 310)]),
    ('vendor/linux-framework/arch/arm64/include/asm/pgtable.h', [(20, 29)]),
    ('kprog/verify/gen.py', [(4, 6), (15, 22)]),
    ('kprog/arm64/trusted_specializer.py', [(69, 76)]),
    ('kprog/verifier_shaping.py', [(2662, 2672), (2715, 2722), (2775, 2785)]),
    ('kprog/formal/KProgFormal/ClightRefinement/Arm64Registers.lean', [(6, 9), (24, 28)]),
    ('kprog/formal/KProgFormal/Reference/Provenance.lean', [(25, 30)]),
]
manifest, extracts = [], []
for name, ranges in specs:
    path = (WORK if name == 'kprog/verifier_shaping.py' else ROOT) / name
    lines = path.read_text().splitlines()
    manifest.append(dict(path=name, source=str(path), sha256=digest(path), ranges=ranges))
    for lo, hi in ranges:
        extracts.append(f'\n{name}:{lo}-{hi}')
        extracts.extend(f'{i}: {lines[i-1]}' for i in range(lo, hi+1))
(OUT / 'source-excerpts.txt').write_text('\n'.join(extracts) + '\n')

prior = ROOT / 'kprog/results/verify-tasks/atetframe73'
evidence = json.loads((prior / 'address-contract.json').read_text())
base = Path('/workspaces/kprog-raw/atetframe63/gen/'
            'arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ')
assert digest(base / 'trusted_arm64.proof.o') == evidence['P_sha256']
assert digest(base / 'trusted_arm64.bpf.o') == evidence['B_sha256']
context_path = ROOT / 'kprog/results/verify-tasks/atetframe67/JJoagQ.context.json'
context = json.loads(context_path.read_text())
shape = next(m for m in context['maps'] if m['name'] == 'process_call_heap')
assert shape['map_type'] == 6 and shape['value_size'] == 25632
assert evidence['relative_interval'] == [152, 6299]

mask = (1 << 64) - 1
low_word = 0x00ff800000000000
tag_witnesses, checked = [], 0
for tag in range(254):
    origin = (tag << 56) | low_word
    expected = int(tag >= 128)
    assert origin + shape['value_size'] - 1 <= mask
    for offset in range(152, 6300):
        word = origin + offset
        assert (word >> 63) == expected and (word >> 55) & 1
        checked += 1
    tag_witnesses.append(dict(tag=tag, origin=hex(origin), bit63=expected,
                              first=hex(origin+152), last=hex(origin+6299)))

# Coordinate cancellation retains an existing top byte; it supplies no tag.
coordinate_checks = 0
for tag in (0, 0x7f, 0x80, 0xfd, 0xff):
    chunk = (tag << 56) | low_word
    boot, static = 0xffff800000000000, 0xffff800008000000
    for cpu in (0, 0x200000, 0x400000):
        for offset in (152, 6299):
            token = (chunk + offset - boot + static) & mask
            result = (token + boot - static + cpu) & mask
            assert result == ((chunk + cpu + offset) & mask)
            assert result >> 63 == tag >> 7
            coordinate_checks += 1

config = Path('/workspaces/.agent-state/kprog-ck/build-arm64/.config')
config_lines = [line for line in config.read_text().splitlines()
                if any(s in line for s in ('CONFIG_KASAN', 'CONFIG_ARM64_VA_BITS', 'CONFIG_SMP='))]
assert '# CONFIG_KASAN is not set' in config_lines
lookup = json.loads(Path('/workspaces/kprog-raw/atetframe74/index-lookup.json').read_text())
assert lookup['verdict'] == 'refused' and lookup['matching_loads'] == 1
for name in ('P-origin.txt', 'B-spill-predicates.txt', 'retained-verdict.json'):
    (OUT / name).write_bytes((prior / name).read_bytes())
(OUT / 'index-lookup.json').write_text(json.dumps(lookup, indent=2) + '\n')
result = dict(
    request='post-JJoagQ', source_commit=git('-C', str(WORK), 'rev-parse', 'HEAD'),
    shared_source_commit=git('-C', str(ROOT), 'rev-parse', 'HEAD'),
    kernel_source_commit=git('-C', str(ROOT / 'vendor/linux-framework'), 'rev-parse', 'HEAD'),
    restored_candidate='7d1ffa7e5d', retained_source=evidence['retained_source'],
    verify_source=evidence['verify_source'], P_sha256=evidence['P_sha256'],
    B_sha256=evidence['B_sha256'], shape=shape, relative_interval=[152, 6299],
    P_result=evidence['result'], predicates=evidence['flags'],
    spill_instruction=33792, first_refusal_instruction=33804,
    sources=manifest, context_sha256=digest(context_path), context_keys=sorted(context),
    target_binding_fields=['native_symbol', 'value_offset', 'map_type', 'value_size'],
    local_config=dict(path=str(config), sha256=digest(config), selected=config_lines,
        scope='Local build configuration; not an authenticated configuration binding for this P invocation or the retained Spark load.'),
    conditional_high_bit_interval=[hex(1 << 63), hex((1 << 64)-shape['value_size'])],
    tag_domain=dict(min=0, max=253, bit63_zero_tags=128, bit63_one_tags=126),
    tag_offset_checks=checked, coordinate_checks=coordinate_checks,
    witnesses=tag_witnesses,
    witness_scope='Arithmetic and generic source-configuration witnesses; not observed allocations or a claim that the retained guest uses software tags.',
    source_route='pcpu_get_vm_areas -> kasan_unpoison_vmap_areas -> __kasan_unpoison_vmalloc -> set_tag/kasan_random_tag -> vms[0]->addr -> chunk->base_addr -> __addr_to_pcpu_ptr -> this_cpu_ptr',
    conclusion='The modeled map identity and object interval do not bind the returned top byte. The local untagged build is evidence for a conditional target instance, not a premise of the generic generator relation.',
    retained_verdict=evidence['retained_verdict'],
    operations=dict(generation=0, bsame=0, claims=0, loads=0, lookup=1),
)
(OUT / 'target-contract.json').write_text(json.dumps(result, indent=2) + '\n')
(OUT / 'counts.tsv').write_text('application\tscope\taccepted_before\taccepted_after\tprograms\n'
    'tetragon\tpost-JJoagQ\t0\t0\t1\n'
    'tetragon\tretained-frame-group-atetframe69\t0\t0\t16\n')
print(f'Tag/offset checks {checked}; coordinate checks {coordinate_checks}; tag words 254')
print('Retained: refused; processed 702715; first refusal instruction 33804')
print('Generation 0; bsame 0; claims 0; loads 0; lookup 1')
