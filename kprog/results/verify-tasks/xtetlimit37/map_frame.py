import bisect
import json
import re
import struct
from pathlib import Path
from elftools.elf.elffile import ELFFile

root = Path('/workspaces/kprog-raw/xtetlimit37')
old = Path('/workspaces/kprog-raw/xtetlimit34')
obj = old/'reuse/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o'
source = (old/'trusted_x86.bpf.c').read_text().splitlines()
offsets = []
offset = None
for line in source:
    m = re.search(r'/\* (0x[0-9a-f]+):', line)
    if m:
        offset = m[1]
    offsets.append(offset)
with obj.open('rb') as stream:
    elf = ELFFile(stream)
    data = elf.get_section_by_name('kprobe/trusted').data()
    btf = elf.get_section_by_name('.BTF').data()
    h = struct.unpack_from('<HBBIIIII', btf)
    strings = btf[h[3]+h[6]:h[3]+h[6]+h[7]]
    def string(i):
        return strings[i:strings.index(b'\0',i)].decode(errors='replace')
    ext = elf.get_section_by_name('.BTF.ext').data()
    h = struct.unpack_from('<HBBIIIIIII',ext)
    pos = h[3]+h[6]
    end = pos+h[7]
    size = struct.unpack_from('<I',ext,pos)[0]
    pos += 4
    sections = {}
    while pos < end:
        name,num = struct.unpack_from('<II',ext,pos)
        pos += 8
        records = []
        for _ in range(num):
            bo,fi,li,co = struct.unpack_from('<IIII',ext,pos)
            pos += size
            ln = co>>10
            file = string(fi)
            records.append(dict(B=bo//8,file=file,line=ln,text=string(li),P=offsets[min(ln,len(offsets))-1] if file.endswith('.c') and ln else None))
        sections[string(name)] = records
    rows = sections['kprobe/trusted']
    starts = [row['B'] for row in rows]
    def mapping(n):
        return dict(rows[max(0,bisect.bisect_right(starts,n)-1)], B=n)
    selected = {-16,-24,-72,-120,-336,-368,-384,-392,-488,-504}
    accesses = {str(off):[] for off in sorted(selected)}
    for n in range(len(data)//8):
        op,regs,off,imm = struct.unpack_from('<BBhi',data,n*8)
        cls = op&7
        if off not in selected or not ((cls == 1 and regs>>4 == 10) or (cls in (2,3) and regs&15 == 10)):
            continue
        accesses[str(off)].append(mapping(n)|dict(op=hex(op),regs=regs,offset=off,imm=imm,kind='read' if cls==1 else 'write'))
    windows = {}
    for lo,hi in [(37197,37218),(43017,43035)]:
        windows[str(lo)] = [mapping(n)|dict(encoding=data[n*8:(n+1)*8].hex()) for n in range(lo,hi+1)]
report = dict(object=str(obj),frame_accesses=accesses,instruction_windows=windows)
(root/'frame-provenance.json').write_text(json.dumps(report,indent=2)+'\n')
for slot,values in accesses.items():
    preceding = [v for v in values if v['kind']=='write' and v['B']<43028]
    print(slot,'accesses',len(values),'recent_writes',[(v['B'],v['P'],v['text']) for v in preceding[-3:]])
