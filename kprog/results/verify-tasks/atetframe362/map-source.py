from pathlib import Path
import sys, json, struct, re, bisect, subprocess, importlib.util
from elftools.elf.elffile import ELFFile
R = Path('/workspaces/kprog-raw/atetframe362')
W = Path('/var/tmp/kprog-worktrees/kprog-atetframe350')
G = Path('/workspaces/kprog-raw/atetframe360/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ')
source = Path('/var/tmp/kprog-tmp/atetframe360/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/generated/trusted_arm64.bpf.c').read_text().splitlines()
native = {}
pc = None
for n, line in enumerate(source, 1):
    m = re.match('arm64_l_([0-9a-f]+):', line) or re.match('\\s*/\\* 0x([0-9a-f]+):', line)
    if m:
        pc = '0x' + m[1]
    native[n] = pc
with (G / 'trusted_arm64.bpf.o').open('rb') as f:
    e = ELFFile(f)
    b = e.get_section_by_name('.BTF').data()
    h = struct.unpack_from('<HBBIIIII', b)
    strings = b[h[3] + h[6]:h[3] + h[6] + h[7]]

    def st(i):
        return strings[i:strings.index(b'\x00', i)].decode(errors='replace')
    x = e.get_section_by_name('.BTF.ext').data()
    h = struct.unpack_from('<HBBIIIIIII', x)
    pos = h[3] + h[6]
    end = pos + h[7]
    size = struct.unpack_from('<I', x, pos)[0]
    pos += 4
    rows = []
    while pos < end:
        name, num = struct.unpack_from('<II', x, pos)
        pos += 8
        for _ in range(num):
            off, file, line, col = struct.unpack_from('<IIII', x, pos)
            pos += size
            if st(name) != 'kprobe/trusted':
                continue
            t = st(line)
            ln = col >> 10
            valid = 0 < ln <= len(source) and source[ln - 1].strip() == t.strip()
            rows.append(dict(B=off // 8, line=ln, text=t, P=native.get(ln) if valid else None, source_line_matches=valid))
(R / 'source-map.json').write_text(json.dumps(rows, indent=2) + '\n')
print('source map records', len(rows), 'matching lines', sum((r['source_line_matches'] for r in rows)))
