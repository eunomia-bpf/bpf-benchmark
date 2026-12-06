import sys,json,os
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit70');sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
P=Path('/workspaces/kprog-raw/xtetlimit70/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
I,functions,end,ro=g.parse_native_linked_program('trusted_x86',P)
from trusted_service import normalize
row=Path('/workspaces/kprog-raw/xtetlimit70/requests.tsv').read_text().split('\t');m=normalize(json.load(open(row[5])))
s=g.render_program('trusted_x86',I,functions,kind='raw',exit_addr=end,rodata16=ro,program_section=m['section'],trusted_map_bindings=[dict(native_symbol=a['name'],value_offset=a.get('value_offset')) for a in m['maps']])

import re,json

lines=s.splitlines();sources={}
evidence=json.loads(Path('/workspaces/kprog-raw/xtetlimit70/new-instruction-evidence.json').read_text())
for row in evidence['source_records'] + evidence['paired_invert_sources']:
    if not row['file'].endswith('trusted_x86.bpf.c'):
        continue
    matches=[j for j,line in enumerate(lines) if line.strip()==row['line'].strip()]
    assert matches
    j=min(matches,key=lambda j:abs(j+1-row['source_line']))
    native=next((line.strip() for line in reversed(lines[:j+1]) if re.search(r'/\* 0x[0-9a-f]+:',line)),None)
    sources[str(row['B'])]=dict(P=native,text=lines[j].strip(),BTF_line=row['source_line'],rendered_line=j+1)
Path('/workspaces/kprog-raw/xtetlimit70/new-source-map.json').write_text(json.dumps(sources,indent=2)+'\n')

report=json.loads(Path('/workspaces/kprog-raw/xtetlimit70/new-instruction-evidence.json').read_text())
report['native_context']=[dict(P=hex(i.addr),op=i.mnemonic,operands=i.operands) for i in I if 0x2230<=i.addr<=0x2254]
report['stop_source']=dict(P='0x2241',op='and edx,0xfffffffc',evidence='B36536 is 32-bit AND immediate -4, between the BTF-mapped P0x223e MOV and P0x2244 load in this native instruction sequence.')
from elftools.elf.elffile import ELFFile
import struct
with (P/'trusted_x86.bpf.o').open('rb') as f:code=ELFFile(f).get_section_by_name('kprobe/trusted').data()
report['new_target_materialization']=[]
for n,r in sources.items():
 if r['P'] and '0x232f:' in r['P']:
  n=int(n);ins=[]
  for k in range(n-5,n+5):
   op,reg,off,imm=struct.unpack_from('<BBhi',code,k*8);ins.append(dict(B=k,opcode=hex(op),dst=reg&15,src=reg>>4,offset=off,immediate=imm))
  report['new_target_materialization'].append(dict(source=r,instructions=ins))
Path('/workspaces/kprog-raw/xtetlimit70/new-instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print('stop P',report['stop_source']['P'],'target source groups',len(report['new_target_materialization']))
