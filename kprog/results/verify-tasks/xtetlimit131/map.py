import sys,json,re,hashlib
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit131');R=Path('/workspaces/kprog-raw/xtetlimit131');G=Path('/workspaces/kprog-raw/xtetlimit130/candidate-gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
sys.path.insert(0,str(W/'kprog/x86'));import trusted_specializer as t
m=json.loads((G/'artifacts.json').read_text())
insns,functions,exit_addr,rodata=t.gen.parse_native_linked_program('trusted_x86',G)
s=t.gen.render_program('trusted_x86',insns,functions,kind='raw',exit_addr=exit_addr,rodata16=rodata,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=x['name'],value_offset=x.get('value_offset')) for x in m['maps']],kernel_functions={})
s=t.x86_affine_ranges(s,[insns,*functions.values()],isa=t.gen)
s=s.replace('#include "../x86_sim_local_bpf.h"','#include '+json.dumps(str(W/'kprog/x86/x86_sim_local_bpf.h')))
s=s.replace('\nx86_l_','\n'+'\n'.join(t.x86_range_identity_declarations())+'x86_l_',1)
Path('/var/tmp/kprog-tmp/xtetlimit131').mkdir(exist_ok=True,parents=True);Path('/var/tmp/kprog-tmp/xtetlimit131/reconstructed.c').write_text(s)
lines=s.splitlines(); site={};native=[];last=None
for i,line in enumerate(lines,1):
 match=re.search(r'/\* 0x([0-9a-f]+):',line)
 if match:last='0x'+match[1]
 if last:site[i]=last
for ins in [*insns,*[x for f in functions.values() for x in f]]:native.append(dict(P=hex(ins.addr),mnemonic=ins.mnemonic,operands=ins.operands,raw=ins.raw))
records=json.loads((Path('/workspaces/kprog-raw/xtetlimit131/btf-source-records.json')).read_text());correct=0;incorrect=[]
for r in records:
 if r['file'].endswith('trusted_x86.bpf.c'):
  line=r['line']; exact=0<line<=len(lines) and lines[line-1]==r['text']
  r['exact_line_text_match']=exact
  if exact:
   correct+=1
   if line in site:r['P']=site[line]
  else:incorrect.append(dict(line=line,text=r['text']))
(R/'mapping-check.json').write_text(json.dumps(dict(exact_line_text_matches=correct,unmatched=incorrect),indent=2)+'\n')
mapping=dict(request='post-13aOPX',source_commit='89d853c560a7a833aea1b4b062d4790739236d41',B_sha256=hashlib.sha256((G/'trusted_x86.bpf.o').read_bytes()).hexdigest(),matched_btf_records=correct,B_to_P=records,native=native)
(R/'native-btf-map.json').write_text(json.dumps(mapping,indent=2)+'\n')
print(json.dumps(dict(matched_btf_records=correct,native_instructions=len(native),source_lines=len(lines))))
