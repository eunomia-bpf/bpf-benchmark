"""Map a retained static-checker refusal and inspect its native copy relation.

Usage: analyze.py SOURCE_TREE RAW_OUT
SOURCE_TREE must contain candidate 96fd2cd83d's source content.
This diagnostic generates and loads no bytecode.
"""
import gzip
import hashlib
import importlib.util
import json
import struct
import subprocess
import sys
from pathlib import Path

from elftools.elf.elffile import ELFFile

source, out = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)
old = Path('/workspaces/kprog-raw/copyhelper166')
request = 'x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'
obj = old / 'gen' / request / 'trusted_x86.bpf.o'
log = old / 'loads' / ('loads-post-fg2gAp') / (request + '.log.gz')
candidate = '96fd2cd83d60486ddfb3422b9625ece231351250'
for path in ['kprog/verifier_shaping.py', 'kprog/x86/micro-prog/generate_micro_sim_proofs.py']:
    expected = subprocess.check_output(['git', '-C', str(source), 'show', candidate+':'+path])
    assert (source/path).read_bytes() == expected, path
sys.path[:0] = [str(source/'kprog'), str(source/'kprog/x86/micro-prog')]
spec = importlib.util.spec_from_file_location('tail_isa', source/'kprog/x86/micro-prog/generate_micro_sim_proofs.py')
isa = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = isa
spec.loader.exec_module(isa)
from verifier_shaping import (x86_stack_reload_bounds, x86_strided_copy_loops,
                              x86_residual_copy_indices, x86_bounded_pair_reloads,
                              x86_byte_copy_pairs)

main, functions, end, _ = isa.parse_native_linked_program('trusted_x86', obj.parent)
by = {i.addr: i for i in main}
states, edges, disjoint, memory = {}, set(), set(), {}
isa.check_definedness([*main, *(i for body in functions.values() for i in body)], {}, end,
    isa, packet_abi=False, incoming_states=states, cfg_edges=edges)
reload_bounds = x86_stack_reload_bounds(main, states, isa=isa, subfunctions=functions.values(),
    count_disjoint=disjoint, scalar_memory=memory)
copies = x86_strided_copy_loops(main, reload_bounds, isa=isa)
residual = x86_residual_copy_indices(main, copies, disjoint, isa=isa)
pair = x86_bounded_pair_reloads(main, states, memory, isa=isa)[0x10b0]
byte = x86_byte_copy_pairs(main, isa=isa)[0x1252]
assert pair['bound'] == 4096
assert pair['remaining_reload'] == 0x10c4
assert byte[1:5] == ('X86_R15', 'X86_RDI', 'X86_RAX', 'X86_RCX'), byte
expected = {
    0x10c4: ('mov', ['eax', 'DWORD PTR [rsp+0x68]']),
    0x10c8: ('test', ['eax', 'eax']),
    0x10cf: ('jle', ['10da <generic_retkprobe_event+0x10da>']),
    0x10d1: ('mov', ['esi', '0x1000']),
    0x10d6: ('sub', ['esi', 'eax']),
    0x10d8: ('mov', ['eax', 'esi']),
    0x10e4: ('mov', ['r15', 'rcx']),
    0x10f9: ('xor', ['eax', 'eax']),
    0x110c: ('mov', ['r12d', 'eax']),
    0x110f: ('and', ['r12d', '0xfff']),
    0x1248: ('test', ['al', '0x1']),
    0x124a: ('je', ['1169 <generic_retkprobe_event+0x1169>']),
    0x1250: ('mov', ['eax', 'ecx']),
    0x1252: ('movzx', ['ecx', 'BYTE PTR [r15+rax*1]']),
}
for pc, (mnemonic, operands) in expected.items():
    assert (by[pc].mnemonic, list(by[pc].operands)) == (mnemonic, operands), (hex(pc), by[pc].mnemonic, by[pc].operands)

# The endpoint arithmetic is conditional on native count construction and on
# transport of the cursor/count values. This diagnostic does not certify a
# new lowering site or substitute for an all-path transport proof.
tail_cases = 0
endpoints = set()
for remaining in range(4097):
    for zero_count_path in [False, True]:
        count = 0 if zero_count_path else ((4096-remaining) if remaining > 0 else remaining)
        count &= 4095
        if not count & 1:
            continue
        index = count & ~1
        assert index < count
        endpoint = remaining + index
        assert endpoint == 4095
        endpoints.add(endpoint)
        tail_cases += 1

lines = gzip.open(log, 'rt', errors='replace').read().splitlines()
failure = next(n for n, line in enumerate(lines) if 'R1 max value is outside' in line)
excerpt = lines[max(0, failure-8):failure+1]
btf = []
with obj.open('rb') as f:
    elf = ELFFile(f)
    b = elf.get_section_by_name('.BTF').data()
    h = struct.unpack_from('<HBBIIIII', b)
    strings = b[h[3]+h[6]:h[3]+h[6]+h[7]]
    def string(n): return strings[n:].split(b'\0', 1)[0].decode()
    b = elf.get_section_by_name('.BTF.ext').data()
    h = struct.unpack_from('<HBBIIIIIII', b)
    at, stop = h[3]+h[6], h[3]+h[6]+h[7]
    size = struct.unpack_from('<I', b, at)[0]
    at += 4
    while at < stop:
        section, count = struct.unpack_from('<II', b, at)
        at += 8
        for _ in range(count):
            offset, file, line, number = struct.unpack_from('<IIII', b, at)
            at += size
            if string(section) == 'kprobe/trusted' and 17323 <= offset//8 <= 17343:
                btf.append(dict(B=offset//8, file=string(file), source=string(line), line=number>>10))
decisions = []
for request_id in ['post-fg2gAp', 'post-vGBOlO']:
    d = json.loads((old/'loads'/('load-decisions-'+request_id+'.json')).read_text())[0]
    decisions.append(dict(request=request_id, decision=d['status'], verdict='refused',
        frame=json.loads((old/'loads'/('x86_kvm_corpus_20261201_164031_677736-'+request_id+'.frames.json')).read_text()),
        comparison=(old/'loads'/('x86_kvm_corpus_20261201_164031_677736-'+request_id+'.bsame.txt')).read_text().strip()))
evidence = dict(candidate=candidate, request='post-fg2gAp', verdict='refused', B=17342,
    P='0x1252', native='movzx ecx, BYTE PTR [r15+rax*1]', processed=10185624,
    frame=480, object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),
    log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(), log=str(log),
    instructions=excerpt, btf=btf, decisions=decisions,
    cause='Separate cursor interval 0..4096 and index 256 admit total offset 4352 for a one-byte read from a 4352-byte map value.',
    native_relation=dict(remaining_bound=pair['bound'], remaining_reload=hex(pair['remaining_reload']),
        residual_fact=residual.get(0x1250), detected_copy_roots=[hex(pc) for pc in copies],
        detected_residual_sites=[hex(pc) for pc in residual], conditional_tail_cases=tail_cases,
        conditional_source_endpoints=sorted(endpoints),
        limitation='Endpoint calculation assumes cursor/count transport from the reload and count construction to the tail. A new emitter needs an all-path proof of that transport.'),
    loop_shape=dict(root='0x1135', recognized=0x1135 in copies,
        native_mnemonics=[i.mnemonic for i in main if 0x1135<=i.addr<=0x114b],
        existing_matcher_mnemonics=['mov','mov','mov','lea','add','cmp','mov','jbe'],
        difference='Native seven-instruction loop reuses the loaded-value register as the counter and uses 64-bit counter moves/comparison. The existing eight-instruction motif requires a distinct 32-bit counter and an explicit restore move.'),
    native_instructions=[dict(P=hex(i.addr), op=i.mnemonic, operands=i.operands)
        for i in main if 0x10b0<=i.addr<=0x1163 or 0x1222<=i.addr<=0x1257])
(out/'instruction-evidence.json').write_text(json.dumps(evidence, indent=2)+'\n')
print(json.dumps(dict(B=evidence['B'], P=evidence['P'], processed=evidence['processed'],
    frame=evidence['frame'], conditional_tail_cases=tail_cases, conditional_source_endpoints=sorted(endpoints))))
