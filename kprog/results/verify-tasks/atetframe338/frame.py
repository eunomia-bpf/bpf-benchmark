from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct, json, hashlib, collections, bisect, re
R = Path('/workspaces/kprog-raw/atetframe338')
P = next(Path('/workspaces/kprog-raw/atetframe338/gen').glob('*/trusted_arm64.bpf.o'))
with P.open('rb') as f:
    e = ELFFile(f)
    sec = e.get_section_by_name('kprobe/trusted')
    ins = list(struct.iter_unpack('<BBhi', sec.data()))
    b = e.get_section_by_name('.BTF').data()
    h = struct.unpack_from('<HBBIIIII', b)
    strings = b[h[3] + h[6]:h[3] + h[6] + h[7]]

    def string(i):
        return strings[i:strings.index(b'\x00', i)].decode()
    x = e.get_section_by_name('.BTF.ext').data()
    eh = struct.unpack_from('<HBBIIIIIII', x)
    p = eh[3] + eh[6]
    end = p + eh[7]
    size = struct.unpack_from('<I', x, p)[0]
    p += 4
    infos = []
    while p < end:
        name, n = struct.unpack_from('<II', x, p)
        p += 8
        for _ in range(n):
            off, filename, line, col = struct.unpack_from('<IIII', x, p)
            p += size
            if string(name) == 'kprobe/trusted':
                infos.append(dict(B=off // 8, file=string(filename), source=string(line), line=col >> 10, column=col & 1023))
    infos.sort(key=lambda r: r['B'])
    positions = [r['B'] for r in infos]

    def access(n):
        op, regs, off, imm = ins[n]
        i = bisect.bisect_right(positions, n) - 1
        return dict(B=n, opcode=op, registers=regs, offset=off, immediate=imm, source=infos[i] if i >= 0 else None)
    direct = [(n, o) for n, (op, regs, o, imm) in enumerate(ins) if op & 7 in (2, 3) and regs & 15 == 10 or (op & 7 == 1 and regs >> 4 == 10)]
    out = dict(request='post-BZEDvA', source_commit=(R / 'source-commit.txt').read_text().strip(), object=str(P), sha256=hashlib.sha256(P.read_bytes()).hexdigest(), instructions=len(ins), deepest_direct_access=min((o for n, o in direct)), first_beyond_512=access(next((n for n, o in direct if o < -512))) if any((o < -512 for n, o in direct)) else None, deepest_first_access=access(next((n for n, o in direct if o == min((o for n, o in direct))))), out_of_frame_accesses=sum((o < -512 for n, o in direct)), offset_histogram=dict(sorted(collections.Counter((o for n, o in direct if o < -512)).items())))
out['source_commit'] = (R / 'source-commit.txt').read_text().strip()
(R / 'frame-evidence.json').write_text(json.dumps(out, indent=2) + '\n')
print('frame', -out['deepest_direct_access'], 'instructions', out['instructions'])
source = Path(infos[0]['file'])
if source.exists():
    out['native_counter_sites'] = source.read_text().count('__u32 __a64_copy_counter = 0;')
    (R / 'frame-evidence.json').write_text(json.dumps(out, indent=2) + '\n')
    labels = [dict(line=i + 1, P='0x' + m[1]) for i, line in enumerate(source.read_text().splitlines()) if (m := re.search('(?:arm64_l_|native P0x)([0-9a-f]+)(?::| )', line))]
    (R / 'source-pc-map.json').write_text(json.dumps(dict(source_file=str(source), labels=labels)) + '\n')

selected = [i for i in infos if '__a64_byte_compare_end =' in i['source'] or 'ARM64_X24) - ARM64_SIM_L_READ_REG(ARM64_X10)' in i['source'] or 'ARM64_X20) + ARM64_SIM_L_READ_REG(ARM64_X8)' in i['source']]
rows = []
for item in selected:
    start = max(item['B'] - 3, 0)
    rows.append(dict(source=item, nearby_instructions=[access(n) for n in range(start, min(item['B'] + 12, len(ins)))]))
(R / 'lowering-evidence.json').write_text(json.dumps(dict(request='post-BZEDvA', source_commit=(R / 'source-commit.txt').read_text().strip(), endpoint_sites=rows), indent=2) + '\n')
