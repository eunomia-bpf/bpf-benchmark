import bisect
import json
import struct
from pathlib import Path
from elftools.elf.elffile import ELFFile

ROOT = Path('/workspaces/kprog-raw/copyhelper128')
OBJECT = Path('/workspaces/kprog-raw/copyhelper125/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o')
with OBJECT.open('rb') as stream:
    elf = ELFFile(stream)
    data = elf.get_section_by_name('.BTF').data()
    h = struct.unpack_from('<HBBIIIII', data)
    strings = data[h[3]+h[6]:h[3]+h[6]+h[7]]
    def string(index):
        return strings[index:strings.index(b'\0', index)].decode(errors='replace')
    ext = elf.get_section_by_name('.BTF.ext').data()
    h = struct.unpack_from('<HBBIIIIIII', ext)
    pos = h[3]+h[6]
    end = pos+h[7]
    size = struct.unpack_from('<I', ext, pos)[0]
    pos += 4
    sections = {}
    while pos < end:
        name, count = struct.unpack_from('<II', ext, pos)
        pos += 8
        rows = []
        for _ in range(count):
            offset, file, text, line = struct.unpack_from('<IIII', ext, pos)
            pos += size
            rows.append(dict(B=offset//8, text=string(text), source_line=line>>10))
        sections[string(name)] = rows
    main = next(name for name in sections if name != '.text')
    code = elf.get_section_by_name(main).data()
    rows = sections[main]
    addresses = [row['B'] for row in rows]
    evidence = []
    for pc in range(len(code)//8):
        op, registers, offset, immediate = struct.unpack_from('<BBhi', code, pc*8)
        dst, src = registers & 15, registers >> 4
        if op in (0x7b, 0x63, 0x73, 0x6b) and dst == 10 and offset in (-352, -432, -384, -464, -472):
            row = dict(rows[bisect.bisect_right(addresses, pc)-1])
            row.update(B=pc, opcode=op, dst=dst, src=src, offset=offset, immediate=immediate)
            evidence.append(row)
    selected = [row for row in evidence if 69000 <= row['B'] <= 126500]
    (ROOT/'spill-evidence.json').write_text(json.dumps(selected, indent=2)+'\n')
    for slot in (-352, -432, -384, -464, -472):
        group = [row for row in selected if row['offset'] == slot]
        print('slot', slot, 'stores', len(group))
        for row in group[-3:]:
            print(' B', row['B'], 'r'+str(row['src']), row['text'][:220])
