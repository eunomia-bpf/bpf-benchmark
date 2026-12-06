"""Measure retained per-function frames and index direct spill definitions.

Reconstruction candidates are observations for MIR analysis. This does not
rewrite bytecode or assert lifetime safety for indirect frame accesses.
"""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile

raw = Path('/workspaces/kprog-raw/xlsframe58')
obj = Path('/workspaces/kprog-raw/xlsframe43/packed-tags/LSEu4v.map-ext.bpf.o')
functions = []
with obj.open('rb') as f:
    elf = ELFFile(f)
    symbols = [s for s in elf.get_section_by_name('.symtab').iter_symbols() if s['st_info']['type'] == 'STT_FUNC']
    for symbol in symbols:
        section = elf.get_section(symbol['st_shndx'])
        start, size = symbol['st_value'], symbol['st_size']
        instructions = list(struct.iter_unpack('<BBhi', section.data()[start:start+size]))
        boundaries = {0}
        for i, (opcode, regs, offset, imm) in enumerate(instructions):
            if opcode & 7 in [5, 6] and opcode not in [0x85, 0x95]:
                boundaries.update([i+1, i+1+(imm if opcode == 0x06 else offset)])
            if opcode == 0x95:
                boundaries.add(i+1)
        slots, stack_roots, calls = {}, [], []
        known = {10: ('frame', 0, 64)}
        def value(reg):
            return known.get(reg)
        for i, (opcode, regs, offset, imm) in enumerate(instructions):
            dst, src = regs & 15, regs >> 4
            if i in boundaries:
                known = {10: ('frame', 0, 64)}
            cls = opcode & 7
            width = {0: 4, 8: 2, 16: 1, 24: 8}[opcode & 24]
            if cls in [1, 2, 3] and (src == 10 if cls == 1 else dst == 10):
                row = slots.setdefault(offset, dict(offset=offset, stores=[], loads=[], widths=[]))
                row['widths'].append(width)
                if cls == 1:
                    row['loads'].append(i)
                    known[dst] = ('slot', offset, width*8)
                else:
                    v = ('constant', imm, width*8) if cls == 2 else value(src)
                    row['stores'].append(dict(instruction=i, value=v))
                continue
            if opcode == 0x85:
                calls.append(dict(instruction=i, kind='subprogram' if src == 1 else 'helper', immediate=imm,
                                  local_frame_arguments={str(r): v for r, v in known.items() if r in range(1, 6) and v[0] == 'frame'}))
                for r in range(6):
                    known.pop(r, None)
            elif cls in [4, 7]:
                operation = opcode & 0xf0
                bits = 64 if cls == 7 else 32
                v = value(src) if opcode & 8 else ('constant', imm, bits)
                if operation == 0xb0:
                    known.pop(dst, None)
                    if v is not None:
                        known[dst] = (v[0], v[1], min(bits, v[2]))
                elif operation == 0 and not opcode & 8 and value(dst) is not None:
                    old = value(dst)
                    known[dst] = old[0], old[1]+imm, min(bits, old[2])
                else:
                    known.pop(dst, None)
                if dst in known and known[dst][0] == 'frame' and dst != 10:
                    stack_roots.append(dict(instruction=i, register=dst, offset=known[dst][1]))
            elif opcode == 0x18 or cls in [0, 1]:
                known.pop(dst, None)
        depth = max([-n for n in slots] + [0])
        inventory = []
        for offset, row in sorted(slots.items()):
            definitions = {tuple(s['value']) if s['value'] is not None else None for s in row['stores']}
            # A single local expression is only a starting point: a MIR proof
            # still establishes root stability, complete definitions and aliases.
            candidate = bool(definitions) and None not in definitions and len(definitions) == 1
            inventory.append(dict(**row, store_kinds=dict(Counter(s['value'][0] if s['value'] else 'unknown' for s in row['stores'])),
                                  one_local_expression=candidate))
        functions.append(dict(function=symbol.name, section=section.name, instructions=len(instructions),
                              direct_frame_bytes=depth, rounded_frame_bytes=(depth+31)//32*32,
                              slots=inventory, frame_address_definitions=stack_roots, calls=calls))
summary = dict(request='post-LSEu4v', object=str(obj), object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),
               verification_source='7a8d11b55502d451e10b9d29558e1a1c09f3d059',
               functions=[dict(function=r['function'], section=r['section'], instructions=r['instructions'],
                               frame_bytes=r['direct_frame_bytes'], rounded=r['rounded_frame_bytes'],
                               direct_offsets=len(r['slots']), deepest_offsets=[dict(offset=s['offset'], stores=len(s['stores']), loads=len(s['loads']), kinds=s['store_kinds']) for s in r['slots'][:4]],
                               one_local_expression_offsets=[s['offset'] for s in r['slots'] if s['one_local_expression']],
                               frame_address_definitions=len(r['frame_address_definitions'])) for r in functions],
               rounded_combined_frame=sum(r['rounded_frame_bytes'] for r in functions),
               rewrite_applied=False,
               limitation='Final MIR and its predecessor MIR were removed. ELF observations do not establish frame alias or lifetime safety for a source transformation.')
(raw/'frame-summary.json').write_text(json.dumps(summary, indent=2)+'\n')
with gzip.open(raw/'frame-definitions.json.gz', 'wt') as f:
    json.dump(dict(summary=summary, functions=functions), f)
print(json.dumps(summary))
