import sys,json,struct,hashlib,collections
from pathlib import Path
from elftools.elf.elffile import ELFFile
from btf_rows import rows
root=Path('/workspaces/kprog-raw');key='arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY'
old=root/'aframe142/gen'/key/'trusted_arm64.bpf.o'
new=root/'aframe145/gen'/key/'trusted_arm64.bpf.o'
oldrows=rows(old);newrows=rows(new)
native=json.loads((root/'aframe144/B-source-map.json').read_text())['rows']
oldby={r['B']:r for r in oldrows};nativeby={r['B']:r for r in native}
assert [r['B'] for r in oldrows]==[r['B'] for r in newrows]
with old.open('rb') as f:oldcode=ELFFile(f).get_section_by_name('kprobe/trusted').data()
with new.open('rb') as f:newcode=ELFFile(f).get_section_by_name('kprobe/trusted').data()
assert oldcode==newcode
anchors=[]
for n,r in enumerate(newrows):
    if 'ARM64_SIM_L_STACK_WRITE(__a64_sp + 0x68' not in r['text']:continue
    b=r['B'];end=newrows[n+1]['B'] if n+1<len(newrows) else len(newcode)//8
    prior=oldby[b];assert 'ARM64_OP_STORE' in prior['text']
    stores=[]
    for k in range(b,end):
        op,regs,off,imm=struct.unpack_from('<BBhi',newcode,k*8)
        if op&7 in (2,3) and op&0xe0==0x60:
            stores.append(dict(B=k,opcode=hex(op),base=regs&15,offset=off,source=(regs>>4) if op&7==3 else imm))
    anchors.append(dict(B=b,P=nativeby[b]['P'],old_line=prior['line'],new_line=r['line'],
        old_source=prior['text'],new_source=r['text'],next_BTF_B=end,stores=stores))
changed=[r['B'] for r in newrows if r['text']!=oldby[r['B']]['text']]
source=Path('/var/tmp/kprog-tmp/aframe147/post-TNNfTY.c').read_text().splitlines()
assert all(source[r['line']-1]==r['text'] for r in newrows if 'ARM64_SIM_L_STACK_WRITE(__a64_sp + 0x68' in r['text'])
summary=dict(request=key,old_commit='a29ac2f8321f962d915b2729f74561853518b971',
    candidate_commit='5244693ff99860b1d476e76d666ce3c78032d51f',old_object=str(old),candidate_object=str(new),
    bytecode_equal=True,executable_sha256=hashlib.sha256(newcode).hexdigest(),
    executable_instructions=len(newcode)//8,BTF_record_count=len(newrows),BTF_instruction_positions_equal=True,
    BTF_changed_text_B=changed,direct_store_anchors=anchors,
    source_reconstruction_exact_matches=len(anchors),
    measured_cause='The selected copy-tail specialization emits the changed direct stack stores. Their BTF source text changes at the same B indices, while the executable bytes remain identical. No bypass of the changed emitter is present at these anchors.')
(root/'aframe147/instruction-evidence.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ('direct_store_anchors','old_object','candidate_object','measured_cause')}))
for a in anchors:
    print(json.dumps(dict(B=a['B'],P=a['P'],stores=len(a['stores']),offsets=dict(collections.Counter(s['offset'] for s in a['stores'])))))
