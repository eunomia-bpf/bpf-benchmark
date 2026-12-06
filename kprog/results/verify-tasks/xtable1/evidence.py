#!/usr/bin/env python3
"""Bind first refusals and the six table reads to emitted instruction records."""
from pathlib import Path
import json
import struct
import subprocess
from elftools.elf.elffile import ELFFile

RAW = Path('/workspaces/kprog-raw/xtable1')
TOOLS = Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
records = json.loads((RAW / 'comparisons.json').read_text())
output = []
for record in records:
    if not record.get('log'):
        continue
    summary = subprocess.run(['python3', str(TOOLS / 'vlog.py'), record['log']],
                             stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True)
    fields = summary.stdout.strip().split('\t')
    refusal = int(fields[2][1:]) if fields[2] != 'B-' else None
    with Path(record['object']).open('rb') as stream:
        elf = ELFFile(stream)
        bt = elf.get_section_by_name('.BTF').data()
        h = struct.unpack_from('<HBB5I', bt)
        strings = bt[h[3]+h[6]:h[3]+h[6]+h[7]]
        def string(offset):
            return strings[offset:].split(b'\0', 1)[0].decode()
        ext = elf.get_section_by_name('.BTF.ext').data()
        h = struct.unpack_from('<HBB7I', ext)
        data = ext[h[3]+h[6]:h[3]+h[6]+h[7]]
        size, = struct.unpack_from('<I', data)
        pos, lines = 4, []
        while pos < len(data):
            name, count = struct.unpack_from('<II', data, pos)
            pos += 8
            for _ in range(count):
                off, file, text, col = struct.unpack_from('<4I', data, pos)
                pos += size
                if string(name) == 'kprobe/trusted':
                    lines.append(dict(B=off//8, file=string(file), line=col>>10, text=string(text)))
        code = elf.get_section_by_name('kprobe/trusted').data()
        table_lines = [r for r in lines if
                       'X86_RBX, X86_RDX, X86_WIDTH_32, X86_WIDTH_32, 0, 0, X86_MEM_AUX(X86_RCX, 2)' in r['text']]
        generated = [r for r in lines if r['file'].endswith('.bpf.c')]
        nearest = max((r for r in generated if refusal is not None and r['B'] <= refusal),
                      key=lambda r:r['B'], default=None)
        depths = {}
        for section in elf.iter_sections():
            if not section['sh_flags'] & 4:
                continue
            depth = 0
            for op, regs, offset, imm in struct.iter_unpack('<BBhi', section.data()):
                if ((op&7 == 1 and regs>>4 == 10) or
                    (op&7 in (2,3) and regs&15 == 10)):
                    depth = max(depth, -offset)
            depths[section.name] = depth
        logpath = record['log']
        # Retain only the table-path instructions in the evidence artifact.
        table_indices = {r['B'] for r in table_lines}
        bounds = []
        for start in sorted(table_indices):
            following = min((r['B'] for r in generated if r['B'] > start), default=start+1)
            helpers = []
            for index in range(start, following):
                op, regs, off, imm = struct.unpack_from('<BBhi', code, index*8)
                if op == 0x85:
                    helpers.append(dict(B=index, helper=imm))
            bounds.append(dict(first_B=start, next_generated_B=following, calls=helpers))
        refusal_hex = code[refusal*8:refusal*8+8].hex() if refusal is not None else None
    output.append(dict(post=record['post'], verdict=record['verdict'], source_commit=record['generation']['source_commit'],
                       first_refusal=refusal, instruction_hex=refusal_hex, generated_btf=nearest,
                       processed=fields[4], stack=fields[5], section_stack_offsets=depths,
                       table_BTF=table_lines, table_ranges=bounds,
                       log=logpath, message=fields[3]))
(RAW / 'instruction-evidence.json').write_text(json.dumps(output, indent=2)+'\n')
for r in output:
    print(r['post'], r['verdict'], 'B'+str(r['first_refusal']), r['processed'])
