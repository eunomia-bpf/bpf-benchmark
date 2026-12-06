#!/usr/bin/env python3
"""Check retained native table facts and bind them to instruction evidence."""
import hashlib, json, re, struct, subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile
RAW = Path('/workspaces/kprog-raw/xrest3')
previous = json.loads(Path('/workspaces/kprog-raw/xrest2/diagnosis.json').read_text())
records = json.loads(Path('/workspaces/kprog-raw/xrest2/prior-records.json').read_text())
by_post = {r['post']: r for r in records}
expected = [0,4,4,8,8,2,1,8,0,8,0,0,0,2,88,0]
output = []
for prior in previous:
    record = by_post[prior['post']]
    proof = Path(prior['B']).with_name('trusted_x86.proof.o')
    digest = hashlib.sha256(proof.read_bytes()).hexdigest()
    assert digest == prior['proof_sha256']
    with proof.open('rb') as stream:
        elf = ELFFile(stream)
        table = list(struct.unpack('<16I', elf.get_section_by_name('.native_link_rodata').data()))
    assert table == expected
    disassembly = subprocess.run(['objdump','-d','-M','intel',str(proof)],
        stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True).stdout
    native = {}
    for line in disassembly.splitlines():
        m = re.match(r'^\s*([0-9a-f]+):\s+(?:[0-9a-f]{2}\s+)+(.+)$', line)
        if m and int(m[1],16) in {0x1be5,0x1be8,0x1bf3,0x1c0f,0x1c16,0x1c1c,0x1c20,0x1c26,0x1c29,0x1c2f,0x1c35,0x1c38,0x1c3b,0x1c97,0x1ca2,0x1cab,0x1cae,0x1cb1,0x1cb3,0x1cb5,0x1e39}:
            native[hex(int(m[1],16))] = m[2].strip()
    assert 'DWORD PTR [rdx+rcx*4]' in native['0x1c26']
    assert 'QWORD PTR [rbp+rax*1+0x0]' in native['0x1ca2']
    metadata = json.loads(Path(record['row'][5]).read_text())
    size = next(m['value_size'] for m in metadata['maps'] if m['name']=='task_info_map')
    assert size == 200 and table[14] == 88
    admitted = sorted(set(v for v in table if ((v-111)&0xffffffff) >= 0xffffff92))
    assert admitted == [1,2,4,8,88]
    assert [v for v in admitted if v&1] == [1]
    assert not any(48 <= v <= 55 for v in table)
    offsets = list(range(0,table[14],8))
    first_outside = next(i for i in offsets if 152+i+8 > size)
    assert first_outside == 48
    assert ((0xa880 >> 14)&1) == 0 and ((0x177e >> 14)&1) == 0
    output.append(dict(post=prior['post'], proof=str(proof), proof_sha256=digest,
        table=table, admitted_values=admitted, odd_values=[1],
        byte_tail_interval=[48,55], byte_tail_interval_intersection=[],
        native=native, native_type14=dict(size=88,source_offset=152,
            map_size=size,first_outside_index=first_outside,access_width=8),
        retained_B=prior['B'],retained_generation_commit=prior['generation_commit'],
        retained_log=prior['log'],first_refusal=prior['first_refusal'],
        first_refusal_native=prior['first_refusal_native'],processed=prior['processed'],
        table_BTF=prior['table_BTF'],table_log_excerpt=prior['table_log_excerpt']))
RAW.mkdir(exist_ok=True)
(RAW/'diagnosis.json').write_text(json.dumps(output,indent=2)+'\n')
print('Six retained proof identities and instruction anchors matched.')
print('Admitted table values: 1,2,4,8,88; odd value: 1; intersection with 48..55: empty.')
print('Native type14: size88, source offset152, map size200, first outside read index48/width8.')
