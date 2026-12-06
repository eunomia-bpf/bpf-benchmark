"""Read retained objects and checker output; generate and load no bytecode."""
import gzip
import hashlib
import importlib.util
import json
import re
import struct
import sys
from pathlib import Path
from elftools.elf.elffile import ELFFile

root = Path('/var/tmp/kprog-worktrees/kprog-copyhelper168')
raw = Path('/workspaces/kprog-raw/copyhelper168')
key = 'x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'
obj = raw/'gen'/key/'trusted_x86.bpf.o'
log = raw/'loads/loads-post-fg2gAp'/(key+'.log.gz')
lines = gzip.open(log, 'rt').read().splitlines()
failure = next(n for n, line in enumerate(lines) if 'invalid access to map value' in line)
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
            if string(section) == 'kprobe/trusted' and 14693 <= offset//8 <= 14707:
                btf.append(dict(B=offset//8, file=string(file), source=string(line), line=number>>10))

sys.path[:0] = [str(root/'kprog'), str(root/'kprog/x86/micro-prog')]
spec = importlib.util.spec_from_file_location('evidence_isa', root/'kprog/x86/micro-prog/generate_micro_sim_proofs.py')
isa = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = isa
spec.loader.exec_module(isa)
main, functions, end, _ = isa.parse_native_linked_program('trusted_x86', obj.parent)
from verifier_shaping import x86_byte_copy_pairs, x86_seven_copy_loops
halfwords = x86_byte_copy_pairs(main, isa=isa, width=16)
native = [dict(P=hex(i.addr), op=i.mnemonic, operands=i.operands)
          for i in main if 0x1222 <= i.addr <= 0x1257]
target = next(i for i in main if i.mnemonic == 'movzx' and len(i.operands)==2
              and 'WORD PTR [r15+rdx*1]' == i.operands[1])
assert target.addr in halfwords
conditional_endpoints = set()
conditional_cases = 0
for remaining in range(4097):
    count = ((4096-remaining) if remaining > 0 else remaining) & 4095
    if count & 2:
        endpoint = remaining + (count & ~3)
        assert endpoint + 1 <= 4095
        conditional_endpoints.add(endpoint)
        conditional_cases += 1
assert conditional_cases == 2048 and conditional_endpoints == {4093,4094}
decisions = []
for request in ['post-fg2gAp', 'post-vGBOlO']:
    name = 'x86_kvm_corpus_20261201_164031_677736-'+request
    decision = json.loads((raw/'loads'/('load-decisions-'+request+'.json')).read_text())[0]
    decisions.append(dict(request=request, decision=decision['status'], verdict='refused',
        frame=json.loads((raw/'loads'/(name+'.frames.json')).read_text()),
        comparison=(raw/'loads'/(name+'.bsame.txt')).read_text().strip()))
evidence = dict(candidate=(raw/'candidate-commit.txt').read_text().strip(),
    request='post-fg2gAp', verdict='refused', B=14706, P=hex(target.addr),
    native=target.mnemonic+' '+', '.join(target.operands), processed=7604110, frame=496,
    object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),
    log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(), log=str(log),
    instructions=lines[failure-9:failure+2], btf=btf, decisions=decisions,
    native_instructions=native,
    seven_loop_recognized=0x1135 in x86_seven_copy_loops(main, isa=isa),
    endpoint_facts=json.loads((raw/'transport.json').read_text()),
    halfword_pair_recognized=True,
    conditional_halfword_arithmetic=dict(cases=conditional_cases,
        source_start_offsets=sorted(conditional_endpoints), max_last_byte=4095,
        limitation='Arithmetic assumes all-path cursor/count transport and residual-index construction; this diagnostic supplies no new transport fact or emitter rule.'),
    cause='B14704 reloads a map cursor with interval 0..4096; B14703 supplies index 256; B14705 adds them. A two-byte read can start at offset 4352 in a 4352-byte map value. The endpoint transfer proof selects byte pairs only; the recognized halfword pair is emitted with its separate cursor and index.',
    next_step='Extend the all-path endpoint transport proof to the halfword residual copy and preserve its equal source address in lowering. Its conditional arithmetic has two source starts, 4093 and 4094, so the current single-constant endpoint rule is insufficient. Prove both bytes lie within the source interval on every reaching path; retain native reads, tags, flags and destination writes. Check unknown entries, clobbers, count construction and boundaries before regenerating only the two still-refused requests.')
(raw/'instruction-evidence169.json').write_text(json.dumps(evidence, indent=2)+'\n')
print(json.dumps({k:evidence[k] for k in ['B','P','processed','frame','seven_loop_recognized','halfword_pair_recognized']}))
