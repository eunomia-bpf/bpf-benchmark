"""Trace the retained SP-alignment refusal without regenerating or loading B."""
import gzip
import hashlib
import json
import re
import struct
from collections import Counter
from pathlib import Path
from elftools.elf.elffile import ELFFile

RAW = Path('/workspaces/kprog-raw/atetframe40')
OUT = Path('/workspaces/kprog-raw/atetframe42')
request = 'arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA'
mir = RAW / 'mir' / (request + '.mir.gz')
obj = RAW / 'ext/gen' / request / 'trusted_arm64.bpf.o'
proof = obj.with_name('trusted_arm64.proof.o')
text = gzip.decompress(mir.read_bytes()).decode()
definitions = {m[1]: m[2] for m in re.finditer(r'^\s*(%[^ =]+) = (.*)$', text, re.M)}
target = '%.3728345831408'
queue = [target]
closure = {}
constants, deltas = [], []
while queue:
    name = queue.pop()
    if name in closure:
        continue
    expression = definitions[name].split(', !dbg')[0]
    closure[name] = expression
    if expression.startswith('phi '):
        values = re.findall(r'\[ ([^ ,]+),', expression)
        dependencies = [v for v in values if v.startswith('%')]
        constants.extend(int(v) for v in values if not v.startswith('%'))
    elif expression.startswith('freeze i64 '):
        dependencies = [expression.split()[-1]]
    elif expression.startswith('add i64 '):
        source, delta = expression[len('add i64 '):].split(', ')
        dependencies = [source]
        deltas.append(int(delta))
    else:
        raise ValueError((name, expression))
    queue.extend(dependencies)
assert constants and all(v % 16 == 0 for v in constants + deltas)
lines = text.splitlines()
call = next(i for i, line in enumerate(lines)
            if 'INLINEASM' in line and 'debug-location !387490' in line)
module_call = next(i for i, line in enumerate(lines)
                   if 'tail call void asm sideeffect "call -1"' in line and '!dbg !387490' in line)
component_report = json.loads((RAW / 'lifetimes-ext.json').read_text())[0]
mapped = [r for r in component_report['rows'] if r['scalar'] and not r.get('context_tag')]
component = mapped[1]
assert component['storage'] == 520 and component['slot'] == 457
body = text.split('body:             |', 1)[1].splitlines()
component_stores = [body[max(0, e['line'] - 4):e['line'] + 1] for e in component['evidence']]
with obj.open('rb') as stream:
    elf = ELFFile(stream)
    code = elf.get_section_by_name('kprobe/trusted').data()
    instructions = [dict(index=i, opcode=c, dst=regs & 15, src=regs >> 4,
                         offset=offset, immediate=immediate)
                    for i in range(537035, 537043)
                    for c, regs, offset, immediate in [struct.unpack_from('<BBhi', code, i * 8)]]
    assert instructions[4]['opcode'] == 0x85 and instructions[4]['immediate'] == -1
    syms = elf.get_section_by_name('.symtab')
    spill_symbol = next(s for s in syms.iter_symbols() if s.name == '__kprog_scalar_spills')
    assert spill_symbol['st_value'] == 0
with proof.open('rb') as stream:
    elf = ELFFile(stream)
    native_bytes = elf.get_section_by_name('.text').data()[0x450:0x454]
assert native_bytes.hex() == 'f30300a9'
metadata = {n: re.search(r'^  !' + n + r' = (.*)$', text, re.M)[1]
            for n in ['31579', '387485', '385800', '387486', '387490']}
report = dict(request=request, source_commit='1d6e1491c4456a62dfbffff57cb8e38b39b54992',
    verdict='refused', instruction=537039, processed=17198,
    cause='SP alignment information lost when a full-width frame spill is mapped to scalar global storage',
    source_operation=dict(proof=str(proof), offset='0x450', bytes=native_bytes.hex(),
                          assembly='stp x19, x0, [sp]', generated_line=3732,
                          generated_label='arm64_l_450', macro='ARM64_SIM_L_SP_ALIGNMENT(ARM64_SP)'),
    sp_alignment=dict(value=target, graph_nodes=len(closure),
                      operations=dict(Counter(t.split()[0] for t in closure.values())),
                      constant_leaves=sorted(set(constants)), add_deltas=sorted(set(deltas)),
                      remainder_mod_16=0, external_inputs=0, closure=closure),
    mapped_spill=dict(map_symbol='__kprog_scalar_spills', map_offset=8,
                      component=component, original_store_neighborhoods=component_stores),
    metadata=metadata, instructions=instructions,
    ir_call_neighborhood=lines[module_call-6:module_call+3],
    physical_call_neighborhood=lines[call-15:call+8],
    source_sha256={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in [mir, obj, proof]},
    next_step='Keep the full SP spill dependency closure in the physical frame, preserving scalar known bits; remeasure frames, generate post-BZEDvA from the task source, bsame against retained B, and claim/load each changed B once. Keep the alignment fault arm unchanged.')
(OUT / 'instruction-evidence.json').write_text(json.dumps(report, indent=2) + '\n')
print('post-BZEDvA: retained refusal B537039; P 0x450 stp; SP graph 40 nodes, all 16-byte aligned; map offset 8 reload loses known bits')
