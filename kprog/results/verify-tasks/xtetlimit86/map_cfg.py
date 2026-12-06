import bisect,collections,gzip,hashlib,importlib.util,json,pathlib,re,struct,sys
from elftools.elf.elffile import ELFFile
W=pathlib.Path('/var/tmp/kprog-worktrees/kprog-xtetlimit86'); R=pathlib.Path('/workspaces/kprog-raw/xtetlimit84'); OUT=pathlib.Path('/workspaces/kprog-raw/xtetlimit86')
spec=importlib.util.spec_from_file_location('mapping_adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
d=R/'gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX';art=json.loads((d/'artifacts.json').read_text())
ins,funcs,end,ro=a.gen.parse_native_linked_program('trusted_x86',d)
text=a.gen.render_program('trusted_x86',ins,funcs,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in art['maps']],kernel_functions={})
text=a.x86_affine_ranges(text,[ins,*funcs.values()],isa=a.gen)
text=text.replace('#include "../x86_sim_local_bpf.h"','#include '+json.dumps(str(W/'kprog/x86/x86_sim_local_bpf.h')))
text=text.replace('\nx86_l_','\n'+'\n'.join(a.x86_range_identity_declarations())+'x86_l_',1)
ls=text.splitlines();labels=[(i+1,int(m.group(1),16)) for i,s in enumerate(ls) if (m:=re.match(r'x86_l_([0-9a-f]+):',s))]

allnative={i.addr:i for i in [*ins,*(q for v in funcs.values() for q in v)]}
rows=[]
for addr,i in sorted(allnative.items()):
 if 0x1cf5<=addr<=0x20fb:
  rows.append(dict(P=hex(addr),mnemonic=i.mnemonic,operands=i.operands,reloc_symbol=i.reloc_symbol))
(OUT/'native-cfg.json').write_text(json.dumps(rows,indent=2)+'\n')
records=[]
with (d/'trusted_x86.bpf.o').open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIII',b);st=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(n):return st[n:st.index(0,n)].decode()
 hdr=struct.unpack_from('<HBBIIIIIII',x);start=hdr[3]+hdr[6];limit=start+hdr[7];size,=struct.unpack_from('<I',x,start);pos=start+4
 while pos<limit:
  sec,n=struct.unpack_from('<II',x,pos);pos+=8
  for _ in range(n):
   off,fn,line,lc=struct.unpack_from('<IIII',x,pos);pos+=size
   if string(sec)!='kprobe/trusted':continue
   source=string(line);filename=string(fn);lineno=lc>>10;r=dict(B=off//8,file=filename,line=lineno,source=source)
   if filename.endswith('trusted_x86.bpf.c'):
    candidates=[j for j in range(max(1,lineno-12),min(len(ls),lineno+12)+1) if ls[j-1]==source]
    if candidates:
     mapped=min(candidates,key=lambda j:abs(j-lineno));idx=bisect.bisect_right(labels,(mapped,sys.maxsize))-1;r['P']=hex(labels[idx][1]);r['rendered_line']=mapped
   records.append(r)
(OUT/'B-source-map.json').write_text(json.dumps(records,indent=2)+'\n')
print(json.dumps(dict(native_region_instructions=len(rows),B_source_records=len(records),native_mapped=sum('P'in r for r in records))))
